import pytest
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from compiler import compile_latex_source, CompilationError, parse_latex_log

@pytest.fixture
def valid_latex():
    return r"""
\documentclass{article}
\begin{document}
Hello, World!
\end{document}
"""

def test_parse_latex_log_undefined_control_sequence():
    log = r"""
This is pdfTeX, Version 3.14159265-2.6-1.40.21 (TeX Live 2020) (preloaded format=pdflatex)
...
! Undefined control sequence.
l.6 \invalidcommand
                    
The control sequence at the end of the top line
of your error message was never \def'ed.
"""
    errors = parse_latex_log(log)
    assert len(errors) == 1
    assert "Undefined control sequence" in errors[0]
    assert "l.6 \\invalidcommand" in errors[0]

def test_parse_latex_log_multiple_errors():
    log = r"""
! LaTeX Error: File `missing.sty' not found.

Type X to quit or <RETURN> to proceed,
or enter new name. (Default extension: sty)

Enter file name: 
! Emergency stop.
<read *> 
         
l.4 \usepackage
               {missing}
"""
    errors = parse_latex_log(log)
    assert len(errors) >= 2
    assert "File `missing.sty' not found" in errors[0]
    assert "Emergency stop" in errors[1]

@patch("subprocess.run")
def test_compile_latex_source_success(mock_run, valid_latex, tmp_path):
    """Test that valid LaTeX compiles successfully to a PDF."""
    
    # Mock successful execution
    mock_process = MagicMock()
    mock_process.returncode = 0
    mock_process.stdout = "Output written on output.pdf"
    mock_process.stderr = ""
    mock_run.return_value = mock_process

    # Simulate PDF creation (since pdflatex won't actually run)
    output_pdf = tmp_path / "output.pdf"
    
    # Side effect to create the PDF file when subprocess.run is called
    def side_effect(*args, **kwargs):
        output_pdf.touch()
        return mock_process
    
    mock_run.side_effect = side_effect

    pdf_path, log = compile_latex_source(valid_latex, output_dir=tmp_path)
    
    assert pdf_path is not None
    assert isinstance(pdf_path, Path)
    assert pdf_path.exists()
    assert pdf_path.suffix == ".pdf"
    assert "Output written on" in log
    
    # Verify subprocess called correctly
    mock_run.assert_called_once()
    args = mock_run.call_args[0][0]
    assert args[0] == "pdflatex"
    assert args[1] == "-interaction=nonstopmode"

@patch("subprocess.run")
def test_compile_latex_source_failure(mock_run, tmp_path):
    """Test that invalid LaTeX raises an error or returns a failure indication."""
    invalid_latex = r"\documentclass{article}\begin{document} \invalidcommand \end{document}"
    
    # Mock failed execution
    mock_process = MagicMock()
    mock_process.returncode = 1
    mock_process.stdout = "Undefined control sequence"
    mock_process.stderr = ""
    mock_run.return_value = mock_process

    with pytest.raises(CompilationError) as excinfo:
        compile_latex_source(invalid_latex, output_dir=tmp_path)
    
    # We expect some error message from the log to be in the exception
    assert "Undefined control sequence" in str(excinfo.value.log)