"""Täglicher Aktien-Scanner.

Holt Kennzahlen über yfinance, bewertet jede Aktie nach zwei Strategien
und schreibt das Ergebnis nach docs/data/ (für die Web-App).

  python scanner/scan.py            # echter Scan
  python scanner/scan.py --limit 10 # schneller Test mit wenigen Tickern
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import re  # noqa: E402

from microcaps import MAX_CAP, MICROCAPS, MIN_CAP, MIN_GROWTH, MIN_REVENUE  # noqa: E402
from universe_ext import EUROPE, sp500_live  # noqa: E402
from scoring import _series_cagr, big, classify, pct, score_buffett, score_innovation  # noqa: E402
from universe import INNOVATION, VALUE  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "data"
PICKS_PER_DAY = 6
BUFFETT_MIN_SCORE = 90   # Buffett-Tab: alle Aktien mit 90-100 Punkten
BUFFETT_MIN_PICKS = 3    # gibt es weniger, wird mit den nächstbesten aufgefüllt
POOL_SIZE = 15  # aus den besten 15 werden täglich 6 gezogen (gewichtet nach Score)

_fx_cache: dict[str, float] = {}


def fx_rate(src: str | None, dst: str | None) -> float:
    """Wechselkurs src -> dst (z. B. EUR -> USD)."""
    if not src or not dst or src == dst:
        return 1.0
    key = f"{src}{dst}"
    if key not in _fx_cache:
        import yfinance as yf
        try:
            _fx_cache[key] = float(yf.Ticker(f"{key}=X").fast_info["lastPrice"])
        except Exception:
            _fx_cache[key] = float("nan")
    return _fx_cache[key]


def _row(df, *names):
    """Zeile aus einem yfinance-Finanz-DataFrame (neueste zuerst) als Liste."""
    if df is None or getattr(df, "empty", True):
        return []
    for n in names:
        if n in df.index:
            vals = [v for v in df.loc[n].tolist() if v is not None and not (isinstance(v, float) and math.isnan(v))]
            return [float(v) for v in vals]
    return []


def _byyear(df, *names) -> dict:
    """Zeile eines Jahres-Finanzberichts als {Jahr: Wert} (fehlende Werte weggelassen)."""
    if df is None or getattr(df, "empty", True):
        return {}
    for n in names:
        if n in df.index:
            out = {}
            for col, v in df.loc[n].items():
                if v is not None and not (isinstance(v, float) and math.isnan(v)):
                    out[int(getattr(col, "year", 0) or 0)] = float(v)
            if out:
                return out
    return {}


def _dividend_yield(info: dict, price: float) -> float | None:
    """Dividendenrendite als Anteil (0.03 = 3 %). Yahoos 'dividendYield' ist je nach Version
    in Prozent oder als Anteil angegeben - daher aus Dividende je Aktie / Kurs berechnen."""
    rate = info.get("dividendRate")
    if rate and price:
        return rate / price
    trailing = info.get("trailingAnnualDividendYield")
    return trailing if trailing is not None and trailing < 0.5 else None


TAX = 0.21  # Sondergewinne werden nach Steuern herausgerechnet


def _clean_income(net_income: dict, unusual: dict) -> dict:
    """Gewinn ohne Sondereffekte (z. B. Buchgewinne auf Beteiligungen) – wie Buffett ihn sehen würde."""
    return {y: v - unusual.get(y, 0.0) * (1 - TAX) for y, v in net_income.items()}


def _ttm_clean_income(t, info: dict) -> float | None:
    """Gewinn der letzten 4 Quartale ohne Sondereffekte (in Berichtswährung)."""
    try:
        q = t.quarterly_income_stmt
        ni = _row(q, "Net Income", "Net Income Common Stockholders")[:4]
        unusual = _row(q, "Total Unusual Items")[:4]
        if len(ni) == 4:
            return sum(ni) - sum(unusual) * (1 - TAX)
    except Exception:  # noqa: BLE001
        pass
    return info.get("netIncomeToCommon")


def _forward_growth(info: dict, ni_ttm_clean: float | None) -> float | None:
    """Von Analysten erwartetes Gewinnwachstum: Forward-EPS vs. bereinigter Trailing-EPS, -50 % … +100 %."""
    fwd, trail = info.get("forwardEps"), info.get("trailingEps")
    if not fwd or not trail or trail <= 0 or fwd <= 0:
        return None
    ni_raw = info.get("netIncomeToCommon")
    if ni_ttm_clean and ni_raw and ni_raw > 0 and ni_ttm_clean > 0:
        trail *= ni_ttm_clean / ni_raw  # Sondergewinne auch aus dem EPS herausrechnen
    return max(-0.5, min(fwd / trail - 1, 1.0))


NON_NUMERIC_INFO = {"longName", "shortName", "sector", "industry", "country", "currency", "financialCurrency",
                    "longBusinessSummary", "symbol", "quoteType"}


def _sanitize(info: dict) -> dict:
    """Yahoo liefert manchmal Text statt Zahl (z. B. KUV "Infinity" ohne Umsatz) -> None."""
    out = {}
    for k, v in info.items():
        if k not in NON_NUMERIC_INFO and isinstance(v, str):
            try:
                v = float(v)
            except ValueError:
                pass
        if isinstance(v, float) and not math.isfinite(v):
            v = None
        out[k] = v
    return out


# Börsen, die in Untereinheiten notieren (London: Pence). Yahoo liefert dort Kurse in der
# Untereinheit, Börsenwert, Dividende und Gewinn je Aktie aber in der Hauptwährung.
SUBUNITS = {"GBp": ("GBP", 100), "GBX": ("GBP", 100), "ZAc": ("ZAR", 100), "ILA": ("ILS", 100)}
_PRICE_KEYS = ("currentPrice", "regularMarketPrice", "previousClose", "targetMeanPrice", "targetHighPrice",
               "targetLowPrice", "fiftyTwoWeekHigh", "fiftyTwoWeekLow", "twoHundredDayAverage", "fiftyDayAverage")


def _normalize_subunit(info: dict) -> dict:
    """Pence-Kurse in Pfund umrechnen, damit alle Werte in derselben Währung sind."""
    sub = SUBUNITS.get(info.get("currency"))
    if not sub:
        return info
    main_cur, factor = sub
    info = dict(info, currency=main_cur)
    for k in _PRICE_KEYS:
        if isinstance(info.get(k), (int, float)):
            info[k] = info[k] / factor
    return info


def fetch(symbol: str) -> dict | None:
    import yfinance as yf

    t = yf.Ticker(symbol)
    info = _normalize_subunit(_sanitize(t.info or {}))
    price = info.get("currentPrice") or info.get("regularMarketPrice")
    if not price or not info.get("marketCap"):
        return None

    try:
        inc = t.income_stmt
    except Exception:
        inc = None
    net_income = _row(inc, "Net Income", "Net Income Common Stockholders")
    revenue = _row(inc, "Total Revenue", "Operating Revenue")
    rnd = _row(inc, "Research And Development")
    try:
        cf = t.cashflow
    except Exception:
        cf = None
    try:
        bs = t.balance_sheet
    except Exception:
        bs = None
    history = {
        "revenue": _byyear(inc, "Total Revenue", "Operating Revenue"),
        "gross_profit": _byyear(inc, "Gross Profit"),
        "net_income": _clean_income(_byyear(inc, "Net Income", "Net Income Common Stockholders"),
                                    _byyear(inc, "Total Unusual Items")),
        "operating_cf": _byyear(cf, "Operating Cash Flow", "Cash Flow From Continuing Operating Activities"),
        "capex": _byyear(cf, "Capital Expenditure"),
        # Jahr für Jahr ergänzen: Cashflow-Zeile hat Vorrang, fehlende Jahre aus der GuV
        "depreciation": {**_byyear(inc, "Reconciled Depreciation"),
                         **_byyear(cf, "Depreciation And Amortization", "Depreciation Amortization Depletion",
                                   "Depreciation")},
        "free_cf": _byyear(cf, "Free Cash Flow"),
        "total_assets": _byyear(bs, "Total Assets"),
        "equity": _byyear(bs, "Stockholders Equity", "Common Stock Equity"),
    }

    ni_ttm_clean = _ttm_clean_income(t, info)
    rate = fx_rate(info.get("financialCurrency"), info.get("currency"))
    fx = rate if math.isfinite(rate) else None

    return {
        "symbol": symbol,
        "name": info.get("longName") or info.get("shortName") or symbol,
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "country": info.get("country"),
        "currency": info.get("currency", "USD"),
        "price": float(price),
        "market_cap": info.get("marketCap"),
        # Aktienzahl aus Börsenwert/Kurs: stimmt auch bei ADRs (z. B. 1 TSM-ADR = 5 Aktien)
        "shares": info["marketCap"] / float(price),
        "summary": (info.get("longBusinessSummary") or "")[:400],
        "roe": info.get("returnOnEquity"),
        "debt_to_equity": (info["debtToEquity"] / 100) if info.get("debtToEquity") is not None else None,
        "gross_margin": info.get("grossMargins"),
        "operating_margin": info.get("operatingMargins"),
        "profit_margin": info.get("profitMargins"),
        "revenue_growth": info.get("revenueGrowth"),
        "earnings_growth": info.get("earningsGrowth"),
        "pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "pb": info.get("priceToBook"),
        "ps": info.get("priceToSalesTrailing12Months"),
        "dividend_yield": _dividend_yield(info, float(price)),
        "beta": info.get("beta"),
        "insider_pct": info.get("heldPercentInsiders"),
        "target_price": info.get("targetMeanPrice"),
        "fifty_two_high": info.get("fiftyTwoWeekHigh"),
        "fifty_two_low": info.get("fiftyTwoWeekLow"),
        "ma200": info.get("twoHundredDayAverage"),
        # Finanzzahlen in Handelswährung umgerechnet
        "free_cashflow": info["freeCashflow"] * fx if info.get("freeCashflow") and fx else None,
        "total_cash": info["totalCash"] * fx if info.get("totalCash") and fx else None,
        "total_debt": info["totalDebt"] * fx if info.get("totalDebt") is not None and fx else None,
        "forward_growth": _forward_growth(info, ni_ttm_clean),
        "net_income_ttm": ni_ttm_clean * fx if ni_ttm_clean and fx else None,
        "revenue_ttm": info["totalRevenue"] * fx if info.get("totalRevenue") and fx else None,
        "history": history,
        "fx": fx,
        "net_income_hist": net_income[:5],
        "revenue_hist": revenue[:5],
        "rnd_latest": rnd[0] if rnd else None,
        "revenue_latest": revenue[0] if revenue else None,
    }


def daily_pick(ranked: list[dict], day: str, salt: str) -> list[dict]:
    """Gewichtete Zufallsauswahl aus den Top-Kandidaten – täglich anders, aber reproduzierbar."""
    pool = ranked[:POOL_SIZE]
    rng = random.Random(f"{day}-{salt}")
    picks = []
    while pool and len(picks) < PICKS_PER_DAY:
        weights = [max(p["score"], 1) ** 2 for p in pool]
        choice = rng.choices(pool, weights=weights, k=1)[0]
        picks.append(choice)
        pool.remove(choice)
    return sorted(picks, key=lambda p: -p["score"])


def clean(obj):
    """NaN/Inf -> None, damit gültiges JSON entsteht."""
    if isinstance(obj, float):
        return None if not math.isfinite(obj) else round(obj, 4)
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clean(v) for v in obj]
    return obj


MORNINGSTAR_CSV = Path(__file__).parent / "morningstar.csv"
MOAT_DE = {"wide": "Breit", "narrow": "Schmal", "none": "Kein"}
UNC_DE = {"low": "Niedrig", "medium": "Mittel", "high": "Hoch", "very high": "Sehr hoch", "extreme": "Extrem"}


def load_morningstar() -> dict:
    """Eigene Morningstar-Notizen: symbol,fair_value,stars,moat,uncertainty,date[,currency]."""
    import csv
    if not MORNINGSTAR_CSV.exists():
        return {}
    out = {}
    with MORNINGSTAR_CSV.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            sym = (row.get("symbol") or "").strip().upper()
            if not sym:
                continue
            try:
                fv = float((row.get("fair_value") or "").replace(",", "."))
            except ValueError:
                fv = None
            stars = (row.get("stars") or "").strip()
            moat = (row.get("moat") or "").strip().lower()
            unc = (row.get("uncertainty") or "").strip().lower()
            out[sym] = {"fair_value": fv, "stars": int(stars) if stars.isdigit() else None,
                        "moat": MOAT_DE.get(moat, moat or None), "uncertainty": UNC_DE.get(unc, unc or None),
                        "date": (row.get("date") or "").strip() or None,
                        "currency": (row.get("currency") or "").strip().upper() or None}
    return out


def attach_morningstar(results: list[dict], ms: dict) -> None:
    for r in results:
        m = ms.get(r["symbol"])
        if not m:
            continue
        m = dict(m)
        if m["fair_value"] and m.get("currency") and m["currency"] != r["currency"]:
            rate = fx_rate(m["currency"], r["currency"])
            if math.isfinite(rate):
                m["fair_value_original"] = f'{m["fair_value"]:.2f} {m["currency"]}'
                m["fair_value"] *= rate
            else:
                m["fair_value"] = None
        if m["fair_value"]:
            m["potential"] = m["fair_value"] / r["price"] - 1
            if r.get("fair_value"):
                m["vs_model"] = r["fair_value"] / m["fair_value"] - 1
        r["morningstar"] = m


def build(stocks_innov: list[dict], stocks_value: list[dict], day: str, previous: dict | None) -> dict:
    innov = [score_innovation(s, INNOVATION.get(s["symbol"])) for s in stocks_innov]
    value = [score_buffett(s) for s in stocks_value]
    ms = load_morningstar()
    attach_morningstar(innov, ms)
    attach_morningstar(value, ms)
    innov.sort(key=lambda x: -x["score"])
    value.sort(key=lambda x: -x["score"])

    prev_syms = set()
    if previous:
        prev_syms = {p["symbol"] for k in ("innovation", "buffett") for p in previous.get(k, {}).get("picks", [])}

    def section(ranked, salt, min_score=None):
        extra = {}
        if min_score is None:
            picks = daily_pick(ranked, day, salt)
        else:
            picks = [r for r in ranked if r["score"] >= min_score]
            extra = {"min_score": min_score, "count_top": len(picks)}
            for r in ranked[len(picks):BUFFETT_MIN_PICKS]:
                picks.append({**r, "below_threshold": True})
        for p in picks:
            p["new_today"] = p["symbol"] not in prev_syms
        ranking = [{**{k: r[k] for k in ("symbol", "name", "score", "price", "currency", "label",
                                         "fair_value", "potential")},
                    "risk": r["risk"]["name"], "risk_level": r["risk"]["level"],
                    "ms_fair_value": (r.get("morningstar") or {}).get("fair_value"),
                    "ms_stars": (r.get("morningstar") or {}).get("stars"),
                    "rules_met": r.get("rules_met")} for r in ranked]
        return {"picks": picks, "ranking": ranking, **extra}

    return clean({
        "date": day,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "innovation": section(innov, "innovation"),
        "buffett": section(value, "buffett", BUFFETT_MIN_SCORE),
    })


# ------------------------------------------------- Small Cap des Tages ---

def theme_of(symbol: str) -> str | None:
    return INNOVATION.get(symbol) or (MICROCAPS.get(symbol) or ("",))[0] or None


def to_usd(x: float | None, cur: str | None) -> float | None:
    """Betrag in Handelswährung -> USD."""
    if x is None:
        return None
    cur = cur or "USD"
    if cur in ("GBp", "GBX"):  # London notiert in Pence
        x, cur = x / 100, "GBP"
    rate = fx_rate(cur, "USD")
    return x * rate if math.isfinite(rate) else None


def market_cap_usd(s: dict) -> float | None:
    return to_usd(s.get("market_cap"), s.get("currency")) if s.get("market_cap") else None


def revenue_growth(s: dict) -> float | None:
    """Umsatzwachstum zum Vorjahr (letztes Quartal), ohne Quartalszahl: Ø pro Jahr laut Jahresberichten."""
    if s.get("revenue_growth") is not None:
        return s["revenue_growth"]
    return _series_cagr((s.get("history") or {}).get("revenue") or {})


def microcap_reason(s: dict) -> str | None:
    """Warum eine Aktie heute NICHT in Frage kommt (None = sie kommt in Frage)."""
    mc = market_cap_usd(s)
    if mc is None:
        return "kein Börsenwert"
    if mc >= MAX_CAP:
        return "zu groß"
    if mc < MIN_CAP:
        return "zu klein"
    rev = to_usd(s.get("revenue_ttm"), s.get("currency"))
    if rev is None or rev < MIN_REVENUE:
        return "noch kaum Umsatz"
    g = revenue_growth(s)
    if g is None or g < MIN_GROWTH:
        return "Umsatz wächst zu wenig"
    return None


def _de(x, digits=2):
    """Zahl im deutschen Format (Komma als Dezimaltrennzeichen, Minuszeichen)."""
    return f"{x:.{digits}f}".replace("-", "−").replace(".", ",")


def _cur(x, cur):
    num, _, unit = big(x).partition(" ")
    return f"{num.replace('-', '−').replace('.', ',')} {unit} {cur}".replace("  ", " ")


def _pct(x):
    return pct(x).replace("-", "−")


def microcap_story(s: dict, r: dict, mc_usd: float) -> dict:
    """Zusammenfassung auf Deutsch: Was macht die Firma, warum Zukunft, Zahlen, Risiken, Fazit."""
    theme, what, future = MICROCAPS[s["symbol"]]
    cur = s["currency"]
    facts = [f"Börsenwert {_cur(mc_usd, 'USD')} – "
             + ("ein kleines Unternehmen mit viel Luft nach oben." if mc_usd < 1e9 else "noch klein genug für eine Vervielfachung.")]
    rev, growth = s.get("revenue_ttm"), revenue_growth(s)
    if rev is None or rev < 10e6:
        facts.append("Noch kaum Umsatz: Die Firma ist in der Entwicklungsphase, der Wert hängt an künftigen Durchbrüchen.")
    else:
        basis = "zum Vorjahresquartal" if s.get("revenue_growth") is not None else "pro Jahr"
        g = f" ({'+' if growth >= 0 else '−'}{abs(growth) * 100:.0f} % {basis})" if growth is not None else ""
        facts.append(f"Umsatz der letzten 12 Monate: {_cur(rev, cur)}{g}.")
    gm, pm = s.get("gross_margin"), s.get("profit_margin")
    if pm is not None and pm > 0:
        facts.append(f"Die Firma ist profitabel (Nettomarge {_pct(pm)}, letzte 12 Monate).")
    elif pm is not None and rev and rev >= 10e6:
        facts.append(f"Sie macht noch Verluste (Nettomarge {_pct(pm)}, letzte 12 Monate).")
    if gm is not None and rev and rev >= 10e6:
        facts.append(f"Bruttomarge {_pct(gm)}" + (" – skalierbares Geschäft." if gm >= 0.5 else "."))
    cash, debt, ni = s.get("total_cash") or 0, s.get("total_debt") or 0, s.get("net_income_ttm")
    if ni is not None and ni < 0:
        years = (cash - debt) / -ni
        facts.append(f"Cash {_cur(cash, cur)}, Schulden {_cur(debt, cur)} – beim aktuellen Verlust reicht das Geld "
                     f"rechnerisch {'etwa ' + _de(years, 1) + ' Jahre' if years > 0 else 'nicht'}.")
    ins = s.get("insider_pct")
    if ins and ins >= 0.05:
        facts.append(f"Insider halten {_pct(ins)} der Aktien.")
    hi, lo, price = s.get("fifty_two_high"), s.get("fifty_two_low"), s["price"]
    if hi and lo:
        facts.append(f"52-Wochen-Spanne {_de(lo)}–{_de(hi)} {cur}; der Kurs liegt {_pct(1 - price / hi)} unter dem Hoch."
                     if price < hi * 0.97 else f"Der Kurs notiert nahe dem 52-Wochen-Hoch ({_de(hi)} {cur}).")
    tp = s.get("target_price")
    if tp:
        up = tp / price - 1
        facts.append(f"Analysten sehen im Schnitt ein Kursziel von {_de(tp)} {cur} "
                     f"({'+' if up >= 0 else '−'}{abs(up) * 100:.0f} %).")

    risk = r.get("risk") or {}
    if rev is None or rev < 100e6:
        stage = "Eine frühe Wette auf die Technologie – nur als kleine Beimischung geeignet."
    elif pm is not None and pm > 0:
        stage = "Schon profitabel – das senkt das Risiko für einen Small Cap deutlich."
    elif growth is not None and growth >= 0.3:
        stage = "Wächst bereits kräftig – jetzt muss der Weg zur Profitabilität folgen."
    else:
        stage = "Spannende Technologie, aber das Wachstum muss erst noch anziehen."
    verdict = (f"Innovations-Score {r['score']}/100 ({r['label']}), Risiko {str(risk.get('name', '–')).lower()}. {stage} "
               "Small Caps schwanken stark – Totalverlust ist möglich.")
    watch = [x for x in r.get("risks", []) if not x.startswith("Spekulativ")][:4]
    watch += [f"Risikofaktoren: {', '.join(risk['factors'])}"] if risk.get("factors") else []
    return {"theme": theme, "what": what, "future": future, "facts": facts, "watch": watch, "verdict": verdict}


def recent_microcaps(day: str, n: int) -> list[dict]:
    """Die letzten n Small-Cap-Vorschläge vor `day` (neueste zuerst) aus der Historie."""
    out = []
    for h in sorted((DATA / "history").glob("*.json"), reverse=True):
        if h.stem >= day:
            continue
        try:
            p = (json.loads(h.read_text()).get("microcap") or {}).get("pick")
        except Exception:  # noqa: BLE001
            p = None
        if p:
            out.append({"date": h.stem, "symbol": p["symbol"], "name": p["name"], "theme": p.get("theme")})
        if len(out) >= n:
            break
    return out


def build_microcap(stocks: list[dict], day: str) -> dict | None:
    """Genau eine Small Cap pro Tag – keine Wiederholung, bis die meisten Kandidaten einmal dran waren."""
    cands, excluded = [], {}
    for s in stocks:
        why = microcap_reason(s)
        if why:
            excluded[why] = excluded.get(why, 0) + 1
            continue
        r = score_innovation(s, MICROCAPS[s["symbol"]][0])
        r["market_cap_usd"] = market_cap_usd(s)
        r["revenue_growth_used"] = revenue_growth(s)
        cands.append((s, r))
    if not cands:
        return None
    cands.sort(key=lambda x: -x[1]["score"])
    recent = recent_microcaps(day, 60)
    block = {x["symbol"] for x in recent[: max(1, int(len(cands) * 0.75))]}
    fresh = [c for c in cands if c[1]["symbol"] not in block] or cands
    rng = random.Random(f"{day}-microcap")
    s, r = rng.choices(fresh, weights=[max(c[1]["score"], 5) ** 2 for c in fresh], k=1)[0]
    pick = {**r, "story": microcap_story(s, r, r["market_cap_usd"]),
            "description_en": s.get("summary")}
    ranking = [{"symbol": r["symbol"], "name": r["name"], "theme": r["theme"], "score": r["score"],
                "label": r["label"], "price": r["price"], "currency": r["currency"],
                "market_cap_usd": r["market_cap_usd"], "risk": r["risk"]["name"], "risk_level": r["risk"]["level"],
                "growth": r["revenue_growth_used"], "shown": r["symbol"] in block}
               for s, r in cands]
    return {"pick": pick, "candidates": ranking,
            "recent": [{"date": day, "symbol": r["symbol"], "name": r["name"], "theme": r["theme"]}] + recent[:13],
            "max_cap": MAX_CAP, "min_cap": MIN_CAP, "min_revenue": MIN_REVENUE, "min_growth": MIN_GROWTH,
            "universe": len(MICROCAPS), "excluded": excluded}


LOOKUP = DATA / "lookup"


def analyze(s: dict, ms: dict) -> dict:
    """Vollständige Analyse einer Aktie nach beiden Strategien (für die Suche)."""
    theme = theme_of(s["symbol"])
    b, i = score_buffett(s), score_innovation(s, theme)
    attach_morningstar([b, i], ms)
    info = classify(s, b, i, theme)
    return clean({
        "symbol": s["symbol"], "name": s["name"], "sector": s.get("sector"), "industry": s.get("industry"),
        "country": s.get("country"), "currency": s["currency"], "price": s["price"],
        "market_cap": s.get("market_cap"), "summary": s.get("summary"),
        "date": dt.date.today().isoformat(),
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        **info, "buffett": b, "innovation": i,
    })


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def slug(query: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", query.upper()).strip("_")[:40] or "LEER"


def write_lookup(a: dict, custom: bool) -> None:
    """Analyse als docs/data/lookup/<SYMBOL>.json speichern und im Such-Index eintragen."""
    LOOKUP.mkdir(parents=True, exist_ok=True)
    (LOOKUP / f"{slug(a['symbol'])}.json").write_text(json.dumps(a, ensure_ascii=False))
    idx_file = LOOKUP / "index.json"
    idx = json.loads(idx_file.read_text()) if idx_file.exists() else {"stocks": []}
    old = {e["symbol"]: e for e in idx["stocks"]}
    prev = old.get(a["symbol"], {})
    old[a["symbol"]] = {"symbol": a["symbol"], "name": a["name"], "file": slug(a["symbol"]),
                        "date": a["date"], "custom": prev.get("custom", False) or custom}
    idx["stocks"] = sorted(old.values(), key=lambda e: e["symbol"])
    idx_file.write_text(json.dumps(idx, ensure_ascii=False))


def resolve(query: str) -> tuple[str | None, dict | None]:
    """Ticker oder Firmenname -> (Yahoo-Ticker, Kennzahlen)."""
    import yfinance as yf
    q = query.strip()
    if re.fullmatch(r"[A-Za-z0-9.\-^=]{1,15}", q):
        try:
            d = fetch(q.upper())
            if d:
                return q.upper(), d
        except Exception:  # noqa: BLE001
            pass
    try:
        quotes = yf.Search(q, max_results=5).quotes
    except Exception:  # noqa: BLE001
        return None, None
    for qt in quotes:
        if qt.get("quoteType") in ("EQUITY", None) and qt.get("symbol"):
            try:
                d = fetch(qt["symbol"])
            except Exception:  # noqa: BLE001
                d = None
            if d:
                return qt["symbol"], d
    return None, None


def lookup(query: str) -> str:
    """Einzelne Aktie bewerten (aus dem Such-Button). Gibt eine Statusmeldung zurück."""
    query = re.sub(r"^\s*bewerten\s*:\s*", "", query, flags=re.I).strip()[:60]
    alias = LOOKUP / "q" / f"{slug(query)}.json"
    alias.parent.mkdir(parents=True, exist_ok=True)
    if not query:
        return "Kein Suchbegriff angegeben."
    sym, s = resolve(query)
    if not s:
        alias.write_text(json.dumps({"query": query, "error": "nicht gefunden", "generated_at": _now()}))
        return f"Keine Aktie zu „{query}“ gefunden. Tipp: den Yahoo-Ticker verwenden (z. B. SAP, NESN.SW, ALV.DE)."
    a = analyze(s, load_morningstar())
    write_lookup(a, custom=sym not in INNOVATION and sym not in VALUE and sym not in MICROCAPS)
    alias.write_text(json.dumps({"query": query, "symbol": sym, "file": slug(sym), "generated_at": _now()}))
    return (f"**{a['name']} ({sym})** bewertet.\n\n{a['verdict']}\n\n"
            f"Ergebnis in der App unter 🔎 Suche (nach ca. 1 Minute sichtbar).")


def run(symbols, pause=0.3):
    """Kennzahlen für viele Ticker laden. Bei 8 Fehlschlägen in Folge (Yahoo-Sperre)
    2 Minuten Pause, dann weiter (höchstens 3 Pausen pro Lauf)."""
    out, streak, breaks = [], 0, 0
    for i, sym in enumerate(symbols, 1):
        try:
            d = fetch(sym)
        except Exception as e:  # noqa: BLE001
            d = None
            print(f"[{i}/{len(symbols)}] {sym} Fehler: {e}", flush=True)
        if d:
            out.append(d)
            streak = 0
            print(f"[{i}/{len(symbols)}] {sym} ok", flush=True)
        else:
            streak += 1
            print(f"[{i}/{len(symbols)}] {sym} keine Daten", flush=True)
            if streak >= 8 and breaks < 3:
                breaks += 1
                print(f"{streak} Fehlschläge in Folge – Yahoo blockiert evtl., Pause 2 Minuten", flush=True)
                time.sleep(120)
                streak = 0
        time.sleep(pause)
    return out


def microcap_only():
    """Small Cap des Tages in die vorhandenen Daten des neuesten Tages einfügen (übrige Auswahl bleibt unverändert)."""
    latest = DATA / "latest.json"
    result = json.loads(latest.read_text())
    stocks = run(list(MICROCAPS))
    result["microcap"] = clean(build_microcap(stocks, result["date"]))
    text = json.dumps(result, ensure_ascii=False, indent=1)
    latest.write_text(text)
    (DATA / "history" / f"{result['date']}.json").write_text(text)
    ms = load_morningstar()
    for s in stocks:
        write_lookup(analyze(s, ms), custom=False)
    p = (result["microcap"] or {}).get("pick")
    print(f"Small Cap des Tages ({result['date']}): {p['symbol'] + ' – ' + p['name'] if p else 'keine'}")


EXTENDED = DATA / "extended.json"
DAILY_BUFFETT_MIN = 80     # aus dem Tiefen-Scan täglich mitgeprüft: Buffett-Score ab 80 …
DAILY_INNOVATION_MIN = 65  # … bzw. Innovations-Score ab 65


def deep_scan() -> None:
    """Wöchentlicher Tiefen-Scan: S&P 500 + Europa bewerten, Kandidaten für den Tages-Scan merken."""
    core = set(INNOVATION) | set(VALUE) | set(MICROCAPS)
    dual_class = {"GOOG", "FOX", "NWS"}  # zweite Aktiengattung derselben Firma (GOOGL, FOXA, NWSA bleiben)
    syms = [x for x in dict.fromkeys(sp500_live() + EUROPE) if x not in core and x not in dual_class]
    step = int(os.environ.get("DEEP_SAMPLE_STEP", "1"))  # nur für Tests: jede n-te Aktie
    syms = syms[::step]
    print(f"Tiefen-Scan: {len(syms)} Aktien (S&P 500 + Europa, ohne Kern-Universum)", flush=True)
    stocks = run(syms, pause=0.5)
    if len(stocks) < len(syms) * 0.5:
        sys.exit(f"Nur {len(stocks)} von {len(syms)} Aktien geladen – Tiefen-Scan verworfen, alte Daten bleiben.")
    ms = load_morningstar()
    rows = []
    for x in stocks:
        try:
            a = analyze(x, ms)
        except Exception as e:  # noqa: BLE001
            print(f"{x['symbol']}: Bewertung fehlgeschlagen: {e}")
            continue
        b, i = a["buffett"], a["innovation"]
        rows.append({"symbol": x["symbol"], "name": x["name"], "currency": x["currency"], "price": x["price"],
                     "country": x.get("country"), "buffett": b["score"], "buffett_label": b["label"],
                     "rules_met": b.get("rules_met"), "potential": b.get("potential"),
                     "innovation": i["score"], "style": a["style"], "fits": a["fits"]})
        if b["score"] >= 60 or i["score"] >= 55:  # nur interessante Aktien in die Suche
            write_lookup(a, custom=False)
    rows.sort(key=lambda r: -r["buffett"])
    EXTENDED.write_text(json.dumps(clean({
        "date": dt.date.today().isoformat(), "universe": len(syms), "loaded": len(stocks), "stocks": rows,
    }), ensure_ascii=False))
    top = [r["symbol"] for r in rows if r["buffett"] >= 90]
    print(f"Tiefen-Scan fertig: {len(stocks)}/{len(syms)} geladen, {len(top)} mit Buffett-Score 90+: {top}")


def extended_candidates() -> tuple[list[str], list[str]]:
    """Aus dem letzten Tiefen-Scan: Kandidaten für Buffett- bzw. Innovations-Ranking."""
    if not EXTENDED.exists():
        return [], []
    rows = json.loads(EXTENDED.read_text()).get("stocks", [])
    return ([r["symbol"] for r in rows if r["buffett"] >= DAILY_BUFFETT_MIN],
            [r["symbol"] for r in rows if r["innovation"] >= DAILY_INNOVATION_MIN])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="nur die ersten N Ticker je Liste (Test)")
    ap.add_argument("--lookup", help="nur eine Aktie bewerten (Ticker oder Name)")
    ap.add_argument("--deep", action="store_true", help="wöchentlicher Tiefen-Scan: S&P 500 + Europa")
    ap.add_argument("--microcap-only", action="store_true",
                    help="nur die Small Cap des Tages berechnen und in die heutigen Daten einfügen")
    args = ap.parse_args()

    if args.lookup is not None:
        msg = lookup(args.lookup)
        print(msg)
        out = Path(os.environ.get("LOOKUP_MSG", "")) if os.environ.get("LOOKUP_MSG") else None
        if out:
            out.write_text(msg)
        if msg.startswith("Keine Aktie"):
            sys.exit(2)  # nicht gefunden (oder Yahoo kurz gesperrt) -> Workflow versucht es erneut
        return

    if args.microcap_only:
        return microcap_only()
    if args.deep:
        return deep_scan()

    innov_syms = list(INNOVATION)
    value_syms = list(VALUE)
    micro_syms = list(MICROCAPS)
    if args.limit:
        innov_syms, value_syms, micro_syms = innov_syms[: args.limit], value_syms[: args.limit], micro_syms[: args.limit]
    idx_file = LOOKUP / "index.json"
    custom_syms = []
    if idx_file.exists() and not args.limit:
        known = set(innov_syms) | set(value_syms) | set(micro_syms)
        custom_syms = [e["symbol"] for e in json.loads(idx_file.read_text())["stocks"]
                       if e.get("custom") and e["symbol"] not in known]

    ext_value, ext_innov = ([], []) if args.limit else extended_candidates()
    known = set(innov_syms) | set(value_syms) | set(micro_syms) | set(custom_syms)
    ext_value = [x for x in ext_value if x not in known]
    ext_innov = [x for x in ext_innov if x not in known and x not in ext_value]
    stocks_innov = run(innov_syms)
    stocks_value = run(value_syms)
    stocks_ext_v = run(ext_value)
    stocks_ext_i = run(ext_innov)
    stocks_custom = run(custom_syms)
    stocks_micro = run(micro_syms)
    if len(stocks_innov) + len(stocks_value) < 10:
        sys.exit("Zu wenige Daten geladen – Scan abgebrochen, alte Daten bleiben erhalten.")

    # Kandidaten aus dem Tiefen-Scan (S&P 500 + Europa) – Buffett-Kandidaten können auch Innovation sein
    stocks_value += stocks_ext_v
    stocks_innov += stocks_ext_i
    print(f"Aus dem Tiefen-Scan: {len(stocks_ext_v)} Buffett- und {len(stocks_ext_i)} Innovations-Kandidaten")

    # Selbst gesuchte Aktien in die passenden Rankings aufnehmen (Buffett, Innovation oder beide)
    have_v = {x["symbol"] for x in stocks_value}
    have_i = {x["symbol"] for x in stocks_innov}
    for x in stocks_custom + stocks_ext_v + stocks_ext_i:
        try:
            b, i = score_buffett(x), score_innovation(x, INNOVATION.get(x["symbol"]))
            info = classify(x, b, i)
        except Exception as e:  # noqa: BLE001
            print(f"{x['symbol']}: Einordnung fehlgeschlagen: {e}")
            continue
        if (info["primary"] == "buffett" or "Buffett-Value" in info["fits"]) and x["symbol"] not in have_v:
            stocks_value.append(x)
        if (info["primary"] == "innovation" or "Innovation / Vervielfacher" in info["fits"]) and x["symbol"] not in have_i:
            stocks_innov.append(x)

    day = dt.date.today().isoformat()
    latest = DATA / "latest.json"
    previous = None
    if latest.exists():
        previous = json.loads(latest.read_text())
        if previous.get("date") == day:  # gleicher Tag neu gescannt -> mit Vortag vergleichen
            hist = sorted((DATA / "history").glob("*.json"))
            hist = [h for h in hist if h.stem < day]
            previous = json.loads(hist[-1].read_text()) if hist else None

    result = build(stocks_innov, stocks_value, day, previous)
    result["microcap"] = clean(build_microcap(stocks_micro, day))

    (DATA / "history").mkdir(parents=True, exist_ok=True)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    latest.write_text(text)
    (DATA / "history" / f"{day}.json").write_text(text)
    dates = sorted((h.stem for h in (DATA / "history").glob("*.json")), reverse=True)
    (DATA / "index.json").write_text(json.dumps({"dates": dates}))

    # Such-Analysen für alle Aktien (Universum + selbst gesuchte) aktualisieren
    ms = load_morningstar()
    seen = set()
    for s in stocks_innov + stocks_value + stocks_custom + stocks_micro:
        if s["symbol"] in seen:
            continue
        seen.add(s["symbol"])
        write_lookup(analyze(s, ms), custom=s["symbol"] in custom_syms)
    mc = (result.get("microcap") or {}).get("pick")
    print(f"Fertig: {len(stocks_innov)} Innovations-, {len(stocks_value)} Value-, {len(stocks_micro)} Small-Cap- und "
          f"{len(stocks_custom)} selbst gesuchte Aktien bewertet. Small Cap des Tages: "
          f"{mc['symbol'] + ' – ' + mc['name'] if mc else 'keine'}")


if __name__ == "__main__":
    main()
