# Prognose-Bot

Nimmt an den Bot-Turnieren von Metaculus teil. Stand 2026-12-23: Probelauf in der Bot Testing Area mit echten Konten gelaufen, noch in keinem Turnier.

- Test: `python -m pytest tests`
- Probelauf ohne Senden: `python bot.py bot-testing-area --any-time --limit 2`
- Senden nur mit `--submit`. Konto, Turniere und erstes Senden entscheidet duy.

## Regeln
- Bei offenen Turnierfragen dürfen Menschen die Ausgabe nicht ansehen und danach etwas ändern. Proben deshalb nur in der Bot Testing Area.
- Zu jeder Prognose gehört eine Begründung als Kommentar. Die Community-Prognose nicht übernehmen.
- Ein Bot je Person. Regeln: https://www.metaculus.com/notebooks/28751/
- Einfach halten. Eine Änderung bleibt nur, wenn sie an aufgelösten Fragen messbar hilft.

## Betrieb
- Freigegeben ist nur die MiniBench-Runde ab 28.12.2026. Die Aktion läuft vom 28.12. bis 03.01. alle 20 Minuten (GitHub lässt geplante Läufe manchmal aus) und stoppt dann von selbst. Weitere Turniere entscheidet duy.
- Geplante Läufe kommen bei GitHub oft viel seltener als eingestellt. Ein anderer Teilnehmer maß 2,3 Stunden statt 20 Minuten, das würde nach eigener Simulation rund ein Viertel der Fragen kosten. `cron-messung.yml` misst es für unser Repo bis 25.12. und wird danach gelöscht. Ist das Repo öffentlich, wartet jeder geplante Lauf 270 Minuten auf neue Fragen (`--stay`), das schließt die Lücken. Privat reichen die Gratis-Minuten dafür nicht. Öffentlich stellen entscheidet duy.
- MiniBench: rund 60 Fragen, die alle in den ersten drei Tagen erscheinen und je 180 Minuten offen sind (Runde vom 14.12.2026).
- Geheimnisse bei GitHub: `PROGNOSEBOT` (Metaculus-Schlüssel, von duy so benannt), `CLAUDEAUTH` (Claude-Zugang aus `claude setup-token`).
- Verpasste Fragen kosten mehr als schwache Prognosen.
- Private Repos haben begrenzte Gratis-Minuten. Verbrauch nach den ersten Tagen prüfen.
- Je Frage ein Agent mit Websuche (Vorgabe seit 24.12.: Kontingent sparen). `BOT_DRAFTS=3` schaltet drei Agenten und einen Prüfer ein, kostet aber rund das Vierfache. Grundlage: research-16 im Projektordner.
- Alle Arbeiten am Projekt teilen sich ein Fünf-Stunden-Limit. Vergleichsläufe vorher ausrechnen und nur in kleinen Teilen starten. Der Verbrauch steht im Protokoll jedes Laufs.
- Gewertet wird der Stand am Ende der Frage. Fragen, die länger offen sind, beantwortet der Bot deshalb erst in den letzten 24 Stunden.
- Ist das Kontingent des Abos leer, endet der Lauf und der nächste versucht es erneut.
- Datumsfragen werden noch nicht unterstützt und nur gemeldet.
