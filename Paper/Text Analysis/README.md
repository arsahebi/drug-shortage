# 483 text paper

This folder holds the paper only. It mirrors the Overleaf project file for file,
so after an edit you upload the same-named file to Overleaf.

| Here | On Overleaf |
|---|---|
| `main.tex` | `main.tex` |
| `supplementary.tex` (outline) | `supplementary.tex` |
| `methods/methods.tex` (short Methods) | `methods/methods.tex` |
| `references.bib`, `naturemag.bst` | same |
| `figures/*.pdf`, `generated_tables/*.tex` | same (only those the paper uses) |
| `main.pdf` | compiled copy for reading |

`complete/` is the long version (full Methods and the full supplement). It is
not uploaded. `main.tex` switches to it only in the local build.

Versions: git keeps every change, Overleaf keeps its own history. Milestones are
git tags (for example `sent-to-team-2026-12-10`), not dated copies.

Rebuild the PDFs (and, with `--assets`, the figures and tables):
`python3 "Analysis/Text Analysis/paper_tools/build_manuscript.py"`
