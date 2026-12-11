"""Erweitertes Universum für den wöchentlichen Tiefen-Scan: S&P 500 + große europäische Aktien.

Die S&P-500-Liste wird beim Tiefen-Scan nach Möglichkeit frisch von Wikipedia geladen
(sp500_live); diese feste Liste (Stand Dezember 2026) ist der Fallback.
Europäische Aktien, die schon als US-Zweitlisting im Kern-Universum stehen
(ASML, SAP, Novo Nordisk, Unilever, Diageo, RELX), fehlen hier absichtlich.
"""

SP500 = [
    "MMM", "AOS", "ABT", "ABBV", "ACN", "ADBE", "AMD", "AFL", "A", "APD", "ABNB", "AKAM", "ALB", "ARE",
    "ALGN", "ALLE", "LNT", "ALL", "GOOGL", "GOOG", "MO", "AMZN", "AMCR", "AEE", "AEP", "AXP", "AIG", "AMT",
    "AWK", "AMP", "AME", "AMGN", "APH", "ADI", "AON", "APA", "APO", "AAPL", "AMAT", "APP", "APTV", "ACGL",
    "ADM", "ARES", "ANET", "AJG", "AIZ", "T", "ATO", "ADSK", "ADP", "AZO", "AVY", "AXON", "BKR", "BALL",
    "BAC", "BAX", "BDX", "BRK-B", "BBY", "BIIB", "BLK", "BX", "XYZ", "BE", "BNY", "BA", "BKNG", "BSX", "BMY",
    "AVGO", "BR", "BRO", "BF-B", "BG", "BXP", "CHRW", "CDNS", "CPT", "COF", "CAH", "CCL", "CARR", "CVNA",
    "CASY", "CAT", "CBOE", "CBRE", "CDW", "COR", "CNC", "CNP", "CF", "CRL", "SCHW", "CHTR", "CVX", "CMG",
    "CB", "CHD", "CIEN", "CI", "CINF", "CTAS", "CSCO", "C", "CFG", "CLX", "CME", "CMS", "KO", "CTSH", "COHR",
    "COIN", "CL", "CMCSA", "FIX", "COP", "ED", "STZ", "CEG", "COO", "CPRT", "GLW", "CPAY", "CSGP", "COST",
    "CRH", "CRWD", "CCI", "CSX", "CMI", "CVS", "DHR", "DRI", "DDOG", "DVA", "DECK", "DE", "DELL", "DAL",
    "DVN", "DXCM", "FANG", "DLR", "DG", "DLTR", "D", "DPZ", "DASH", "DOV", "DOW", "DHI", "DTE", "DUK", "DD",
    "ETN", "EBAY", "ECHO", "ECL", "EIX", "EW", "ELV", "EME", "EMR", "ETR", "EOG", "EQT", "EFX", "EQIX",
    "ERIE", "ESS", "EL", "EG", "EVRG", "P", "ES", "EXC", "EXE", "EXPE", "EXPD", "EXR", "XOM", "FFIV", "FDS",
    "FICO", "FAST", "FRT", "FDX", "FDXF", "FERG", "FIS", "FITB", "FSLR", "FE", "FISV", "FLEX", "F", "FTNT",
    "FTV", "FOXA", "FOX", "BEN", "FCX", "GRMN", "IT", "GE", "GEHC", "GEV", "GEN", "GNRC", "GD", "GIS", "GM",
    "GPC", "GILD", "GPN", "GL", "GDDY", "GS", "HAL", "HIG", "HAS", "HCA", "DOC", "HSIC", "HSY", "HPE", "HLT",
    "HD", "HONA", "HON", "HRL", "HST", "HWM", "HPQ", "HUBB", "HUM", "HBAN", "HII", "IBM", "IEX", "IDXX",
    "ITW", "ILMN", "INCY", "IR", "PODD", "INTC", "IBKR", "ICE", "IFF", "IP", "INTU", "ISRG", "IVZ", "INVH",
    "IQV", "IRM", "JBHT", "JBL", "JKHY", "J", "JNJ", "JCI", "JPM", "KDP", "KEY", "KEYS", "KMB", "KIM", "KMI",
    "KKR", "KLAC", "KHC", "KR", "LHX", "LH", "LRCX", "LVS", "LDOS", "LEN", "LII", "LLY", "LIN", "LYV", "LMT",
    "L", "LOW", "LULU", "LITE", "LYB", "MTB", "MPC", "MAR", "MRSH", "MLM", "MRVL", "MAS", "MA", "MKC", "MCD",
    "MCK", "MDT", "MRK", "META", "MET", "MTD", "MGM", "MCHP", "MU", "MSFT", "MAA", "MRNA", "MDLZ", "MPWR",
    "MNST", "MCO", "MS", "MOS", "MSI", "MSCI", "NDAQ", "NTAP", "NFLX", "NEM", "NWSA", "NWS", "NEE", "NKE",
    "NI", "NDSN", "NSC", "NTRS", "NOC", "NCLH", "NRG", "NUE", "NVDA", "NVR", "NXPI", "ORLY", "OXY", "OKTA",
    "ODFL", "OMC", "ON", "OKE", "ORCL", "OTIS", "PCAR", "PKG", "PLTR", "PANW", "PH", "PAYX", "PYPL", "PNR",
    "PEP", "PFE", "PCG", "PM", "PSX", "PNW", "PNC", "PPG", "PPL", "PFG", "PG", "PGR", "PLD", "PRU", "PTC",
    "PEG", "PSA", "PHM", "Q", "QCOM", "PWR", "DGX", "RL", "RJF", "RDDT", "O", "REG", "REGN", "RF", "RSG",
    "RMD", "RVTY", "HOOD", "RKT", "ROK", "ROL", "ROP", "ROST", "RCL", "RTX", "SPGI", "CRM", "SNDK", "SBAC",
    "SLB", "STX", "SRE", "NOW", "SN", "SHW", "SPG", "SKYD", "SWKS", "SJM", "SW", "SNA", "SOLV", "SO", "LUV",
    "SWK", "SBUX", "STT", "STLD", "STE", "SYK", "SMCI", "SYF", "SNPS", "SYY", "TMUS", "TROW", "TTWO", "TPR",
    "TRGP", "TGT", "TEL", "TDY", "TER", "TSLA", "TXN", "TPL", "TXT", "TMO", "TJX", "TKO", "TSCO", "TT", "TDG",
    "TRV", "TRMB", "TFC", "TWLO", "TYL", "TSN", "USB", "UBER", "UDR", "ULTA", "UNP", "UAL", "UPS", "URI",
    "UNH", "UHS", "VLO", "VEEV", "VTR", "VLTO", "VRSN", "VRSK", "VZ", "VRTX", "VRT", "VTRS", "VICI", "V",
    "VST", "VMRK", "VMC", "VYLR", "WRB", "GWW", "WAB", "WMT", "DIS", "WM", "WAT", "WEC", "WFC", "WELL", "WST",
    "WDC", "WY", "WSM", "WMB", "WTW", "WDAY", "WYNN", "XEL", "XYL", "YUM", "ZBRA", "ZBH", "ZTS",
]

EUROPE = [
    # Deutschland
    "SIE.DE", "ALV.DE", "DTE.DE", "MUV2.DE", "MRK.DE", "BAS.DE", "BAYN.DE", "BMW.DE", "MBG.DE", "VOW3.DE",
    "IFX.DE", "ADS.DE", "DB1.DE", "DHL.DE", "RWE.DE", "EOAN.DE", "HEN3.DE", "BEI.DE", "SY1.DE", "MTX.DE",
    "RHM.DE", "HNR1.DE", "ZAL.DE", "P911.DE", "SHL.DE", "DBK.DE", "CBK.DE", "SRT3.DE", "NEM.DE", "CTS.DE",
    "HEI.DE", "AIR.DE", "ENR.DE", "QIA.DE", "FRE.DE",
    # Frankreich
    "MC.PA", "OR.PA", "RMS.PA", "TTE.PA", "SAN.PA", "AI.PA", "SU.PA", "AIR.PA", "BNP.PA", "CS.PA", "EL.PA",
    "KER.PA", "DG.PA", "SAF.PA", "CAP.PA", "DSY.PA", "RI.PA", "BN.PA", "ENGI.PA", "SGO.PA", "ML.PA", "HO.PA",
    "LR.PA", "PUB.PA", "ERF.PA", "BVI.PA", "TEP.PA", "STMPA.PA", "CA.PA", "ACA.PA",
    # Niederlande/Belgien
    "ADYEN.AS", "PRX.AS", "INGA.AS", "HEIA.AS", "WKL.AS", "AD.AS", "BESI.AS", "ASM.AS", "IMCD.AS", "UMG.AS",
    "ABI.BR", "UCB.BR", "ARGX.BR",
    # Schweiz
    "NESN.SW", "NOVN.SW", "ROG.SW", "UBSG.SW", "ZURN.SW", "CFR.SW", "ABBN.SW", "SIKA.SW", "LONN.SW",
    "GIVN.SW", "PGHN.SW", "ALC.SW", "SREN.SW", "STMN.SW", "GEBN.SW", "LOGN.SW", "KNIN.SW", "SOON.SW",
    "PARG.SW", "VACN.SW", "SCHP.SW", "EMSN.SW",
    # Großbritannien
    "AZN.L", "SHEL.L", "HSBA.L", "BP.L", "GSK.L", "RIO.L", "BATS.L", "LSEG.L", "RKT.L", "CPG.L", "EXPN.L",
    "AHT.L", "III.L", "HLMA.L", "SGE.L", "LLOY.L", "BARC.L", "NG.L", "AV.L", "TSCO.L", "AUTO.L", "RMV.L",
    "SPX.L", "CRDA.L", "BA.L", "RR.L", "IMB.L", "NXT.L", "JD.L", "ITRK.L", "DPLM.L", "GAW.L", "FCIT.L",
    # Italien/Spanien
    "ENEL.MI", "ISP.MI", "UCG.MI", "RACE.MI", "ENI.MI", "STLAM.MI", "G.MI", "MONC.MI", "PRY.MI", "RECI.MI",
    "ITX.MC", "IBE.MC", "SAN.MC", "BBVA.MC", "AMS.MC", "CABK.MC", "FER.MC",
    # Skandinavien
    "DSV.CO", "NSIS-B.CO", "CARL-B.CO", "COLO-B.CO", "VWS.CO", "GMAB.CO", "ATCO-A.ST", "INVE-B.ST",
    "VOLV-B.ST", "ASSA-B.ST", "ERIC-B.ST", "SAND.ST", "EVO.ST", "HEXA-B.ST", "ABB.ST", "EPI-A.ST",
    "INDU-C.ST", "LIFCO-B.ST", "ADDT-B.ST", "EQNR.OL", "DNB.OL", "MOWI.OL", "KOG.OL", "NOKIA.HE", "NESTE.HE",
    "KNEBV.HE", "SAMPO.HE",
]


def sp500_live() -> list[str]:
    """Aktuelle S&P-500-Liste von Wikipedia; bei Fehlern die feste Liste."""
    try:
        import io

        import pandas as pd
        import requests
        html = requests.get("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",
                            headers={"User-Agent": "Mozilla/5.0 (aktien-app)"}, timeout=30).text
        syms = [str(s).replace(".", "-") for s in pd.read_html(io.StringIO(html))[0]["Symbol"]]
        if len(syms) > 450:
            return syms
    except Exception as e:  # noqa: BLE001
        print("S&P-500-Liste von Wikipedia nicht geladen, nutze feste Liste:", e)
    return list(SP500)
