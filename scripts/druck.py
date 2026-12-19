"""Erstelle die fünf Druckausgaben mit lokalem Schriftsatz und geprüften Bildquellen."""
from pathlib import Path
import math, json, os, sys, hashlib, concurrent.futures
import cairo, gi, pymupdf
from PIL import Image
for package,version in [('Pango','1.0'),('PangoCairo','1.0'),('Rsvg','2.0')]:
    gi.require_version(package,version)
from gi.repository import Pango,PangoCairo,Rsvg
from unterricht import C, CODE, NAME, CREDIT, LANG, ROOT, material

def rgb(s):
    return tuple(int(s[i:i+2],16)/255 for i in [1,3,5])

INK=rgb('#192A37')
MUTED=rgb('#455565')
ACC=rgb(C['accent'])
PALE=tuple(.925+.075*v for v in ACC)
WHITE=(1,1,1)
FONT=dict(ja='Noto Sans CJK JP',zh='Noto Sans CJK SC',ar='Noto Naskh Arabic',fa='Noto Naskh Arabic').get(LANG,'Noto Sans')
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

class Page:
    def __init__(self,path,d,role):
        self.d=d
        self.land=role=='Folien'
        self.role=role
        self.w,self.h=(960,540) if self.land else (595,842)
        self.m=48 if self.land else 40
        self.bw=self.w-2*self.m
        self.s=cairo.PDFSurface(str(path),self.w,self.h)
        for key,value in [('AUTHOR',CREDIT),('TITLE',NAME+' · '+d['title']+' · '+role),('SUBJECT',d['stage']+' · '+d['level']+' · Offene Übungsfassung'),('CREATOR','Boulingua'),('KEYWORDS',NAME+', Boulingua, CC BY-SA 4.0'),('CREATE_DATE','2026-12-19T00:00:00Z')]:
            self.s.set_metadata(getattr(cairo,'PDF_METADATA_'+key),value)
        self.ctx=cairo.Context(self.s)
        self.i=0
    def box(self,x,y,w,h,color):
        self.ctx.set_source_rgb(*color);self.ctx.rectangle(x,y,w,h);self.ctx.fill()
    def text(self,x,y,w,h,s,size=12,bold=False,target=False,color=INK,minimum=9.8):
        ctx=self.ctx
        layout=PangoCairo.create_layout(ctx)
        layout.set_width(int(w*Pango.SCALE))
        layout.set_wrap(Pango.WrapMode.WORD_CHAR)
        layout.set_text(s,-1)
        if target:
            layout.get_context().set_language(Pango.Language.from_string(LANG))
            layout.set_auto_dir(False)
            if LANG in ('ar','fa'):
                layout.get_context().set_base_dir(Pango.Direction.RTL)
                layout.set_alignment(Pango.Alignment.RIGHT)
        font=Pango.FontDescription()
        font.set_family(FONT if target else 'Lato')
        font.set_weight(Pango.Weight.BOLD if bold else Pango.Weight.NORMAL)
        while True:
            font.set_absolute_size(round(size*Pango.SCALE))
            layout.set_font_description(font)
            layout.set_spacing(round(size*.16*Pango.SCALE))
            tw,th=layout.get_pixel_size()
            if th<=h and tw<=w+1:break
            size-=.4
            if size<minimum:raise ValueError((self.d['ident'],self.role,self.i,tw,th,w,h,s[:65]))
        if layout.get_unknown_glyphs_count():raise ValueError(('glyph',self.d['ident'],s))
        ctx.move_to(x,y);ctx.set_source_rgb(*color)
        PangoCairo.show_layout(ctx,layout)
        return th
    def header(self,heading):
        self.i+=1
        m,b=self.m,self.bw
        self.box(m,24,17,17,ACC)
        self.box(m+4,28,9,9,WHITE)
        self.text(m+25,24,b*.62,18,'BOULINGUA  /  '+NAME.split(' (')[0].upper()+'  /  '+self.d['stage']+'  /  '+str(self.d['n']).zfill(2),11,True)
        self.text(self.w-m-173,24,173,18,self.role.upper(),10,True,color=MUTED)
        self.box(m,50,b,1.4,ACC)
        self.text(m,62,b,46 if self.land else 43,heading,28 if self.land else 23,True)
        y=self.h-43
        self.box(m,y,b,1,ACC)
        self.text(m,y+10,b-36,17,'S. Le Boulanger  ·  Boulingua  ·  CC BY-SA 4.0     /     Offene Übungsfassung',10,color=MUTED)
        self.text(self.w-m-24,y+9,24,18,f'{self.i:02d}',11,True)
    def plate(self,x,y,w):
        art=self.d['u']
        file=Path(sys.argv[1])/'plates'/(art['art']+'.svg')
        if digest(file)!=art['sha256']:raise ValueError(file)
        rect=Rsvg.Rectangle();rect.x=x;rect.y=y;rect.width=w;rect.height=w*7/12
        Rsvg.Handle.new_from_file(str(file)).render_document(self.ctx,rect)
    def area(self,y,h,label,body,lines=0,target=False):
        m=self.m
        self.text(m,y,self.bw,22,label,14,True,color=INK)
        self.text(m,y+26,self.bw,h-31-18*lines,body,13.2 if target else 12,False,target)
        for i in range(lines):self.box(m,y+h-5-18*i,self.bw,.6,(.60,.65,.69))
    def panel(self,y,h,body):
        self.box(self.m,y,self.bw,h,PALE); self.box(self.m,y,3,h,ACC)
        self.text(self.m+14,y+11,self.bw-28,h-22,body,16 if LANG in ('ar','fa') else 14.5,target=True)
    def sheet(self,teacher):
        d=self.d
        self.header(d['title'])
        self.plate(354,111,198)
        self.text(40,117,302,18,'01    /    Vor dem Lesen',14,True)
        self.text(40,149,294,74,'Was vermutest du beim Bild „'+d['caption']+'“? Formuliere eine Frage und lies dann den Text. Markiere einen Beleg für deine Antwort.',12)
        self.panel(237,176,d['reading'])
        self.area(435,101,'02    /    Die Notiz prüfen',d['compare'],2)
        self.area(551,96,'03    /    Eine Frage zum Text',d['question'],2)
        self.area(665,115,'04    /    Dein Beitrag',d['task']+' Schreibe '+d['mode']+'. Nutze ein eigenes Blatt für die längere Fassung.',1 if LANG=='la' else 2)
        self.ctx.show_page()
        self.header('Sprachwerkstatt · '+d['title'])
        self.area(119,78,'05    /    Genauer hinsehen','Lies den Auszug ohne die erste Seite. Welcher Ausdruck fehlt in der Lücke? Schreibe ihn auf und vergleiche dann mit dem Wortlaut der Vorlage.')
        self.panel(198,180,d['cloze'])
        self.area(400,95,'06    /    Eine Wendung für die Sammlung',d['sentence'],1,True)
        self.area(512,119,'07    /    Eine andere Situation','Welche Bedeutung hat die Wendung aus Aufgabe 6? Erfinde eine Situation, zu der sie passt. Notiere, wer die Aussage verstehen soll und wie die Person reagieren könnte.',3)
        self.area(644,132,'08    /    Rückblick','Prüfe deinen Beitrag aus Aufgabe 4. Markiere die wichtigste Angabe. Schreibe einen Satz, den du beim nächsten Mal anders formulieren möchtest, und begründe die Änderung.',3)
        self.ctx.show_page()
        if teacher:
            self.header('Lösungen und Unterrichtshinweise')
            self.area(119,80,'01    /    Einstieg','Begründete Vermutungen zulassen. Bild und Text dürfen abweichen. Vor der Auflösung einen Beleg aus der Vorlage verlangen.')
            self.area(210,92,'02    /    Die Notiz prüfen',d['key1'])
            self.area(310,105,'03    /    Beispielantwort',d['u']['answer'])
            self.area(423,110,'04    /    Schreibauftrag','Die Person und der Anlass müssen erkennbar sein. Auf genaue Bezüge achten. Als Richtwert dienen '+d['amount']+'. Bei einem vorgegebenen Umfang gilt der konkrete Auftrag.')
            self.area(544,87,'05    /    Fehlender Ausdruck',d['mark'],0,True)
            self.area(636,137,'06–08    /    Übertragung und Rückblick','Sinngemäß „'+d['meaning']+'“ Eine passende Situation muss den Anlass erkennen lassen. Die Überarbeitung sollte an einem konkreten Wort oder Satz nachvollziehbar sein. Prüfen Sie vor dem Einsatz die Übersetzung, das Niveau und mögliche Antwortvarianten.')
            self.ctx.show_page()
    def paper(self,teacher):
        d=self.d
        self.header(d['title'])
        self.text(40,118,515,22,'Richtzeit '+str(d['time'])+' Minuten    /    10 Punkte    /    Antworten auf einem eigenen Blatt',12,True)
        self.panel(157,212,d['stimulus'])
        self.area(394,110,'01    /    Informationen sichern    ·    3 Punkte',d['examq']+' '+d['add'])
        self.area(519,105,'02    /    Frage und Antwort    ·    3 Punkte','Schreibe '+d['mode']+' eine passende Frage, eine vollständige Antwort und eine weitere Frage, die der Text offenlässt. Markiere die offene Frage. Jede der drei Leistungen zählt einen Punkt.')
        self.area(638,141,'03    /    Ein eigener Beitrag    ·    4 Punkte',d['extask']+' Schreibe '+d['mode']+'. Achte auf den Auftrag, einen genauen Bezug zur Vorlage, den Aufbau und verständliche Formulierungen. Jedes Kriterium zählt einen Punkt.')
        self.ctx.show_page()
        if teacher:
            self.header('Erwartungshorizont · 10 Punkte')
            self.area(118,164,'01    /    Informationen sichern    ·    3 Punkte',d['exanswer']+' Je ein Punkt für '+d['xp']+'.')
            self.area(304,85,'02    /    Frage und Antwort    ·    3 Punkte','Je ein Punkt für eine präzise Frage, die belegbare Antwort und eine weitere offene Frage. Möglicher Ausgangspunkt für die erste Frage ist dieser Ausschnitt.')
            self.panel(396,170,d['clips'][-1])
            self.area(590,115,'03    /    Ein eigener Beitrag    ·    4 Punkte','Je ein Punkt für den erfüllten Auftrag, einen korrekten Textbezug, die nachvollziehbare Reihenfolge und verständliche Formulierungen. Gleichwertige Antworten akzeptieren. Derselbe Fehler zählt nur einmal.')
            self.text(40,719,515,53,'Aufgabe 1  ____ / 3       Aufgabe 2  ____ / 3       Aufgabe 3  ____ / 4       Gesamt  ____ / 10',11,True)
            self.ctx.show_page()
    def slides(self):
        d=self.d
        self.header(d['title'])
        self.plate(464,138,428)
        self.text(48,157,389,257,'Welches Detail in „'+d['caption']+'“ weckt deine Neugier? Notiere eine Frage zum Titel.',27,True)
        self.ctx.show_page()
        for heading,text,target in [('Lesen und verstehen',d['reading'],True),('Eine Angabe prüfen',d['compare'],False),('Genau lesen',d['question'],False),('Welche Wendung fehlt?',d['cloze'],True),('Dein Beitrag',d['task']+' Schreibe '+d['mode']+'.',False),('Rückblick','Zeige eine Stelle, die dir beim Verstehen geholfen hat. Welche Formulierung möchtest du morgen noch einmal verwenden?',False)]:
            self.header(heading)
            self.box(48,141,864,306,PALE)
            self.text(75,166,810,254,text,30,False,target,minimum=14)
            self.ctx.show_page()
    def finish(self):
        self.s.finish()

def render(u):
    d=material(u); result={}
    for role,meta,k,func,expected in [
        ('Lernblatt','fm','worksheet','sheet',2),('Lehrkraft · Lernblatt','fm','worksheet_teacher','sheet',3),
        ('Folien','fm','presentation','slides',7),('Prüfungsübung','efm','assessment','paper',1),
        ('Lehrkraft · Übung','efm','assessment_teacher','paper',2)]:
        path=ROOT/'static'/d[meta][k]['file'].split('/',2)[2]
        path.parent.mkdir(parents=True,exist_ok=True)
        page=Page(path,d,role)
        if func=='slides': page.slides()
        else:getattr(page,func)(k.endswith('teacher'))
        page.finish()
        png=path.with_suffix('.png')
        with pymupdf.open(path) as doc:
            assert len(doc)==expected and doc.metadata['author']==CREDIT
            assert all(p.get_text().strip() for p in doc)
            cover=doc[0]; scale=1000/cover.rect.width
            pix=cover.get_pixmap(matrix=pymupdf.Matrix(scale,scale))
            image=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            if image.width!=1000: image=image.resize((1000,round(image.height*1000/image.width)))
            image.quantize(colors=32,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(png,compress_level=5)
        result[str(path.relative_to(ROOT))]=dict(pdf_sha256=digest(path),png_sha256=digest(png),standard='1000px',width=1000)
    return result

if __name__=='__main__':
    units=[u for u in C['units'] if len(sys.argv)==2 or u['id'] in sys.argv[2:]]
    lock={}
    with concurrent.futures.ProcessPoolExecutor(max_workers=int(os.getenv('PRINT_WORKERS','4'))) as pool:
        for i,r in enumerate(pool.map(render,units)):
            lock.update(r)
            if (i+1)%40==0:print(CODE,i+1,len(lock),flush=True)
    if len(units)==240:
        assert len(lock)==1200
        (ROOT/'thumbnails.lock.json').write_text(json.dumps(lock,indent=2,sort_keys=True)+'\n')
