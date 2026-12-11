#!/usr/bin/env python3
"""Compare extracted structure/layout with the independent manual corpus."""
import json
import re
import unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', s.casefold()) if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

def require(ok, message):
    if not ok:
        raise AssertionError(message)

def main():
    generated = json.loads((ROOT/'results/generated.json').read_text())
    golden = json.loads((ROOT/'golden/manual-corpus.json').read_text())
    by_file = {x.get('sourceFilename'): x for x in generated['instruments']}
    checked = []
    for spec in golden['instruments']:
        filename = spec['source_pdf'].rsplit('/', 1)[-1]
        rec = by_file.get(filename)
        require(rec is not None, f"missing generated fixture for {spec['title_en']}: {filename}")
        require(rec['pdfPages'] == spec['pages'], f"{spec['title_en']}: PDF page count differs")
        checked.append(spec['title_en'])
        if spec['id'] in ('adoption-act', 'adoption-regulations'):
            for item in spec['sections']:
                for lang in ('en', 'fr'):
                    found = [s for s in rec[lang]['sections'] if s['context'] == item.get('context', 'body') and s['label'] == item['label']]
                    # Part-context examples are listed as body labels with a separate hand-read part heading.
                    if not found and item.get('part_context'):
                        part = 'part:' + item['part_context'].split()[-1].upper()
                        found = [s for s in rec[lang]['sections'] if s['context'] == part and s['label'] == item['label']]
                    require(found, f"{spec['title_en']} {lang}: missing {item.get('context','body')}/{item['label']}")
                    expected = item.get(f'{lang}_heading')
                    if expected:
                        require(any(norm(expected) in norm(s['heading']) or norm(s['heading']) in norm(expected) for s in found),
                                f"{spec['title_en']} {lang} {item['label']}: heading mismatch")
                    expected_subs = item.get('subsections', [])
                    found_subs = [m['label'] for s in found for m in s['subdivisions'] if m['kind'] == 'ss']
                    require(set(expected_subs).issubset(set(found_subs)),
                            f"{spec['title_en']} {lang} {item['label']}: subsection markers missing")
                    expected_paragraphs = item.get(f'paragraphs_{lang}', [])
                    if expected_paragraphs:
                        found_paragraphs = [m['label'] for s in found for m in s['subdivisions'] if m['kind'] in ('p', 'sp')]
                        require(set(expected_paragraphs).issubset(set(found_paragraphs)),
                                f"{spec['title_en']} {lang} {item['label']}: paragraph markers missing")
            if spec['id'] == 'adoption-regulations':
                for page in (50, 51, 52, 53):
                    p = rec['pageLayoutAudit'][page-1]
                    require(p['language'] in ('en', 'fr'), f"Adoption Regulations p.{page}: page language not classified")
                for label in ('75', '76', '77', '78', '79'):
                    require(any(s['context']=='body' and s['label']==label for s in rec['en']['sections']), f"Adoption Regulations EN missing body {label}")
                for lang in ('en','fr'):
                    sec75 = next(s for s in rec[lang]['sections'] if s['context']=='body' and s['label']=='75')
                    found_paragraphs = [m['label'] for m in sec75['subdivisions'] if m['kind']=='p']
                    expected_paragraphs = spec['paragraph_case'][f'paragraphs_{lang}']
                    require(expected_paragraphs == found_paragraphs[:len(expected_paragraphs)],
                            f"Adoption Regulations {lang} section 75: paragraph markers differ")
                    refs = rec[lang]['rawReferences']
                    part_refs = [r for r in refs if r.get('targetPositionKind')=='part' and 'child-and-family-services-act' in r['targetInstrument']]
                    require({r['targetSection'] for r in part_refs} >= {'I','II'} and all(not r['dangling'] for r in part_refs),
                            f"Adoption Regulations {lang}: external Parts I and II not position-resolved")
                    act_ref = [r for r in refs if r['targetSection']=='18' and r['kind']=='external']
                    require(any('adoption-act' in r['targetInstrument'] and not r['dangling'] for r in act_ref),
                            f"Adoption Regulations {lang}: subsection 18(5) of the defined Act not position-resolved")
            elif spec['id'] == 'adoption-act':
                for lang in ('en', 'fr'):
                    refs = rec[lang]['rawReferences']
                    for source, target in (('48', '104'), ('72', '4.1')):
                        require(any(r['sourceLabel'] == source and r['targetSection'] == target
                                    and r['targetInstrument'] == 'external-child-welfare-act'
                                    and r['kind'] == 'external' and r['dangling'] for r in refs),
                                f"Adoption Act {lang} section {source}: predecessor Child Welfare Act {target} not retained as external")
                    part_refs = [r for r in refs if r['sourceLabel'] == '77.2' and r.get('targetPositionKind') == 'part'
                                 and r['targetSection'] == 'I']
                    require(any('child-and-family-services-act' in r['targetInstrument']
                                and r['kind'] == 'external' and not r['dangling'] and r['targetPartPos'] == 0
                                for r in part_refs),
                            f"Adoption Act {lang} section 77.2: Part I of the Child and Family Services Act not resolved")
        elif spec['id'] == 'petroleum-lands-royalty-regulations':
            for lang in ('en','fr'):
                found = {(s['context'],s['label']) for s in rec[lang]['sections']}
                for context in ('body','schedule:A','schedule:B'):
                    require((context,'1') in found, f"Petroleum Lands {lang}: repeated label 1 missing in {context}")
                oil_refs = [r for r in rec[lang]['rawReferences'] if r['sourceLabel'] == '3' and r['targetSection'] == '56']
                require(any('oil-and-gas-operations-act' in r['targetInstrument'] and r['kind'] == 'external'
                            and r['targetSectionContext'] == 'part:2' and not r['dangling'] for r in oil_refs),
                        f"Petroleum Lands {lang}: section 56 of the Oil and Gas Operations Act not resolved")
        elif spec['id'] == 'property-assessment-regulations':
            for lang in ('en', 'fr'):
                refs = rec[lang]['rawReferences']
                for endpoint in ('1.180.000', '1.180.050'):
                    require(any(r['sourceLabel'] == '1' and r['targetSection'] == endpoint
                                and r['targetInstrument'] == 'external-alberta-assessment-manual-schedule'
                                and r['kind'] == 'external' and r['dangling'] for r in refs),
                            f"Property Assessment {lang}: Alberta Schedule range endpoint {endpoint} missing")
                parent_ref = [r for r in refs if r['sourceLabel'] == '1.01' and r['targetSection'] == '117']
                require(any('property-assessment-and-taxation-act' in r['targetInstrument']
                            and r['targetSectionContext'] == 'part:V' and not r['dangling'] for r in parent_ref),
                        f"Property Assessment {lang}: parent Act section 117 not resolved")
            for page,lang in ((28,'en'),(29,'fr'),(30,'en'),(31,'fr')):
                p = rec['pageLayoutAudit'][page-1]
                require(p['language'] == lang, f"Property Assessment p.{page}: expected whole-page {lang}, got {p['language']}")
                require(p['mode'] == 'single-language-wide', f"Property Assessment p.{page}: layout not classified as whole-page")
            table_refs = [r for lang in ('en','fr') for r in rec[lang]['rawReferences'] if r['block']=='table']
            require(any(r['targetSection']=='22' and not r['dangling'] for r in table_refs), "Property Assessment: table subsection 22(2) reference not resolved")
            require(any(r['targetSection']=='24' and not r['dangling'] for r in table_refs), "Property Assessment: table section 24 reference not resolved")
            require(any(r['targetSection']=='3' and r['targetSectionContext']=='part:I' and not r['dangling'] for r in table_refs),
                    "Property Assessment: Schedule C paragraph 3 reference not resolved to Part I")
    print(json.dumps({'goldenInstruments':len(checked),'passed':checked},ensure_ascii=False))
if __name__=='__main__': main()
