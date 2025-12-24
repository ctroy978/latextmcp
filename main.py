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
    return _handle_compilation(latex_code)

def _handle_compilation(latex_code: str) -> str:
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

@mcp.tool()
def list_templates() -> list[str]:
    """
    Lists available LaTeX templates.

    Returns:
        A list of template names.
    """
    template_dir = Path("./templates")
    if not template_dir.exists():
        return []
    
    return [f.stem for f in template_dir.glob("*.tex")]

@mcp.tool()
def generate_handout(template_name: str, title: str, content: str, author: str = "") -> str:
    """
    Generates a handout from a template and content.

    Args:
        template_name: The name of the template to use (e.g., 'academic').
        title: The title of the handout.
        content: The main content of the handout.
        author: The author of the handout (optional).

    Returns:
        A string indicating success or failure.
    """
    template_path = Path("./templates") / f"{template_name}.tex"
    if not template_path.exists():
        return f"Error: Template '{template_name}' not found."
    
    template_text = template_path.read_text(encoding="utf-8")
    
    # Simple placeholder replacement
    latex_code = template_text.replace("{{title}}", title)
    latex_code = latex_code.replace("{{author}}", author)
    latex_code = latex_code.replace("{{content}}", content)
    
    return _handle_compilation(latex_code)

if __name__ == "__main__":
    mcp.run()