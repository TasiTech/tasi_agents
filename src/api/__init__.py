from __future__ import annotations

from importlib import import_module


_EXPORTS = {
    "bi_streaming_chat_api": ("src.api.chat_api", "bi_streaming_chat_api"),
    "gpt_realtime_chat_api": ("src.api.chat_api", "gpt_realtime_chat_api"),
    "interact_chat_api": ("src.api.chat_api", "interact_chat_api"),
    "upload_doc": ("src.api.sys_api.doc_api", "upload_doc"),
    "doc_list": ("src.api.sys_api.doc_api", "doc_list"),
    "doc_info": ("src.api.sys_api.doc_api", "doc_info"),
    "delete_doc": ("src.api.sys_api.doc_api", "delete_doc"),
    "get_apps_api": ("src.api.sys_api.apps_api", "get_apps_api"),
    "create_apps_api": ("src.api.sys_api.apps_api", "create_apps_api"),
    "update_apps_api": ("src.api.sys_api.apps_api", "update_apps_api"),
    "delete_apps_api": ("src.api.sys_api.apps_api", "delete_apps_api"),
    "get_agents_api": ("src.api.sys_api.agent_api", "get_agents_api"),
    "create_agents_api": ("src.api.sys_api.agent_api", "create_agents_api"),
    "update_agents_api": ("src.api.sys_api.agent_api", "update_agents_api"),
    "delete_agents_api": ("src.api.sys_api.agent_api", "delete_agents_api"),
    "generate_workflow_api": ("src.api.sys_api.agent_api", "generate_workflow_api"),
    "get_agent_settings_api": ("src.api.sys_api.agent_api", "get_agent_settings_api"),
    "update_agent_settings_api": ("src.api.sys_api.agent_api", "update_agent_settings_api"),
    "get_mcps_api": ("src.api.sys_api.agent_api", "get_mcps_api"),
    "get_tools_api": ("src.api.sys_api.agent_api", "get_tools_api"),
    "update_mcp_configs_api": ("src.api.sys_api.agent_api", "update_mcp_configs_api"),
    "get_llms_api": ("src.api.sys_api.llm_api", "get_llms_api"),
    "update_llm_configs_api": ("src.api.sys_api.llm_api", "update_llm_configs_api"),
    "get_settings_api": ("src.api.sys_api.settings_api", "get_settings_api"),
    "update_settings_api": ("src.api.sys_api.settings_api", "update_settings_api"),
    "register_user_api": ("src.api.sys_api.user_api", "register_user_api"),
    "login_user_api": ("src.api.sys_api.user_api", "login_user_api"),
    "get_user_profile_api": ("src.api.sys_api.user_api", "get_user_profile_api"),
    "update_user_profile_api": ("src.api.sys_api.user_api", "update_user_profile_api"),
    "list_users_api": ("src.api.sys_api.user_api", "list_users_api"),
    "add_user_phone_api": ("src.api.sys_api.user_api", "add_user_phone_api"),
    "delete_user_api": ("src.api.sys_api.user_api", "delete_user_api"),
    "get_skills_api": ("src.api.sys_api.agent_api", "get_skills_api"),
    "delete_skills_api": ("src.api.sys_api.agent_api", "delete_skills_api"),
    "upload_skills_api": ("src.api.sys_api.agent_api", "upload_skills_api"),
    "append_history_api": ("src.api.sys_api.history_api", "append_history_api"),
    "get_history_api": ("src.api.sys_api.history_api", "get_history_api"),
    "get_history_sessions_api": ("src.api.sys_api.history_api", "get_history_sessions_api"),
    "delete_history_api": ("src.api.sys_api.history_api", "delete_history_api"),
    "list_tasks_api": ("src.api.sys_api.tasks_api", "list_tasks_api"),
    "create_task_api": ("src.api.sys_api.tasks_api", "create_task_api"),
    "update_task_api": ("src.api.sys_api.tasks_api", "update_task_api"),
    "delete_task_api": ("src.api.sys_api.tasks_api", "delete_task_api"),
    "run_task_now_api": ("src.api.sys_api.tasks_api", "run_task_now_api"),
    "list_live_queue_tasks_api": ("src.api.sys_api.tasks_api", "list_live_queue_tasks_api"),
}

__all__ = list(_EXPORTS.keys())


def __getattr__(name: str):
    if name not in _EXPORTS:
        raise AttributeError(f"module 'src.api' has no attribute {name!r}")

    module_name, attr_name = _EXPORTS[name]
    module = import_module(module_name)
    value = getattr(module, attr_name)
    globals()[name] = value
    return value
