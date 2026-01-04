import subprocess
import os
import shutil
import uuid
from pathlib import Path
from typing import Tuple, List, Dict, Optional

class CompilationError(Exception):
    """Raised when LaTeX compilation fails."""
    def __init__(self, message: str, log: str):
        super().__init__(message)
        self.log = log

def compile_latex_source(
    latex_code: str, 
    work_dir: Path, 
    assets: Optional[List[Dict[str, str]]] = None
) -> Tuple[Path, str]:
    """
    Compiles a string of LaTeX code into a PDF within a specified work directory.

    Args:
        latex_code: The LaTeX source code string.
        work_dir: The directory where compilation occurs.
        assets: Optional list of assets to copy into work_dir. 
                Each asset should be {"source_path": str, "target_name": str}.

    Returns:
        A tuple containing:
        - The Path to the generated PDF (inside work_dir).
        - The stdout/log output from the compilation process.

    Raises:
        CompilationError: If pdflatex returns a non-zero exit code.
    """
    work_dir.mkdir(parents=True, exist_ok=True)

    # Copy assets
    if assets:
        for asset in assets:
            src = Path(asset["source_path"])
            dst = work_dir / asset["target_name"]
            if src.exists():
                shutil.copy2(src, dst)
            else:
                # We could raise an error here or just log it. 
                # For now, let's assume assets must exist.
                raise FileNotFoundError(f"Asset not found: {src}")

    # Define file paths
    job_name = "output"
    tex_file = work_dir / f"{job_name}.tex"
    pdf_file = work_dir / f"{job_name}.pdf"

    # Write LaTeX code to file
    tex_file.write_text(latex_code, encoding="utf-8")

    try:
        # Run pdflatex
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                f"-output-directory={str(work_dir)}",
                str(tex_file)
            ],
            capture_output=True,
            text=True,
            check=False,
            cwd=str(work_dir) # Run in the work dir context
        )

        log_output = result.stdout + "\n" + result.stderr

        if result.returncode != 0:
            raise CompilationError("LaTeX compilation failed.", log_output)

        if not pdf_file.exists():
             raise CompilationError("pdflatex exited successfully but PDF was not created.", log_output)

        return pdf_file, log_output

    except FileNotFoundError:
        raise RuntimeError("pdflatex command not found. Please ensure a LaTeX distribution is installed.")

def save_artifact(pdf_path: Path, artifacts_dir: Path, original_filename: str = "output.pdf") -> Path:
    """
    Moves a compiled PDF to a persistent artifacts directory with a unique name.

    Args:
        pdf_path: Current path to the PDF.
        artifacts_dir: Target directory for persistent storage.
        original_filename: Preferred base name (will be suffixed with UUID).

    Returns:
        The new Path to the artifact.
    """
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    
    unique_id = uuid.uuid4().hex[:8]
    base_name = Path(original_filename).stem
    new_name = f"{base_name}_{unique_id}.pdf"
    target_path = artifacts_dir / new_name
    
    shutil.copy2(pdf_path, target_path)
    return target_path.absolute()

def parse_latex_log(log: str) -> List[str]:
    """
    Parses a LaTeX log string and returns a list of error messages.
    """
    errors = []
    lines = log.splitlines()
    current_error = []
    
    for line in lines:
        if line.startswith("!"):
            if current_error:
                errors.append("\n".join(current_error))
            current_error = [line]
        elif current_error:
            # Simple heuristic: stop on empty line or next error
            if line.strip() == "":
                pass 
            current_error.append(line)
    
    if current_error:
        errors.append("\n".join(current_error))
        
    return errors