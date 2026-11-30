"""Use the skill renderer with a PDF exported by Microsoft Word on Windows.

The standard renderer was attempted first; the Windows runtime has no bundled
LibreOffice. Preserve the renderer's DPI calculation, page naming and rasterizer.
"""
from pathlib import Path
import importlib.util, shutil, sys

skill=Path('C:/Users/Denis/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents')
spec=importlib.util.spec_from_file_location('render_docx',skill/'render_docx.py')
renderer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)
pdf=Path(sys.argv[2]).resolve()
def from_word(doc_path, user_profile, convert_tmp_dir, stem, verbose=False):
    target=Path(convert_tmp_dir)/pdf.name
    shutil.copy2(pdf,target)
    return str(target),'PDF exported with Microsoft Word; no LibreOffice on Windows runtime.'
renderer.convert_to_pdf=from_word
sys.argv=[str(skill/'render_docx.py'),sys.argv[1],'--output_dir',sys.argv[3],'--emit_pdf']
renderer.main()
