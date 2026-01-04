# Specification: Concurrency & Image Support

## Context
The current implementation of `latextMCP` uses a single shared directory (`_output`) for all compilation tasks. This creates race conditions if multiple users (e.g., faculty members) access the system simultaneously. Additionally, there is no mechanism to include external assets like images in the generated PDFs.

## Goals
1.  **Multi-User Isolation:** Ensure every compilation request runs in a completely isolated environment to prevent data collisions.
2.  **Image Support:** Allow the `compile_latex` tool to accept references to local image files, which will be included in the compilation build.
3.  **Artifact Persistence:** Save successful outputs to a dedicated `artifacts/` directory with unique filenames, ensuring users can retrieve their specific documents.

## Functional Requirements

### 1. Compiler Refactoring (`compiler.py`)
*   **Isolation:** The `compile_latex_source` function must accept or create a temporary directory for each run. It should no longer rely on a hardcoded path.
*   **Asset Handling:** The function must accept a list of `assets`. An asset is defined by:
    *   `source_path`: The absolute path to the file on the local system.
    *   `target_name`: The filename expected by the LaTeX code (e.g., `graph.png`).
*   **Execution:** The compiler must copy all `assets` into the temporary work directory before invoking `pdflatex`.

### 2. Artifact Management
*   **Directory:** A persistent `artifacts/` directory must be created in the project root.
*   **Naming:** Output PDFs should be saved with a unique identifier (e.g., UUID or timestamp-based hash) to prevent overwrites.
*   **Return Value:** The tool should return the absolute path to the persistent artifact, not the temporary file.

### 3. MCP Tool Interface (`main.py`)
*   **`compile_latex` Update:**
    *   New Argument: `image_assets` (List[Dict] or similar structure).
    *   Behavior: specific isolation logic should be handled here or in the compiler wrapper.
*   **`generate_handout` Update:**
    *   Ensure it uses the new safe compilation flow.

## constraints
*   The `pdflatex` command must be run with flags to ensure it looks for assets in the temporary directory.
*   Temporary directories must be cleaned up after execution (success or failure) to prevent disk clutter, while the final PDF in `artifacts/` remains.
