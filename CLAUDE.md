# Prognose-Bot

Nimmt an den Bot-Turnieren von Metaculus teil. Stand 2026-12-23: gebaut und mit Attrappen getestet, noch nie mit echtem Claude-Zugang oder echtem Metaculus-Konto gelaufen.

- Test: `python -m pytest tests`
- Probelauf ohne Senden: `python bot.py bot-testing-area --limit 2`
- Senden nur mit `--submit`. Konto, Turniere und erstes Senden entscheidet duy.

## Regeln
- Bei offenen Turnierfragen dürfen Menschen die Ausgabe nicht ansehen und danach etwas ändern. Proben deshalb nur in der Bot Testing Area.
- Zu jeder Prognose gehört eine Begründung als Kommentar. Die Community-Prognose nicht übernehmen.
- Ein Bot je Person. Regeln: https://www.metaculus.com/notebooks/28751/
- Einfach halten. Eine Änderung bleibt nur, wenn sie an aufgelösten Fragen messbar hilft.

## Betrieb
- Die GitHub-Aktion läuft stündlich, aber erst, wenn die Variable `BOT_TOURNAMENTS` gesetzt ist. Geheimnisse bei GitHub: `PROGNOSEBOT` (Metaculus-Schlüssel, von duy so benannt), `CLAUDEAUTH` (Claude-Zugang aus `claude setup-token`).
- Fragen sind oft nur etwa drei Stunden offen. Verpasste Fragen kosten mehr als schwache Prognosen.
- Private Repos haben begrenzte Gratis-Minuten. Verbrauch nach den ersten Tagen prüfen.
- Datumsfragen werden noch nicht unterstützt und nur gemeldet.
