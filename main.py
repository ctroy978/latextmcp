from fastmcp import FastMCP
from pathlib import Path
from compiler import compile_latex_source, CompilationError, parse_latex_log

mcp = FastMCP("latextMCP")

@mcp.tool()
def ping() -> str:
    """A simple ping tool to check if the server is running."""
    return "pong"

@mcp.tool()
def compile_latex(latex_code: str) -> str:
    """
    Compiles LaTeX code into a PDF.

    Args:
        latex_code: The LaTeX source code to compile.

    Returns:
        A string indicating success (with path) or failure (with error log).
    """
    output_dir = Path("./_output")
    
    try:
        pdf_path, log = compile_latex_source(latex_code, output_dir)
        return f"Successfully compiled PDF: {pdf_path}"
    except CompilationError as e:
        errors = parse_latex_log(e.log)
        error_summary = "\n".join(errors)
        return f"Compilation failed:\n{error_summary}\n\nFull Log (truncated):\n{e.log[-500:]}"
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"

if __name__ == "__main__":
    mcp.run()