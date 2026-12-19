"""Prüft Zuordnung, Abdeckung und Trennung der Fassungen nach dem Build."""
from collections import Counter
import json,re,hashlib
from pathlib import Path
import pymupdf
from unterricht import C, ROOT, material, CODE, LANG

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

if not __debug__:raise RuntimeError('Assertions required')
lock=json.loads((ROOT/'thumbnails.lock.json').read_text())
courses=Counter()
pages=set()
seen=set()
readings=set()
tests=set()
for u in C['units']:
    d=material(u)
    courses[d['section']]+=1
    assert len(u['target'])==len(u['texts'])
    assert d['mark'] and d['cloze']!=d['reading']
    assert d['reading']!=d['stimulus']
    readings.add(d['reading']);tests.add(d['stimulus'])
    for s,k,roles in [('', 'fm',['presentation','worksheet','worksheet_teacher']),('-exam','efm',['assessment','assessment_teacher'])]:
        path=d['page']+s
        body=(ROOT/'public'/path/'index.html').read_text()
        assert 'Offene Übungsfassung' in body and 'data-role=key' in body
        assert 'data-pagefind-ignore=all' in body and 'lang='+LANG in body
        if LANG in ('ar','fa'):assert 'dir=rtl' in body
        if s:assert '/'+CODE+'/'+d['page']+'/' in body
        else:assert '/'+CODE+'/'+d['page']+'-exam/' in body and 'selfcheck' in body
        pages.add(path)
        for role in roles:
            href=d[k][role]['file']
            assert href in body and href.startswith('/'+CODE+'/')
            rel='static/'+href.split('/',2)[2];file=ROOT/rel
            assert rel not in seen and sha(file)==lock[rel]['pdf_sha256']
            assert sha(file.with_suffix('.png'))==lock[rel]['png_sha256']
            assert sha(ROOT/'public'/rel[7:])==sha(file)
            seen.add(rel)
            with pymupdf.open(file) as pdf:
                assert pdf.metadata['author']=='S. Le Boulanger'
                assert len(pdf)==dict(presentation=7,worksheet=2,worksheet_teacher=3,assessment=1,assessment_teacher=2)[role]
                text=' '.join(p.get_text() for p in pdf)
                assert ('Erwartungshorizont' in text or 'Lösungen und Unterrichtshinweise' in text)==role.endswith('_teacher'),file
                assert '\ufffd' not in text, file
assert len(courses)==20 and set(courses.values())=={12}
assert len(readings)==len(tests)==240 and len(pages)==480 and len(seen)==1200 and set(lock)==seen
assert {str(f.relative_to(ROOT)) for f in (ROOT/'static').rglob('*.pdf')}==seen
graph=json.loads((ROOT/'public/network/graph.json').read_text())
assert graph['stats']['articles']==240 and len(graph['nodes'])==720
assert {n['url'] for n in graph['nodes'] if n['type']=='article'}=={'/'+CODE+'/'+p+'/' for p in pages if not p.endswith('-exam')}
print(json.dumps(dict(code=CODE,courses=len(courses),units=len(readings),exams=len(tests),pdf=len(seen),png=len(lock),graph=graph['stats'])))

for key in ('','formen','glossar','kompetenzen','lernwege','unterricht','bewertung','planung','quellen'):
    page=(ROOT/'public/hilfe'/key/'index.html').read_text()
    if key=='formen':
        assert page.count('data-role=key')==5 and page.count('lang='+LANG)>=10
    if key=='planung':assert page.count('/units/')>=40
