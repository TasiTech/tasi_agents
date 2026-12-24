import asyncio
from typing import Any, Dict, List, Optional
from contextlib import AsyncExitStack
from datetime import timedelta

from src.common.log import logger
from src.agent.tools.base_tool import BaseTool, ToolResult


class McpClient:
    def __init__(self, ):
        from mcp import ClientSession
        self.session: Optional[ClientSession] = None
        self.tools: list = None
        self._exit_stack = AsyncExitStack()
        self.resources: bool = False
        self._last_mcp_server_name = None
        self._last_mcp_server = None
        self.client_id = None  # For replacing in MCPManager.clients
        self._loop = None

    async def connect(self, server_name, server_config):
        from src.agent.vm.routing import block_host_tools
        block_host_tools()
        self._loop = asyncio.get_running_loop()
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.sse import sse_client
        from mcp.client.stdio import stdio_client
        from mcp.client.streamable_http import streamablehttp_client
        """Connect to an MCP server and retrieve the available tools."""
        # Save parameters
        self._last_mcp_server_name = server_name
        self._last_mcp_server = server_config

        try:
            if 'url' in server_config:
                from functools import partial
                import httpx
                from src.agent.vm.mcp_runtime import tls_verification
                verify = tls_verification(server_config)
                client_options = {}
                if verify is not True:
                    client_options["httpx_client_factory"] = partial(
                        httpx.AsyncClient, verify=verify, trust_env=False, follow_redirects=False)
                url = server_config.get('url')
                sse_read_timeout = server_config.get('sse_read_timeout', 300)
                logger.info(f'{server_name} sse_read_timeout: {sse_read_timeout}s')
                if server_config.get('type', 'sse') == 'streamable-http':
                    # streamable-http mode
                    """streamable-http mode mcp example:
                    {"mcpServers": {
                            "streamable-mcp-server": {
                            "type": "streamable-http",
                            "url":"http://0.0.0.0:8000/mcp"
                            }
                        }
                    }
                    """
                    headers = server_config.get('headers', {})
                    self._streams_context = streamablehttp_client(
                        url=url, headers=headers, sse_read_timeout=timedelta(seconds=sse_read_timeout), **client_options)
                    read_stream, write_stream, get_session_id = await self._exit_stack.enter_async_context(
                        self._streams_context)
                    self._session_context = ClientSession(read_stream, write_stream)
                    self.session = await self._exit_stack.enter_async_context(self._session_context)
                else:
                    # sse mode
                    headers = server_config.get('headers', {'Accept': 'text/event-stream'})
                    self._streams_context = sse_client(url, headers, sse_read_timeout=sse_read_timeout, **client_options)
                    streams = await self._exit_stack.enter_async_context(self._streams_context)
                    self._session_context = ClientSession(*streams)
                    self.session = await self._exit_stack.enter_async_context(self._session_context)
            else:
                from src.agent.sandbox import sandbox_service
                if sandbox_service.host_imports_blocked():
                    raise PermissionError("Local stdio MCP servers are disabled in sandbox mode. Use an independently isolated remote MCP server.")
                server_params = StdioServerParameters(command=server_config['command'],
                                                      args=server_config['args'],
                                                      env=server_config.get('env', None))
                stdio_transport = await self._exit_stack.enter_async_context(stdio_client(server_params))
                self.stdio, self.write = stdio_transport
                self.session = await self._exit_stack.enter_async_context(ClientSession(self.stdio, self.write))
                logger.info(
                    f'Initializing a MCP stdio_client, if this takes forever, please check the config of this mcp server: {server_name}'
                )

            await self.session.initialize()
            from src.agent.vm.mcp_runtime import list_all
            self.tools = await list_all(self.session)
            try:
                list_resources = await self.session.list_resources()  # Check if the server has resources
                if list_resources.resources:
                    self.resources = True
            except Exception:
                # logger.info(f"No list resources: {e}")
                pass
        except Exception:
            logger.warning("Failed to connect to MCP service")
            raise

    async def reconnect(self):
        if self.client_id is None:
            raise RuntimeError(
                'Cannot reconnect: client_id is None. This usually means the client was not properly registered in MCPManager.'
            )
        new_client = McpClient()
        new_client.client_id = self.client_id
        await new_client.connect(self._last_mcp_server_name, self._last_mcp_server)
        return new_client

    async def list_tools(self):
        """List available tools from the MCP server."""
        if not self.session:
            raise RuntimeError("Client not connected")
        from src.agent.vm.mcp_runtime import list_all
        return await list_all(self.session)

    async def call_tool(self, name: str, arguments: Dict[str, Any]):
        """Call a tool on the MCP server."""
        from src.agent.vm.routing import block_host_tools
        block_host_tools()
        from src.agent.sandbox import sandbox_service
        if sandbox_service.host_imports_blocked() and not (self._last_mcp_server or {}).get("url"):
            raise PermissionError("Local stdio MCP servers cannot bypass sandbox execution; use an isolated remote server")
        # Check if we are in the correct loop
        current_loop = asyncio.get_running_loop()
        if self._loop and current_loop != self._loop:
            logger.debug(f"Dispatching McpTool call to loop {self._loop} from {current_loop}")
            future = asyncio.run_coroutine_threadsafe(self._call_tool_impl(name, arguments), self._loop)
            return await asyncio.wrap_future(future)
        
        return await self._call_tool_impl(name, arguments)
    
    async def _call_tool_impl(self, name: str, arguments: Dict[str, Any]): 
        if not self.session:
            raise RuntimeError("Client not connected")

        try:
            logger.debug(f'Pinging MCP server before calling tool {name}')
            await self.session.send_ping()
        except Exception as e:
            logger.warning(f'Ping failed, trying to reconnect MCP client: {e}')
            new_client = await self.reconnect()
            self.session = new_client.session
        logger.debug(f'Calling MCP tool {name} with arguments: {arguments}')
        result = await self.session.call_tool(name, arguments)
        return result

    async def close(self):
        """Close the connection to the MCP server."""
        await self._exit_stack.aclose()


class McpTool(BaseTool):
    """A tool that wraps an MCP tool."""

    def __init__(self, client: McpClient, name: str, description: str, parameters: Dict[str, Any]):
        self.client = client
        self._mcp_server_name = client._last_mcp_server_name
        self._name = name
        self._description = description
        self._parameters = parameters
        self._type = "mcp"

    @property
    def type(self) -> str:
        return self._type

    @property
    def mcp_server_name(self) -> str:
        return self._mcp_server_name
    
    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    @property
    def parameters(self) -> Dict[str, Any]:
        return self._parameters

    async def execute(self, **kwargs) -> ToolResult:
        try:
            logger.info(f"Calling MCP tool '{self.name}' on server '{self.mcp_server_name}' with args: {kwargs}")
            # The client should already be connected
            result = await self.client.call_tool(self.name, kwargs)
            logger.info(f"Received result from MCP tool '{self.name}': {result}")
            # Extract content from result
            output_text = ""
            if result and hasattr(result, 'content'):
                for content in result.content:
                    if hasattr(content, 'text'):
                        output_text += content.text + "\n"
                    else:
                        output_text += str(content) + "\n"
            
            is_error = False
            if result and hasattr(result, 'isError'):
                is_error = result.isError

            return ToolResult(success=not is_error, content=output_text.strip())
        except Exception as e:
            return ToolResult(success=False, error=str(e))
