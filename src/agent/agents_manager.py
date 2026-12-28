import os
import traceback
import yaml
from typing import Dict, List, Optional
from pathlib import Path

from src.common import logger
from src.agent.agent_interface import Agent
from src.agent.base_agent import BaseAgent
from src.agent.loop_agent import LoopAgent
from src.agent.llm_agent import LLMAgent
from src.agent.rag_agent import RAGAgent
from src.agent.workflow_agent import WorkflowAgent
from src.agent.live_agent import LiveAgent
from src.agent.live_model import LiveModel
from src.agent.runtime.context import without_sandbox_overrides
from src.agent.tools.workspace_paths import get_builtin_resource_path, normalize_user_id, sync_user_resource_dir

class AgentsManager:
    _agentNameAliases = {
        "root_agent": "loop_agent",
    }

    _agentsDict = {
        "BaseAgent": BaseAgent,
        "LLMAgent": LLMAgent,
        "RAGAgent": RAGAgent,
        "WorkflowAgent": WorkflowAgent,
        "LoopAgent": LoopAgent,
        "LiveAgent": LiveAgent,
        "LiveModel": LiveModel,
    }

    def __init__(self,  user_id: Optional[str] = None):
        """
        Initialize the agents manager.
        
        Args:
            user_id: Optional user ID for loading user-specific agents. If None, will use "default_user".
        """
        self.user_id = normalize_user_id(user_id)

        user_agents_dir = sync_user_resource_dir(self.user_id, "agents")
        if user_agents_dir is None:
            raise ValueError("workspace.base_path is not configured; user agents now require a user workspace directory")
        self.user_agents_dir = user_agents_dir

        self.inner_agents_dir = get_builtin_resource_path("agents")

        logger.debug(
            "AgentsManager directories set to user_agents=%s sync_source=%s for user=%s",
            self.user_agents_dir,
            self.inner_agents_dir,
            self.user_id,
        )

    @classmethod
    def create_agent(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict):
        agent_config = cls._sanitize_agent_config(agent_config)
        agent_class_name = agent_config.get("agent_class", None)

        if agent_class_name is None:
            raise ValueError("Agent class name is not specified in the configuration.")

        if agent_class_name not in cls._agentsDict:
            raise ValueError(f"Unknown agent type: {agent_class_name}")
        
        agent_cls = cls._agentsDict[agent_class_name]
        from src.agent import vm
        if vm.required(user_id):
            from src.agent.vm.routing import is_local_qa
            if not is_local_qa(agent_config, agent_cls):
                raise PermissionError("Only built-in, tool-free LLM and RAG Agents may run on the VM control plane")
        from src.agent.sandbox.context import creation_context

        with creation_context(user_id, session_id, agent_config.get("name", "")):
            return agent_cls.from_config(agent_config, user_id=user_id, session_id=session_id,
                                         args=without_sandbox_overrides(args))

    @staticmethod
    def _sanitize_agent_config(agent_config: Dict) -> Dict:
        sanitized = without_sandbox_overrides(agent_config)
        if isinstance(sanitized.get("args"), dict):
            sanitized["args"] = without_sandbox_overrides(sanitized["args"])
        sanitized.pop("model", None)
        sanitized.pop("model_name", None)
        sanitized.pop("_config_key", None)
        if sanitized.get("agent_class") == "RAGAgent":
            if "refusal_instruction" not in sanitized and "response_instruction" in sanitized:
                sanitized["refusal_instruction"] = sanitized["response_instruction"]
            sanitized.pop("response_instruction", None)
            sanitized.pop("use_knowledge_base", None)
            sanitized.pop("doc_ids", None)
        return sanitized

    def _load_builtin_agent_defaults(self, config_key: str, agent_config: Dict) -> Dict:
        candidate_paths = [
            self.inner_agents_dir / f"{config_key}.yaml",
            self.inner_agents_dir / f"{config_key}.yml",
        ]
        for candidate in candidate_paths:
            if candidate.exists():
                with open(candidate, "r", encoding="utf-8") as f:
                    builtin_config = yaml.safe_load(f)
                if isinstance(builtin_config, dict):
                    return builtin_config

        configured_name = str(agent_config.get("name") or "").strip()
        if not configured_name:
            return {}

        for yaml_file in list(self.inner_agents_dir.glob("*.yaml")) + list(self.inner_agents_dir.glob("*.yml")):
            try:
                with open(yaml_file, "r", encoding="utf-8") as f:
                    builtin_config = yaml.safe_load(f)
                if isinstance(builtin_config, dict) and str(builtin_config.get("name") or "").strip() == configured_name:
                    return builtin_config
            except Exception:
                continue
        return {}

    def _merge_builtin_agent_defaults(self, config_key: str, agent_config: Dict) -> Dict:
        builtin_config = self._load_builtin_agent_defaults(config_key, agent_config)
        if not builtin_config:
            return agent_config
        if builtin_config.get("agent_class") != agent_config.get("agent_class"):
            return agent_config
        merged_config = self._sanitize_agent_config(builtin_config)
        merged_config.update(agent_config)
        return merged_config
        
    def _validate_agent(self, agent_config: Dict) -> bool:
        """
        Validate the current agent configuration.
        
        Returns:
            True if the configuration is valid, False otherwise.
        """
        required_fields = ["name", "agent_class", "instruction"]
        for field in required_fields:
            if field not in agent_config:
                logger.debug(f"Validation Error: Missing required field '{field}'")
                return False
        return True
    
    def load_agent_config(self, agent_name: str) -> Optional[Dict]:
        """
        Load a single agent configuration from a YAML file.
        
        Args:
            agent_name: Name of the agent (filename without extension).
        Returns:
            The agent configuration dictionary, or None if not found.
        """
        agent_name = self._agentNameAliases.get(str(agent_name or "").strip(), agent_name)
        self._validate_agent_filename(agent_name)

        # Built-in resource agents are copied to the user workspace during
        # initialization. Runtime loading only reads the user's agent directory.
        config_file = None
        for ext in ['.yaml', '.yml']:
            candidate = self.user_agents_dir / f"{agent_name}{ext}"
            if candidate.exists():
                config_file = candidate
                break
            
        logger.debug(f"Looking for agent config at: {config_file}")
        if config_file and config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                agent_config = yaml.safe_load(f)
                if not isinstance(agent_config, dict):
                    return None
                agent_config = self._sanitize_agent_config(agent_config)
                return self._merge_builtin_agent_defaults(config_file.stem, agent_config)

        if self.user_agents_dir.exists():
            yaml_files = list(self.user_agents_dir.glob("*.yaml")) + list(self.user_agents_dir.glob("*.yml"))
            for yaml_file in yaml_files:
                try:
                    with open(yaml_file, 'r', encoding='utf-8') as f:
                        agent_config = yaml.safe_load(f)
                    if not isinstance(agent_config, dict):
                        continue
                    if str(agent_config.get("name", "")).strip() == agent_name:
                        logger.debug("Loaded agent config by configured name %s from %s", agent_name, yaml_file)
                        agent_config = self._sanitize_agent_config(agent_config)
                        return self._merge_builtin_agent_defaults(yaml_file.stem, agent_config)
                except Exception as e:
                    logger.debug(f"Error scanning agent config from {yaml_file.name}: {e}")
                    continue

        logger.debug(f"Agent configuration not found: {agent_name}")
        return None
    
    
    def load_all_agents_configs(self) -> Dict[str, Dict]:
        """
        Load all agent configurations from the user agent directory.
        
        Returns:
            Dictionary with agent names as keys and their configurations as values.
            Format: {
                'agent_name_1': {agent_config_dict},
                'agent_name_2': {agent_config_dict},
                ...
            }
        """
        agents_configs = {}
        if not self.user_agents_dir.exists():
            logger.debug(f"Warning: Agent directory not found: {self.user_agents_dir}")
            return agents_configs

        yaml_files = list(self.user_agents_dir.glob("*.yaml")) + list(self.user_agents_dir.glob("*.yml"))
        logger.debug(f"Found {len(yaml_files)} agent config files in {self.user_agents_dir}")

        for yaml_file in yaml_files:
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    agent_config = yaml.safe_load(f)
                    if not isinstance(agent_config, dict):
                        logger.debug(f"Skipping invalid agent config in {yaml_file}")
                        continue

                    agent_config = self._sanitize_agent_config(agent_config)
                    agent_config = self._merge_builtin_agent_defaults(yaml_file.stem, agent_config)
                    agent_config["_config_key"] = yaml_file.stem
                    agent_name = agent_config["name"]
                    if agent_name in agents_configs:
                        logger.debug(
                            "Skipping duplicate agent config for %s from %s; already loaded from %s",
                            agent_name,
                            yaml_file,
                            agents_configs[agent_name].get("_config_key"),
                        )
                        continue
                    agents_configs[agent_name] = agent_config
                    logger.debug(f"Loaded agent: {agent_name} from {yaml_file}")
            except Exception as e:
                logger.debug(f"Error loading agent config from {yaml_file.name}: {e}")
                continue

        return agents_configs
    
    def load_agent(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]:
        """
        Load a single agent configuration from a YAML file.
        
        Args:
            agent_name: Name of the agent (filename without extension).
        Returns:
            An instance of the loaded agent, or None if not found.
        """
        agent_config = self.load_agent_config(agent_name)
        if agent_config is None:
            logger.debug(f"Agent configuration not found: {agent_name}")
            return None

        runtime_args = dict(args or {})
        if runtime_args.pop("_disable_memory", False):
            agent_config = dict(agent_config)
            agent_config["memory"] = False
            logger.info("Agent %s memory disabled for this runtime load.", agent_name)
        
        try:
            agent = AgentsManager.create_agent(agent_config, user_id=user_id, session_id=session_id, args=runtime_args)
            return agent
        except Exception as e:
            from src.agent import vm
            if isinstance(e, PermissionError) and vm.required(user_id):
                raise
            logger.debug(f"Error creating agent {agent_name}: {e} {traceback.format_exc()}")
            return None
    
    def load_all_agents(self) -> Dict[str, Agent]:
        """
        Load all agent configurations from the user_agents directory.
        
        Returns:
            Dictionary with agent names as keys and their instances as values.
            Format: {
                'agent_name_1': agent_instance_1,
                'agent_name_2': agent_instance_2,
                ...
            }
        """
        agents = {}
        agents_configs = self.load_all_agents_configs()
        
        for agent_name, agent_config in agents_configs.items():
            try:
                agent = AgentsManager.create_agent(agent_config, user_id=self.user_id, session_id="", args={})
                agents[agent_name] = agent
                logger.debug(f"Loaded agent instance: {agent_name}")
            except Exception as e:
                logger.debug(f"Error creating agent {agent_name}: {e}")
                continue
        
        return agents

    def save_agent(self, agent_config: Dict, agent_name: str, *, _record_versions=True, _replace=False):
        """
        Save the current agent configuration back to its YAML file.
        """
        agent_config = self._sanitize_agent_config(agent_config)
        self.user_agents_dir.mkdir(parents=True, exist_ok=True)
        target_agent_name = str(agent_config.get("name") or agent_name).strip() or agent_name
        self._validate_agent_filename(agent_name)
        self._validate_agent_filename(target_agent_name)
        if target_agent_name.casefold() == "auto":
            raise ValueError("The agent name auto is reserved for automatic routing")
        if _record_versions:
            from src.agent.catalog import Catalog
            return Catalog().save_agent(self, agent_name, agent_config,
                lambda value: self.save_agent(value, agent_name, _record_versions=False, _replace=True),
                replace=_replace)
        config_file = self.user_agents_dir / f"{target_agent_name}.yaml"
        source_config_file = self.user_agents_dir / f"{agent_name}.yaml"
        existing_file = source_config_file if source_config_file.exists() else config_file
        if existing_file.exists() and not _replace:
            with open(existing_file, 'r', encoding='utf-8') as f:
                existing_config = yaml.safe_load(f)
                if isinstance(existing_config, dict):
                    merged_config = dict(existing_config)
                    merged_config.update(agent_config)
                    agent_config = self._sanitize_agent_config(merged_config)
        
        if not self._validate_agent(agent_config):
            logger.debug("Agent configuration is invalid. Aborting save.")
            raise ValueError("Invalid agent configuration.")

        import tempfile
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.user_agents_dir, prefix=".agent-", suffix=".tmp", delete=False) as f:
                temporary = Path(f.name)
                yaml.safe_dump(agent_config, f, sort_keys=False, allow_unicode=True)
            os.replace(temporary, config_file)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

        if source_config_file != config_file and source_config_file.exists():
            os.remove(source_config_file)
        for ext in (".yaml", ".yml"):
            duplicate_file = self.user_agents_dir / f"{target_agent_name}{ext}"
            if duplicate_file != config_file and duplicate_file.exists():
                os.remove(duplicate_file)


    def delete_agent(self, agent_name: str):
        """
        Delete the agent configuration file.
        """
        self._validate_agent_filename(agent_name)
        for ext in (".yaml", ".yml"):
            config_file = self.user_agents_dir / f"{agent_name}{ext}"
            if config_file.exists():
                os.remove(config_file)
                logger.debug(f"Agent '{agent_name}' configuration deleted.")
                return True

        logger.debug(f"Agent configuration file for '{agent_name}' does not exist in {self.user_agents_dir}.")
        return False

    @staticmethod
    def _validate_agent_filename(name: str):
        if not name or name in {".", ".."} or any(char in name for char in '/\\:'):
            raise ValueError("Invalid agent name")
