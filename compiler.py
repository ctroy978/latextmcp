import subprocess
import os
from pathlib import Path
from typing import Tuple, Optional

class CompilationError(Exception):
    """Raised when LaTeX compilation fails."""
    def __init__(self, message: str, log: str):
        super().__init__(message)
        self.log = log

def compile_latex_source(latex_code: str, output_dir: Path) -> Tuple[Path, str]:
    """
    Compiles a string of LaTeX code into a PDF.

    Args:
        latex_code: The LaTeX source code string.
        output_dir: The directory to write temporary files and the output PDF.

    Returns:
        A tuple containing:
        - The Path to the generated PDF.
        - The stdout/log output from the compilation process.

    Raises:
        CompilationError: If pdflatex returns a non-zero exit code.
    """
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Define file paths
    job_name = "output"
    tex_file = output_dir / f"{job_name}.tex"
    pdf_file = output_dir / f"{job_name}.pdf"

    # Write LaTeX code to file
    tex_file.write_text(latex_code, encoding="utf-8")

    try:
        # Run pdflatex
        # -interaction=nonstopmode prevents pdflatex from pausing on errors
        # -halt-on-error stops compilation immediately on the first error
        # -output-directory specifies where to put the output files
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                f"-output-directory={str(output_dir)}",
                str(tex_file)
            ],
            capture_output=True,
            text=True,
            check=False 
        )

        log_output = result.stdout + "\n" + result.stderr

        if result.returncode != 0:
            raise CompilationError("LaTeX compilation failed.", log_output)

        if not pdf_file.exists():
             raise CompilationError("pdflatex exited successfully but PDF was not created.", log_output)

        return pdf_file, log_output

    except FileNotFoundError:
        raise RuntimeError("pdflatex command not found. Please ensure a LaTeX distribution is installed.")

def parse_latex_log(log: str) -> list[str]:
    """
    Parses a LaTeX log string and returns a list of error messages.

    Args:
        log: The raw stdout/stderr output from pdflatex.

    Returns:
        A list of error strings.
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
            if line.strip() == "":
                # Blank line usually ends the error context in logs, 
                # but sometimes it's just spacing. 
                # For simplicity, we keep collecting until the next error or end.
                # Actually, standard latex errors are usually followed by line numbers like l.6
                pass
            current_error.append(line)
    
    if current_error:
        errors.append("\n".join(current_error))
        
    return errors
