import os
from pathlib import Path
import main

def test_compile_with_image():
    latex_code = r"""
\documentclass{article}
\usepackage{graphicx}
\begin{document}
Hello world.
\includegraphics{test_red.png}
\end{document}
"""
    asset_path = str(Path("_test_assets/test_red.png").absolute())
    assets = [{"source_path": asset_path, "target_name": "test_red.png"}]
    
    result = main.handle_compile_latex(latex_code, assets)
    print(f"Test 1 Result: {result}")
    assert "Successfully compiled PDF" in result
    
    artifact_path = result.split(": ")[1].strip()
    assert os.path.exists(artifact_path)

def test_concurrency_simulation():
    latex_code = r"\documentclass{article}\begin{document}Isolated test\end{document}"
    
    res1 = main.handle_compile_latex(latex_code)
    res2 = main.handle_compile_latex(latex_code)
    
    path1 = res1.split(": ")[1].strip()
    path2 = res2.split(": ")[1].strip()
    
    print(f"Path 1: {path1}")
    print(f"Path 2: {path2}")
    
    assert path1 != path2
    assert os.path.exists(path1)
    assert os.path.exists(path2)

def test_generate_handout_with_image():
    content = r"Check this red box: \includegraphics{test_red.png}"
    asset_path = str(Path("_test_assets/test_red.png").absolute())
    assets = [{"source_path": asset_path, "target_name": "test_red.png"}]
    
    res_template = main.handle_generate_handout(
        template_name="academic",
        title="Image Test",
        content=content,
        author="Test Author",
        image_assets=assets
    )
    
    print(f"Handout Result: {res_template}")
    assert "Successfully compiled PDF" in res_template

if __name__ == "__main__":
    test_compile_with_image()
    test_concurrency_simulation()
    test_generate_handout_with_image()
    print("All concurrency and image tests passed!")