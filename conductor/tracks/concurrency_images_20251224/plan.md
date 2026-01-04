# Plan: Concurrency & Image Support

## Phase 1: Compiler Refactoring
- [x] Task: Update `compiler.py` to support dynamic temporary directories and asset copying.
- [x] Task: Create `artifacts/` directory management logic.

## Phase 2: MCP Tool Updates
- [x] Task: Update `main.py` -> `compile_latex` to accept `image_assets`.
- [x] Task: Update `main.py` -> `generate_handout` to use the new isolated compiler flow.

## Phase 3: Testing & Verification
- [x] Task: Create a test case with an image.
- [x] Task: Create a test case for concurrent/repeated access.
- [x] Task: Conductor - User Manual Verification (Protocol in workflow.md)
