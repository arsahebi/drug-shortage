"""Build the 483 text paper PDFs from Paper/Text Analysis.

Run: python3 'Analysis/Text Analysis/paper_tools/build_manuscript.py'
     add --assets to regenerate figures and tables from the analysis outputs first.

Outputs (nothing else is written to the paper folder):
  Paper/Text Analysis/main.pdf                         short version, same as Overleaf
  Paper/Text Analysis/complete/main_complete.pdf       full Methods, real supplement refs
  Paper/Text Analysis/complete/supplementary_complete.pdf

Compiler intermediates stay in a temporary folder. No models or APIs are run.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[2] / 'Paper/Text Analysis'


def check_citations():
    bib = (PAPER / 'references.bib').read_text()
    keys = set(re.findall(r'@\w+\{([^,]+),', bib))
    sources = [PAPER / 'main.tex', PAPER / 'methods/methods.tex',
               *sorted((PAPER / 'complete').glob('*.tex'))]
    cited = {k.strip() for f in sources
             for group in re.findall(r'\\cite\w*\{([^}]+)\}', f.read_text())
             for k in group.split(',')}
    missing = cited - keys
    assert not missing, f'Cited but not in references.bib: {sorted(missing)}'


def compile_one(stage: Path, job: str, body: str, pdf_to: Path | None = None) -> list[str]:
    """Compile a small wrapper in the stage folder so aux files for cross-refs live there."""
    (stage / f'{job}.tex').write_text(body)
    proc = subprocess.run(['tectonic', f'{job}.tex', '--keep-intermediates', '--keep-logs',
                           '-Z', f'search-path={PAPER}'],
                          cwd=stage, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        print(proc.stdout[-10000:]); raise SystemExit(proc.returncode)
    if pdf_to:
        shutil.copy2(stage / f'{job}.pdf', pdf_to)
    return [f'{job}: {line}' for line in proc.stdout.splitlines()
            if any(x in line.lower() for x in ['overfull', 'undefined', 'not found', 'error:', 'float too large'])]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--assets', action='store_true')
    args = parser.parse_args()
    if args.assets:
        for script in ['generate_manuscript_tables.py', 'generate_manuscript_figures.py']:
            subprocess.run([sys.executable, str(HERE / script)], cwd=HERE, check=True)
    subprocess.run([sys.executable, str(HERE / 'export_measurement_specification.py')], cwd=HERE, check=True)
    check_citations()
    complete_main = '\\def\\buildCompleteManuscript{1}\n\\input{main.tex}\n'
    complete_supp = '\\input{complete/supplementary_complete.tex}\n'
    with tempfile.TemporaryDirectory(prefix='483_paper_') as tmp:
        stage = Path(tmp)
        # Complete pair first; each references the other's labels, so run twice.
        compile_one(stage, 'supplementary_complete', complete_supp)
        compile_one(stage, 'main_complete', complete_main)
        warnings = compile_one(stage, 'main_complete', complete_main, PAPER / 'complete/main_complete.pdf')
        warnings += compile_one(stage, 'supplementary_complete', complete_supp,
                                PAPER / 'complete/supplementary_complete.pdf')
        # Short version, exactly what Overleaf compiles.
        warnings += compile_one(stage, 'short_main', '\\input{main.tex}\n', PAPER / 'main.pdf')
        warnings += compile_one(stage, 'short_supplementary', '\\input{supplementary.tex}\n')
    print('\n'.join(warnings) if warnings else 'All PDFs compiled without overflow or unresolved-reference warnings.')
    print('Main:', PAPER / 'main.pdf')
    print('Complete:', PAPER / 'complete/main_complete.pdf', '+ supplementary_complete.pdf')


if __name__ == '__main__':
    main()
