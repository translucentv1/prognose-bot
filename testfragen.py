"""Eigene Testfragen, deren Ergebnis beim Rechnen noch offen ist. Keine Metaculus-Fragen, es wird nichts gesendet.

Aufbau: Nummer, Block, Typ (B Ja/Nein, M Auswahl, N Zahl), Frage, Regel, Skala (unten, oben) oder Optionen.
Block A löst sich bis zum 27.12.2026 mittags auf, Block B bis Anfang Januar.
"""
FRAGEN = [
    (9001, "A", "N", "What will the BTC/USDT price on Binance be at 00:00 UTC on 27 December 2026?", "Open price of the Binance BTCUSDT daily candle for 2026-12-27, in USDT.", (38000, 56000)),
    (9002, "A", "N", "How many combined points will the Packers and Bears score in their game on December 25, 2026?", "Final score including overtime, per NFL.com or ESPN.", (0, 100)),
    (9003, "A", "N", "What will Avengers: Doomsday gross domestically on Friday, December 25, 2026 (in millions of USD)?", "Single-day US/Canada gross for Friday Dec 25, 2026 as first listed by Box Office Mojo or The Numbers (estimate counts).", (15, 115)),
    (9004, "A", "N", "How many earthquakes of magnitude 5.0 or higher will USGS list worldwide for December 25 and 26, 2026 (UTC)?", "USGS earthquake catalog, magnitude >= 5.0, origin time 2026-12-25 00:00 to 2026-12-26 23:59 UTC, as listed on December 27, 2026.", (-0.5, 40.5)),
    (9005, "A", "M", "What will be the result of the Premier League match Newcastle United vs Manchester City on 26 December 2026?", "Result after regular time and stoppage time, per premierleague.com.", ["Newcastle win", "Draw", "Manchester City win"]),
    (9006, "A", "N", "What will be the highest temperature in Central Park, New York City, on December 26, 2026 (degrees Fahrenheit)?", "Daily maximum in the NWS climate report (CLI) for Central Park for 2026-12-26.", (10, 70)),
    (9007, "A", "B", "Will the Seattle Seahawks beat the Los Angeles Rams by 4 or more points on December 25, 2026?", "Yes if the Seahawks' final score is at least 4 points higher than the Rams', including overtime.", None),
    (9008, "A", "N", "How many combined points will the Spurs and Knicks score in their NBA game on December 25, 2026?", "Final score including overtime, per NBA.com.", (150, 300)),
    (9009, "A", "N", "How many goals will be scored in total in the Premier League matches played on 26 December 2026?", "Sum of goals in all Premier League matches with kick-off on 26 December 2026 local time, per premierleague.com.", (-0.5, 45.5)),
    (9010, "A", "N", "What will the AAA national average price of regular gasoline be on December 26, 2026 (USD per gallon)?", "National average for regular shown at gasprices.aaa.com for December 26, 2026.", (2.0, 5.0)),
    (9011, "A", "B", "Will the Philadelphia 76ers beat the Los Angeles Lakers on December 25, 2026?", "Final result including overtime, per NBA.com.", None),
    (9012, "A", "N", "What will the Crypto Fear & Greed Index of alternative.me show for December 26, 2026?", "Value listed at alternative.me/crypto/fear-and-greed-index for 2026-12-26.", (0, 60)),
    (9013, "A", "N", "What will Dune: Part Three gross domestically on Friday, December 25, 2026 (in millions of USD)?", "Single-day US/Canada gross for Friday Dec 25, 2026 as first listed by Box Office Mojo or The Numbers (estimate counts).", (2, 42)),
    (9014, "A", "N", "By how many points will the Minnesota Vikings beat the Washington Commanders on December 26, 2026? (negative if they lose)", "Vikings' final score minus Commanders' final score, including overtime.", (-45, 55)),
    (9015, "A", "N", "How many user pageviews will the English Wikipedia article \"Avengers: Doomsday\" get on December 25, 2026 (in thousands)?", "Wikimedia Pageviews tool, en.wikipedia.org, all platforms, agent user, 2026-12-25, divided by 1000.", (0, 1200)),
    (9016, "A", "N", "What will be the highest temperature at London Heathrow on 26 December 2026 (degrees Celsius)?", "Daily maximum for Heathrow (EGLL) on 2026-12-26 from METAR reports or the Met Office.", (-5, 18)),
    (9017, "A", "N", "By how many points will the Boston Celtics beat the Miami Heat on December 25, 2026? (negative if they lose)", "Celtics' final score minus Heat's final score, including overtime.", (-50, 60)),
    (9018, "A", "N", "What will Jumanji: Open World gross domestically on Friday, December 25, 2026 (in millions of USD)?", "Single-day US/Canada gross for Friday Dec 25, 2026, as first listed by Box Office Mojo or The Numbers (estimate counts).", (2, 62)),
]
