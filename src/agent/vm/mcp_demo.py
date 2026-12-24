"""Connection examples only. Tool names and schemas come from tools/list."""

HTTP_ENDPOINT = "http://127.0.0.1:8765/mcp"


def demo_connections():
    return [
        {"name": "demo_stdio", "transport": "stdio", "command": "python",
         "args": ["-I", "-B", "/opt/tasi/src/agent/vm/mcp_demo_server.py", "stdio"]},
        {"name": "demo_http", "transport": "streamable-http", "url": HTTP_ENDPOINT},
    ]


def matches_example(example, config):
    if not isinstance(config, dict):
        return False
    if example["transport"] == "stdio":
        return (config.get("type", "stdio") == "stdio" and "url" not in config
                and config.get("command") == example["command"] and config.get("args") == example["args"]
                and not config.get("env"))
    return (config.get("type") == "streamable-http" and "command" not in config
            and config.get("url") == example["url"] and not config.get("headers"))
