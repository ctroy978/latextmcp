# Spec: Setup FastMCP Server & LaTeX Loop

## Overview
This track focuses on building the core infrastructure for `latextMCP`. This includes initializing the FastMCP server, creating the mechanism to compile LaTeX code into PDFs, and handling errors during the compilation process.

## Requirements
- **FastMCP Server:** A functioning MCP server using the `fastmcp` Python framework.
- **LaTeX Compilation Tool:** A tool named `compile_latex` that accepts LaTeX source code and returns a status (success/fail) and a path to the generated PDF.
- **Error Handling:** Capture `pdflatex` output and provide meaningful error messages to the AI to facilitate auto-correction.
- **Human-in-the-Loop:** A way for the server to serve the PDF for user review.

## Technical Details
- **Framework:** FastMCP 2.0
- **External Dependencies:** `pdflatex` or `latexmk` must be installed on the host system.
- **Storage:** A temporary directory to store `.tex`, `.log`, and `.pdf` files.
