# Chinesisch · Redaktion und Prüfung

Die [Kursseite](https://boulingua.github.io/cfl/) gibt Zugang zu 20 Kursen mit jeweils zwölf Einheiten. Die [Planung](AUSBAUPLAN.md) hält den Ausgangspunkt und die sprachlichen Schwerpunkte fest. Der [Leitfaden](https://boulingua.github.io/cfl/hilfe/) erläutert Lernwege, Zeitplanung und Bewertung.

## Bestand

| Bereich | Geprüfter Umfang |
|---|---|
| Stufen | A1 bis C1 mit 60 Einheiten |
| Schule | 72 Einheiten für G+M in Klasse 5–10 und 108 für E in Klasse 5–13 |
| Prüfungsübungen | 240 eigene Seiten mit Vorlage, zehn Punkten und offener Lösung |
| Druck | 240 Foliensätze und je 240 Lernblätter, Lehrkraftfassungen, Prüfungsblätter und Prüfungsschlüssel |
| Materialsuche | 240 Texte, 240 Foliensätze und 240 Lernblätter als 720 Einträge mit Filtern und Listenansicht |
| Digitale Ausgabe | 20 Kurse mit jeweils zwölf Einheiten und acht Aktivitäten je Einheit in [einer SQLite-Datei](https://boulingua.github.io/cfl/lab/cfl.sqlite) |
| Sprache | Mandarin mit Kurzzeichen mit deutschen Aufgaben und fünf [Sprachvergleichen](https://boulingua.github.io/cfl/hilfe/formen/) |

Die Texte stammen aus Bearbeitungen von DaF und EFL. Die Quellen der einzelnen Einheiten stehen in kurs.json und unter jeder Einheit. [CITATION.cff](CITATION.cff) beschreibt die Sammlung. Für einzelne Materialien immer auch die jeweilige Vorlage und das verwendete Bild angeben.

## Änderungen nachverfolgen

1. In kurs.json die betroffene Einheit über ihre ID finden. Lesetext und Prüfungsvorlage getrennt mit den Ausgangstexten vergleichen. Namen, Zahlen, Zeiten, Negationen und Anrede besonders prüfen. Anschließend die Sprachprobe mit Blick auf Pinyin mit Tonzeichen, Silbengrenzen, Zähleinheitswörter und Satzpartikeln wiederholen.
2. Nach der [Buildanleitung](README.md) Webausgabe, Druck und Datenbank zusammen erneuern. Bei einem geänderten Titel den bisherigen Link erhalten. Eine ältere URL als Hugo-Alias führen und alte Drucklinks im Unterrichtsmaterial kontrollieren.
3. Das Materialnetz wird aus den Kursseiten aufgebaut. Im Browser die Foliensätze filtern und die Auswahl zurücksetzen. Danach auf schmalem Bildschirm eine Einheit, ihren Lösungsteil und den Rückweg von der Prüfung testen. Mit scripts/pruefen.py alle Seiten, Metadaten und Druckdateien gegen die Prüfsummen abgleichen.
4. Eine neue Datenbank als eigene Ausgabe behandeln. Den veröffentlichten Commit und die Prüfsumme gemeinsam mit dem Verzeichnis der optionalen Ausgaben in Boulingua Lab aktualisieren. Frühere Dateien dürfen bei abweichender Prüfsumme keine neue Freigabe erben.

## Noch offen

Vor der Unterrichtsfreigabe fachkundige Durchsicht, Verständlichkeit, Alternativlösungen und tatsächliche Bearbeitungszeit pro Einheit dokumentieren. Die Vorschläge in curriculum.yml stellen keine bestätigte Einstufung dar. Die Lösungen sind öffentlich. Für Hörübungen stehen keine freigegebenen Aufnahmen bereit. Die Kit-Warnungen zu VG Wort erfordern eine separate Prüfung.

Quellen, Nutzungsbedingungen und Drittanbieter stehen in [NOTICE.md](NOTICE.md), [LICENSE](LICENSE) und [LICENSE-CONTENT.md](LICENSE-CONTENT.md). Vor Änderungen an Einbindungen die Hinweise im [Datenschutz](https://boulingua.github.io/cfl/datenschutz/), im [Impressum](https://boulingua.github.io/cfl/impressum/) und im [Haftungsausschluss](https://boulingua.github.io/cfl/haftungsausschluss/) mit dem tatsächlichen Build abgleichen.
