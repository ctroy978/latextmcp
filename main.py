from fastmcp import FastMCP

mcp = FastMCP("latextMCP")

@mcp.tool()
def ping() -> str:
    """A simple ping tool to check if the server is running."""
    return "pong"

if __name__ == "__main__":
    mcp.run()