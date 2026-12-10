# 📈 Aktien des Tages

Eine Web-App, die dir **jeden Tag neue Aktien-Vorschläge** macht:

## 💎 Small Cap des Tages

Jeden Tag **eine** neue innovative Aktie mit **weniger als 3 Mrd. USD Börsenwert**, deren **Umsatz schon wächst** –
mit Zusammenfassung auf Deutsch:

- **Was macht die Firma?** und **Warum könnte sie in Zukunft wichtig sein?** (kuratiert in `scanner/microcaps.py`)
- **Zahlen auf einen Blick**: Börsenwert, Umsatz & Wachstum, Gewinn/Verlust, Bruttomarge, wie lange das Geld reicht,
  Insider-Anteil, 52-Wochen-Spanne, Analysten-Kursziel (täglich live von Yahoo Finance)
- **Worauf achten?** (Risiken) und ein **Fazit** mit Innovations-Score und Risikostufe

Auswahl: ~100 Firmen aus Zukunftsfeldern (Quantensicherheit, Raumfahrt, Batterien, Kernkraft, Photonik, KI, Robotik,
Drohnen, Robotaxis, Medizintechnik, Gen- und Zelltherapie …). Täglich live geprüft:

- Börsenwert zwischen 50 Mio. und 3 Mrd. USD
- mindestens 20 Mio. USD Umsatz in den letzten 12 Monaten
- Umsatzwachstum mindestens 10 % zum Vorjahr (letztes Quartal; sonst Ø der letzten Jahre)

Wer das heute nicht erfüllt (zu groß, noch kein Umsatz, Umsatz schrumpft), bleibt draußen, bis er es wieder erfüllt.
Gezogen wird gewichtet nach Innovations-Score; keine Aktie wiederholt sich, bevor ~75 % der Kandidaten dran waren.
Eigene Kandidaten: in `scanner/microcaps.py` mit Thema und zwei Sätzen Beschreibung ergänzen.

## Weitere Kategorien (je 6 Aktien pro Tag)

| Kategorie | Idee | Kriterien (je 0–100 Punkte) |
|---|---|---|
| 🚀 **Innovation · 10–100-Bagger** | Nach Christopher Mayer, „100 Baggers“: kleine, schnell wachsende, skalierbare Firmen mit Gründern an Bord | Wachstumstempo, Wachstums-Beständigkeit, Größe, Skalierbarkeit (Bruttomarge), Gründer/Insider, Innovationskraft, Weg zur Profitabilität, Preis vs. Wachstum, finanzielle Reichweite → **Wachstumschance** (Hoch/Mittel/Niedrig), fairer Wert per Wachstumsmodell und **Vervielfachung in 10 Jahren** |
| 🏛️ **Buffett-Value** | Qualitätsfirmen mit Burggraben zu einem vernünftigen Preis | Eigenkapitalrendite Ø ≥ 15 %, Gesamtkapitalrendite Ø ≥ 10 %, Bruttomarge ≥ 40 %, Nettomarge ≥ 15 %, stetiges Umsatz- und Gewinnwachstum, Cashflow jedes Jahr positiv, KGV ≤ 25, wenig Schulden, **Sicherheitsmarge** zum inneren Wert (DCF auf **Owner Earnings** = Gewinn + Abschreibungen − Erhaltungsinvestitionen; Wachstum 70 % Historie / 30 % Analysten; Mindestrendite 8,5–10 % je nach Risiko) |

Pro Kategorie werden täglich **6 Aktien** gezogen – gewichtet aus den 15 besten. So wechselt die Auswahl täglich,
starke Aktien tauchen aber immer wieder auf. „Neu heute“ markiert Aktien, die gestern nicht dabei waren.
Jede Karte zeigt Gründe ✓, Risiken ! und die Punkte im Detail. Ältere Tage lassen sich über das Datum-Menü ansehen.

> ⚠️ Keine Anlageberatung. Automatische Auswertung öffentlicher Kennzahlen (Yahoo Finance) mit einem einfachen Punktesystem.

## So funktioniert's

```
GitHub Actions (täglich)  →  scanner/scan.py  →  docs/data/*.json  →  docs/index.html (GitHub Pages)
```

## Einrichten (einmalig)

1. Diesen Branch in `main` mergen (geplante Workflows laufen nur auf dem Standard-Branch).
2. **Settings → Pages** → Source: *Deploy from a branch* → `main` / `docs`.
3. **Actions → „Tägliche Aktien-Vorschläge“ → Run workflow** für die ersten Daten.
4. Danach läuft der Scan automatisch Di–Sa morgens. Seite öffnen und auf dem Handy „Zum Startbildschirm hinzufügen“.

## Lokal ausführen

```bash
pip install -r requirements.txt
python scanner/scan.py                  # ~4–5 Minuten
python scanner/scan.py --microcap-only   # nur die Small Cap des Tages neu berechnen
python -m http.server -d docs 8000
# -> http://localhost:8000
```

## 🌍 S&P 500 + Europa (wöchentlicher Tiefen-Scan)

Sonntags bewertet `deep.yml` zusätzlich alle S&P-500-Aktien und ~180 große europäische Aktien
(`scanner/universe_ext.py`). Die Ergebnisse stehen in `docs/data/extended.json`; interessante Aktien
kommen in die Suche. Der tägliche Scan prüft die besten Kandidaten (Buffett ≥ 80, Innovation ≥ 65) jeden Tag
mit aktuellen Kursen mit – so landen z. B. alle 90+-Buffett-Aktien im Buffett-Tab.
Manuell starten: **Actions → „Wöchentlicher Tiefen-Scan“ → Run workflow** (ca. 20 Minuten).

## 🔎 Suche – jede Aktie analysieren

Oben in der App Ticker oder Namen eingeben. Du bekommst beide Bewertungen (Buffett & Innovation), die
Einstufung (Value, Growth, Qualität, Qualitäts-Wachstum, Spekulativ …), Merkmale (Dividende, zyklisch, defensiv …),
fairen Wert, Potenzial und Risiko.

- Aktien aus der täglichen Liste erscheinen **sofort**.
- Andere Aktien: **„Jetzt bewerten“** öffnet ein vorausgefülltes GitHub-Issue („Bewerten: …“). Absenden genügt –
  der Workflow `lookup.yml` bewertet die Aktie, schließt das Issue mit dem Ergebnis und nach ca. 2–3 Minuten
  zeigt die App die Analyse. Gesuchte Aktien werden danach täglich mit aktualisiert.
- Aus Sicherheitsgründen reagiert der Workflow nur auf Issues des Repo-Besitzers.

## Morningstar-Vergleich

Die App loggt sich **nicht** bei Morningstar ein. Stattdessen trägst du die Werte, die dich interessieren,
selbst in `scanner/morningstar.csv` ein (geht auch am Handy: Datei auf GitHub öffnen → ✏️ → Commit):

```csv
symbol,fair_value,stars,moat,uncertainty,date,currency
AAPL,180,3,wide,medium,2026-11-25,USD
TSM,500,4,wide,medium,2026-11-25,EUR
```

- `currency` (optional): Währung des Morningstar-Werts, z. B. `EUR` – wird automatisch in die Kurswährung umgerechnet
- `moat`: wide / narrow / none · `uncertainty`: low / medium / high / very high / extreme
- Nach dem Speichern rechnet der Workflow automatisch neu. Auf der Karte erscheint dann der Morningstar-Wert
  mit Sternen, Burggraben und dem Vergleich zur eigenen Schätzung.

## Anpassen

- **Small-Cap-Kandidaten & Regeln:** `scanner/microcaps.py` (`MAX_CAP`, `MIN_CAP`, `MIN_REVENUE`, `MIN_GROWTH`, `MICROCAPS`).
- **Aktien-Universum:** `scanner/universe.py` – Ticker hinzufügen/entfernen (Yahoo-Symbole, z. B. `SAP`, `ASML`).
- **Bewertungsregeln & Gewichte:** `scanner/scoring.py`.
- **Anzahl Vorschläge:** `PICKS_PER_DAY` / `POOL_SIZE` in `scanner/scan.py`.
