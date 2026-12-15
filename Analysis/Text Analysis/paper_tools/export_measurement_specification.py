"""Archive prompt/specification constants without importing or running analysis code.

Run from any directory. Only literal AST expressions, references to already
decoded constants, sorted(), and copy.deepcopy() are supported. No API calls.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'Analysis/Text Analysis/01_extract_observation_signals.py'
OUT = HERE / 'measurement_specification'
PAPER_TEX = ROOT / 'Paper/Text Analysis/complete/prompt_transcription.tex'


def decode(node, values):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        return values[node.id]
    if isinstance(node, (ast.List, ast.Set, ast.Tuple)):
        vals = [decode(n, values) for n in node.elts]
        return set(vals) if isinstance(node, ast.Set) else vals
    if isinstance(node, ast.Dict):
        return {decode(k, values): decode(v, values) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'sorted':
        return sorted(decode(node.args[0], values))
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and (node.func.value.id, node.func.attr) == ('copy', 'deepcopy')):
        return copy.deepcopy(decode(node.args[0], values))
    raise ValueError('Unsupported source expression: ' + ast.dump(node)[:100])


def tex_text(text):
    """Readable typeset transcription; original UTF-8 files remain byte-exact."""
    text = text.replace('\u2014', '--').replace('\u2013', '-').replace('\u2192', '->')
    text = text.replace('\u2265', '>=').replace('\u2264', '<=').replace('\u2260', '!=')
    text = text.replace('\u201c', '"').replace('\u201d', '"').replace('\u2019', "'")
    escapes = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
               '#': r'\#', '_': r'\_\allowbreak{}', '{': r'\{', '}': r'\}',
               '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(escapes.get(c, c) for c in text)


def main():
    OUT.mkdir(exist_ok=True)
    source = SOURCE.read_text()
    tree = ast.parse(source)
    wanted = {'VALID_VIOLATION_CATEGORY_V2', 'VALID_SEVERITY_TIER', 'VALID_SCOPE',
              'VALID_ROOT_CAUSE_TYPE', 'VALID_REMEDIATION', 'MAX_TOKENS',
              'OPENAI_JSON_SCHEMA_V2', '_ANTHROPIC_SCHEMA_V2', 'ANTHROPIC_TOOL_V2',
              '_ANTHROPIC_PROMPT_FIXED_V2', '_ANTHROPIC_PROMPT_VARIABLE_TEMPLATE',
              '_PROMPT_TEMPLATE_V2', '_PATIENT_RISK_RULE_OPENAI_V2'}
    values = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id in wanted:
            values[target.id] = decode(node.value, values)
        elif isinstance(target, ast.Subscript):
            keys = []
            root = target
            while isinstance(root, ast.Subscript):
                keys.append(decode(root.slice, values))
                root = root.value
            if isinstance(root, ast.Name) and root.id == '_ANTHROPIC_SCHEMA_V2':
                obj = values[root.id]
                keys.reverse()
                for key in keys[:-1]:
                    obj = obj[key]
                obj[keys[-1]] = decode(node.value, values)

    texts = {
        'anthropic_v2_fixed.txt': values['_ANTHROPIC_PROMPT_FIXED_V2'],
        'anthropic_v2_observation_template.txt': values['_ANTHROPIC_PROMPT_VARIABLE_TEMPLATE'],
        'openai_v2_expanded_template.txt': values['_PROMPT_TEMPLATE_V2'].format(
            obs_text_clean='{obs_text_clean}', cfr_codes='{cfr_codes}',
            patient_risk_rule=values['_PATIENT_RISK_RULE_OPENAI_V2']),
    }
    for name, text in texts.items():
        (OUT / name).write_text(text)
    for name, value in [('openai_v2_schema.json', values['OPENAI_JSON_SCHEMA_V2']),
                        ('anthropic_v2_tool.json', values['ANTHROPIC_TOOL_V2'])]:
        (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

    validators = [ast.get_source_segment(source, n) for n in tree.body
                  if isinstance(n, ast.FunctionDef)
                  and n.name in ['_coerce_categorical', '_coerce_bool', '_validate']]
    (OUT / 'postprocessing_source_excerpt.py.txt').write_text(
        '# Source excerpt, not a standalone program; regex/constants are defined in the source file.\n\n'
        + '\n\n'.join(validators) + '\n')
    (OUT / 'provider_delivery.json').write_text(json.dumps({
        'source_snapshot_date': '2026-10-20',
        'production_model_from_manuscript': 'claude-sonnet-5',
        'comparison_model_from_manuscript': 'gpt-5-mini',
        'max_output_tokens_in_source': values['MAX_TOKENS'],
        'temperature': 'not set; source workflow does not accept the requested setting',
        'anthropic_system': 'You extract structured risk signals from FDA Form 483 observations. '
                            'Use the extract_483_signals_v2 tool to return your analysis.',
        'anthropic_user_blocks': ['anthropic_v2_fixed.txt', 'anthropic_v2_observation_template.txt'],
        'anthropic_delivery': 'forced extract_483_signals_v2 tool; fixed block and tool are cached',
        'openai_system': 'You extract structured risk signals from FDA Form 483 observations. '
                         'Return only schema-valid JSON.',
        'openai_user': 'openai_v2_expanded_template.txt',
        'openai_delivery': 'strict JSON schema, Responses API',
        'scope': 'Current-source snapshot; historical extraction rows do not record a prompt-content hash.',
    }, indent=2) + '\n')

    rendered = [r'\subsection*{S8.4 Prompt wording from the available source snapshot}',
                'The following transcription makes the available wording readable in the PDF. '
                'UTF-8 source strings, provider delivery descriptions and output schemas are supplied '
                'as separate files in the measurement specification directory. Typography is normalized '
                'in this transcription; the text files preserve the decoded source strings.',
                r'\begingroup\footnotesize\raggedright']
    for name, text in texts.items():
        rendered.append(r'\subsubsection*{' + tex_text(name) + '}')
        for paragraph in text.split('\n\n'):
            rendered.append(r'\noindent ' + tex_text(' '.join(paragraph.split())) + r'\par\medskip')
    rendered.append(r'\endgroup')
    PAPER_TEX.write_text('\n\n'.join(rendered) + '\n')
    artifacts = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in OUT.iterdir() if p.is_file() and p.name != 'manifest.json'}
    (OUT / 'manifest.json').write_text(json.dumps({
        'source': str(SOURCE.relative_to(ROOT)),
        'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'snapshot_date': '2026-10-20',
        'historical_run_identity_verified': False,
        'files_sha256': artifacts,
    }, indent=2) + '\n')
    print('Archived', len(artifacts), 'prompt/specification files without importing analysis code.')


if __name__ == '__main__':
    main()
