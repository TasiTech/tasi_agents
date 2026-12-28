import os
import sys
import importlib.util
import inspect
import pathlib
import traceback
from typing import Dict, List, Optional


sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.common import logger
from src.agent.tools.base_tool import BaseTool
from src.agent.tools.mcps_manager import McpManager
from src.agent.tools.skills_manager import SkillsManager
from src.agent.tools.workspace_paths import get_user_workspace_subdir, normalize_user_id

class ToolsManager:
    _instances: Dict[str, "ToolsManager"] = {}

    def __init__(self, tools_dir: Optional[str] = None, user_id: Optional[str] = None):
        self.user_id = normalize_user_id(user_id)
        if tools_dir:
            self.default_tools_dir = pathlib.Path(tools_dir)
        else:
            # default: src/agent/tools
            self.default_tools_dir = pathlib.Path(__file__).parent

        self.workspace_tools_dir = get_user_workspace_subdir(self.user_id, "tools", create=False)

        logger.info(
            "Tools directories set to builtin=%s workspace=%s for user=%s",
            self.default_tools_dir,
            self.workspace_tools_dir,
            self.user_id,
        )

        self.mcps_manager = McpManager.get_instance(user_id=self.user_id)
        self.skills_manager = SkillsManager.get_instance(user_id=self.user_id)

        self.tools: List[BaseTool] = []
        self.mcp_tools: List[BaseTool] = []
        self.function_tools: List[BaseTool] = []
        self.skill_tools: List[BaseTool] = []

        self._load_tools()

    @property
    def tools_dir(self) -> pathlib.Path:
        """Compatibility alias for callers expecting a single tool directory."""
        return self.workspace_tools_dir or self.default_tools_dir

    def _iter_tool_dirs(self) -> List[pathlib.Path]:
        directories: List[pathlib.Path] = []
        from src.agent import vm
        from src.agent.sandbox import sandbox_service
        if self.workspace_tools_dir is not None and not vm.required(getattr(self, "user_id", "")) and not sandbox_service.host_imports_blocked():
            directories.append(self.workspace_tools_dir)
        directories.append(self.default_tools_dir)
        return directories

    def _import_module_from_path(self, path: pathlib.Path):
        name = f"{path.stem}_{abs(hash(str(path.resolve())))}"
        spec = importlib.util.spec_from_file_location(name, str(path))
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot import module from {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore
        return module

    def _instantiate_tool_class(self, tool_cls):
        try:
            signature = inspect.signature(tool_cls)
            if "user_id" in signature.parameters:
                return tool_cls(user_id=self.user_id)
        except Exception:
            pass
        return tool_cls()
    

    def _load_tools(self) -> List[BaseTool]:
        """Load tools from the tools directory and also load function-based tools.

        If `tool_names` is provided, only return tools whose `name` is in the list.
        """

        self.tools = []
        self.mcp_tools = []
        self.function_tools = []
        self.skill_tools = []
        seen_tool_names = set()

        for tool_dir in self._iter_tool_dirs():
            if not tool_dir.exists():
                continue

            for p in sorted(tool_dir.iterdir()):
                if not p.is_file() or p.suffix != ".py":
                    continue
                if p.name.startswith("__") or p.name in ["base_tool.py", 
                                                         "skill_tool.py",
                                                         "mcp_tool.py", 
                                                         "skills_manager.py", 
                                                         "mcps_manager.py", 
                                                         "tools_manager.py",
                                                         "workspace_paths.py"]:
                    continue

                try:
                    logger.info("Importing tool module from %s", p)
                    module = self._import_module_from_path(p)
                except Exception:
                    logger.error("Failed to import tool module %s: %s", p, traceback.format_exc())
                    continue

                for obj in vars(module).values():
                    try:
                        logger.debug(f"Inspecting object {type(obj)} in module {module} issubclass BaseTool {issubclass(obj, BaseTool)}")
                        if inspect.isclass(obj) and issubclass(obj, BaseTool) and obj is not BaseTool:
                            try:
                                tool_instance = self._instantiate_tool_class(obj)
                            except TypeError:
                                # cannot instantiate without args; skip
                                logger.debug("Skipping tool class that cannot be instantiated without args: %s", obj)
                                continue
                            if getattr(tool_instance, "name", "") in seen_tool_names:
                                continue
                            logger.info("Loaded tool: %s", tool_instance.name)
                            tool_instance._tasi_workspace_tool = bool(self.workspace_tools_dir and p.is_relative_to(self.workspace_tools_dir))
                            self.tools.append(tool_instance)
                            seen_tool_names.add(tool_instance.name)
                    except Exception:
                        continue

        #load mcp tools
        try:
            logger.info("Loading MCP tools")
            mcps_tools = self.mcps_manager.get_tools()
            self.mcp_tools = list(mcps_tools)
            logger.info("Loaded %d MCP tools", len(mcps_tools))
        except Exception:
            logger.error("Failed to load MCP tools: %s", traceback.format_exc())

        # load skill-based tools
        try:
            logger.info("Loading skill tools")
            self.skill_tools = self.skills_manager.get_skills()
            logger.info("Loaded %d skill tools", len(self.skill_tools))
        except Exception:
            logger.error("Failed to load skill tools: %s", traceback.format_exc())

        return self.tools + self.function_tools + self.mcp_tools + self.skill_tools

    def _get_all_root_tools(self) -> List[BaseTool]:
        return self.tools + self.function_tools + self.skill_tools

    def get_tools(self, tool_names: Optional[List[str]] = None) -> List[BaseTool]:
        logger.info(f"Getting tools from ToolsManager {tool_names}")
        for tool in self.tools:
            logger.debug(f"Available tool: {getattr(tool, 'name', 'unknown')}")

        if tool_names is None or len(tool_names) == 0 or any(str(name).strip().upper() == "ALL" for name in tool_names):
            root_tools = self._get_all_root_tools()
            logger.info("Returning all root tools without implicit MCP tools: %d", len(root_tools))
            return root_tools

        tools = []
        for name in tool_names:
            if name.startswith("mcps."):
                # ensure MCP tools are loaded
                mcp_server_name = name.split(".", 1)[1]
                from src.agent.tools.mcp_oauth import grants, profiles

                if mcp_server_name in profiles() or mcp_server_name in grants(self.user_id):
                    tools.extend(self.mcps_manager.oauth_tools(mcp_server_name))
                    continue
                for tool in self.mcp_tools:
                    if getattr(tool, 'mcp_server_name', '') == mcp_server_name:
                        tools.append(tool)
            elif name.startswith("functions."):
                function_name = name.split(".", 1)[1]
                for tool in self.function_tools:
                    if getattr(tool, 'name', '') == function_name:
                        tools.append(tool)
            elif name.startswith("skills."):
                skill_name = name.split(".", 1)[1]
                for tool in self.skill_tools:
                    if (
                        getattr(tool, 'name', '') == skill_name
                        or getattr(tool, 'display_name', '') == skill_name
                        or getattr(tool, 'metadata', {}).get('name') == skill_name
                    ):
                        tools.append(tool)
            else:
                tool_name = name
                # Try to extract tool name if it has a prefix (e.g. "tools.my_tool")
                if "." in name:
                    try:
                        tool_name = name.split(".", 1)[1]
                    except IndexError:
                        tool_name = name
                
                logger.debug(f"Searching for tool: {tool_name}")
                matching = [tool for tool in self.mcp_tools if tool.name == tool_name]
                if matching:
                    tools.extend(matching)
                    continue
                found = False

                # 1. Search in class-based tools
                for tool in self.tools:
                    logger.debug(f"Checking tool: {getattr(tool, 'name', 'unknown')}")
                    if getattr(tool, 'name', '') == tool_name:
                        tools.append(tool)
                        found = True
                        break
                
                # 2. Search in function-based tools (fallback)
                if not found:
                     for tool in self.function_tools:
                        if getattr(tool, 'name', '') == tool_name:
                            tools.append(tool)
                            found = True
                            break
                
                if not found:
                    logger.warning(f"Tool not found: {tool_name} (original: {name})")
                        
        logger.info(f"Loaded total {len(tools)} tools.")
        return tools
    
    @classmethod
    def get_instance(cls, user_id: Optional[str] = None, refresh: bool = False):
        """Get an instance of the given class."""
        from src.agent.vm import bridge
        if bridge.channel is not None:
            return bridge.channel.tools
        try:
            cache_key = normalize_user_id(user_id)
            if refresh or cache_key not in cls._instances:
                cls._instances[cache_key] = cls(user_id=user_id)
            return cls._instances[cache_key]
        except TypeError:
            logger.debug("Cannot instantiate class %s without arguments", cls)
            return None

    def save_tool(self, tool_name: str, tool_content: str):
        """Save a tool file under the tools directory with given content."""
        target_dir = get_user_workspace_subdir(self.user_id, "tools", create=True)
        if target_dir is None:
            raise ValueError("Workspace base_path is not configured; cannot save tool")
        target = target_dir / f"{tool_name}.py"
        with open(target, "w", encoding="utf-8") as f:
            f.write(tool_content)
        self._load_tools()

    def delete_tool(self, tool_name: str):
        target_dir = get_user_workspace_subdir(self.user_id, "tools", create=False)
        if target_dir is None:
            raise ValueError("Workspace base_path is not configured; cannot delete tool")
        target = target_dir / f"{tool_name}.py"
        if target.exists():
            target.unlink()
            self._load_tools()
        else:
            raise FileNotFoundError(f"User workspace tool file not found: {target}")
        

    def load_mcp_configs(self):
        """Load all MCP configurations from the tools directory."""
        return self.mcps_manager.load_mcp_configs(refresh=True)
    

    def update_mcp_config(self, mcp_config: dict):
        """Update the MCP configuration for a specific server."""
        self.mcps_manager.update_mcp_configs(mcp_config)
        self.mcp_tools = list(self.mcps_manager.get_tools())

    def get_skills_names(self) -> List[str]:
        """Load skill names."""
        self.skill_tools = self.skills_manager.load_skills()
        self.skills_manager.skill_tools = self.skill_tools
        return self.skills_manager.get_skills_names()

    def get_skill_display_names(self) -> List[str]:
        """Load unique skill display names for UI."""
        self.skill_tools = self.skills_manager.load_skills()
        self.skills_manager.skill_tools = self.skill_tools
        return self.skills_manager.get_skill_display_names()

    def get_skills_details(self):
        """Load skill details."""
        self.skill_tools = self.skills_manager.load_skills()
        self.skills_manager.skill_tools = self.skill_tools
        return self.skills_manager.get_skills_details()

    def delete_skill(self, skill_dir: str) -> bool:
        """Delete a skill and refresh loaded skill tools."""
        deleted = self.skills_manager.delete_skill(skill_dir)
        self.skill_tools = self.skills_manager.get_skills()
        return deleted


    def upload_skill_archive(self, archive_name: str, archive_bytes: bytes, *, install_dependencies: bool = True):
        """Upload a skill archive to user workspace and install dependencies."""
        result = self.skills_manager.upload_skill_archive(
            archive_name=archive_name, archive_bytes=archive_bytes, install_dependencies=install_dependencies,
        )
        self.skill_tools = self.skills_manager.get_skills()
        return result
