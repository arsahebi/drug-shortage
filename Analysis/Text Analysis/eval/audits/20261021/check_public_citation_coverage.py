"""Assess exact FEI/date citation coverage before proposing a paired benchmark.

No matching tolerance, inferred zero citations, model fitting or outcome selection.
Uses the complete local FDA citation download, not the FEI-filtered derivative.
"""
from pathlib import Path
import hashlib
import json
import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE = ROOT / 'Data/14 - FDA - Inspection/raw/Inspections Citations Details.xlsx'
INSPECTIONS = ROOT / 'Analysis/Text Analysis/step00_redica_inspections.csv'
PANEL = ROOT / 'Analysis/Text Analysis/vai_signal_validation/outputs/20261021_faers_benchmark/defect_product_analysis_rows.csv'


def main():
    inspections = pd.read_csv(INSPECTIONS)
    inspections['insp_date'] = pd.to_datetime(inspections.insp_date).dt.strftime('%Y-%m-%d')
    feis = set(inspections.fei.astype(int))
    workbook = load_workbook(SOURCE, read_only=True, data_only=True)
    sheet = workbook.active
    records = sheet.iter_rows(values_only=True)
    header = next(records)
    idx = {c: i for i, c in enumerate(header)}
    found = []
    scanned = 0
    for row in records:
        scanned += 1
        try:
            fei = int(row[idx['FEI Number']])
        except (TypeError, ValueError):
            continue
        if fei not in feis:
            continue
        date = pd.to_datetime(row[idx['Inspection End Date']], errors='coerce')
        if pd.isna(date):
            continue
        found.append({'fei': fei, 'insp_date': date.strftime('%Y-%m-%d'),
                      'inspection_id': row[idx['Inspection ID']],
                      'cfr': row[idx['Act/CFR Number']]})
    workbook.close()
    citations = pd.DataFrame(found)
    counts = citations.groupby(['fei', 'insp_date']).size().rename('observed_citation_rows').reset_index()
    coverage = inspections.merge(counts, on=['fei', 'insp_date'], how='left', validate='one_to_one')
    coverage['has_exact_citation_record'] = coverage.observed_citation_rows.notna()
    coverage.to_csv(HERE / 'public_citation_coverage.csv', index=False)
    panel = pd.read_csv(PANEL)
    panel['insp_date'] = pd.to_datetime(panel.insp_date).dt.strftime('%Y-%m-%d')
    paired = panel[['fei', 'insp_date']].merge(coverage[['fei', 'insp_date', 'has_exact_citation_record']],
                                             on=['fei', 'insp_date'], validate='one_to_one')
    subsets = {'all_corpus': coverage, 'eligible_drug_quality': coverage.loc[coverage.keep],
               'known_grade': coverage.loc[coverage.keep & coverage.dqa_grade.notna()],
               'product_defect_model_panel': paired}
    summary = {'scanned_source_rows': scanned,
               'exact_match_rule': 'FEI plus FDA inspection end date equals Redica Form 483 date',
               'unmatched_interpretation': 'Missing citation record is not evidence of zero citations.',
               'subsets': {name: {'n': len(d), 'matched': int(d.has_exact_citation_record.sum())}
                           for name, d in subsets.items()},
               'inputs': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in [SOURCE, INSPECTIONS, PANEL]}}
    (HERE / 'public_citation_coverage.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary['subsets'], indent=2))


if __name__ == '__main__':
    main()
