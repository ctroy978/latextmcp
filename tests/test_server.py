import pytest
from fastmcp import FastMCP, Client

@pytest.fixture
def mcp():
    from main import mcp
    return mcp

@pytest.mark.asyncio
async def test_ping_tool(mcp):
    async with Client(mcp) as client:
        result = await client.call_tool("ping", {})
        assert result.data == "pong"
