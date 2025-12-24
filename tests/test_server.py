import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path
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

@pytest.mark.asyncio
async def test_compile_latex_tool_success(mcp):
    latex_code = r"\documentclass{article}\begin{document}Hello\end{document}"
    
    with patch("main.compile_latex_source") as mock_compile:
        # Mock successful compilation
        mock_pdf_path = Path("/tmp/output.pdf")
        mock_compile.return_value = (mock_pdf_path, "Log output")
        
        async with Client(mcp) as client:
            result = await client.call_tool("compile_latex", {"latex_code": latex_code})
            
            # Verify the tool calls the compiler
            mock_compile.assert_called_once()
            assert mock_compile.call_args[0][0] == latex_code
            
            # Verify the result contains the path and status
            assert "Successfully compiled" in result.data
            assert str(mock_pdf_path) in result.data

@pytest.mark.asyncio
async def test_compile_latex_tool_failure(mcp):
    latex_code = r"\invalid"
    
    with patch("main.compile_latex_source") as mock_compile:
        # Mock failed compilation
        # We need to import CompilationError from where it's defined
        from compiler import CompilationError
        mock_compile.side_effect = CompilationError("Compilation failed", "Undefined control sequence")
        
        async with Client(mcp) as client:
            # We expect the tool to catch the exception and return a useful error message
            # rather than crashing.
            result = await client.call_tool("compile_latex", {"latex_code": latex_code})
            
            assert "Compilation failed" in result.data
            assert "Undefined control sequence" in result.data

@pytest.mark.asyncio
async def test_list_templates_tool(mcp):
    async with Client(mcp) as client:
        result = await client.call_tool("list_templates", {})
        assert "academic" in result.data
        assert "modern" in result.data

@pytest.mark.asyncio
async def test_generate_handout_tool(mcp):
    with patch("main.compile_latex_source") as mock_compile:
        mock_pdf_path = Path("/tmp/handout.pdf")
        mock_compile.return_value = (mock_pdf_path, "Log output")
        
        async with Client(mcp) as client:
            result = await client.call_tool("generate_handout", {
                "template_name": "academic",
                "title": "My Handout",
                "content": "This is the content.",
                "author": "Teacher"
            })
            
            assert "Successfully compiled PDF" in result.data
            assert str(mock_pdf_path) in result.data
            
            # Verify compilation called with replaced placeholders
            compiled_latex = mock_compile.call_args[0][0]
            assert "\\title{My Handout}" in compiled_latex
            assert "This is the content." in compiled_latex
