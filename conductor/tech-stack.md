# Technology Stack

## Core Language & Runtime
- **Python (>=3.13):** Utilizing the latest stable Python features for performance and modern syntax.
- **uv:** A high-performance Python package installer and resolver.

## MCP Framework
- **FastMCP (v2.0):** Used to build the Model Context Protocol server, enabling the AI to interact with the LaTeX tools.

## LaTeX Compilation & Tooling
- **LaTeX Distribution:** Requires a standard distribution (e.g., TeX Live, MiKTeX) for rendering PDFs.
- **pdflatex/latexmk:** Core tools for converting LaTeX source files into PDF documents.
- **Pre-defined Templates:** A collection of `.tex` templates specifically designed for educational handouts.

## Dependencies (Planned)
- `fastmcp`: The primary framework for the server implementation.
- `subprocess` (Python standard library): For executing LaTeX compilation commands.
