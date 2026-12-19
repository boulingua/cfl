"""Leseatelier. Die Redaktionsdatei ist die gemeinsame Quelle für Web, Druck und Lab."""
from pathlib import Path
import json, re, hashlib, collections
import yaml

ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'kurs.json').read_text())
CODE=C['code']
LANG=C['lang']
LATIN=CODE=='lle'
NAME=C['name']
CREDIT='S. Le Boulanger'
LEVELS=['A1','A2','B1','B2','C1']
STEPS=['activate','input','practise','apply','reflect']
CALL='{{< details title="Lösungen und Belege" role="key" >}}'
END='{{< /details >}}'
SOURCES={'daf':'fee8791a435992b345b86f09da92750fa20b25b3','efl':'3000790c0023ee48b315a07cf761774b804b3dd5','illustrations':'8ad20b7c3ef5060c8a153f19212d26b5706d49ed'}

def write(path,content):
    p=ROOT/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content.strip()+'\n',encoding='utf-8')

def dump(data):
    return yaml.safe_dump(data,allow_unicode=True,sort_keys=False,width=500)

def save(path,title,body,**values):
    meta=dict(title=title,author=CREDIT,page_type='section')
    meta.update(values)
    write('content/'+path+'.md','---\n'+dump(meta)+'---\n\n'+body)

def tl(text):
    return '{{< tl block >}}\n'+text+'\n{{< /tl >}}'

def src(path):
    site,file=path.split('/',1)
    return 'https://github.com/boulingua/'+site+'/blob/'+SOURCES[site]+'/'+file

def links(name):
    return {k:'/'+CODE+'/'+name+'.'+s for k,s in [('file','pdf'),('thumbnail','png')]}

def phrase(text):
    if LANG in ('ja','zh'):
        return [s.strip() for s in re.split('[。？！、，；：]',text) if s.strip()]
    return re.findall(r"[\w\u064b-\u065f\u200c]+(?:[’'-][\w\u064b-\u065f\u200c]+)*",text)

def recall(text):
    words=list(dict.fromkeys(t for t in phrase(text) if len(t)>1))
    return [words[i] for i in sorted(set(round((len(words)-1)*j/3) for j in range(4)))] if words else []

def material(u):
    ident=u['id']; group=ident.split('-')[0]; n=u['n']; level=u['level']; j=LEVELS.index(level)
    school='theme' in u
    grade=int(group[-2:]) if school else 0
    track=group[:-2] if school else ''
    stage=('Klasse '+str(grade)+' · '+('G+M' if track=='gm' else 'E')) if school else level
    section='track-'+track+'-kl'+group[-2:] if school else 'kurs-'+group
    stem=f'unit{n:02d}-'+u['slug']
    page=section+'/units/'+stem
    key=section+'_'+stem
    clips=u['target']
    reading=' '.join(clips[:2]) if school else clips[0]
    stimulus=' '.join(clips) if school else clips[-1]
    title=u['title']; task=u['task']; caption=u['caption']
    mode='auf Deutsch mit lateinischen Belegen' if LATIN else 'in der Zielsprache'
    time=[20,25,30,40,55][j]
    amount=['zwei bis drei kurze Sätze','vier bis sechs Sätze','einen kurzen zusammenhängenden Absatz','zwei Absätze mit einer begründeten Einschränkung','einen differenzierten Text mit Gegenargument und begründetem Schluss'][j]
    high=grade>=11 or level=='C1'
    sentence,meaning=C['frames'][(n-1+grade+j*2)%12]
    alt=C['frames'][(n+grade+j*2)%12]
    topic=u['topic']
    question=u['question']
    if school:
        compare='In einer deutschen Notiz steht „'+u['wrong']+'“ Finde den Widerspruch und berichtige die Angabe.'
        key1=u['correct']
        examq='Notiere zwei verschiedene Angaben aus dem Text vor dem letzten Satz. Welche neue Information bringt der letzte Satz?'
        exanswer='Zwei Angaben aus diesem Zusammenhang sind möglich. '+u['texts'][0]+' '+u['correct']+' Die Ergänzung lautet sinngemäß „'+u['extra']+'“'
        extask=task+' Beziehe dabei die zusätzliche Information aus der letzten Zeile ein.'
        add='Nenne die beiden Angaben jeweils mit einem passenden Textausschnitt. Erkläre danach in eigenen Worten, was du erst am Schluss erfährst.'
        xp='eine passende Angabe aus dem ersten Teil mit Beleg, eine weitere zutreffende Angabe mit Beleg und die richtige Ergänzung'
    else:
        compare='Formuliere die erste Aussage für jemanden, der den Text nicht lesen kann. Welche Information darf bei der Übertragung nicht fehlen?'
        key1='Orientiere dich an der ersten Sinneinheit. Vergleiche Personen, Handlung und Zeit mit dem Anfang der Vorlage.'
        examq=u['examq']; exanswer=u['examkey']; extask=u['examtask']
        add='Beantworte beide Fragen einzeln. Zeige dann an einem kurzen Originalzitat, wie du zu einer deiner Antworten gekommen bist. Erkläre den Bezug zwischen dem Wortlaut und deiner Aussage.'
        xp='die erste zutreffende Antwort, die zweite zutreffende Antwort und ein passend erklärtes Zitat'
    if LATIN:
        task='Belege zwei Stellen auf Latein. '+task
        extask='Übersetze zwei Stellen für diesen Auftrag. '+extask
    art=u['art']
    source=src(u['source'])
    # Advanced Latin texts include a separate B1 reading and mediation task.
    core='B1' if LATIN and j>2 else level
    targets=[core+'.LING.vocabulary-range.01',core+'.REC.overall-reading-comprehension.01',core+('.MED.translating-a-written-text.0'+str([2,4,3][LEVELS.index(core)]) if LATIN else '.PROD.overall-written-production.01')]
    base=dict(cefr_level=level,niveau=level,unit_nr=n,topic=topic,cartoon=art,
              curriculum=dict(framework='boulingua-curriculum',level=core,implements=targets,implements_basis='proposed',level_basis='proposed'),
              audio_policy='transcript-only',review_status='pending',materials_status='draft',
              layout='practice')
    if school: base.update(klassenstufe=grade,track=track)
    skills=['reading','mediation'] if LATIN else ['reading','writing']
    fm=dict(base,page_type='unit',steps=STEPS,material_slug=key,unit_slug=u['slug'],skills_focus=skills,
            tags=[topic,level.lower(),group],presentation=links('materials/presentations/'+key),
            worksheet=links('materials/worksheets/'+key),worksheet_teacher=links('materials/worksheets/'+key+'-teacher'),
            exam=dict(page=page+'-exam',format='module-practice',duration_minutes=time,points=10,skills=skills))
    print_key=f"downloads/{level.lower()}/unit{n:02d}_{u['slug']}_exam"
    efm=dict(base,page_type='exam',material_slug=key+'-exam',assessment_review='pending',
             assessment=links(print_key),assessment_teacher=links(print_key+'-teacher'))
    terms=recall(reading)
    mark=max(terms,key=len) if terms else reading
    cloze=reading.replace(mark,'〔 … 〕',1)
    return locals()

def bodies(d):
    u=d['u']; n=d['n']; j=d['j']; high=d['high']; q=d['question']; task=d['task']
    page=d['page']; title=d['title']; caption=d['caption']; stage=d['stage']; source=d['source']
    focus=C['feature']; target=d['mode']; purpose=d['amount']
    wordset=' · '.join(d['terms'])
    frame=tl(d['sentence'])
    need='Schreibe deine Antwort '+target+'.'
    prompt=[
        'Skizziere einen Ort oder Gegenstand, der zu der Überschrift passt. Gib dem Bild zwei Beschriftungen. Zeige auf eine Stelle, an der noch etwas fehlt.',
        'Schreibe zwei Namen auf kleine Zettel. Gib jeder Person eine Frage zum Titel. Welche Frage könnte schon ein einziges Wort beantworten?',
        'Lies den Titel, decke ihn ab und rekonstruiere ihn aus dem Gedächtnis. Welche Einzelheit hilft dir am meisten? Skizziere dazu ein Zeichen.',
        'Wähle für den Titel eine Farbe und ein Geräusch. Erkläre einer zweiten Person deine Wahl. Lass sie eine andere Möglichkeit vorschlagen.',
        'Stell dir eine Nachricht mit dieser Überschrift vor. Von wem könnte sie kommen? Notiere einen möglichen ersten Satz und einen Anlass.',
        'Erfinde eine Überschrift, die eine andere Erwartung weckt. Welche konkrete Angabe müsste sich ändern, damit die zweite Überschrift besser passt?'
    ][(n+d['grade'])%6]
    method=[
        'Zeichne zwei Spalten für Personen und Dinge. Setze einen Pfeil, wenn zwei Einträge zusammengehören. Schreibe ein Wort aus dem Text neben den Pfeil.',
        'Gib jedem Satz ein Zeichen. Lege die Zeichen in eine Reihe. Verdecke einen Satz und finde anhand der Nachbarzeichen heraus, welche Angabe fehlt.',
        'Setze eine Marke dort, wo die erste Information endet. Vergleiche die folgenden Wörter mit dem Anfang. Was ist neu, was kennst du schon?',
        'Zeichne einen Zeitstrahl. Trage nur Ereignisse ein, die du belegen kannst. Falls eine Reihenfolge unklar bleibt, verbinde die Ereignisse mit einer gestrichelten Linie.',
        'Halte eine Aussage fest, bei der du sehr sicher bist, und eine, bei der du zögerst. Suche für beide den kürzesten brauchbaren Beleg.',
        'Trenne Beschreibung und Bewertung. Markiere ein Wort, dessen Austausch die Wirkung verändern könnte. Lass einen Partner deine Entscheidung prüfen.'
    ][(n%3)+(3 if j>=2 else 0)]
    strategy=[
        'Nimm für jede wichtige Angabe eine Karte. Schreibe vorn das Wort aus der Vorlage auf und zeichne hinten eine Gedächtnishilfe. Mische die Karten und lege sie in die Reihenfolge des Textes. Beginne deinen Entwurf mit der Karte, die deiner Leserin am schnellsten weiterhilft.',
        'Sortiere die Sätze nach ihrem Zweck. Unterstreiche, was die andere Person wissen soll, und kreise ein, was sie tun soll. Ergänze einen Übergang, wenn der Zusammenhang beim Lesen noch unklar bleibt.',
        'Trenne den Anlass von der Folge. Beginne mit einem Satz, der das Problem deutlich macht. Erprobe dann eine zweite Reihenfolge mit dem Ergebnis am Anfang. Wähle die passendere Fassung für die Person, die deinen Beitrag erhält.',
        'Lege neben deinem Entwurf eine Spalte für Einwände an. Ordne jeder strittigen Behauptung eine mögliche Gegenposition zu. Wähle den stärksten Einwand aus und zeige, unter welcher Bedingung er deine Entscheidung verändern würde.',
        'Kennzeichne im Entwurf jeden Perspektivwechsel. Prüfe, ob er bereits durch die Wortwahl erkennbar ist oder einen ausdrücklichen Hinweis braucht. Vergleiche zwei Fassungen desselben Übergangs und begründe, welche Lesart du für dein Publikum offenhalten möchtest.'
    ][j]
    if d['track']=='gm':
        differentiation='**Mit Hilfe.** Teile deinen Text in kleine Sinnabschnitte. Lege unter jede Zeile einen Papierstreifen, den du beim Lesen verschiebst. Schreibe zuerst nur Stichwörter. Ergänze zu jedem Stichwort eine Handlung. Zeige dann, welche zwei Angaben dein Gegenüber unbedingt braucht.'
    elif d['track']=='e':
        differentiation='**Eigenständig weiterarbeiten.** Wähle einen Satz und erprobe eine zweite Formulierung. Behalte Ort, Zeit und handelnde Personen bei. Gib beide Versionen an eine andere Gruppe und frage, welche leichter zu verstehen ist und warum. Allein vergleichst du beide mit etwas Abstand.'
    else:
        differentiation='**Für das Selbststudium.** Arbeite zuerst ohne Wörterbuch. Setze neben jede unsichere Wortgruppe einen kleinen Punkt. Schlage anschließend nur eine Wendung nach, deren Bedeutung für deinen Auftrag entscheidend ist. Halte die passende Lesart zusammen mit dem Satz fest, in dem sie vorkommt.'
    partner=('Vergleiche zwei deutsche Übersetzungen einer lateinischen Stelle. Bezeichne die Form, die deine Wahl stützt. Unterscheide eine wörtliche Glosse von einem gut lesbaren deutschen Satz.' if LATIN else 'Erprobe zu zweit einen kurzen Austausch in der Zielsprache. Eine Person hat nur den Titel gelesen und fragt nach einem Detail. Die zweite sucht die passende Stelle und antwortet ohne abzulesen. Wechselt die Rollen. Allein kannst du Frage und Antwort zeitversetzt aufnehmen oder beide aufschreiben.')
    challenge=('Beobachte eine Endung, bestimme ihre Aufgabe im Satz und vergleiche zwei deutsche Entsprechungen. Welche passt zur Handlung?' if LATIN else 'Überlege, wie die Aussage bei einem anderen Gegenüber klingen müsste. Schreibe eine Fassung für eine vertraute Person und eine zweite für jemanden, den du zum ersten Mal triffst. Markiere die Stelle, an der man den Unterschied erkennt.')
    deep=''
    if high:
        deep=f"""### Quellenwerkstatt zu „{title}“

Lege drei Spalten an. In die erste schreibst du, was die Vorlage ausdrücklich mitteilt. In die zweite gehören Schlüsse, für die du mehrere Angaben zusammenführen musst. Die dritte enthält Informationen, die du erst beschaffen müsstest. Ordne jeder Spalte mindestens eine passende Beobachtung zu. Prüfe anschließend, ob du eine bloße Vermutung in der ersten Spalte stehen gelassen hast.

**Zwei Lesarten.** Formuliere eine These, die den Titel möglichst gut erklärt. Stelle ihr eine Lesart gegenüber, die denselben Wortlaut ernst nimmt und dennoch zu einem anderen Ergebnis kommt. Beide dürfen dieselbe Einzelheit verwenden. Halte in diesem Fall genau fest, an welcher Schlussfolgerung sich die Wege trennen. Falls eine zweite Deutung nur unter einer zusätzlichen Annahme möglich ist, benenne diese ausdrücklich.

**Stimme und Verantwortung.** Wähle die Stelle, die du für eine öffentliche Kurzfassung unbedingt erhalten würdest. Schreibe sie einmal mit einer klar benannten handelnden Person und einmal ohne diesen Hinweis. Welche Fassung entspricht der Beleglage besser? Wer könnte durch die andere Fassung zu Unrecht als verantwortlich erscheinen? Vermerke, ob die Ausgangssprache diese Entscheidung offenlassen kann.

**Eine Rückfrage an die Quelle.** Überlege, welche Information über den Entstehungszusammenhang dir fehlt. Richte eine einzelne, möglichst präzise Frage an die Person, die den Text weitergegeben hat. Nenne zwei denkbare Antworten. Erkläre für jede, welche Zeile deiner bisherigen Darstellung du ändern müsstest. Gib keine der erfundenen Antworten als Tatsache aus.

**Probe für eine Redaktion.** Reduziere den Informationskern auf eine Überschrift und einen Satz. Schreibe als Gegenprobe einen erläuternden Absatz für eine Person, die mit dem Thema kaum vertraut ist. Vergleiche beide Fassungen anhand einer konkreten Auslassung. Welche Wirkung entfällt in der kürzeren Fassung? Ist das für den vorgesehenen Zweck vertretbar? Begründe deine Entscheidung am genauen Wortlaut.

**Rückmeldung.** Tauscht eure Kurzfassungen ohne die Begründungen aus. Unterstreicht jeweils eine Aussage, die zweifelsfrei durch die Vorlage gedeckt ist. Verseht eine weitergehende Aussage mit einer offenen Frage. Wer allein arbeitet, kann die Rolle der Redaktion übernehmen und dieselbe Prüfung am nächsten Tag durchführen. Notiere, ob die Rückfrage eine Änderung am Inhalt, an der Wortwahl oder nur an der Reihenfolge nahelegt.

**Überarbeitung.** Stelle deine Ausgangsthese jetzt neben die letzte Fassung. Markiere den kleinsten Eingriff, der die größte Veränderung bewirkt hat. Erkläre, ob du eine Schlussfolgerung abgeschwächt, eine Einschränkung ergänzt oder einen Bezug verdeutlicht hast. Formuliere ein Gegenbeispiel, an dem deine Entscheidung falsch wäre. Hebe beide Fassungen sowie die entscheidende Textstelle als Beleg für deinen Lernfortschritt auf.
"""
    credit=f"""## Quellen

Bearbeitung der [Unterrichtsvorlage]({source}) · [Bild {d['art']} „{caption}“]({src('illustrations/plates/'+d['art']+'.svg')}) · S. Le Boulanger, Boulingua · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Lesetext, Arbeitsaufträge und Ausgaben für {NAME} bearbeitet."""
    unit=f"""**{NAME} · {stage} · {d['level']}** · [Zum Kurs](/{d['section']}/) · [Sprachhilfe](/einstieg/)

Du lernst, eine Angabe in „{title}“ zu überprüfen, sie in eigenen Worten weiterzugeben und die passende Textstelle zu zeigen. Verwende für Namen und persönliche Angaben erfundene Beispiele. Du brauchst keine Aufnahme.

## 1. Einstieg {{#activate}}

{prompt}

Sieh dir die Zeichnung „{caption}“ auf dem Lernblatt an. Falls du ohne Bild arbeitest, verwende den Bildtitel. Notiere eine Einzelheit, die auch im Text vorkommen könnte. Halte daneben fest, was du über die Situation noch nicht weißt. Vergleiche deine Vermutung nach dem ersten Lesen mit der Vorlage. Bilder können einen anderen Ausschnitt zeigen.

**Darauf arbeitest du hin.** {task} Überlege vor dem Lesen, wer dein Ergebnis braucht. Notiere eine Frage, die diese Person stellen könnte. Lass unter der Frage Platz für eine Antwort aus dem Text.

## 2. Lesen und verstehen {{#input}}

{tl(d['reading'])}

{method}

**Aus dem Text**

{tl(wordset)}

Zeige jede dieser Stellen in der Vorlage. Wähle zwei aus. Schreibe neben die erste eine deutsche Bedeutung oder zeichne ein passendes Symbol. Übernimm die zweite mit den Wörtern, die unmittelbar davor oder danach stehen. Erkläre mit diesem Ausschnitt einer anderen Person, warum du genau diese Bedeutung gewählt hast.

### Sprachhilfe

{frame}

Die Wendung bedeutet sinngemäß „{d['meaning']}“ Sie gehört zu deiner Sammlung von Sprachbeispielen. Entscheide, ob sie in diese Situation passt oder ob sie auf einer Karte für einen anderen Anlass besser aufgehoben ist. Begründe deine Wahl mit einem Hinweis auf den Text.

Achte bei der Übertragung besonders auf diese Merkmale der Sprache — {focus}. Wähle ein Merkmal, das du am Beispiel oder in der [Sprachhilfe](/einstieg/) zeigen kannst. Markiere die genaue Stelle und schreibe sie ein zweites Mal aus dem Gedächtnis auf. Prüfe Zeichen für Zeichen. Welche Abweichung könnte beim Lesen stören?

## 3. Üben {{#practise}}

### Aufgabe 1 · Nachrichten prüfen

{d['compare']} Suche den kürzesten Beleg in der Zielsprache und notiere die Bedeutung auf Deutsch. Decke anschließend die Vorlage ab und prüfe, ob jemand mit deiner Angabe die richtige Stelle wiederfinden könnte. Ergänze bei Bedarf eine Einzelheit.

### Aufgabe 2 · Genau lesen

{q}

Gib die Antwort zunächst auf Deutsch. Bei einem Beispiel für direkte Rede kannst du die Rolle selbst übernehmen. Unterstreiche in deiner Antwort den Teil, den du am Text zeigen kannst. Kennzeichne selbst ergänzte Beispiele mit einem Stern. Vergleiche deine Lösung erst am Schluss mit der Musterantwort.

### Aufgabe 3 · Eine Lücke schließen

{tl(d['cloze'])}

Decke den vollständigen Text ab. Ergänze die markierte Stelle aus dem Gedächtnis. Prüfe zuerst, ob der Sinn stimmt, und vergleiche danach die Schreibweise mit der Vorlage. Schreibe eine eigene Lernkarte mit der Lücke auf der Vorderseite und der richtigen Fassung auf der Rückseite.

### Aufgabe 4 · Eine Rückfrage klären

{partner}

Notiere eine weitere Frage, auf die der Text keine Antwort gibt. Überlege, wen du um die fehlende Auskunft bitten würdest. Vermeide eine Formulierung, die bereits eine bestimmte Antwort nahelegt. Prüfe den Unterschied zwischen einer echten Frage und einer Vermutung.

### Aufgabe 5 · Die Wirkung verändern

{challenge}

Gib deinem Gegenüber zuerst nur eine Fassung. Bitte um eine kurze Zusammenfassung. Vergleiche die Rückmeldung mit deiner Absicht. Was wurde richtig verstanden? Welche einzelne Stelle könntest du ändern, wenn die wichtigste Angabe fehlt? Arbeite allein mit zwei verschiedenfarbigen Markierungen für Vorlage und eigene Ergänzungen.

{CALL}

1. {d['key1']}
2. {u['answer']}
3. Vergleiche die vollständige Schreibweise mit dem folgenden Abschnitt.

{tl(d['mark'])}

Bei Aufgabe 4 muss die erste Antwort aus dem Text hervorgehen. Die zusätzliche Frage geht darüber hinaus. Bei Aufgabe 5 bleibt die Kernaussage erhalten. Eine andere Formulierung ist möglich, wenn sie den Zusammenhang wahrt.

{END}

## 4. Anwenden {{#apply}}

### Dein Beitrag zu „{title}“

{task} {need} Plane als Orientierung {purpose}. Wenn dein Auftrag eine bestimmte Länge vorgibt, hat sie Vorrang. Bei kurzen Zielformaten gehören deine Erläuterungen auf ein separates Blatt.

{strategy}

{differentiation}

**Eine zweite Fassung.** Stell dir vor, deine erste Version ist zu lang für eine kurze Nachricht. Welche Information darf auf keinen Fall fehlen? Streiche probeweise eine andere Angabe und vergleiche die Wirkung. Gib der Kurzfassung eine treffende Überschrift. Lies beide Texte mit etwas Abstand noch einmal. Entscheide, welche Fassung du weitergeben würdest.

**Für eine zusätzliche Herausforderung.** Schreibe einen Einwand gegen deine Wahl oder formuliere eine mögliche Nachfrage. Greife ihn in einer weiteren Zeile auf. Bleibe dabei so nah an der Vorlage, dass dein Gegenüber zwischen einer Textangabe und deinem Vorschlag unterscheiden kann. Markiere ein Wort, das diese Unterscheidung besonders deutlich macht.

{deep}
## 5. Rückblick {{#reflect}}

Nimm deine Frage vom Anfang wieder zur Hand. Beantworte sie mit einer konkreten Stelle oder erkläre, welche Information noch fehlt. Vergleiche die Wörter, mit denen du begonnen hast, mit deinem letzten Entwurf. Schreibe eine nützliche Wendung auf eine Karte und ergänze auf der Rückseite den Anlass, bei dem du sie wieder verwenden möchtest.

- [ ] Ich kann eine Angabe aus „{title}“ mit dem Wortlaut belegen.
- [ ] Ich kann die fehlende Stelle ergänzen und ihre Bedeutung erklären.
- [ ] Ich kann meinen Beitrag für eine bestimmte Person verständlich gestalten.

**Morgen noch einmal.** Lege die Karte mit der Bedeutung nach oben vor dich. Versuche die andere Seite aus dem Gedächtnis aufzuschreiben. Vergleiche die Form mit dem Original und markiere nur die Stelle, an der du unsicher warst. Trage ein Datum für die nächste Wiederholung ein. Nimm dir dafür eine konkrete Handlung vor, etwa eine neue Frage zu formulieren oder einen Satz mit einem anderen Beispiel zu ergänzen.

## Prüfung {{#exam}}

[Zur eigenen Prüfungsübung](/{page}-exam/) · {d['time']} Minuten als Richtwert · 10 Punkte. Bearbeite die Aufgaben vor dem Öffnen der Lösungen.

## Hinweise für Lehrkräfte {{#teacher-notes}}

Prüfen Sie vor dem Einsatz die Lesefassung gegen die Ausgangsquelle. Beobachten Sie bei „{title}“, ob die Gruppe zwischen belegten und ergänzten Angaben unterscheidet. Besprechen Sie Aufgabe 2 anhand der Antwort „{u['answer']}“ und lassen Sie andere begründete Lösungen zu. Halten Sie benötigte Hilfen und tatsächliche Bearbeitungszeit getrennt fest.

{credit}"""
    exam=f"""**Bewertung (10 Punkte)** · Richtzeit {d['time']} Minuten · [Zur Einheit](/{page}/)

Arbeite zunächst allein. Du brauchst dieses Blatt und Platz für deine Antworten. Lies die Vorlage einmal vollständig. Überfliege danach die drei Aufgaben. Lies beim zweiten Mal mit einem Stift und markiere nur die Angaben, die du für deine Antwort brauchst. Nummeriere deine Lösungen. Lass dir am Ende Zeit für einen Kontrollgang.

## Lesetext

{tl(d['stimulus'])}

## Aufgabe 1 · Informationen sichern

{d['examq']}

{d['add']} Kurze Antworten auf Deutsch genügen, wenn klar bleibt, worauf sie sich beziehen. Schreibe Zitate in der Sprache der Vorlage ab. Achte auf Namen und auf Wörter, die eine Aussage einschränken. Wenn mehrere Stellen passen, wähle diejenige, an der die Information am deutlichsten wird.

## Aufgabe 2 · Eine Lücke im Wissen klären

Eine andere Person kennt nur die Überschrift „{title}“. Formuliere eine genaue Frage, die du mit dem Lesetext beantworten kannst. Gib dazu eine passende Antwort in einem ganzen Satz. Schreibe anschließend eine zweite Frage, die zum Thema passt und sich aus der Vorlage allein nicht beantworten lässt. Kennzeichne die zweite Frage als offen. {need}

Wähle für deine erste Frage eine Information, die für das Verständnis der Situation wichtig ist. Vermeide eine Frage, die man einfach mit Ja beantworten kann. Prüfe bei der offenen Frage noch einmal alle Textstellen. Wenn du eine Antwort findest, suche einen anderen Aspekt.

## Aufgabe 3 · Einen eigenen Beitrag verfassen

{d['extask']}

{need} Orientiere dich an folgender Länge, sofern der Auftrag nichts Genaueres vorgibt — {purpose}. Ordne deine Angaben so, dass die Person, die deinen Text liest, den Anlass versteht. Verwende eine genaue Einzelheit aus dem Material als Bezugspunkt. Eine erfundene Ergänzung darf keine belegte Angabe verändern. Wenn du eine Entscheidung triffst, gib den ausschlaggebenden Grund an.

{strategy}

## Vor der Abgabe

Vergleiche jede Antwort mit der zugehörigen Aufgabenstellung. Prüfe besonders die Zuordnung von Personen, Orten, Zeitangaben und Meinungen. Lies deinen Beitrag einmal ohne die Vorlage. Sind alle Verweise verständlich? Streiche überflüssige Wiederholungen und ergänze einen fehlenden Zusammenhang. Prüfe zum Schluss Schreibweise und Satzzeichen. Bewahre deinen ersten Versuch getrennt von deinen späteren Korrekturen auf.

| Kriterium | Punkte |
|---|---|
| Aufgabe 1 · Informationen und Textbelege | 0–3 |
| Aufgabe 2 · Frage, Antwort und offene Frage | 0–3 |
| Aufgabe 3 · Auftrag, Bezug, Aufbau und Verständlichkeit | 0–4 |
| Gesamt | 10 |

{CALL}

1. {d['exanswer']} Je ein Punkt für {d['xp']}.
2. Je ein Punkt für eine präzise beantwortbare Frage, die zutreffende Antwort und eine thematisch passende offene Frage. Als Bezug für die erste Frage eignet sich etwa der folgende Ausschnitt.

{tl(d['clips'][-1])}

3. Vergib je einen Punkt für die Umsetzung des Auftrags, einen korrekten Textbezug, die nachvollziehbare Reihenfolge und verständliche Formulierungen. Akzeptiere gleichwertige Lösungen. Ein bloßes Abschreiben erfüllt den Auftrag nicht. Bewerte denselben Fehler nur einmal.

{END}

{credit}"""
    practice='''<div class="selfcheck" data-pagefind-ignore="all">
<label for="wort">Deine Lösung für die Lücke</label>
<input id="wort" dir="auto" lang="'''+LANG+'''" autocomplete="off" spellcheck="false">
<button type="button">Vergleichen</button>
<output for="wort" aria-live="polite"></output>
</div>'''
    unit=unit.replace('### Aufgabe 4 ·',practice+'\n\n### Aufgabe 4 ·')
    if LATIN and j>2:
        bridge='**Leseaufgabe zum B1-Kern.** Wähle einen kurzen Satz, der eine konkrete Handlung beschreibt. Markiere das Verb und kläre, wer handelt. Gib den Satz auf Deutsch wieder. Unterstreiche den lateinischen Ausdruck, auf den du dich stützt, und erkläre seine Bedeutung. Vergleiche Handlung, Zeit und Beteiligte mit dem Original.'
        note='Die Stufe '+d['level']+' bezeichnet die Vertiefung am längeren Text. Im Profil für Latein ist nur die folgende Teilaufgabe dem B1-Kern zugeordnet.'
        unit=unit.replace('### Sprachhilfe',note+'\n\n'+bridge+'\n\n### Sprachhilfe')
        exam=exam.replace('**Bewertung (10 Punkte)**',note+'\n\n'+bridge+' Diese Vorübung zählt nicht zur Punktzahl.\n\n**Bewertung (10 Punkte)**')
    if LANG in ('zh','ja'):
        example=('In 公交车 gehören die drei Zeichen zusammen. Das Wort bezeichnet einen Bus. In 坐公交车 steht das Verb davor.' if LANG=='zh' else 'In 本を読む steht die Partikel を zwischen dem Gegenstand 本 und dem Verb 読む. Die Lesung des Verbs ergibt sich aus dem ganzen Wort.')
        segment='### Wo endet ein Wort?\n\n'+example+' Nimm einen Satz aus dem Lesetext. Trenne die Sinneinheiten im Heft mit einem senkrechten Strich. Suche in der Kurssuche zwei oder drei benachbarte Zeichen aus diesem Satz. Vergleiche die Wörter links und rechts davon an einer zweiten Fundstelle. Wenn du nur einen Treffer erhältst, kürze den Suchausdruck um ein Zeichen. Prüfe mit einem Wörterbuch, welche Zeichen gemeinsam einen Ausdruck bilden. Begründe deine Einteilung mit der Bedeutung des ganzen Satzes.'
        unit=unit.replace('### Sprachhilfe',segment+'\n\n### Sprachhilfe')
    return unit,exam

def pages():
    courses=collections.defaultdict(list)
    manifest=dict(framework='boulingua-curriculum',framework_version='1.3.0',language=LANG,
        declared_conformance='core-restricted' if LATIN else 'full',conformance_status='in-progress',
        levels_claimed=LEVELS[:3] if LATIN else LEVELS,pages={},implements={},realizations=[],gaps=[],out_of_scope=[])
    if LATIN: manifest['profile']='classical-reception'
    passages=[]
    def add(d):
        ident=d['section']; u=d['u']
        lessons=courses[ident]
        lessons.append((d['page'],d['title'],d['level'],d['stage'],u.get('theme',['Menschen, Orte und erste Wege','Pläne und Überraschungen','Gemeinsam etwas verändern','Argumentieren und entscheiden','Sprache und Deutung'][d['j']]),d['task']))
        unit,exam=bodies(d)
        for suffix,meta,body,prefix in [('',d['fm'],unit,'Einheit'),('-exam',d['efm'],exam,'Prüfungsübung')]:
            page=d['page']+suffix
            if LANG in ('zh','ja'):
                from unicodedata import normalize
                text=d['stimulus' if suffix else 'reading']
                label=d['stage']+' · '+prefix+' '+str(d['n'])+' · '+d['title']
                passages.append([page+'/',label,normalize('NFKC',text),LANG])
            save(page+'/index',prefix+' '+str(d['n'])+' · '+d['title'],body,**meta)
            mapped=meta['curriculum']['level']
            manifest['pages'][mapped]=manifest['pages'].get(mapped,0)+1
            for desc in meta['curriculum']['implements']:
                manifest['realizations'].append(dict(implements_id=desc,page=page))
    for u in C['units']: add(material(u))
    manifest['implements']=dict(distinct_descriptors=len({r['implements_id'] for r in manifest['realizations']}),proposed=sum(manifest['pages'].values()),asserted=0)
    write('curriculum.yml',dump(manifest))
    if passages:
        write('static/lesetexte.json',json.dumps(passages,ensure_ascii=False))
    intro=f"""**Offene Übungsfassung** · [Schrift und Sprachhilfe](/einstieg/) · [Lernhilfen](/hilfe/) · [Materialien](/materials/) · [Suche](/search/)

**DaF, EFL und FLE sind redaktionell geprüft. Diese Sprachfassung ist noch in Prüfung.**

Für die weiteren Kurse wurden Unterrichtssituationen und Aufgaben aus den Originalkursen auf andere Sprachen übertragen. Bei der Bearbeitung kamen maschinelle Übersetzung und lokal betriebene Sprachmodelle zum Einsatz. Das Vorgehen orientiert sich an der bei CTTIR beschriebenen Arbeitsweise, die auch den KISSKI-Dienst der GWDG umfasst.

Wähle eine Stufe oder einen Jahrgang. Zu jedem Lesetext gehören Übungen, Folien, Lernblätter und eine eigene Prüfungsübung mit Lösungen. Die Niveaustufen dienen zur Orientierung. Sprachliche und pädagogische Prüfung sowie Unterrichtserprobung stehen aus.
"""
    if LATIN: intro+='\nDie Stufen ordnen Lesetexte und Übersetzungsaufgaben. Die modernen Situationen sind neulateinische Bearbeitungen. B2 und C1 sind Vertiefungen mit gesonderten Teilaufgaben für den B1-Kern. Das Profil für klassische Sprachen umfasst hier A1 bis B1. Ein Latinumsnachweis ist damit nicht verbunden.\n'
    home='''{{< hero >}}
{{< kicker >}}20 Kurse · 240 Einheiten · A1 bis C1{{< /kicker >}}
{{< lead >}}
'''+intro+'''
{{< /lead >}}
{{< /hero >}}

[Mit der ersten Einheit beginnen](/'''+courses['kurs-a1'][0][0]+'''/) · [Lernblätter](/materials/worksheets/) · [Foliensätze](/materials/presentations/)

Die Aufgaben stehen auf Deutsch. Bearbeite sie zuerst ohne Lösung und öffne danach die Hinweise. Nimm dir für den zweiten Versuch eine konkrete Änderung vor.
'''
    for route,label in [('kurs-','Lesestufen A1 bis C1' if LATIN else 'Niveaustufen A1 bis C1'),('track-gm-','G+M · Klasse 5 bis 10'),('track-e-','E · Klasse 5 bis 13')]:
        home+='\n## '+label+'\n\n{{< card-grid >}}\n'
        for section,group in courses.items():
            if not section.startswith(route):continue
            _,_,level,stage,theme,_=group[0]
            home+='{{< card >}}\n'+f'### [{stage} · {theme}](/{section}/)\n\n{len(group)} Einheiten von „{group[0][1]}“ bis „{group[-1][1]}“.\n'+'{{< /card >}}\n'
            lines=[f'**{NAME} · {stage} · {level}** · [Alle Kurse](/) · [Sprachhilfe](/einstieg/)',f'## {theme}']
            for i,(page,title,_,_,_,task) in enumerate(group,1):
                lines.append(f'### [{i}. {title}](/{page}/)\n\n{task} [Prüfungsübung](/{page}-exam/)')
            save(section+'/_index',stage+' · '+theme,'\n\n'.join(lines),layout='catalogue')
        home+='{{< /card-grid >}}\n'
    save('_index',NAME+' lernen',home)
    save('about','Über diese Übungsfassung',intro+f"""
## Arbeitsweise

{C['variant'].capitalize()} ist die Grundlage der Lesetexte. Lies zuerst ohne Lösung, beantworte dann die Fragen und vergleiche mit den Beispielen. In der Lehrkraftfassung stehen Hilfen für die Besprechung. Zeitangaben sind Schätzungen. Es gibt keine freigegebenen Aufnahmen. Alle Vorlagen stehen als Text bereit.

## Digital lernen

[Alle 20 Kurse als SQLite-Datei](/lab/{CODE}.sqlite) · [Boulingua Lab](https://github.com/boulingua/boulinguaLab). Für den Import ist eine App-Version erforderlich, die den Prüfwert dieses Kurses kennt. Die Lückenübungen auf den Kursseiten kannst du ohne Installation verwenden. Deine Eingaben bleiben im Browser.

## Material und Herkunft

[CTTIR](https://github.com/CTTIR/website/blob/fb0651833b78987094fe3e8bc681436b101af454/README.md#use-of-llm-tools) · [KISSKI / GWDG](https://kisski.gwdg.de/leistungen/2-02-llm-service/)

Die Schulsituationen beruhen auf [DaF]({src('daf/scripts/schule/unterricht.txt')}), die Niveaueinheiten auf den [englischen Kursen]({src('efl/content')}). Übersetzungen und Aufgaben sind für diesen Kurs bearbeitet. Die [Zeichnungen]({src('illustrations/plates.json')}) begleiten die Lernblätter. Alle drei Vorlagen stammen von S. Le Boulanger, Boulingua, und stehen unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Die Einheiten sind offene Übungen mit einsehbaren Lösungen. Sie eignen sich in dieser Form weder für benotete Prüfungen noch für eine Einstufung. [Quellen und Redaktionsplan](https://github.com/boulingua/{CODE}/blob/main/AUSBAUPLAN.md)
""")
    helptext=f"""**{NAME} · {C['variant']}** · [Kurswahl](/)

## Den ersten Satz lesen

{tl(C['example'])}

{C['gloss']}

Schreibe die Vorlage ab. Vergleiche Form und Reihenfolge der Zeichen. Decke die Zeile ab und versuche sie selbst zu schreiben. Achte besonders auf folgende Merkmale der Sprache — {C['feature']}.
"""
    if LANG in ('ar','fa'):helptext+='\nDie Zieltexte liest du von rechts nach links. Die deutschen Aufgaben bleiben linksbündig. Beobachte, wie sich die Form eines Buchstabens je nach Nachbarzeichen verändert.\n'
    if LANG=='ja': helptext+='\nBei 田中 liest du die beiden Zeichen zusammen als たなか. Vergleiche die folgenden Schreibungen und lies die Hilfe in Klammern erst im zweiten Durchgang. 入り口（いりぐち） · 明日（あした） · 本文（ほんぶん） · 解釈（かいしゃく）.\n'
    if LANG=='zh': helptext+='\nLies erst die Zeichen und dann die Umschrift. Vergleiche 入口 (rùkǒu), 明天 (míngtiān), 帮助 (bāngzhù) und 证据 (zhèngjù). Zeige bei jeder Silbe auf das zugehörige Zeichen.\n'
    helptext+='\n## Zwölf Wendungen zum Wiederholen\n\nLies die Frage oder Aussage. Notiere vor dem Öffnen eine sinngemäße deutsche Fassung. Vergleiche sie mit dem Vorschlag und erfinde eine passende Situation.\n'
    for i,(a,b) in enumerate(C['frames'],1):helptext+=f'\n### {i}\n\n{tl(a)}\n\n{CALL}\n\n{b}\n\n{END}\n'
    save('einstieg','Schrift und Sprachhilfe',helptext,page_type='reference',layout='practice')
    save('materials/_index','Materialien',"""[Alle Foliensätze](/materials/presentations/) · [Alle Lernblätter](/materials/worksheets/) · [Alle Kurse](/)

Öffne eine Einheit für die Fassung mit Lösungen. Die Prüfungsübung hat eigene Druckfassungen für Lernende und Lehrkräfte. Die Materialien gehören zur offenen Übungsfassung.""",layout='material-discovery',description=NAME+' · Die Liste und das Netzwerk zeigen die Einheiten mit den zugehörigen Unterrichtsmaterialien.')
    for group,kind,label in [('presentations','presentation','Foliensätze'),('worksheets','worksheet','Arbeitsblätter')]:
        save('materials/'+group+'/_index',label,'[Zum Materialnetz](/materials/)',material_kind=kind,layout='materials-list')
    save('search','Suche','',layout='search')
    from anhang import ausgeben
    ausgeben(C,courses,save,tl,CALL,END,LEVELS)

if __name__=='__main__':pages()
