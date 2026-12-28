from builtins import BaseExceptionGroup
import json
import asyncio
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
import threading
from typing import Dict, List, Optional, Any

from src.agent.tools.mcp_tool import McpClient, McpTool
from src.common.log import logger
from src.agent.tools.workspace_paths import (
    get_builtin_resource_path, get_user_workspace_subdir, get_workspace_base_path, normalize_user_id, sync_user_resource_dir,
)


def read_account_mcp_config(user_id: str) -> Dict[str, Any]:
    """Read the saved configuration without starting MCP clients or loading tools."""
    from src.agent.sandbox.files import open_file

    root = get_workspace_base_path()
    if root is not None:
        try:
            with open_file(root, f"{normalize_user_id(user_id)}/mcps/mcp_config.json") as stream:
                config = json.load(stream)
        except FileNotFoundError:
            pass
        else:
            if not isinstance(config, dict):
                raise ValueError("Invalid MCP configuration")
            return config
    try:
        with get_builtin_resource_path("mcps", "mcp_config.json").open(encoding="utf-8") as stream:
            config = json.load(stream)
    except FileNotFoundError:
        return {}
    if not isinstance(config, dict):
        raise ValueError("Invalid MCP configuration")
    return config


class McpManager:

    _instances: Dict[str, "McpManager"] = {}
    @classmethod
    def get_instance(cls, user_id: Optional[str] = None, refresh: bool = False):
        """Get an instance of the given class."""
        try:
            cache_key = normalize_user_id(user_id)
            if refresh or cache_key not in cls._instances:
                cls._instances[cache_key] = cls(user_id=user_id)
            return cls._instances[cache_key]
        except TypeError:
            logger.debug("Cannot instantiate class %s without arguments", cls)
            return None
        
    def __init__(self, config_path: Optional[str] = None, user_id: Optional[str] = None):
        """
        Initialize McpManager.
        
        Args:
            config_path: Path to the MCP configuration file.
                         If None, defaults to config/mcp_config.json in the project root.
        """
        self.user_id = normalize_user_id(user_id)
        self.discovery_issues: Dict[str, str] = {}
        if config_path:
            self.default_config_path = Path(config_path)
        else:
            self.default_config_path = get_builtin_resource_path("mcps", "mcp_config.json")

        workspace_mcps_dir = sync_user_resource_dir(self.user_id, "mcps")
        self.workspace_config_path = workspace_mcps_dir / "mcp_config.json" if workspace_mcps_dir is not None else None
        self.config_path = self.workspace_config_path if self.workspace_config_path and self.workspace_config_path.exists() else self.default_config_path
        
        self.clients: Dict[str, McpClient] = {}
        self.tools: List[McpTool] = []
        self._is_initialized = False
        self.mcp_configs: Dict[str, Any] = {}
        self.loop = asyncio.new_event_loop()
        self.loop_thread = threading.Thread(target=self.start_loop, daemon=True)
        self.loop_thread.start()

        future = asyncio.run_coroutine_threadsafe(self._initialize(), self.loop)
        try:
            result = future.result()  # You can specify a timeout if desired
            logger.info(f"MCP tools initialized {result}.")
        except Exception as e:
            logger.info(f'Failed in initializing MCP tools: {e}')
            raise e

    def _load_effective_configs(self) -> Dict[str, Any]:
        config_path = self.default_config_path
        if self.workspace_config_path is not None and self.workspace_config_path.exists():
            config_path = self.workspace_config_path
        self.config_path = config_path

        if not config_path.exists():
            logger.warning(f"MCP config file not found at {config_path}")
            return {}

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load MCP config from {config_path}: {e}")
            return {}

    async def _initialize(self):
        """
        Load config, connect to MCP servers, and discover tools.
        """
        if self._is_initialized:
            return

        self.mcp_configs = self._load_effective_configs()
        self.discovery_issues.clear()
        from src.agent import vm
        if vm.required(self.user_id):
            return  # Web catalog may read configuration but cannot start MCP clients.
        if not self.mcp_configs:
            return

        servers = self.mcp_configs.get("mcp_servers", {})
        from src.agent.tools.mcp_oauth import profiles
        reserved = profiles()
        
        for server_name, server_config in servers.items():
            if server_name in reserved:
                continue
            try:
                logger.info(f"Connecting to MCP server: {server_name}")
                client = McpClient()
                await client.connect(server_name, server_config)
                self.clients[server_name] = client
                
                from src.agent.vm.mcp_runtime import DiscoveredTool, definitions, transport
                if not client.tools:
                    self.discovery_issues[server_name] = "empty"
                for row in definitions(client.tools):
                    self.tools.append(DiscoveredTool(server_name, transport(server_config), row, client=client))

            except Exception as e:
                from src.agent.vm.mcp_runtime import discovery_issue
                self.discovery_issues[server_name] = discovery_issue(e, server_config)
                logger.warning("MCP discovery failed for %s", server_name)

        self._is_initialized = True
        logger.info("MCP Manager initialization complete.")
        return self._is_initialized
    
    def start_loop(self):
        asyncio.set_event_loop(self.loop)

        # Set a global exception handler to silently handle cross-task exceptions from MCP SSE connections
        def exception_handler(loop, context):
            exception = context.get('exception')
            if exception:
                # Silently handle cross-task exceptions from MCP SSE connections
                if (isinstance(exception, RuntimeError) and
                        'Attempted to exit cancel scope in a different task' in str(exception)):
                    return  # Silently ignore this type of exception
                if (isinstance(exception, BaseExceptionGroup) and  # noqa
                        'Attempted to exit cancel scope in a different task' in str(exception)):  # noqa
                    return  # Silently ignore this type of exception

            # Other exceptions are handled normally
            loop.default_exception_handler(context)

        self.loop.set_exception_handler(exception_handler)
        self.loop.run_forever()

    def load_mcp_configs(self, refresh: bool = False) -> Dict[str, Any]:
        if refresh:
            self.mcp_configs = self._load_effective_configs()
        return self.mcp_configs or {}
    
    def update_mcp_configs(self, mcp_configs: Dict[str, Any]):
        """Update MCP configurations and save to file."""
        workspace_mcps_dir = get_user_workspace_subdir(self.user_id, "mcps", create=True)
        if workspace_mcps_dir is None:
            raise ValueError("Workspace base_path is not configured; cannot save MCP config")
        self.workspace_config_path = workspace_mcps_dir / "mcp_config.json"
        self.config_path = self.workspace_config_path
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=workspace_mcps_dir, delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(mcp_configs, stream, indent=4)
            os.replace(temporary, self.config_path)
            self.mcp_configs = mcp_configs
            logger.info(f"MCP configs saved to {self.config_path}")
        except Exception as e:
            logger.error(f"Failed to save MCP config to {self.config_path}: {e}")
            raise
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

        self.reload()

    def reload(self):
        future = asyncio.run_coroutine_threadsafe(self._reload_async(), self.loop)
        future.result()
    
    def get_tools(self) -> List[McpTool]:
        """Return the list of loaded MCP tools."""
        return self.tools

    def oauth_tools(self, name: str) -> List[McpTool]:
        from src.agent import vm
        if vm.required(self.user_id):
            return []
        from src.agent.tools import mcp_oauth
        import time

        identity = mcp_oauth.grants(self.user_id).get(name)
        if not identity:
            return []
        cache = self.__dict__.setdefault("_oauth_tools", {})
        cached = cache.get(name)
        if cached and cached[0] == identity and cached[1] > time.monotonic():
            return list(cached[2])
        client = mcp_oauth.OAuthClient(self.user_id, name, identity)
        future = asyncio.run_coroutine_threadsafe(client.list_tools(), self.loop)
        try:
            definitions = future.result(timeout=20)
        except Exception:
            future.cancel()
            logger.warning("Could not discover OAuth tools for MCP connection %s", name)
            return []
        tools = [McpTool(client, item.name, item.description or "", item.inputSchema) for item in definitions]
        cache[name] = (identity, time.monotonic() + 60, tools)
        return tools
    
    def get_client(self, server_name: str) -> Optional[McpClient]:
        """Get an MCP client by server name."""
        return self.clients.get(server_name)

    async def close(self):
        """Close all MCP client connections."""
        for name, client in self.clients.items():
            try:
                await client.close()
                logger.info(f"Closed MCP server connection: {name}")
            except Exception as e:
                logger.error(f"Error closing MCP client {name}: {e}")
        self.clients.clear()
        self.tools.clear()
        self._is_initialized = False

    async def _reload_async(self):
        await self.close()
        await self._initialize()

if __name__ == "__main__":
    async def main():
        mcp_manager = McpManager().get_instance()
        tools = mcp_manager.get_tools()
        logger.info(f"Total MCP tools loaded: {len(tools)}")
        for tool in tools:
            logger.info(f"Tool: {tool.name}, Description: {tool.description}")
            await tool.execute(query="今天天气怎么样")  # Example execution; adjust parameters as needed
        await mcp_manager.close()

    asyncio.run(main())
