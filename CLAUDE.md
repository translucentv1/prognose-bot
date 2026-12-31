# Prognose-Bot

Nimmt an den Bot-Turnieren von Metaculus teil. Stand 2026-12-31: erste MiniBench-Runde vollständig beantwortet, Ergebnis Mitte Januar.

- Test: `python -m pytest tests`
- Probelauf ohne Senden: `python bot.py bot-testing-area --any-time --limit 2`
- Senden nur mit `--submit`. Konto, Turniere und erstes Senden entscheidet duy.

## Regeln
- Bei offenen Turnierfragen dürfen Menschen die Ausgabe nicht ansehen und danach etwas ändern. Proben deshalb nur in der Bot Testing Area.
- Zu jeder Prognose gehört eine Begründung als Kommentar. Die Community-Prognose nicht übernehmen.
- Ein Bot je Person. Regeln: https://www.metaculus.com/notebooks/28751/
- Einfach halten. Eine Änderung bleibt nur, wenn sie an aufgelösten Fragen messbar hilft.

## Betrieb
- Freigegeben von duy: MiniBench-Runde ab 28.12.2026; MiniBench-Runde ab etwa 11.01.2027, wenn die erste genug vom Wochenlimit übrig lässt, sonst vorher fragen; FutureEval-Frühjahrssaison ab 25.01.2027; Market Pulse 27Q1; ACX 2027. Jede weitere Runde entscheidet duy. Die Startzeiten im Workflow gelten nur für die erste Runde.
- Auf geplante Starts bei GitHub ist kein Verlass: Ein 20-Minuten-Takt startete hier in 28 Stunden (24. und 25.12.) nur 4 statt rund 84 Mal, mit 4 bis 8 Stunden Abstand. Deshalb startet jeder Lauf mit `chain_until` seinen Nachfolger, `stay` ist die Wartezeit je Lauf in Minuten. Das Repo ist seit 24.12. öffentlich, privat würden die Gratis-Minuten nicht reichen. Also nichts Privates in Code, Commits oder Protokolle.
- MiniBench: rund 60 Fragen, die alle in den ersten drei Tagen erscheinen und je 180 Minuten offen sind (Runde vom 14.12.2026). Die Runde vom 28.12.2026 war schon nach zwei Tagen durch: 60 von 60 beantwortet, 26,81 $ (0,45 $ je Frage).
- Alle Pakete stehen mit Version und Prüfsumme in `requirements.txt`, weil litellm 1.107.0 am 21.10.2026 mit Schadcode auf PyPI lag. Ändern nur in `requirements.in`, dann `uv pip compile requirements.in --python-version 3.13 --python-platform linux --generate-hashes -o requirements.txt`. Die Schlüssel sieht nur der Schritt mit `bot.py`.
- Geheimnisse bei GitHub: `PROGNOSEBOT` (Metaculus-Schlüssel, von duy so benannt), `CLAUDEAUTH` (Claude-Zugang aus `claude setup-token`).
- Verpasste Fragen kosten mehr als schwache Prognosen.
- Je Frage ein Agent mit Websuche (Vorgabe seit 24.12.: Kontingent sparen). `BOT_DRAFTS=3` schaltet drei Agenten und einen Prüfer ein, kostet aber rund das Vierfache. Vergleich am 27.12. an 21 aufgelösten MiniBench-Fragen: ein Agent besser als der alte Bot, drei Agenten mit Prüfer nicht besser als einer, Gemini als Zweitmeinung schlechter, Streuung der Zahlenprognosen passt.
- Alle Arbeiten am Projekt teilen sich ein Fünf-Stunden-Limit. Vergleichsläufe vorher ausrechnen und nur in kleinen Teilen starten. Der Verbrauch steht im Protokoll jedes Laufs.
- Gewertet wird der Stand am Ende der Frage. Fragen, die länger offen sind, beantwortet der Bot deshalb erst in den letzten 24 Stunden.
- Ist das Kontingent des Abos leer, endet der Lauf und der nächste versucht es erneut.
- Turniere mit einem festen Stichtag (ACX 2027) mit der Eingabe `any_time` starten, sonst wartet der Bot bis zu den letzten 24 Stunden.
- Das Protokoll zählt Suchen und gelesene Seiten je Prognose und warnt, wenn der Agent ohne Recherche geantwortet hat.
- Metaculus zeigt Auflösungen nicht über die API an, nur auf den öffentlichen Frageseiten.
