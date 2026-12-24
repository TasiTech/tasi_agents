__all__ = ["Agent"]


def __getattr__(name):
    # Guest workers must reserve stdout and set isolated configuration paths
    # before loading the application's logging and storage modules.
    if name == "Agent":
        from src.agent.agent_interface import Agent
        return Agent
    raise AttributeError(name)
