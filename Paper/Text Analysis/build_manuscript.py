"""Build advisor and complete manuscripts, plus both supplementary versions.

Run: python3 build_manuscript.py
Use --assets to regenerate figures and tables from the existing analysis outputs.
Use --complete-supplement for a complete primary supplementary PDF.
No analysis models or LLM APIs are run.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
BUILD=HERE/'output/build'
PDF=HERE/'output/pdf'


def normalize_bibliography():
    """Formatting-only bibliography derivative from the preserved shared source."""
    source=(HERE/'references.bib').read_text()
    journals={
      'npj Digital Medicine':'npj Digit. Med.',
      'Therapeutic Innovation \\& Regulatory Science':'Ther. Innov. Regul. Sci.',
      'Manufacturing \\& Service Operations Management':'Manuf. Serv. Oper. Manag.',
      'Clinical Drug Investigation':'Clin. Drug Investig.',
      'Therapeutic Advances in Drug Safety':'Ther. Adv. Drug Saf.',
      'Journal of Managed Care \\& Specialty Pharmacy':'J. Manag. Care Spec. Pharm.',
      'Mayo Clinic Proceedings':'Mayo Clin. Proc.',
    }
    manuscripts='\n'.join((HERE/f).read_text() for f in
                          ['manuscript_483_text_patient_harm.tex','supplementary_information.tex',
                           'methods/methods_advisor.tex','methods/methods_complete.tex'])
    cited={key for group in re.findall(r'\\cite\w*\{([^}]+)\}',manuscripts) for key in group.split(',')}
    entries=[]
    for start in re.finditer(r'@(\w+)\{([^,]+),',source):
        kind,key=start[1],start[2]
        if key not in cited:continue
        i=start.end();depth=1
        while i<len(source) and depth:
            if source[i]=='{':depth+=1
            elif source[i]=='}':depth-=1
            i+=1
        raw=source[start.end():i-1];fields={}
        j=0
        while j<len(raw):
            m=re.search(r'(\w+)\s*=\s*\{',raw[j:])
            if not m:break
            name=m[1];k=j+m.end();begin=k;level=1
            while k<len(raw) and level:
                if raw[k]=='{':level+=1
                elif raw[k]=='}':level-=1
                k+=1
            fields[name]=raw[begin:k-1];j=k
        if 'journal' in fields:fields['journal']=journals.get(fields['journal'],fields['journal'])
        if key=='fox2014shortage':fields['author']='Erin R. Fox and Burgunda V. Sweet and Valerie Jensen'
        if key=='Wang2025MSOM':fields['author']=fields['author'].replace('Yixin (Iris)','Yixin')
        if key=='Li2026LLMDevice':fields.update(volume='9',pages='221')
        if key=='Sardella2021':fields.update(author='Marco Sardella and others',volume='12',pages='20420986211038436')
        if key=='Brown2020':fields['pages']='1050'
        if key=='Rahman2017FAERS':fields.update(volume='37',pages='1143--1152')
        # Source-provenance notes do not belong in the published reference list.
        fields.pop('note',None)
        if 'doi' in fields:fields['note']=r'\url{https://doi.org/'+fields['doi']+'}'
        elif kind.lower()=='misc':fields['note']='Accessed '+('21 October 2026' if key in {'FDAQualityMetrics2026','FDAQualitySystems2006','FDAInspectionClassifications2026'} else '20 October 2026')
        entries.append('@'+kind+'{'+key+',\n'+''.join('  '+name+' = {'+value+'},\n' for name,value in fields.items())+'}\n')
    assert len(entries)==len(cited), 'Missing cited bibliography entry'
    (BUILD/'references_npj.bib').write_text('% Formatting derivative; edit references.bib and rebuild.\n'+'\n'.join(entries))


def compile_one(stem: str, stage: Path, pdf_name: str | None = None):
    command=['tectonic',stem+'.tex','--outdir',str(stage),'--keep-intermediates','--keep-logs']
    proc=subprocess.run(command,cwd=HERE,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (BUILD/(stem+'.compiler.log')).write_text(proc.stdout)
    if proc.returncode:
        print(proc.stdout[-10000:]);raise SystemExit(proc.returncode)
    for suffix in ['.aux','.bbl','.blg','.log']:
        f=stage/(stem+suffix)
        if f.exists():shutil.copy2(f,BUILD/f.name)
    shutil.copy2(stage/(stem+'.pdf'),PDF/(pdf_name or stem+'.pdf'))
    serious=[line for line in proc.stdout.splitlines()
             if any(x in line.lower() for x in ['overfull','undefined','not found','error:','float too large'])]
    return serious


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--assets',action='store_true')
    parser.add_argument('--complete-supplement',action='store_true',
                        help='Use the complete supplement as the primary output instead of the advisor placeholders.')
    args=parser.parse_args()
    BUILD.mkdir(parents=True,exist_ok=True);PDF.mkdir(parents=True,exist_ok=True)
    if args.assets:
        for script in ['generate_manuscript_tables.py','generate_manuscript_figures.py']:
            subprocess.run([sys.executable,str(HERE/script)],cwd=HERE,check=True)
    subprocess.run([sys.executable,str(HERE/'export_measurement_specification.py')],cwd=HERE,check=True)
    normalize_bibliography()
    # External supplementary table labels are resolved by the second main pass.
    with tempfile.TemporaryDirectory(prefix='483_npj_',dir='/private/tmp') as tmp:
        stage=Path(tmp)
        compile_one('supplementary_information',stage)
        compile_one('manuscript_483_text_patient_harm_complete',stage)
        warnings=compile_one('manuscript_483_text_patient_harm_complete',stage)
        compile_one('manuscript_483_text_patient_harm',stage)
        warnings+=compile_one('manuscript_483_text_patient_harm',stage)
        # Refresh complete supplement references after the final main labels.
        warnings+=compile_one('supplementary_information',stage)
        shutil.copy2(PDF/'supplementary_information.pdf',PDF/'supplementary_information_complete.pdf')
        if not args.complete_supplement:
            warnings+=compile_one('supplementary_information_advisor',stage,
                                  pdf_name='supplementary_information.pdf')
    if warnings:
        print('\n'.join(warnings))
    else:print('All PDFs compiled without overflow or unresolved-reference warnings.')
    print('Main:',PDF/'manuscript_483_text_patient_harm.pdf')
    print('Complete manuscript:',PDF/'manuscript_483_text_patient_harm_complete.pdf')
    print('Supplement:',PDF/'supplementary_information.pdf')
    print('Complete supplement retained:',PDF/'supplementary_information_complete.pdf')


if __name__=='__main__':main()
