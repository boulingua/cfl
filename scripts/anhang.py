"""Begleitmaterial der zwanzig Kurse. Verweise aus der Kursfolge ableiten."""

def ausgeben(c, kurse, save, tl, call, end, levels):
    name = c['name']
    latein = c['code']=='lle'
    links = {
        'formen':'Fünf Sprachvergleiche',
        'glossar':'Wendungen und Arbeitsbegriffe',
        'kompetenzen':'Übungen nach Lernziel',
        'lernwege':'Strategien für das Selbststudium',
        'unterricht':'Zwölf Unterrichtstermine',
        'bewertung':'Bewertungsraster und Beispiel',
        'planung':'Stufen und Schuljahre',
        'quellen':'Quellen und Mitwirkende'
    }
    def seite(key, text):
        links_unten=' · '.join(f'[{v}](/hilfe/{k}/)' for k,v in links.items() if k!=key)
        save('hilfe/'+key+'/index',links[key],f'**{name}** · [Alle Lernhilfen](/hilfe/) · [Zum Kurs](/)\n\n'+text+'\n\n## Weitere Lernhilfen\n\n'+links_unten,
             layout='practice',page_type='appendix')
    def aufgabe(s,n):
        url,titel=kurse[s][n-1][:2]
        return f'[{titel}](/{url}/)'
    def stufe(i):return 'kurs-'+levels[i].lower()
    start='\n\n'.join(f'### [{v}](/hilfe/{k}/)\n\n{t}' for (k,v),t in zip(links.items(),[
        'Lies zwei ähnliche Sätze und erkläre, wie eine kleine Änderung die Aussage beeinflusst.',
        'Schlage eine Wendung für deine Antwort nach oder kläre, was genau eine Aufgabe verlangt.',
        'Wähle eine Einheit nach dem, was du üben möchtest.',
        'Arbeite mit einer zweiten Lesung und prüfe deinen Entwurf ohne fremde Hilfe.',
        'Plane eine Reihe aus zwölf Einheiten mit Wiederholungen und Lernproben.',
        'Erprobe die zehn Punkte an einer konkreten Lösung und gib eine hilfreiche Rückmeldung.',
        'Vergleiche die Stufen der Lesetexte mit den Schuljahrgängen und deren Aufgaben.',
        'Sieh nach, woher Texte und Bilder stammen und was noch geprüft werden muss.']))
    save('hilfe/_index','Lernhilfen für '+name,'[Kurswahl](/) · [Schrift und Einstieg](/einstieg/)\n\n'+start,layout='catalogue')
    parts=['Lies beide Zeilen. Entscheide zuerst selbst, welche Stelle den Unterschied macht. Öffne dann die Lösung und markiere in der verlinkten Einheit ein weiteres Beispiel, das du erklären kannst.']
    assert len(c['vergleiche'])==len(levels)
    for i,(titel,a,b,frage,antwort) in enumerate(c['vergleiche']):
        parts.append(f'## {levels[i]} · {titel}\n\n{tl(a)}\n\n{tl(b)}\n\n**{frage}**\n\n{call}\n\n{antwort}\n\n{end}\n\nZum Weiterlesen · '+aufgabe(stufe(i),i+1))
    seite('formen','\n\n'.join(parts))
    glossar="""## Was verlangt die Aufgabe?

- **Angeben** heißt, eine Information möglichst genau zu nennen. Eine Begründung ist erst nötig, wenn danach gefragt wird.
- **Belegen** heißt, die Stelle zu zeigen, auf der deine Antwort beruht. Ein kurzes Zitat mit einer Erklärung genügt.
- **Vergleichen** heißt, beide Texte zur selben Frage zu lesen. Nenne eine Gemeinsamkeit und einen Unterschied.
- **Übertragen** heißt, einer anderen Person die benötigte Information zugänglich zu machen. Ihre Situation entscheidet mit über die Wortwahl.
- **Abwägen** heißt, zwei begründete Möglichkeiten gegeneinander zu prüfen. Nenne ein Kriterium für deine Entscheidung.

## In welcher Sprache antworte ich?

Die **Ausgangssprache** (englisch *source language*) ist die Sprache der Vorlage. Die **Zielsprache** (englisch *target language*) ist bei einer Übersetzung die Sprache deiner Fassung. Im Sprachkurs kann das Wort auch die Sprache bezeichnen, die du lernst. Prüfe deshalb, für wen du schreibst. Wenn du einer deutschsprachigen Person eine Nachricht erklärst, gib den Inhalt auf Deutsch wieder und zitiere den entscheidenden Ausdruck im Original.

## Welche Wendung brauche ich?

Wähle zuerst nach der Absicht. Decke die Formulierung beim nächsten Versuch ab und schreibe sie aus dem Gedächtnis auf.
"""
    for i,(a,b) in enumerate(c['frames']):
        if i%3==0:glossar+='\n### '+['Kontakt aufnehmen','Eine Aufgabe klären','Auf einen Beitrag reagieren','Eine Aussage einschränken'][i//3]+'\n'
        glossar+='\n**'+b+'**\n\n'+tl(a)+'\n'
    seite('glossar',glossar)
    text='Wenn du den Text verstehst, aber deine Antwort schwer begründen kannst, beginne mit den Belegen. Falls dir schon das Thema unklar ist, nimm zuerst die Orientierung.'
    for j,(ziel,aktion) in enumerate([
        ('Orientierung','Lies nur Titel, ersten und letzten Satz. Formuliere eine Frage und lies auf der Suche nach ihrer Antwort weiter.'),
        ('Eine Angabe belegen','Schreibe eine Antwort und zitiere genau die wenigen Wörter, die sie stützen.'),
        ('Eine Lücke schließen','Untersuche die Wörter vor und nach der Lücke. Begründe die gewählte Form, bevor du vergleichst.'),
        ('Eine andere Person erreichen','Erkläre die Hauptaussage jemandem, der nur eine Minute Zeit hat. Nenne eine Information, die du bewusst weglässt.'),
        ('Eine zweite Lesart prüfen','Formuliere die stärkste Alternative zu deiner Deutung. Finde die Textstelle, an der sich beide unterscheiden.')]):
        text+=f'\n\n## {ziel}\n\n{aktion}\n\n'+' · '.join(level+' '+aufgabe(stufe(i),j*2+1) for i,level in enumerate(levels))
    seite('kompetenzen',text)
    seite('lernwege',"""## Vor dem Lesen

Falte ein Blatt längs. Links sammelst du Textstellen, rechts deine Vermutungen. Schreibe zunächst nur den Titel nach links. Überlege, welche zwei Wörter du wegen des Titels erwarten würdest. Trag sie rechts ein.

## Wenn du stecken bleibst

Lies über eine unklare Stelle hinweg bis zum Satzende. Unterstreiche Namen, Zeitangaben und wiederkehrende Wörter. Setze probeweise ein vertrautes Wort ein. Ändert es die Handlung? Schlage zuerst den Ausdruck nach, der für deine Antwort entscheidend ist.

## Nach dem ersten Entwurf

Verdecke die Vorlage. Gib den Inhalt in zwei Sätzen wieder. Prüfe danach, welche Angaben du ergänzt oder verwechselt hast. Korrigiere genau eine Stelle und erkläre am Rand, warum du sie geändert hast.

## Am nächsten Tag

Lies nur die rechte Hälfte des Blatts und versuche die passenden Textstellen zurückzuholen. Wähle eine Wendung für eine neue Situation. Wenn du sie am Ende der Woche noch verwenden kannst, nimm eine zweite hinzu. [Mit den Sprachvergleichen weiterüben](/hilfe/formen/).""")
    text="""## Vorschlag für eine Unterrichtsreihe

Wähle eine Stufe oder einen Jahrgang. Jede Zeile bezieht sich auf die gleich nummerierte Einheit des gewählten Kurses. Die Beispiele führen durch A1. Die Zeitanteile lassen sich an die Lerngruppe anpassen. Teile längere Lektüren auf zwei Termine auf.

| Termin | Schwerpunkt | Beispiel |
|---|---|---|
"""
    for i,aktion in enumerate(['Ein Vorwissen-Blatt anlegen und zwei Erwartungen festhalten','Eine kurze Antwort mit einem Beleg verbinden','Eine Wendung in einem neuen Zusammenhang verwenden','Zu dritt Text und Zusammenfassung vergleichen','Für ein anderes Gegenüber umformulieren','Eine Prüfungsübung bearbeiten und die Zeit protokollieren','Die schwierigste Stelle aus dem ersten Durchgang neu lösen','Mit zwei unterschiedlichen Lesarten arbeiten','Eine Rückfrage formulieren und beantworten','Einen Entwurf mit dem Raster überarbeiten','Einander eine hilfreiche Lernstrategie zeigen','Eine zweite Lernprobe mit der ersten vergleichen'],1):
        text+=f'| {i} | {aktion} | {aufgabe(stufe(0),i)} |\n'
    seite('unterricht',text+"""
## Ein möglicher Termin von 45 Minuten

Beginne mit fünf Minuten für Bild und Erwartungen. Plane zehn Minuten für die gemeinsame Lektüre und zehn für die Arbeit zu zweit ein. Reserviere fünfzehn Minuten für einen eigenen Beitrag und fünf für die Rückmeldung. Für die Prüfungsübungen gelten eigene Zeitvorschläge.

Bei Bedarf bekommt eine Gruppe den Text in Abschnitten und die andere nur den Titel vorab. Vergleiche anschließend, welche Hilfe tatsächlich genutzt wurde. Behalte je eine erste und eine überarbeitete Fassung als Grundlage für das nächste Gespräch.""")
    seite('bewertung',"""Bewerte erst nach dem Bearbeiten. Die Punkte beschreiben eine einzelne Übung. Für eine Zeugnisnote oder die Zuordnung zu einer Sprachstufe fehlt eine erprobte Norm.

| Aufgabe | Je ein Punkt für | Höchstwert |
|---|---|---|
| 1 · Lesen | drei einzeln nachprüfbare Teile gemäß Lösung der Einheit | 3 |
| 2 · Rückfragen | passende Frage, belegbare Antwort, offene Anschlussfrage | 3 |
| 3 · Eigener Beitrag | erfüllter Auftrag, Textbezug, nachvollziehbarer Aufbau, Verständlichkeit | 4 |

## Ein Beispiel für eine Rückmeldung

Angenommen, eine Einladung nennt einen Ort und die Uhrzeit, aber keinen Preis. „Wo treffen wir uns?“ ist passend. „Um vier“ beantwortet diese Frage nicht. „Wie viel kostet es?“ bleibt offen und ist für die Planung nützlich. Damit sind zwei der drei Kriterien in Aufgabe 2 erfüllt. Eine konkrete Rückmeldung wäre „Du hast die fehlende Information entdeckt. Suche jetzt für deine erste Frage die Ortsangabe.“

## Zu zweit vergleichen

Bewertet dieselbe Antwort zunächst getrennt. Nennt zu jedem strittigen Punkt eine Stelle im Beitrag und den genauen Arbeitsauftrag. Begründete Alternativen sind möglich. Eine einzelne Schreibabweichung sollte nur dort ins Gewicht fallen, wo sie das jeweilige Kriterium betrifft.""")
    text='Die Stufen dienen der Orientierung. G+M und E ordnen das Material nach Jahrgängen. Ein Jahrgang ist keine Bescheinigung einer Sprachstufe. Für die Planung gilt der tatsächliche Lernstand der Gruppe.'
    if latein:text+=' Die Stufen sind hier Lesewege. Für die beiden höheren Reihen wird keine zusätzliche formelle Konformität beansprucht.'
    text+='\n\n| Kurs | Lesestufe | Erste Einheit | Letzte Einheit |\n|---|---|---|---|\n'
    for k in sorted(kurse):
        g=kurse[k]
        text+='| ['+g[0][3]+'](/'+k+'/) | '+', '.join(sorted(set(x[2] for x in g)))+' | '+aufgabe(k,1)+' | '+aufgabe(k,12)+' |\n'
    seite('planung',text+"""
## Bezug zum Unterricht

Bestimme zunächst das gewünschte Arbeitsprodukt. Wähle dann anhand der ersten Einheit einen Einstieg. Unterscheide beim Abgleich mit dem eigenen Lehrplan zwischen Textverstehen, sprachlicher Form und der Aufgabe für eine konkrete Person. Die Zuordnungen im Kursmanifest sind Vorschläge. Eine verbindliche curriculare Anerkennung steht aus.""")
    seite('quellen',f"""## Texte und Bilder

S. Le Boulanger · Boulingua. Die 180 Schulsituationen beruhen auf [DaF](https://github.com/boulingua/daf/tree/fee8791a435992b345b86f09da92750fa20b25b3), die 60 Stufeneinheiten auf [EFL](https://github.com/boulingua/efl/tree/3000790c0023ee48b315a07cf761774b804b3dd5). Die Zusammenstellung der Lernhilfen orientiert sich auch an [FLE](https://github.com/boulingua/fle). Die Zeichnungen stammen aus der [Illustrationsbibliothek](https://github.com/boulingua/illustrations/tree/8ad20b7c3ef5060c8a153f19212d26b5706d49ed).

## Weiterverwenden

Die einzelnen Einheiten nennen ihre Vorlagen. Übernimm bei einer Bearbeitung Titel, Urheber, Link und [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Benenne deine Änderungen und behalte die Lizenz für die Bearbeitung bei.

## Stand der Bearbeitung

Die Texte wurden für {name} übertragen. Aufgaben, Lösungen und Druckfassungen sind auf die Lesefassung zugeschnitten. Sprachliche Prüfung, pädagogische Erprobung und eine Freigabe von Tonaufnahmen stehen aus. Im [Ausbauplan](https://github.com/boulingua/{c['code']}/blob/main/AUSBAUPLAN.md) stehen die Prüfschritte für diese Sprache.""")
