# Chinesisch lernen

[Zum Kurs](https://boulingua.github.io/cfl/) · [Materialien](https://boulingua.github.io/cfl/materials/) · [Ausbauplan](AUSBAUPLAN.md)

Offene Unterrichtsmaterialien von **S. Le Boulanger** für Boulingua. 20 Kurse mit je zwölf Einheiten und einer eigenen Prüfungsübung pro Einheit. Fünf Stufen A1 bis C1, sechs Jahrgänge G+M (5–10) und neun Jahrgänge E (5–13). Jede Einheit hat Folien, Lernblatt und Lehrkraftfassung. Zu jeder Prüfungsübung gehören zwei getrennte Druckfassungen.

**Arbeitsstand.** Die Texte sind Bearbeitungen von [DaF](https://github.com/boulingua/daf) und [EFL](https://github.com/boulingua/efl). Die Sprachfassungen, Lösungen, Stufenzuordnungen und Zeitangaben müssen vor dem Unterricht geprüft werden. Keine benotete Prüfung, keine bestätigte GER-Abdeckung und keine freigegebenen Aufnahmen. Kurzzeichen im SC-Schriftschnitt setzen. Töne der Pinyin-Hilfe, Zeilenanfang und Satzzeichen im Druck kontrollieren.

[Lernhilfen](https://boulingua.github.io/cfl/hilfe/) mit fünf Sprachvergleichen, Glossar, Kompetenzübersicht, Lernstrategien, Unterrichtsplanung und Bewertungsbeispiel.

## Redaktion und Build

Die Daten in kurs.json enthalten Quellverweise, Zieltexte, Arbeitsaufträge, Schlüssel und Bildprüfsummen. Änderungen dort vornehmen und die Ausgaben anschließend prüfen. Alte Meilensteine in ROADMAP.md und REFINEMENT.md sind historische Planungsstände.

1. Neben diesem Repository die Stände aus release-pins.json für kit, curriculum und .github bereitstellen. Für den Druck illustrations auf Stand 8ad20b7c3ef5060c8a153f19212d26b5706d49ed ergänzen.
2. Python 3.12 mit den Abhängigkeiten aus ../kit/requirements.txt, Node 22, Hugo Extended 0.159.2 und Go 1.26.1 verwenden. Mit npm ci im Kurs und im Kit die Pakete installieren.
3. Mit python scripts/unterricht.py die Seiten erneuern. Der Druck mit python scripts/druck.py ../illustrations verwendet zusätzlich PyGObject, Pycairo, Pango, librsvg sowie Lato und Noto einschließlich CJK und Arabisch. CI verwendet die eingecheckten Dateien.
4. Eine Go-Arbeitsdatei mit go work init ../kit anlegen und HUGO_MODULE_WORKSPACE auf den absoluten Pfad dieser Datei setzen. Dann python ../kit/bin/kit build . und python ../kit/bin/kit check . --ci --owner-root curriculum=../curriculum --owner-root .github=../.github ausführen. Für die Browserprüfung Chromium über Playwright installieren.

## Herkunft und Lizenz

**DaF, EFL und FLE sind redaktionell geprüft. Diese Sprachfassung ist noch in Prüfung.**

Für die weiteren Kurse wurden Unterrichtssituationen und Aufgaben aus den Originalkursen auf andere Sprachen übertragen. Bei der Bearbeitung kamen maschinelle Übersetzung und lokal betriebene Sprachmodelle zum Einsatz. Das Vorgehen orientiert sich an der bei CTTIR beschriebenen Arbeitsweise, die auch den KISSKI-Dienst der GWDG umfasst.

[CTTIR](https://github.com/CTTIR/website/blob/fb0651833b78987094fe3e8bc681436b101af454/README.md#use-of-llm-tools) · [KISSKI / GWDG](https://kisski.gwdg.de/leistungen/2-02-llm-service/)

Die jeweilige Quelle ist in der Einheit verlinkt. Lesetexte, Aufgaben und Layout wurden angepasst. [Illustrationen](https://github.com/boulingua/illustrations), Texte und Bearbeitungen von S. Le Boulanger · Boulingua · CC BY-SA 4.0. Code unter MIT. Hinweise in LICENSE, LICENSE-CONTENT.md und NOTICE.md.

## Digitale Ausgabe

[SQLite-Datei mit den 20 Kursen](https://boulingua.github.io/cfl/lab/cfl.sqlite) im Datenformat von Boulingua Lab. Die Datei enthält acht Aktivitäten pro Einheit, einschließlich Wortschatz und Selbstkontrolle. Für die App ist eine Ausgabe erforderlich, die den Prüfwert dieser Datei kennt. Die erste Version 0.3.0 enthält nur die drei bisherigen Sprachen. Die Lückenübung im Browser funktioniert ohne Installation und überträgt keine Antworten.

Zum Erneuern der Datenbank den Quellstand 8287e12f99f3b631f17350e87addb05e47ca4ab0 von boulinguaLab bereitstellen und python scripts/labor.py ../boulinguaLab ../illustrations ausführen. Nach dem Build prüft python scripts/pruefen.py die Zuordnung aller Ausgaben.
