"""Exportiert eine Kursdatenbank im Schema von Boulingua Lab 0.3.0."""
import sys,re,json,hashlib,sqlite3,importlib.util
from pathlib import Path
from unterricht import C, LANG, CODE, NAME, ROOT, material, src

def build(lab,art):
    spec=importlib.util.spec_from_file_location('course_tools',lab/'tools/courses.py')
    tools=importlib.util.module_from_spec(spec);spec.loader.exec_module(tools)
    site='https://boulingua.github.io/'+CODE+'/'
    target=ROOT/'static/lab'/(CODE+'.sqlite')
    target.parent.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(':memory:')
    db.executescript(tools.SCHEMA)
    db.execute('INSERT INTO sources VALUES (?,?,?,?,?,?,?)',(CODE,hashlib.sha256((ROOT/'kurs.json').read_bytes()).hexdigest(),'S. Le Boulanger',site,(ROOT/'LICENSE-CONTENT.md').read_text(),'Sprachliche Bearbeitung und digitale Lernblätter. Unterrichtshinweise und Prüfungsschlüssel ausgenommen.',(ROOT/'NOTICE.md').read_text()))
    for u in C['units']:
        d=material(u)
        course=CODE+'-'+d['section'].removeprefix('kurs-')
        unit=course+'/'+d['stem']
        db.execute('INSERT OR IGNORE INTO courses VALUES (?,?,?,?,?)',(course,CODE,LANG,NAME,d['stage']))
        data=(art/'plates'/(d['art']+'.svg')).read_bytes()
        assert hashlib.sha256(data).hexdigest()==u['sha256']
        db.execute('INSERT OR IGNORE INTO illustrations VALUES (?,?,?,?,?,?)',(d['art'],data.decode(),u['sha256'],src('illustrations/plates/'+d['art']+'.svg'),'S. Le Boulanger · Boulingua',tools.LICENCE))
        def get(suffix):
            return tools.page((ROOT/'content'/(d['page']+suffix)/'index.md').read_text())[1]
        text=get('');exam=get('-exam')
        text=re.sub(r'<div class="selfcheck".*?</div>','',text,flags=re.S)
        text=re.sub(r'\[([^\]]+)\]\(/[^)]+\)',r'\1',text)
        exam=re.sub(r'\[([^\]]+)\]\(/[^)]+\)',r'\1',exam)
        steps,key,refs=tools.lesson('daf',d['fm'],text,exam)
        def pdf(k):
            return tools.SITE+(d['fm'] if k in d['fm'] else d['efm'])[k]['file']
        db.execute('INSERT INTO units VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(unit,course,d['n'],d['title'],d['level'],', '.join(d['skills']),site+d['page']+'/',pdf('worksheet'),pdf('presentation'),site+d['page']+'-exam/',pdf('assessment'),d['source'],steps[1][1],key,refs,d['art'],d['caption']))
        steps=[step for step in steps if step[0] not in ('words','recall')]
        steps.insert(2,('words','Schreibe die Bedeutung oder einen Beispielsatz.',[('word',t,'') for t in d['terms']]))
        steps.append(('recall','Welche Stelle fehlt? Ergänze den Wortlaut.',[('recall',d['cloze'],d['mark'])]))
        for i,(phase,body,fields) in enumerate(steps,1):
            assert fields and '{{' not in body
            if phase=='exam':assert 'Lösungen und Belege' not in body and 'Vergib je einen Punkt' not in body
            db.execute('INSERT INTO steps VALUES (?,?,?,?,?)',(unit,i,phase,body,''))
            for j,(kind,prompt,answer) in enumerate(fields,1):
                token=hashlib.sha256('\0'.join([unit,phase,str(j),body,prompt,answer,key if phase=='practise' else '']).encode()).hexdigest()[:24]
                db.execute('INSERT INTO fields VALUES (?,?,?,?,?,?,?)',(unit,phase,j,token,kind,prompt,answer))
    assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
    assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
    assert db.execute('SELECT count(*) FROM units').fetchone()==(240,)
    assert db.execute('SELECT count(*) FROM courses').fetchone()==(20,)
    db.commit()
    target.write_bytes(db.serialize())
    print(target.name,hashlib.sha256(target.read_bytes()).hexdigest(),len(target.read_bytes()),db.execute('SELECT count(*) FROM fields').fetchone()[0])
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
