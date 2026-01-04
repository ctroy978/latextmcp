import tempfile
from pathlib import Path
from typing import List, Dict, Optional
from fastmcp import FastMCP
from compiler import compile_latex_source, save_artifact, CompilationError, parse_latex_log

mcp = FastMCP("latextMCP")

# Constants
ARTIFACTS_DIR = Path("./artifacts")

# --- Logic Functions (Undecorated for easy testing) ---

def handle_compile_latex(latex_code: str, image_assets: Optional[List[Dict[str, str]]] = None) -> str:
    return _handle_isolated_compilation(latex_code, image_assets)

def handle_generate_handout(
    template_name: str, 
    title: str, 
    content: str, 
    author: str = "",
    image_assets: Optional[List[Dict[str, str]]] = None
) -> str:
    template_path = Path("./templates") / f"{template_name}.tex"
    if not template_path.exists():
        return f"Error: Template '{template_name}' not found."
    
    template_text = template_path.read_text(encoding="utf-8")
    
    # Simple placeholder replacement
    latex_code = template_text.replace("{{title}}", title)
    latex_code = latex_code.replace("{{author}}", author)
    latex_code = latex_code.replace("{{content}}", content)
    
    return _handle_isolated_compilation(latex_code, image_assets)

def _handle_isolated_compilation(latex_code: str, assets: Optional[List[Dict[str, str]]] = None) -> str:
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir)
            pdf_path, log = compile_latex_source(latex_code, work_dir, assets)
            artifact_path = save_artifact(pdf_path, ARTIFACTS_DIR)
            return f"Successfully compiled PDF.\nDownload Link/Path: {artifact_path}"
    except CompilationError as e:
        errors = parse_latex_log(e.log)
        error_summary = "\n".join(errors)
        return f"Compilation failed:\n{error_summary}\n\nFull Log (truncated):\n{e.log[-500:]}"
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"

# --- MCP Tool Definitions ---

@mcp.tool()
def ping() -> str:
    """A simple ping tool."""
    return "pong"

@mcp.tool()
def compile_latex(latex_code: str, image_assets: Optional[List[Dict[str, str]]] = None) -> str:
    """
    POWER USER TOOL: Compiles raw LaTeX code into a PDF. 
    Use this ONLY when:
    1. The user requires complex mathematical notation, custom diagrams (TikZ), or specialized scientific formatting.
    2. The user requests a custom layout that is not supported by standard templates.
    3. The user provides their own full LaTeX source code.
    
    Args:
        latex_code: The full LaTeX source code (including preamble).
        image_assets: Optional list of images to include. 
                     Format: [{"source_path": "/path/to/img.png", "target_name": "img.png"}]
    """
    return handle_compile_latex(latex_code, image_assets)

@mcp.tool()
def list_templates() -> list[str]:
    """
    Lists available LaTeX templates. Use this to discover available formats before calling generate_handout.
    """
    template_dir = Path("./templates")
    if not template_dir.exists(): return []
    return [f.stem for f in template_dir.glob("*.tex")]

@mcp.tool()
def generate_handout(
    template_name: str, 
    title: str, 
    content: str, 
    author: str = "",
    image_assets: Optional[List[Dict[str, str]]] = None
) -> str:
    """
    PREFERRED TOOL: Generates a professionally formatted handout from a template.
    Use this for: Quizzes, Syllabus, Reading Material, Announcements, and most standard faculty documents.
    It ensures consistent branding and formatting without requiring the AI to write complex LaTeX boilerplate.

    Args:
        template_name: The name of the template (e.g., 'academic', 'modern').
        title: The title of the document.
        content: The main body text. You can use standard LaTeX commands inside the content (like \\textbf{} or \\begin{enumerate}).
        author: The faculty member's name.
        image_assets: Optional list of images to include.
    """
    return handle_generate_handout(template_name, title, content, author, image_assets)

if __name__ == "__main__":
    mcp.run()