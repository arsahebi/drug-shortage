"""Export the current short-Methods manuscript as a self-contained Overleaf ZIP.

Run build_manuscript.py first to refresh the formatted bibliography.
No analytical data, scripts, archives or full supplementary results are exported.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / 'output/overleaf'


def replace_once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, f'Expected one source block: {old[:70]}'
    return text.replace(old, new, 1)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    source = (HERE / 'manuscript_483_text_patient_harm.tex').read_text()
    text = replace_once(source, '\\usepackage{xr-hyper}\n', '')
    text = replace_once(text,
        '\\externaldocument[supp-]{output/build/supplementary_information}\n', '')
    text = replace_once(text,
        '\\ifdefined\\buildCompleteManuscript\n'
        '\\date{Complete working draft, 21 October 2026}\n'
        '\\else\n\\date{Advisor review draft, 21 October 2026}\n\\fi',
        '\\date{Advisor review draft, 21 October 2026}')
    text = replace_once(text,
        '% Advisor-facing supplement references are intentional placeholders.\n'
        '% The complete wrapper restores full Methods and real supplementary references.\n',
        '% Supplementary references remain intentional placeholders.\n')
    text = replace_once(text,
        '\\ifdefined\\buildCompleteManuscript\n'
        '\\completeSupplementRefstrue\n\\else\n'
        '\\completeSupplementRefsfalse\n\\fi',
        '\\completeSupplementRefsfalse')
    text = replace_once(text,
        '% The advisor draft keeps only a short Methods outline.\n'
        '\\ifdefined\\buildCompleteManuscript\n'
        '\\input{methods/methods_complete.tex}\n\\else\n'
        '\\input{methods/methods_advisor.tex}\n\\fi',
        '\\input{methods/methods.tex}')
    text = replace_once(text,
        '\\bibliography{output/build/references_npj}',
        '\\bibliography{references}')
    assert '\\section*{Data availability}' not in text
    assert 'github.com' not in text

    bst = subprocess.run(['kpsewhich', 'naturemag.bst'],
                         capture_output=True, text=True).stdout.strip()
    if not bst:
        candidates = sorted((Path.home() / 'Library/Caches/Tectonic/bundles/data')
                            .glob('*/naturemag.bst'))
        assert candidates, 'Cannot locate the Nature bibliography style.'
        bst = str(candidates[0])

    with tempfile.TemporaryDirectory(prefix='483_overleaf_export_', dir='/private/tmp') as tmp:
        project = Path(tmp)
        (project / 'main.tex').write_text(text)
        (project / 'methods').mkdir()
        shutil.copy2(HERE / 'methods/methods_advisor.tex', project / 'methods/methods.tex')
        shutil.copy2(HERE / 'output/build/references_npj.bib', project / 'references.bib')
        shutil.copy2(bst, project / 'naturemag.bst')
        shutil.copy2(HERE / 'supplementary_information_advisor.tex',
                     project / 'supplementary.tex')
        for relative in re.findall(r'\\(?:input|includegraphics)(?:\[[^\]]*\])?\{([^}]+)\}', text):
            destination = project / relative
            if destination.exists():
                continue
            origin = HERE / relative
            assert origin.is_file(), f'Missing dependency: {relative}'
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origin, destination)
        (project / '.latexmkrc').write_text('$pdf_mode = 1;\n')
        (project / 'README.txt').write_text(
            'OVERLEAF PROJECT\n\n'
            'Upload this ZIP as a new Overleaf project.\n'
            'Main document: main.tex\n'
            'Compiler: pdfLaTeX (bibliography: BibTeX, handled automatically).\n\n'
            'The ZIP contains the current manuscript with short Methods, its five\n'
            'vector figures, the main model table, editable references.bib and\n'
            'the bundled Nature bibliography style. Supplementary references\n'
            'and Methods placeholders remain unfinished. Data availability\n'
            'has been removed; Code availability remains a TODO.\n\n'
            'supplementary.tex is the unfinished supplementary outline. Select\n'
            'it as the main document only when compiling that separate document.\n\n'
            'The complete Methods and full supplementary results remain in the\n'
            'local project and are not included in this short-draft export.\n'
            'No Python, local absolute paths or external project files are needed.\n'
        )
        files = sorted(f for f in project.rglob('*') if f.is_file())
        hashes = {str(f.relative_to(project)): hashlib.sha256(f.read_bytes()).hexdigest()
                  for f in files}
        manifest = {'main_document': 'main.tex', 'compiler': 'pdfLaTeX',
                    'bibliography': 'BibTeX', 'files': hashes,
                    'source_sha256': hashlib.sha256(source.encode()).hexdigest()}
        (project / 'export_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        target = OUTPUT / '483_text_manuscript_overleaf.zip'
        with zipfile.ZipFile(target, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for f in sorted(project.rglob('*')):
                if f.is_file():
                    archive.write(f, f.relative_to(project))
        print(f'Overleaf ZIP: {target}')
        print(f'Files: {len(hashes) + 1}; bytes: {target.stat().st_size}')


if __name__ == '__main__':
    main()
