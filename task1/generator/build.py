#!/usr/bin/env python3
"""task1 Architecture 2 generator: Limmat Vorsorge Cooperative 2027 Strategic Restructuring Mandate.

Imports the frozen mathematical core directly from core.py (seeds 202711, 202712, 202803) and builds:
  - 15 realistic institutional files across 9 distinct formats under target/ (incl. 4 unlabelled distractors)
  - target.zip (with distinct per-file Zurich timestamps via postprocess.zip_folder)
  - golden/limmat_2027_mandate_analysis.xlsx (5 domain-native tabs, live Excel formulas, scrubbed via postprocess)
  - golden/limmat_2027_trustee_briefing.pptx (6-slide executive briefing with charts, scrubbed via postprocess)
  - limmat_2027_mandate_golden.zip
  - generator/figures.json, generator/effort.json, metadata.json, submission.md

Accepts --out <dir> so gates.py --full can run two independent rebuilds and verify byte-for-byte identity.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
import shutil
import sqlite3
import sys
import tempfile
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt as PptxPt
from reportlab.lib import colors as rl_colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS_DIR = os.path.join(REPO, ".agents", "skills", "reduce-house-fixes", "scripts", "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS_DIR)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Limmat Vorsorge Cooperative"
AS_OF = "2026-12-31"
MANDATE_DISPLAY = {
    "Core_Equity_Tilt": "Core Equity Tilt",
    "Unhedged_Balanced": "Unhedged Balanced",
    "Buyout_Expansion": "Buyout Expansion",
    "Hedged_MultiFactor": "Hedged Multi-Factor Equity",
}

# =============================================================================
# DETERMINISTIC INSTITUTIONAL REFERENCE NAMING (varied shapes, non-sequential)
# =============================================================================
EQUITY_CATALOG = [
    ("ALPN", "CH0148291042", "Alpenblick Industrial Controls AG", "SIX", "Industrials", "CHF"),
    ("SILA", "CH0284917305", "Sihl Photonics Holdings AG", "SIX", "Technology", "CHF"),
    ("BRGG", "CH0193748216", "Brugg Precision Hydraulics AG", "SIX", "Industrials", "CHF"),
    ("GLAR", "CH0318274910", "Glarner Hydro Components AG", "SIX", "Utilities", "CHF"),
    ("THUN", "CH0172940583", "Thunersee Optical Instruments AG", "SIX", "Technology", "CHF"),
    ("AARE", "CH0429183746", "Aarebahn Freight Systems AG", "SIX", "Logistics", "CHF"),
    ("LINT", "CH0264819037", "Linth Packaging Materials AG", "SIX", "Materials", "CHF"),
    ("REUS", "CH0384910265", "Reuss Automation Engineering AG", "SIX", "Industrials", "CHF"),
    ("TICI", "CH0159283741", "Ticino Grid Metering SA", "SIX", "Utilities", "CHF"),
    ("VALS", "CH0492018374", "Valser Thermal Ceramics AG", "SIX", "Materials", "CHF"),
    ("ZUGM", "CH0238471920", "Zuger Microelectronics AG", "SIX", "Technology", "CHF"),
    ("KRON", "CH0349182735", "Kronberg Railway Signaling AG", "SIX", "Industrials", "CHF"),
    ("SEEL", "CH0184729301", "Seeland Cold-Chain Logistics AG", "SIX", "Logistics", "CHF"),
    ("FRIB", "CH0451928376", "Fribourg Precision Bearings SA", "SIX", "Industrials", "CHF"),
    ("SOLO", "CH0293847561", "Solothurn Watch Components AG", "SIX", "Consumer", "CHF"),
    ("BIEL", "CH0362819405", "Bieler Sensorik Systems AG", "SIX", "Technology", "CHF"),
    ("WINT", "CH0129384752", "Winterthur Turbine Blades AG", "SIX", "Industrials", "CHF"),
    ("OLTN", "CH0481927364", "Olten Intermodal Terminals AG", "SIX", "Logistics", "CHF"),
    ("CHUR", "CH0219384750", "Chur Alpine Timber Products AG", "SIX", "Materials", "CHF"),
    ("NYON", "CH0394817263", "Nyon Precision Optics SA", "SIX", "Technology", "CHF"),
    ("VEVY", "CH0164829371", "Vevey Food Equipment SA", "SIX", "Consumer", "CHF"),
    ("MORG", "CH0419283745", "Morges Acoustic Instruments SA", "SIX", "Technology", "CHF"),
    ("SCHA", "CH0273849102", "Schaffhausen Power Transformers AG", "SIX", "Utilities", "CHF"),
    ("AARG", "CH0351928476", "Aargau Specialty Polymers AG", "SIX", "Materials", "CHF"),
    ("GRIN", "CH0192837465", "Grindelwald Cableway Engineering AG", "SIX", "Industrials", "CHF"),
    ("STGA", "CH0462819304", "Sankt Gallen Technical Textiles AG", "SIX", "Consumer", "CHF"),
    ("LUCE", "CH0249183720", "Lucerne Maritime Propulsion AG", "SIX", "Industrials", "CHF"),
    ("BASE", "CH0371928405", "Baselland Filtration Systems AG", "SIX", "Materials", "CHF"),
    ("MEIR", "CH0138472916", "Meiringen Specialty Alloys AG", "SIX", "Materials", "CHF"),
    ("DAVO", "CH0449182731", "Davos Climate Controls AG", "SIX", "Industrials", "CHF"),
    ("RAPP", "CH0251928374", "Rapperswil Marine Electronics AG", "SIX", "Technology", "CHF"),
    ("BADN", "CH0329184756", "Baden High-Voltage Switchgear AG", "SIX", "Utilities", "CHF"),
    ("ULMG", "DE000A2B9142", "Ulmer Werkzeugmaschinen SE", "XETRA", "Industrials", "EUR"),
    ("FREI", "DE000A1K8374", "Freiburg Solar Inverters AG", "XETRA", "Utilities", "EUR"),
    ("KONZ", "DE000A3C4920", "Konstanz Marine Sensors GmbH", "XETRA", "Technology", "EUR"),
    ("AUGS", "DE000A2M7183", "Augsburg Automated Warehousing SE", "XETRA", "Logistics", "EUR"),
    ("REGN", "DE000A1N5294", "Regensburg Laser Foundry AG", "XETRA", "Technology", "EUR"),
    ("KARL", "DE000A3E6305", "Karlsruhe Grid Analytics SE", "XETRA", "Utilities", "EUR"),
    ("MANN", "DE000A2P8416", "Mannheim Industrial Compressors AG", "XETRA", "Industrials", "EUR"),
    ("HEID", "DE000A1R9527", "Heidelberg Printing Robotics SE", "XETRA", "Industrials", "EUR"),
    ("NURN", "DE000A3G1638", "Nurnberg Motion Drives AG", "XETRA", "Industrials", "EUR"),
    ("WURZ", "DE000A2T2749", "Wurzburg Packaging Machinery SE", "XETRA", "Materials", "EUR"),
    ("TUBI", "DE000A1V3850", "Tubingen Precision Metrology AG", "XETRA", "Technology", "EUR"),
    ("BREG", "AT0000A2K491", "Bregenz Alpine Hydro AG", "VIE", "Utilities", "EUR"),
    ("INNS", "AT0000A1M502", "Innsbruck Rail Electrification AG", "VIE", "Industrials", "EUR"),
    ("SALZ", "AT0000A3P613", "Salzburg Specialty Glass AG", "VIE", "Materials", "EUR"),
    ("LINZ", "AT0000A2R724", "Linz Cold-Rolled Components AG", "VIE", "Materials", "EUR"),
    ("GRAZ", "AT0000A1T835", "Graz Powertrain Testing AG", "VIE", "Industrials", "EUR"),
    ("LYON", "FR001400B192", "Rhone Valley Filtration SA", "EPA", "Materials", "EUR"),
    ("GREN", "FR001400C203", "Grenoble Micro-Optics SA", "EPA", "Technology", "EUR"),
    ("ANNE", "FR001400D314", "Annecy Precision Bearings SA", "EPA", "Industrials", "EUR"),
    ("STRA", "FR001400E425", "Strasbourg Barge Logistics SA", "EPA", "Logistics", "EUR"),
    ("DIJO", "FR001400F536", "Dijon Industrial Valves SA", "EPA", "Industrials", "EUR"),
    ("NANC", "FR001400G647", "Nancy Thermal Insulation SA", "EPA", "Materials", "EUR"),
    ("TORI", "IT0005481920", "Torino Robotics Actuators SpA", "MIL", "Industrials", "EUR"),
    ("BERG", "IT0005482031", "Bergamo Specialty Pumps SpA", "MIL", "Industrials", "EUR"),
    ("BOLO", "IT0005483142", "Bologna Packaging Lines SpA", "MIL", "Consumer", "EUR"),
    ("VERO", "IT0005484253", "Verona Intermodal Freight SpA", "MIL", "Logistics", "EUR"),
    ("TREN", "IT0005485364", "Trento Hydroelectric Turbines SpA", "MIL", "Utilities", "EUR"),
    ("COMO", "IT0005486475", "Como Technical Fabrics SpA", "MIL", "Consumer", "EUR"),
    ("EIND", "NL001500A718", "Eindhoven Photonic Wafers NV", "AMS", "Technology", "EUR"),
    ("DELF", "NL001500B829", "Delft Maritime Robotics NV", "AMS", "Industrials", "EUR"),
    ("UTRE", "NL001500C930", "Utrecht Rail Telemetry NV", "AMS", "Technology", "EUR"),
    ("ROTT", "NL001500D041", "Maasvlakte Port Automation NV", "AMS", "Logistics", "EUR"),
    ("GENT", "BE0974381152", "Ghent Specialty Coatings NV", "EBR", "Materials", "EUR"),
    ("ANTW", "BE0974382263", "Scheldt Chemical Logistics NV", "EBR", "Logistics", "EUR"),
    ("LEUV", "BE0974383374", "Leuven Semiconductor Test NV", "EBR", "Technology", "EUR"),
    ("BILB", "ES0105491485", "Bilbao Marine Bearings SA", "MAD", "Industrials", "EUR"),
    ("ZARA", "ES0105492596", "Aragon District Thermal Tech SA", "MAD", "Utilities", "EUR"),
    ("VALE", "ES0105493607", "Valencia Optical Sensors SA", "MAD", "Technology", "EUR"),
    ("NAVR", "ES0105499718", "Navarra Grid Transformers SA", "MAD", "Utilities", "EUR"),
    ("VIGO", "ES0105490829", "Galicia Cobot Actuators SA", "MAD", "Industrials", "EUR"),
    ("TARR", "ES0105491930", "Tarragona Cold-Chain Freight SA", "MAD", "Logistics", "EUR"),
    ("TAMM", "FI4000528041", "Tampere Forestry Machinery Oyj", "HEL", "Industrials", "EUR"),
    ("OULU", "FI4000529152", "Oulu Wireless Telemetry Oyj", "HEL", "Technology", "EUR"),
    ("TURK", "FI4000520263", "Turku Marine Propulsion Oyj", "HEL", "Industrials", "EUR"),
    ("ESPO", "FI4000521374", "Espoo Subsea Sensors Oyj", "HEL", "Technology", "EUR"),
    ("VAAS", "FI4000522485", "Vaasa Power Inverters Oyj", "HEL", "Utilities", "EUR"),
    ("KOTK", "FI4000523596", "Kotka Port Automation Oyj", "HEL", "Logistics", "EUR"),
    ("PORI", "FI4000524607", "Pori Industrial Valves Oyj", "HEL", "Industrials", "EUR"),
]
assert len(EQUITY_CATALOG) == 80

FUND_CATALOG = [
    # 12 Passive Indexers (cls=0)
    ("PI-ZRH-418", "Helvetia Core Equity Index Collective", "passive_indexer", "Switzerland", "CHF", 2006, "Swiss-Euro Broad Cap"),
    ("PI-BSL-209", "Rheinland Large-Cap Index Trust", "passive_indexer", "Switzerland", "CHF", 2009, "Swiss-Euro Broad Cap"),
    ("PI-GVA-774", "Leman Institutional Equity Tracker", "passive_indexer", "Switzerland", "CHF", 2011, "Swiss-Euro Broad Cap"),
    ("PI-FRA-512", "Mainufer Pan-European Index SICAV", "passive_indexer", "Germany", "EUR", 2008, "Euro Core Cap"),
    ("PI-LUX-831", "Moselle Passive Equity Core Fund", "passive_indexer", "Luxembourg", "EUR", 2012, "Euro Core Cap"),
    ("PI-DUB-346", "Liffey Continental Equity Index ICAV", "passive_indexer", "Ireland", "EUR", 2014, "Euro Core Cap"),
    ("PI-NYC-619", "Hudson International Developed Index", "passive_indexer", "United States", "USD", 2007, "Global Developed"),
    ("PI-BOS-905", "Charles River Europe Core Tracker", "passive_indexer", "United States", "USD", 2010, "Global Developed"),
    ("PI-ZRH-163", "Sihl Industrials & Tech Index Sleeve", "passive_indexer", "Switzerland", "CHF", 2015, "Sector Index"),
    ("PI-FRA-287", "Taunus Euro Utilities & Materials ETF", "passive_indexer", "Germany", "EUR", 2016, "Sector Index"),
    ("PI-LUX-492", "Alzette European Logistics Index Fund", "passive_indexer", "Luxembourg", "EUR", 2017, "Sector Index"),
    ("PI-NYC-738", "Battery Park Quality Europe Tracker", "passive_indexer", "United States", "USD", 2018, "Sector Index"),
    # 24 Active Institutional Funds (cls=1)
    ("AI-ZRH-104", "Gotthard Intrinsic Value Equity Fund", "active_institutional", "Switzerland", "CHF", 2004, "Swiss Active"),
    ("AI-ZRH-582", "Uetliberg Dividend Compounders", "active_institutional", "Switzerland", "CHF", 2008, "Swiss Active"),
    ("AI-BSL-319", "Dreiland Concentrated European Equity", "active_institutional", "Switzerland", "CHF", 2011, "Euro Active"),
    ("AI-GVA-847", "Mont-Blanc Quality Growth Mandate", "active_institutional", "Switzerland", "CHF", 2005, "Swiss Active"),
    ("AI-BRN-226", "Aare Institutional Mid-Cap Select", "active_institutional", "Switzerland", "CHF", 2013, "Mid-Cap Active"),
    ("AI-ZUG-691", "Baar Industrial Leaders Equity", "active_institutional", "Switzerland", "CHF", 2015, "Industrial Focus"),
    ("AI-FRA-438", "Neckar Fundamental Value SICAV", "active_institutional", "Germany", "EUR", 2007, "Euro Value"),
    ("AI-MUN-765", "Isar European Profitability Mandate", "active_institutional", "Germany", "EUR", 2010, "Euro Quality"),
    ("AI-PAR-193", "Marais Continental Core Equity", "active_institutional", "France", "EUR", 2009, "Euro Active"),
    ("AI-PAR-540", "Saint-Honore Dividend & Quality Fund", "active_institutional", "France", "EUR", 2012, "Euro Income"),
    ("AI-MIL-812", "Navigli European Industrials Fund", "active_institutional", "Italy", "EUR", 2014, "Industrial Focus"),
    ("AI-AMS-367", "Amstel Low-Volatility Core Mandate", "active_institutional", "Netherlands", "EUR", 2006, "Euro Defensive"),
    ("AI-LUX-924", "Kirchberg Pan-Euro Value Opportunities", "active_institutional", "Luxembourg", "EUR", 2011, "Euro Value"),
    ("AI-LUX-258", "Clausen European Mid-Cap Compounders", "active_institutional", "Luxembourg", "EUR", 2016, "Mid-Cap Active"),
    ("AI-VIE-603", "Danube Alpine Equities Institutional", "active_institutional", "Austria", "EUR", 2008, "DACH Focus"),
    ("AI-STO-479", "Skargard Nordic & Alpine Equity", "active_institutional", "Sweden", "EUR", 2013, "Nordic-Alpine"),
    ("AI-CPH-715", "Kattegat Defensive European Equity", "active_institutional", "Denmark", "EUR", 2015, "Euro Defensive"),
    ("AI-OSL-148", "Fjord Real-Economy Equities Fund", "active_institutional", "Norway", "EUR", 2012, "Nordic-Alpine"),
    ("AI-NYC-886", "Gramercy International Value Trust", "active_institutional", "United States", "USD", 2005, "Global Active"),
    ("AI-BOS-302", "Beacon Hill Europe Select Mandate", "active_institutional", "United States", "USD", 2009, "Global Active"),
    ("AI-CHI-574", "Dearborn Overseas Quality Equity", "active_institutional", "United States", "USD", 2011, "Global Active"),
    ("AI-SFO-931", "Embarcadero Global Industrials Fund", "active_institutional", "United States", "USD", 2014, "Global Active"),
    ("AI-TOR-416", "Bay Street Continental Equity Pool", "active_institutional", "Canada", "USD", 2010, "Global Active"),
    ("AI-ZRH-659", "Bellevue Swiss-European Balance Sleeve", "active_institutional", "Switzerland", "CHF", 2017, "DACH Focus"),
    # 12 Quant-Arbitrage Funds (cls=2)
    ("QA-ZRH-311", "Paradeplatz Systematic Value Arbitrage", "quant_arbitrage", "Switzerland", "CHF", 2014, "Systematic Arb"),
    ("QA-ZRH-784", "Enge Statistical Dispersion Sleeve", "quant_arbitrage", "Switzerland", "CHF", 2016, "Systematic Arb"),
    ("QA-GVA-205", "Rhone Quantitative Contrarian Fund", "quant_arbitrage", "Switzerland", "CHF", 2015, "Systematic Arb"),
    ("QA-FRA-649", "Eschborn Cross-Sectional Factor Pool", "quant_arbitrage", "Germany", "EUR", 2013, "Systematic Arb"),
    ("QA-AMS-917", "Zuidas Liquidity Provision Mandate", "quant_arbitrage", "Netherlands", "EUR", 2012, "Systematic Arb"),
    ("QA-PAR-452", "Opera Systematic Mean-Reversion LP", "quant_arbitrage", "France", "EUR", 2017, "Systematic Arb"),
    ("QA-LUX-138", "Belair Multi-Factor Equity Arbitrage", "quant_arbitrage", "Luxembourg", "EUR", 2016, "Systematic Arb"),
    ("QA-DUB-583", "Docklands Quantitative Europe Fund", "quant_arbitrage", "Ireland", "EUR", 2018, "Systematic Arb"),
    ("QA-NYC-826", "Midtown Systematic Continental LP", "quant_arbitrage", "United States", "USD", 2011, "Systematic Arb"),
    ("QA-NYC-274", "Bryant Quantitative Dispersion Trust", "quant_arbitrage", "United States", "USD", 2015, "Systematic Arb"),
    ("QA-BOS-690", "Back Bay Statistical Equity Fund", "quant_arbitrage", "United States", "USD", 2017, "Systematic Arb"),
    ("QA-CHI-409", "Wacker Drive European Alpha Pool", "quant_arbitrage", "United States", "USD", 2014, "Systematic Arb"),
    # 1 Custodial Residual Float (cls=3)
    ("CR-ZRH-990", "SIX-Euroclear Custodial Residual Free-Float", "custodial_residual", "Switzerland", "CHF", 2000, "Market Free-Float"),
]
assert len(FUND_CATALOG) == 49

SLEEVE_CATALOG = [
    ("CH-EQ-CORE", "Swiss Large-Cap Core Equity"),
    ("EU-EQ-QUAL", "Eurozone Quality Factor Equity"),
    ("EU-EQ-VALU", "Continental Value Equity"),
    ("NO-EQ-MID", "Nordic & Alpine Mid-Cap Equity"),
    ("CH-IG-CORP", "Swiss Investment-Grade Corporate Credit"),
    ("EU-IG-CORP", "Eurozone Senior Investment-Grade Credit"),
    ("EU-HY-SHORT", "European Short-Duration High Yield"),
    ("GL-CV-BOND", "Global Investment-Grade Convertibles"),
    ("CH-INF-LNK", "Swiss & Euro Inflation-Linked Bonds"),
    ("EU-INF-DEB", "European Core Infrastructure Debt"),
    ("GL-EQ-MINV", "Global Developed Minimum-Volatility Equity"),
    ("EU-RE-LIST", "Listed European Real Estate Securities"),
    ("CH-COV-BND", "Swiss Pfandbrief & Covered Bonds"),
    ("GL-EM-HARD", "Hard-Currency Sovereign Credit"),
]
assert len(SLEEVE_CATALOG) == 14

REGIME_NAMES = {
    0: "Normal",
    1: "Policy_Auction",
    2: "Earnings_Peak",
    3: "Macro_CPI_QuarterEnd",
}

QUARTERS_S1 = [
    ("2023-Q1", "2023-03-31"), ("2023-Q2", "2023-06-30"), ("2023-Q3", "2023-09-29"), ("2023-Q4", "2023-12-29"),
    ("2024-Q1", "2024-03-28"), ("2024-Q2", "2024-06-28"), ("2024-Q3", "2024-09-30"), ("2024-Q4", "2024-12-30"),
    ("2025-Q1", "2025-03-31"), ("2025-Q2", "2025-06-30"), ("2025-Q3", "2025-09-30"), ("2025-Q4", "2025-12-30"),
    ("2026-Q1", "2026-03-31"), ("2026-Q2", "2026-06-30"), ("2026-Q3", "2026-09-30"), ("2026-Q4", "2026-12-30"),
]

# Realistic Swiss/Euro quarterly FX rates to CHF (1 EUR -> CHF, 1 USD -> CHF)
FX_EUR_CHF = [
    0.9924, 0.9768, 0.9675, 0.9289, 0.9732, 0.9628, 0.9415, 0.9384,
    0.9541, 0.9472, 0.9368, 0.9312, 0.9426, 0.9390, 0.9345, 0.9378,
]
FX_USD_CHF = [
    0.9154, 0.8952, 0.9148, 0.8414, 0.9016, 0.8988, 0.8456, 0.9042,
    0.8835, 0.8712, 0.8640, 0.8794, 0.8742, 0.8685, 0.8619, 0.8698,
]


def _quarter_label_and_end(q_idx, start_year=1981):
    """Map 0-based quarter index (0 = 1981-Q1 .. 183 = 2026-Q4) to (YYYY-QN, YYYY-MM-DD)."""
    yr = start_year + (q_idx // 4)
    q = (q_idx % 4) + 1
    end_md = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[q]
    return f"{yr}-Q{q}", f"{yr}-{end_md}"


def _nonseq_id(prefix, seed_key, length=7):
    """Deterministic, non-sequential realistic institutional record identifier."""
    h = hashlib.sha256(seed_key.encode("utf-8")).hexdigest().upper()
    return f"{prefix}-{h[:length]}"


def _generate_trading_calendar(n_active=2000):
    """Generate 2,043 chronological weekday dates spanning 2019-01-17 through 2026-12-30:
    2,000 OPEN joint Zurich/Eurozone trading days plus 43 authentic cross-border settlement
    holidays (Jan 2 Berchtoldstag, May 1 Labor Day, Ascension, Whit Monday, Aug 1 Swiss National
    Day, Dec 24 Christmas Eve, Dec 31 New Year's Eve), excluding joint global closures (Jan 1,
    Good Friday, Easter Monday, Dec 25, Dec 26)."""
    easters = {
        2019: dt.date(2019, 4, 21), 2020: dt.date(2020, 4, 12), 2021: dt.date(2021, 4, 4),
        2022: dt.date(2022, 4, 17), 2023: dt.date(2023, 4, 9), 2024: dt.date(2024, 3, 31),
        2025: dt.date(2025, 4, 20), 2026: dt.date(2026, 4, 5),
    }
    both_closed, zurich_hol, target2_hol = set(), set(), set()
    for yr, eas in easters.items():
        for d in (dt.date(yr, 1, 1), eas - dt.timedelta(days=2), eas + dt.timedelta(days=1),
                  dt.date(yr, 12, 25), dt.date(yr, 12, 26)):
            both_closed.add(d)
        for d in (dt.date(yr, 1, 2), eas + dt.timedelta(days=39), eas + dt.timedelta(days=50),
                  dt.date(yr, 8, 1), dt.date(yr, 12, 24), dt.date(yr, 12, 31)):
            if d.weekday() < 5:
                zurich_hol.add(d)
        d_may = dt.date(yr, 5, 1)
        if d_may.weekday() < 5:
            target2_hol.add(d_may)

    cur = dt.date(2026, 12, 30)
    rev_rows = []
    open_seen = 0
    while open_seen < n_active:
        if cur.weekday() < 5 and cur not in both_closed:
            if cur in zurich_hol:
                rev_rows.append((cur.isoformat(), "ZURICH_HOLIDAY"))
            elif cur in target2_hol:
                rev_rows.append((cur.isoformat(), "TARGET2_HOLIDAY"))
            else:
                rev_rows.append((cur.isoformat(), "OPEN"))
                open_seen += 1
        cur -= dt.timedelta(days=1)

    rev_rows.reverse()
    rows = []
    active_counter = 0
    for d_str, status in rev_rows:
        if status == "OPEN":
            rows.append((d_str, status, active_counter))
            active_counter += 1
        else:
            rows.append((d_str, status, None))
    assert active_counter == n_active, f"Expected {n_active} active days, got {active_counter}"
    return rows


# =============================================================================
# STREAM 1 PACK FILES
# =============================================================================
def build_stream1_files(target_dir, d1):
    """Write institutional_holdings_2023_2026.csv, mandate_charters_registry.sqlite,
    and equity_reallocation_baskets_2027.json from exact core.py Stream 1 arrays."""
    rng = np.random.default_rng(202751)
    I, N, T = d1["I"], d1["N"], d1["T"]
    cls = d1["cls"]

    # Deterministic base share counts per stock (millions) and realistic mid-2024 splits (2024-Q3 = t >= 6)
    base_shares_m = rng.uniform(22.0, 210.0, size=N)
    split_stocks = set(int(x) for x in rng.choice(N, size=14, replace=False))
    split_mult_map = {n: (3.0 if (n % 3 == 0) else 2.0) for n in split_stocks}

    # --- 1. mandate_charters_registry.sqlite ---
    db_path = os.path.join(target_dir, "mandate_charters_registry.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE fund_master (
            fund_id TEXT PRIMARY KEY,
            fund_name TEXT NOT NULL,
            investor_class TEXT NOT NULL,
            domicile TEXT NOT NULL,
            reporting_currency TEXT NOT NULL,
            charter_inception_year INTEGER NOT NULL,
            benchmark_family TEXT NOT NULL
        );
        CREATE TABLE stock_master (
            stock_id TEXT PRIMARY KEY,
            ticker TEXT UNIQUE NOT NULL,
            isin TEXT UNIQUE NOT NULL,
            issuer_name TEXT NOT NULL,
            primary_exchange TEXT NOT NULL,
            sector TEXT NOT NULL,
            listing_currency TEXT NOT NULL
        );
        CREATE TABLE quarterly_fx_rates (
            quarter TEXT NOT NULL,
            quarter_end_date TEXT NOT NULL,
            currency TEXT NOT NULL,
            fx_to_chf REAL NOT NULL,
            PRIMARY KEY (quarter, currency)
        );
        CREATE TABLE fund_aum_flows (
            fund_id TEXT NOT NULL,
            quarter TEXT NOT NULL,
            quarter_end_date TEXT NOT NULL,
            aum_chf_m REAL NOT NULL,
            net_client_flow_chf_m REAL NOT NULL,
            outside_asset_share REAL NOT NULL,
            pull_date TEXT NOT NULL,
            PRIMARY KEY (fund_id, quarter)
        );
        CREATE TABLE mandate_eligibility (
            fund_id TEXT NOT NULL,
            quarter TEXT NOT NULL,
            ticker TEXT NOT NULL,
            is_eligible INTEGER NOT NULL,
            PRIMARY KEY (fund_id, quarter, ticker)
        );
    """)

    cur.executemany(
        "INSERT INTO fund_master VALUES (?, ?, ?, ?, ?, ?, ?)",
        FUND_CATALOG,
    )
    stock_rows = []
    for n, (tkr, isin, name, exch, sec, lcur) in enumerate(EQUITY_CATALOG):
        sid = _nonseq_id("EQ", f"stock-{n}-{tkr}", 6)
        stock_rows.append((sid, tkr, isin, name, exch, sec, lcur))
    cur.executemany("INSERT INTO stock_master VALUES (?, ?, ?, ?, ?, ?, ?)", stock_rows)

    fx_rows = []
    fx_lookup = {}
    for t, (qtr, qend) in enumerate(QUARTERS_S1):
        for ccy, rate in (("CHF", 1.0), ("EUR", FX_EUR_CHF[t]), ("USD", FX_USD_CHF[t])):
            fx_rows.append((qtr, qend, ccy, rate))
            fx_lookup[(qtr, ccy)] = rate
    cur.executemany("INSERT INTO quarterly_fx_rates VALUES (?, ?, ?, ?)", fx_rows)

    aum_rows = []
    for i in range(I):
        fid = FUND_CATALOG[i][0]
        for t, (qtr, qend) in enumerate(QUARTERS_S1):
            aum_rows.append((
                fid, qtr, qend,
                round(float(d1["A"][i, t]), 6),
                round(float(d1["flows"][i, t]), 6),
                round(float(d1["w0"][i, t]), 8),
                "2026-12-31",
            ))
    cur.executemany("INSERT INTO fund_aum_flows VALUES (?, ?, ?, ?, ?, ?, ?)", aum_rows)

    elig_rows = []
    for t, (qtr, _) in enumerate(QUARTERS_S1):
        for i in range(I):
            fid = FUND_CATALOG[i][0]
            for n in range(N):
                if d1["elig"][i, n, t]:
                    elig_rows.append((fid, qtr, EQUITY_CATALOG[n][0], 1))
    cur.executemany("INSERT INTO mandate_eligibility VALUES (?, ?, ?, ?)", elig_rows)
    cur.execute("CREATE INDEX idx_elig_qtr ON mandate_eligibility(quarter, ticker)")
    cur.execute("CREATE INDEX idx_aum_qtr ON fund_aum_flows(quarter, fund_id)")
    conn.commit()
    conn.close()

    # --- 2. institutional_holdings_2023_2026.csv ---
    csv_path = os.path.join(target_dir, "institutional_holdings_2023_2026.csv")
    # Shuffle row order deterministically so rows are not alphabetically or sequentially ordered
    row_keys = []
    for t in range(T):
        for i in range(I):
            for n in range(N):
                if d1["elig"][i, n, t]:
                    row_keys.append((t, i, n))
    perm = rng.permutation(len(row_keys))

    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "record_id", "quarter", "quarter_end_date", "fund_id", "ticker", "isin",
            "reporting_currency", "shares_held", "price_local", "split_adjustment_factor",
            "shares_outstanding_m", "outside_asset_share",
            "book_to_market", "operating_profitability", "dividend_yield", "realized_vol",
            "pull_date",
        ])
        for idx_p in perm:
            t, i, n = row_keys[int(idx_p)]
            qtr, qend = QUARTERS_S1[t]
            fid = FUND_CATALOG[i][0]
            ccy = FUND_CATALOG[i][4]
            fx = fx_lookup[(qtr, ccy)]
            tkr, isin = EQUITY_CATALOG[n][0], EQUITY_CATALOG[n][1]

            s_fac = split_mult_map[n] if (n in split_mult_map and t >= 6) else 1.0
            sh_out_m = base_shares_m[n] * s_fac
            me_chf_m = math.exp(float(d1["me"][n, t]))
            price_chf = me_chf_m / sh_out_m
            price_local = price_chf / fx

            hold_chf_m = float(d1["A"][i, t] * d1["W"][i, n, t])
            shares_held = (hold_chf_m * 1e6) / price_chf
            rec_id = _nonseq_id("HLD", f"{qtr}|{fid}|{tkr}", 8)

            w.writerow([
                rec_id, qtr, qend, fid, tkr, isin, ccy,
                f"{shares_held:.4f}",
                f"{price_local:.6f}",
                f"{s_fac:.1f}",
                f"{sh_out_m:.6f}",
                f"{float(d1['w0'][i, t]):.8f}",
                f"{0.85 + 0.20 * float(d1['X'][n, t, 0]):.6f}",
                f"{0.12 + 0.045 * float(d1['X'][n, t, 1]):.6f}",
                f"{2.90 + 0.85 * float(d1['X'][n, t, 2]):.6f}",
                f"{24.5 + 5.00 * float(d1['X'][n, t, 3]):.6f}",
                "2026-12-31",
            ])

    # --- 3. equity_reallocation_baskets_2027.json ---
    basket_path = os.path.join(target_dir, "equity_reallocation_baskets_2027.json")
    mandate_list = []
    for code, p in core.MANDATES.items():
        mandate_list.append({
            "mandate_code": code,
            "mandate_name": MANDATE_DISPLAY[code],
            "mu_pub_bps_yr": p["mu_pub"],
            "q_pub_chf_m": p["Q_pub"],
            "w_pe": p["w_pe"],
            "d_rate": p["d_rate"],
            "rc_base_pct_nav": p["rc_base"],
            "fee_bps_yr": p["fee"],
        })
    basket_weights = []
    for n, (tkr, isin, name, exch, sec, lcur) in enumerate(EQUITY_CATALOG):
        basket_weights.append({
            "ticker": tkr,
            "isin": isin,
            "issuer_name": name,
            "sector": sec,
            "target_weight": round(float(d1["v_2027"][n]), 10),
        })
    # Adjust exact last weight for 1.0000000000 sum
    w_diff = 1.0 - sum(x["target_weight"] for x in basket_weights)
    basket_weights[-1]["target_weight"] = round(basket_weights[-1]["target_weight"] + w_diff, 10)

    payload = {
        "organization": ORG,
        "as_of": AS_OF,
        "valuation_currency": "CHF",
        "strategic_cycle": "2027-2031",
        "strategic_horizon_years": core.H_YEARS,
        "reference_holdings_quarter": "2026-Q4",
        "candidate_mandates": mandate_list,
        "target_reallocation_basket_2027": basket_weights,
    }
    with open(basket_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    return len(row_keys)


# =============================================================================
# STREAM 2 PACK FILES
# =============================================================================
def build_stream2_files(target_dir, d2):
    """Write daily_cross_asset_returns_2019_2026.csv, central_bank_and_earnings_calendar.tsv,
    and stress_capital_framework_2027.json from exact core.py Stream 2 arrays."""
    cal_rows = _generate_trading_calendar(n_active=d2["T"])
    rng = np.random.default_rng(202752)

    # --- 1. daily_cross_asset_returns_2019_2026.csv ---
    csv_path = os.path.join(target_dir, "daily_cross_asset_returns_2019_2026.csv")
    n_csv_rows = 0
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "obs_id", "trade_date", "sleeve_code", "sleeve_name",
            "trading_day_status", "sleeve_return_pct",
            "sovereign_10y_yield_change", "yield_quote_unit",
            "global_macro_factor", "pull_date",
        ])
        for date_str, status, act_idx in cal_rows:
            # Authentic feed unit transition on 2022-01-03: pre-2022 quoted in bps, 2022+ in pct_pts
            unit = "bps" if date_str < "2022-01-03" else "pct_pts"
            # Permute sleeve order slightly per date so ordering is not rigidly alphabetical
            s_order = rng.permutation(d2["S_sleeves"])
            for s in s_order:
                s = int(s)
                scode, sname = SLEEVE_CATALOG[s]
                oid = _nonseq_id("MKT", f"{date_str}|{scode}", 10)
                if status != "OPEN":
                    w.writerow([oid, date_str, scode, sname, status, "", "", unit, "", "2026-12-31"])
                else:
                    y1_val = float(d2["y1"][act_idx])
                    y1_out = y1_val * 100.0 if unit == "bps" else y1_val
                    r_val = float(d2["r_sleeves"][act_idx, s])
                    c_val = float(d2["c_macro"][act_idx])
                    w.writerow([
                        oid, date_str, scode, sname, status,
                        f"{r_val:.6f}", f"{y1_out:.6f}", unit, f"{c_val:.6f}", "2026-12-31",
                    ])
                n_csv_rows += 1

    # --- 2. central_bank_and_earnings_calendar.tsv ---
    tsv_path = os.path.join(target_dir, "central_bank_and_earnings_calendar.tsv")
    cat_map = {
        0: "Regular_Session",
        1: "SNB_ECB_Decision_or_Confederation_Auction",
        2: "European_Corporate_Earnings_Window",
        3: "Inflation_Print_or_Quarter_End_Rebalance",
    }
    with open(tsv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["trade_date", "trading_day_status", "calendar_regime", "event_category", "pull_date"])
        for date_str, status, act_idx in cal_rows:
            if status != "OPEN":
                w.writerow([date_str, status, "Non_Trading_Holiday", "Exchange_or_Settlement_Closure", "2026-12-30"])
            else:
                reg = int(d2["regime"][act_idx])
                w.writerow([date_str, status, REGIME_NAMES[reg], cat_map[reg], "2026-12-30"])

    # --- 3. stress_capital_framework_2027.json ---
    json_path = os.path.join(target_dir, "stress_capital_framework_2027.json")
    sleeve_wts = []
    for s, (scode, sname) in enumerate(SLEEVE_CATALOG):
        sleeve_wts.append({
            "sleeve_code": scode,
            "sleeve_name": sname,
            "composite_weight": round(float(d2["w_s"][s]), 10),
        })
    w_diff = 1.0 - sum(x["composite_weight"] for x in sleeve_wts)
    sleeve_wts[-1]["composite_weight"] = round(sleeve_wts[-1]["composite_weight"] + w_diff, 10)

    fw_payload = {
        "organization": ORG,
        "as_of": AS_OF,
        "framework_id": "LVC-RISK-2027-SC",
        "stress_horizon_trading_days": 21,
        "confidence_level": 0.99,
        "normal_quantile_z99": 2.326347874,
        "reference_stress_regime": "Policy_Auction",
        "yield_feed_unit_cutover_date": "2022-01-03",
        "pre_cutover_yield_unit": "bps",
        "post_cutover_yield_unit": "pct_pts",
        "sub_sleeve_composite_weights": sleeve_wts,
        "mandate_baseline_stress_capital_pct_nav": {
            code: {"mandate_name": MANDATE_DISPLAY[code], "rc_base_pct_nav": p["rc_base"], "d_rate_multiplier": p["d_rate"]}
            for code, p in core.MANDATES.items()
        },
    }
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(fw_payload, fh, indent=2)
    return n_csv_rows


# =============================================================================
# STREAM 3 PACK FILES
# =============================================================================
def build_stream3_files(target_dir, d3):
    """Write private_buyout_cashflows_1981_2025.xlsx (scrubbed via postprocess.normalize_ooxml),
    public_benchmark_total_returns.ndjson, private_mandate_terms_2027.json, and
    fund_administrator_audit_log.txt from exact core.py Stream 3 arrays."""
    rng = np.random.default_rng(202753)
    N_f, T_q = d3["N_f"], d3["T_q"]

    # Realistic varied CHF committed capital per fund (independent of performance; 32M to 118M)
    commit_chf_m = np.round(rng.uniform(32.0, 118.0, size=N_f), 2)

    gp_catalog = [
        ("Helvetic Capital", "DACH", "DACH Control Buyout"),
        ("Aare Equity Partners", "DACH", "Upper-Mid Industrial"),
        ("Badenia Buyout", "DACH", "DACH Control Buyout"),
        ("Rheinische Industriekapital", "DACH", "Upper-Mid Industrial"),
        ("Leman Mid-Market", "Benelux-France", "Core Mid-Market"),
        ("Nordsee Private Capital", "Nordics", "Cross-Border Carveout"),
        ("Alpenland Growth Buyout", "DACH", "Core Mid-Market"),
        ("Voralpen Partners", "DACH", "Upper-Mid Industrial"),
        ("Mainz Industrial Equity", "DACH", "Upper-Mid Industrial"),
        ("Brabant Control Buyout", "Benelux-France", "European Services Buyout"),
        ("Lombardia Industrial Capital", "Pan-European", "Upper-Mid Industrial"),
        ("Skandia Mid-Cap", "Nordics", "Core Mid-Market"),
        ("Sihl Private Equity", "DACH", "DACH Control Buyout"),
        ("Taunus Control Partners", "DACH", "Cross-Border Carveout"),
        ("Jura Industrial Buyout", "Benelux-France", "Upper-Mid Industrial"),
        ("Zug Mid-Market Capital", "DACH", "Core Mid-Market"),
    ]
    romans = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]

    fund_meta = []
    key_map = []
    n_legacy_funds = 0
    for i in range(N_f):
        v_qtr, _ = _quarter_label_and_end(int(d3["vintages"][i]))
        e_qtr, _ = _quarter_label_and_end(int(d3["fund_exit_q"][i]))
        v_yr = int(v_qtr[:4])
        fcode = _nonseq_id("PEF", f"buyout-fund-{i}-{v_qtr}", 6)
        has_pre = (v_qtr < "2008-Q1")
        has_post = (e_qtr >= "2008-Q1")
        leg_key = _nonseq_id("OLDADM", f"legacy-{i}", 6) if has_pre else ""
        cur_key = _nonseq_id("NAVADM", f"modern-{i}", 6) if has_post else ""
        if has_pre:
            n_legacy_funds += 1
        stem, reg_tag, foc_tag = gp_catalog[i % len(gp_catalog)]
        series_num = romans[(i // len(gp_catalog)) % len(romans)]
        fname = f"{stem} {series_num} LP"
        fund_meta.append({
            "idx": i,
            "fund_code": fcode,
            "fund_name": fname,
            "legacy_admin_key": leg_key,
            "current_admin_key": cur_key,
            "vintage_year": v_yr,
            "vintage_quarter": v_qtr,
            "exit_quarter": e_qtr,
            "strategy_focus": foc_tag,
            "region": reg_tag,
            "committed_capital_chf_m": float(commit_chf_m[i]),
        })
        if has_pre and has_post:
            cut_lbl, trans_lbl = "2008-Q1", "Legacy HelvetiaFundAdmin -> Zurich Private Markets Custody"
        elif has_pre:
            cut_lbl, trans_lbl = "Pre-2008 Archive", "Settled under Legacy HelvetiaFundAdmin (Archived)"
        else:
            cut_lbl, trans_lbl = "Post-Cutover", "Originated on Zurich Private Markets Custody"
        key_map.append((leg_key, cur_key, fcode, cut_lbl, trans_lbl))

    # --- 1. private_buyout_cashflows_1981_2025.xlsx ---
    wb = openpyxl.Workbook()
    ws_cf = wb.active
    ws_cf.title = "Cashflow_Ledger"
    ws_nav = wb.create_sheet("Quarterly_NAV_Reports")
    ws_meta = wb.create_sheet("Fund_Metadata")
    ws_map = wb.create_sheet("Admin_Key_Map")

    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="D9E2EC")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_header(ws, headers, widths):
        ws.append(headers)
        for col_idx, width in enumerate(widths, 1):
            c = ws.cell(row=1, column=col_idx)
            c.fill = hdr_fill
            c.font = hdr_font
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = border_cell
            ws.column_dimensions[get_column_letter(col_idx)].width = width
        ws.freeze_panes = "A2"

    _style_header(
        ws_cf,
        ["ledger_ref", "admin_fund_key", "quarter", "quarter_end_date", "cashflow_type",
         "gross_amount_chf_m", "carried_interest_withheld_chf_m", "net_amount_chf_m", "currency"],
        [16, 16, 11, 14, 15, 19, 25, 18, 10],
    )
    _style_header(
        ws_nav,
        ["nav_ref", "admin_fund_key", "quarter", "quarter_end_date", "reported_nav_chf_m", "appraisal_status", "currency"],
        [16, 16, 11, 14, 19, 18, 10],
    )
    _style_header(
        ws_meta,
        ["fund_code", "fund_name", "vintage_year", "vintage_quarter", "exit_quarter",
         "strategy_focus", "region", "committed_capital_chf_m", "liquidation_status"],
        [14, 34, 13, 15, 14, 24, 16, 22, 18],
    )
    _style_header(
        ws_map,
        ["legacy_admin_key", "current_admin_key", "fund_code", "cutover_quarter", "administrator_transition"],
        [18, 18, 14, 15, 48],
    )

    # Shuffle fund presentation order so tables are not sorted alphabetically/sequentially
    f_perm = rng.permutation(N_f)
    for idx_i in f_perm:
        m = fund_meta[int(idx_i)]
        ws_meta.append([
            m["fund_code"], m["fund_name"], m["vintage_year"], m["vintage_quarter"],
            m["exit_quarter"], m["strategy_focus"], m["region"],
            m["committed_capital_chf_m"], "LIQUIDATED",
        ])
        km = key_map[int(idx_i)]
        ws_map.append(list(km))

    tot_calls_chf = 0.0
    tot_net_dists_chf = 0.0
    tot_carry_chf = 0.0
    n_cf_rows = 0
    n_nav_rows = 0

    for i in range(N_f):
        m = fund_meta[i]
        C_i = m["committed_capital_chf_m"]
        t0, te = int(d3["vintages"][i]), int(d3["fund_exit_q"][i])
        tvpi_i = float(d3["dists"][i].sum() / d3["calls"][i].sum())
        # Authentic carried interest withheld on profitable distributions (gross - carry = exact net!)
        carry_rate = 0.16 if tvpi_i > 1.35 else (0.09 if tvpi_i > 1.05 else 0.0)
        for q in range(t0, te + 1):
            qtr, qend = _quarter_label_and_end(q)
            adm_key = m["legacy_admin_key"] if qtr < "2008-Q1" else m["current_admin_key"]
            c_val = float(d3["calls"][i, q])
            d_val = float(d3["dists"][i, q])
            nav_val = float(d3["navs"][i, q])
            if c_val > 0.0:
                amt = round(c_val * C_i, 8)
                tot_calls_chf += amt
                ws_cf.append([
                    _nonseq_id("CFC", f"{m['fund_code']}|{qtr}|C", 8),
                    adm_key, qtr, qend, "CAPITAL_CALL", amt, 0.0, amt, "CHF",
                ])
                n_cf_rows += 1
            if d_val > 0.0:
                net_amt = round(d_val * C_i, 8)
                carry_amt = round(net_amt * (carry_rate / max(1.0 - carry_rate, 0.5)), 8) if carry_rate > 0 else 0.0
                gross_amt = round(net_amt + carry_amt, 8)
                tot_net_dists_chf += net_amt
                tot_carry_chf += carry_amt
                ws_cf.append([
                    _nonseq_id("CFD", f"{m['fund_code']}|{qtr}|D", 8),
                    adm_key, qtr, qend, "DISTRIBUTION", gross_amt, carry_amt, net_amt, "CHF",
                ])
                n_cf_rows += 1
            status_nav = "FINAL_LIQUIDATION" if q == te else "QUARTERLY_APPRAISAL"
            ws_nav.append([
                _nonseq_id("NAV", f"{m['fund_code']}|{qtr}", 8),
                adm_key, qtr, qend, round(nav_val * C_i, 8), status_nav, "CHF",
            ])
            n_nav_rows += 1

    # Apply clean number formats on numeric columns
    for row in ws_cf.iter_rows(min_row=2, max_row=ws_cf.max_row):
        for ci in (6, 7, 8):
            row[ci - 1].number_format = "#,##0.0000"
    for row in ws_nav.iter_rows(min_row=2, max_row=ws_nav.max_row):
        row[4].number_format = "#,##0.0000"
    for row in ws_meta.iter_rows(min_row=2, max_row=ws_meta.max_row):
        row[7].number_format = "#,##0.00"

    xlsx_path = os.path.join(target_dir, "private_buyout_cashflows_1981_2025.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Gabriele Fischer",
        last_by="Gabriele Fischer",
        created="2026-12-23T08:41:15Z",
        modified="2026-12-28T16:14:52Z",
        title="Limmat Vorsorge Cooperative - Settled Private Buyout Cashflows and Appraisals (1981-2025)",
        excel=True,
        company=ORG,
    )

    # --- 2. public_benchmark_total_returns.ndjson ---
    ndjson_path = os.path.join(target_dir, "public_benchmark_total_returns.ndjson")
    with open(ndjson_path, "w", encoding="utf-8") as fh:
        for q in range(T_q):
            qtr, qend = _quarter_label_and_end(q)
            rm = float(d3["Rm"][q])
            rf = float(d3["Rf"][q])
            rec = {
                "quarter": qtr,
                "quarter_end_date": qend,
                "gross_return_mkt": round(rm, 10),
                "gross_return_rf": round(rf, 10),
                "gross_return_lev15x": round(1.5 * rm - 0.5 * rf, 10),
                "gross_return_bal5050": round(0.5 * rm + 0.5 * rf, 10),
                "log_return_mkt": round(float(d3["log_Rm"][q]), 10),
                "log_return_rf": round(float(d3["rf_q"][q]), 10),
            }
            fh.write(json.dumps(rec) + "\n")

    # --- 3. private_mandate_terms_2027.json ---
    terms_path = os.path.join(target_dir, "private_mandate_terms_2027.json")
    terms_payload = {
        "organization": ORG,
        "as_of": AS_OF,
        "effective_date": "2027-01-01",
        "mandate_cycle": "2027-2031",
        "asset_class": "European and Global Private Buyout",
        "historical_management_fee_bps_yr": 200.0,
        "mandate_2027_management_fee_bps_yr": 160.0,
        "negotiated_2027_fee_rebate_bps_yr": 40.0,
        "carried_interest_tier_pct": 20.0,
        "preferred_return_hurdle_pct": 8.0,
        "cashflow_reporting_basis": "Net of carried interest withheld; quarter-end booking",
        "pooling_convention": "Equal-committed-capital standardized across settled funds",
    }
    with open(terms_path, "w", encoding="utf-8") as fh:
        json.dump(terms_payload, fh, indent=2)

    # --- 4. fund_administrator_audit_log.txt ---
    log_path = os.path.join(target_dir, "fund_administrator_audit_log.txt")
    log_lines = [
        "ZURICH PRIVATE MARKETS CUSTODY & ADMINISTRATION - LIQUIDATION CLOSURE LOG",
        "Client: Limmat Vorsorge Cooperative (Zurich) | Portfolio: Settled Buyout Program (1981-2020 Vintages)",
        "Sign-off Officer: Gabriele Fischer, Head of Private Markets Operations",
        "Audit Cutoff Date: 2026-12-29 17:30:00 CET | Reporting Currency: CHF (Millions)",
        "-" * 88,
        "[2026-12-29 16:04:12] INIT   Reconciliation run LVC-PM-2026Q4 started against Cashflow_Ledger.",
        f"[2026-12-29 16:05:44] MAP    Verified {n_legacy_funds} / {n_legacy_funds} pre-2008-Q1 legacy administrator keys mapped 1-to-1",
        "                              via Admin_Key_Map across all 320 settled funds. Zero orphan entries.",
        f"[2026-12-29 16:08:19] LEDGER Total cash-flow postings checked: {n_cf_rows:,d} rows across 320 funds.",
        f"[2026-12-29 16:09:03] CALLS  Cumulative capital calls reconciled: CHF {tot_calls_chf:,.3f}M (0 breaks).",
        f"[2026-12-29 16:10:27] DISTS  Cumulative net-of-carry distributions: CHF {tot_net_dists_chf:,.3f}M.",
        f"[2026-12-29 16:10:41] CARRY  Carried interest withheld at distribution notices: CHF {tot_carry_chf:,.3f}M.",
        f"[2026-12-29 16:12:55] NAV    Quarterly appraisal table checked: {n_nav_rows:,d} rows. Open residual NAV",
        "                              as of 2025-Q4 and 2026-Q4 equals CHF 0.000M across all 320 funds.",
        "[2026-12-29 16:15:08] STATUS ALL 320 BUYOUT FUNDS CONFIRMED 100% LIQUIDATED AND CASH-SETTLED.",
        "[2026-12-29 16:15:22] CLOSE  Sign-off hash archived. Approved for 2027 Strategic Restructuring review.",
    ]
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")
    return n_cf_rows, n_nav_rows, commit_chf_m


# =============================================================================
# FOUR AUTHENTIC UNLABELLED SWISS PENSION DISTRACTORS
# =============================================================================
def build_distractor_files(target_dir):
    """Build 4 authentic, unlabelled out-of-scope Swiss pension files (XML, JSON, TSV, CSV).
    None mentions candidate mandates or ranks options (zero Gate G conflict)."""
    rng = np.random.default_rng(202760)

    # 1. bvg_actuarial_solvency_filings_2024_2025.xml
    xml_path = os.path.join(target_dir, "bvg_actuarial_solvency_filings_2024_2025.xml")
    root = ET.Element("BVGActuarialSolvencyFiling", attrib={"canton": "ZH", "currency": "CHF_millions", "as_of": "2026-12-19"})
    org_el = ET.SubElement(root, "Institution")
    ET.SubElement(org_el, "Name").text = ORG
    ET.SubElement(org_el, "RegistrationNumber").text = "ZH-BVG-04182"
    ET.SubElement(org_el, "MortalityTable").text = "BVG2020_Generational"
    ET.SubElement(org_el, "TechnicalInterestRatePct").text = "1.75"
    for yr, dg, act_n, pen_n, liab, resv in [
        ("2024", "113.4", "48215", "19402", "15840.2", "2122.6"),
        ("2025", "115.8", "49108", "19864", "16025.7", "2532.1"),
    ]:
        f_el = ET.SubElement(root, "AnnualReturn", attrib={"fiscal_year": yr})
        ET.SubElement(f_el, "StatutoryCoverageRatioPct").text = dg
        ET.SubElement(f_el, "ActiveInsuredMembers").text = act_n
        ET.SubElement(f_el, "PensionBeneficiaries").text = pen_n
        ET.SubElement(f_el, "ActuarialPensionObligations").text = liab
        ET.SubElement(f_el, "ValueFluctuationReserve").text = resv
        ET.SubElement(f_el, "SupervisoryStatus").text = "Compliant_Art44_BVV2"
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(xml_path, encoding="utf-8", xml_declaration=True)

    # 2. swiss_real_estate_appraisal_index_2026.json
    re_path = os.path.join(target_dir, "swiss_real_estate_appraisal_index_2026.json")
    cantons = ["Zurich", "Geneva", "Basel-Stadt", "Bern", "Vaud"]
    re_series = []
    for yr in range(2022, 2027):
        for q in range(1, 5):
            qtr = f"{yr}-Q{q}"
            for c_idx, ctn in enumerate(cantons):
                cap_r = round(float(2.85 + 0.14 * c_idx + 0.06 * (yr - 2022) + rng.normal(0.0, 0.04)), 3)
                comm_spread = float(0.56 + 0.04 * c_idx + rng.normal(0.0, 0.055))
                vac = round(float(1.45 + 0.25 * c_idx + rng.normal(0.0, 0.09)), 2)
                re_series.append({
                    "quarter": qtr,
                    "canton": ctn,
                    "residential_cap_rate_pct": cap_r,
                    "commercial_cap_rate_pct": round(cap_r + max(0.38, comm_spread), 3),
                    "vacancy_rate_pct": max(0.35, vac),
                    "appraisal_index_base100": round(float(100.0 + 2.8 * (yr - 2022) + 0.55 * q + rng.normal(0.0, 0.45)), 2),
                })
    with open(re_path, "w", encoding="utf-8") as fh:
        json.dump({
            "organization": ORG,
            "as_of": "2026-12-22",
            "scope": "Direct Swiss Real Estate Appraisal Monitor (Non-Securities Portfolio)",
            "valuation_standard": "SIA_DCF_Cantonal",
            "observations": re_series,
        }, fh, indent=2)

    # 3. chf_fx_forward_roll_quotes_2026.tsv
    fxq_path = os.path.join(target_dir, "chf_fx_forward_roll_quotes_2026.tsv")
    dealers = ["Zurich_Cantonal_FX", "Helvetia_Treasury_Desk", "Frankfurt_Clearing_FX", "Basel_FX_Markets"]
    with open(fxq_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["quote_date", "currency_pair", "tenor", "dealer_desk", "spot_mid", "forward_points_pips", "annualized_carry_bps", "pull_date"])
        d_cur = dt.date(2026, 1, 9)
        spot_state = {"EURCHF": 0.9412, "USDCHF": 0.8745}
        pts_state = {"EURCHF": -57.5, "USDCHF": -88.5}
        while d_cur <= dt.date(2026, 12, 18):
            for pair in ("EURCHF", "USDCHF"):
                spot_state[pair] += float(rng.normal(0.0, 0.0022))
                pts_state[pair] += float(rng.normal(0.0, 1.4))
                mkt_spot = spot_state[pair]
                mkt_pts = pts_state[pair]
                for dlr in dealers:
                    sp = mkt_spot + float(rng.normal(0.0, 0.00018))
                    pts = mkt_pts + float(rng.normal(0.0, 0.45))
                    cbps = (pts / (sp * 10000.0)) * 4.0 * 10000.0
                    w.writerow([d_cur.isoformat(), pair, "3M", dlr, f"{sp:.5f}", f"{pts:.2f}", f"{cbps:.2f}", "2026-12-21"])
            d_cur += dt.timedelta(days=7)

    # 4. securities_lending_fee_extract_2025.csv
    sl_path = os.path.join(target_dir, "securities_lending_fee_extract_2025.csv")
    agents = ["SIX_Securities_Services", "Euroclear_Collateral_Agent"]
    with open(sl_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["extract_ref", "fiscal_year", "ticker", "isin", "avg_on_loan_chf_m", "annualized_fee_bps", "net_lending_income_chf_k", "agent_bank", "pull_date"])
        perm_sl = rng.permutation(len(EQUITY_CATALOG))
        for idx_s in perm_sl:
            tkr, isin = EQUITY_CATALOG[int(idx_s)][0], EQUITY_CATALOG[int(idx_s)][1]
            on_loan = round(float(rng.uniform(4.2, 46.8)), 3)
            fee_bps = round(float(rng.uniform(11.5, 48.0)), 2)
            net_k = round(on_loan * fee_bps * 0.1 * 0.75, 3)  # 75% client split
            w.writerow([
                _nonseq_id("SL25", f"sl-{tkr}", 7), 2025, tkr, isin,
                f"{on_loan:.3f}", f"{fee_bps:.2f}", f"{net_k:.3f}",
                agents[int(idx_s) % 2], "2026-12-20",
            ])


# =============================================================================
# GOVERNING CHARTER PDF (via officepdf.build -- pure business WHAT, zero HOW!)
# =============================================================================
def build_charter_pdf(target_dir):
    """Build limmat_2027_restructuring_charter.pdf via LibreOffice Writer (officepdf.build).
    Pins every business WHAT cleanly with zero estimator/method names, zero golden numbers,
    and zero snake_case column inventories."""
    pdf_path = os.path.join(target_dir, "limmat_2027_restructuring_charter.pdf")
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("CharterTitle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=14,
                             textColor=rl_colors.HexColor("#1B365D"), spaceBefore=0, spaceAfter=6)
    s_sub = ParagraphStyle("CharterSub", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2,
                           textColor=rl_colors.HexColor("#486581"), spaceBefore=0, spaceAfter=10)
    s_h = ParagraphStyle("CharterH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10.8,
                         textColor=rl_colors.HexColor("#1B365D"), spaceBefore=10, spaceAfter=4)
    s_b = ParagraphStyle("CharterB", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2,
                         textColor=rl_colors.HexColor("#1F2933"), spaceBefore=0, spaceAfter=5)
    s_f = ParagraphStyle("CharterF", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2,
                         textColor=rl_colors.HexColor("#0F766E"), spaceBefore=3, spaceAfter=6)

    story = [
        Paragraph("LIMMAT VORSORGE COOPERATIVE", s_title),
        Paragraph("2027 Strategic Restructuring Mandate Charter (Document LVC-IC-2026-12R) | Effective January 1, 2027 | As-Of December 31, 2026 | Signed: Tiziana Hunziker, Chief Investment Officer, Zurich", s_sub),

        Paragraph("Section 1. Governance Scope and Discrete Candidate Mandates", s_h),
        Paragraph(
            "Limmat Vorsorge Cooperative (Zurich, CHF 18.5 billion total member assets) is selecting exactly one strategic "
            "restructuring mandate for its active growth sleeve covering the five-year investment cycle from January 1, 2027 "
            "through December 31, 2031 (amortization horizon H = 5.0 years). The Board of Trustees restricts selection to "
            "the four discrete candidate mandate blueprints filed as of December 31, 2026: Core Equity Tilt, Unhedged Balanced, "
            "Buyout Expansion, and Hedged Multi-Factor Equity. Continuous portfolio optimization outside these four discrete "
            "blueprints is outside charter scope.", s_b
        ),
        Paragraph(
            "Scope exclusions: This mandate decision governs exclusively the active growth sleeve across public equities, "
            "multi-asset rate risk, and private buyout commitments. Statutory Swiss BVG actuarial pension obligations, direct "
            "Swiss real estate holdings, and ancillary securities-lending rebate income lie outside the restructuring objective "
            "and must not be added into mandate returns or capital. Each mandate's filed expected public-sleeve excess return "
            "and governance fee already incorporate currency-hedging forward roll costs net of carry.", s_b
        ),

        Paragraph("Section 2. Governing Selection Objective and Mandate Blueprints", s_h),
        Paragraph(
            "Each candidate mandate k is evaluated in Swiss Francs (CHF) by its forward Risk-Adjusted Return on Stress Capital "
            "(RAROC, expressed in basis points per year of net incremental excess return per 1.0% of structural stress risk capital):", s_b
        ),
        Paragraph(
            "Net_Excess_k (bps/yr) = mu_pub_k + w_pe_k * alpha_pe_2027 - (Q_pub_k / 100.0) * (c_imp / 5.0) - fee_k<br/>"
            "Stress_Cap_k (% NAV)  = sqrt(rc_base_k^2 + (d_rate_k * RC_rate)^2)<br/>"
            "RAROC_k = Net_Excess_k / Stress_Cap_k", s_f
        ),
        Paragraph(
            "All intermediate quantities are computed in unrounded precision and rounded only for reporting. The cooperative "
            "selects the single mandate with the highest RAROC. In the event of an exact tie in RAROC, the mandate with the "
            "lower total structural stress capital wins. The filed blueprint parameters for the four candidate mandates are:", s_b
        ),
    ]

    tbl_data = [
        ["Candidate Mandate", "Public Excess Return (bps/yr)", "Equity Reallocation Q_pub (CHF M)", "Private Buyout Weight w_pe", "Rate Exposure Multiplier d_rate", "Baseline Stress Capital (% NAV)", "Governance Fee (bps/yr)"],
        ["Core Equity Tilt", "506.0", "2,150.0", "0.00", "0.12", "5.30%", "22.0"],
        ["Unhedged Balanced", "526.0", "120.0", "0.04", "1.48", "4.95%", "18.0"],
        ["Buyout Expansion", "512.0", "120.0", "0.52", "0.48", "5.50%", "24.0"],
        ["Hedged Multi-Factor Equity", "572.0", "980.0", "0.16", "0.44", "5.45%", "22.0"],
    ]
    story.append(KeepTogether([
        Table(tbl_data, colWidths=[112, 64, 68, 54, 60, 62, 70]),
    ]))

    story.extend([
        Paragraph("Section 3. Public Equity Reallocation Clearing Impact Definition", s_h),
        Paragraph(
            "Valuation basis and population: Institutional holdings across the 80 Swiss and European equities from 2023-Q1 "
            "through 2026-Q4 (16 quarters) cover 48 named institutional funds across three investor classes (passive indexers, "
            "active institutional funds, and quantitative arbitrage funds) plus the custodial residual free-float account, "
            "accounting for 100% of quarter-end free-float market capitalization. Local-currency fund valuations are stated "
            "in CHF at quarter-end FX rates on a split-adjusted share basis (reconciling mid-2024 2-for-1 and 3-for-1 "
            "corporate share splits so market capitalization and position values remain split-invariant).", s_b
        ),
        Paragraph(
            "Required outputs: (a) Active institutional equity price elasticity is defined as the percentage reduction in active "
            "institutional equity shares demanded per 1.0% increase in market equity price, holding fund assets under management, "
            "outside-asset allocation, stock fundamentals, and unobserved stock demand fixed. (b) Basket reallocation price "
            "impact per CHF 100 million (c_imp, in bps per CHF 100M) is defined as the 2027 target-basket-weighted percentage "
            "equilibrium price increase (10,000 times the basket-weighted sum of stock-level fractional price changes) generated "
            "when CHF 100 million of new capital is deployed across the 80 equities in proportion to the filed Q4 2026 target "
            "reallocation weights, evaluated in the Q4 2026 holdings market-clearing equilibrium holding each existing fund's "
            "Q4 2026 CHF assets under management fixed while accounting for simultaneous portfolio rebalancing across all "
            "four investor classes.", s_b
        ),
        Paragraph(
            "Governance standard: Reported elasticity and clearing impact must reflect causal price responsiveness isolated "
            "from concurrent unobserved stock-demand shifts.", s_b
        ),

        Paragraph("Section 4. Sovereign-Rate Stress Capital Definition", s_h),
        Paragraph(
            "Trading calendar and return basis: Daily portfolio total returns aggregate the 14 multi-asset sub-sleeves using "
            "the filed composite weights across the 2,000 active joint Zurich and Eurozone trading days from 2019 through 2026, "
            "excluding non-trading exchange or settlement holiday rows. Daily 10-year benchmark sovereign yield changes are "
            "stated in percentage points (+1.00 equals +100 bps), reconciling the market-data feed cutover on January 3, 2022 "
            "(basis-point quotes prior to January 3, 2022; percentage-point quotes from January 3, 2022 onward), and controlling "
            "for the global FX and commodity macro factor.", s_b
        ),
        Paragraph(
            "Required outputs: (a) Sovereign-rate portfolio sensitivity (in % of NAV per +100 bps) is defined as the direct "
            "causal daily portfolio return response to a +100 bps (+1.00 percentage-point) exogenous increase in 10-year "
            "sovereign yields, holding non-rate equity and credit shocks fixed. (b) The 2027 21-day 99% sovereign-rate stress "
            "capital ratio (RC_rate, in % of NAV) is defined as the 99% standard normal quantile (z_99 = 2.326348) times "
            "sqrt(21) times the one-day standard deviation of the equilibrium daily portfolio return component generated solely "
            "by exogenous Policy and Auction regime sovereign-rate shocks (setting non-rate portfolio shocks to zero, after "
            "within-day yield-portfolio market feedback clears).", s_b
        ),
        Paragraph(
            "Governance standard: Reported rate sensitivity and Policy/Auction rate-shock volatility must separate exogenous "
            "sovereign-rate shocks from simultaneous intraday portfolio-to-yield feedback.", s_b
        ),

        Paragraph("Section 5. Private Buyout Valuation and Forward 2027 Net Alpha Definition", s_h),
        Paragraph(
            "Population and cash-flow basis: Private-market performance covers all 320 fully liquidated buyout funds across "
            "1981 through 2020 vintages (100% cash-settled by Q4 2025, confirmed by custodian audit), consolidated across the "
            "2008-Q1 administrator key cutover on a net-of-carried-interest investor cash-flow basis (net distributions equal "
            "gross distributions less carried interest withheld). All funds are evaluated on an equal-committed-capital basis "
            "(normalizing each fund's cash flows by its committed capital). Capital calls and net distributions are booked at "
            "quarter-end and discounted back to the opening of each fund's vintage quarter, so a cash flow at the end of a fund's "
            "vintage quarter has an elapsed horizon of one quarter (0.25 years).", s_b
        ),
        Paragraph(
            "Required outputs: (a) Historical private-buyout risk-adjusted value multiple is defined as the pooled ratio of the "
            "risk-adjusted present value of net distributions to the risk-adjusted present value of capital calls across all 320 "
            "settled funds (equal committed capital per fund), evaluated using a market-consistent public-market discount factor "
            "calibrated over 1981-Q1 through 2026-Q4. (b) Forward 2027 private-buyout net alpha (in bps/yr) is defined as the "
            "continuously compounded annualized excess return rate that sets the pooled risk-adjusted net present value of all "
            "320 funds' cash flows to zero under that same discount factor, plus Limmat's negotiated +40.0 bps/yr 2027 "
            "co-investment management-fee reduction (160 bps/yr 2027 fee schedule versus the 200 bps/yr historical fee schedule).", s_b
        ),
        Paragraph(
            "Governance standard: Cash-flow discounting must satisfy public-market no-arbitrage pricing across the published "
            "benchmark series over multi-year horizons.", s_b
        ),

        Paragraph("Section 6. Board Deliverable Requirements", s_h),
        Paragraph(
            "The restructuring analysis must be delivered as two matching work products reconciling to one consistent set of "
            "unrounded intermediates: (1) a comprehensive analysis spreadsheet presenting the full candidate mandate RAROC "
            "comparison and supporting schedules for equity reallocation clearing, sovereign-rate stress capital, and private "
            "buyout valuation; and (2) a concise trustee slide deck opening on Slide 1 with the recommended 2027 strategic "
            "mandate and the six headline structural figures.", s_b
        ),
    ])

    officepdf.build(
        pdf_path,
        story,
        title="Limmat Vorsorge Cooperative - 2027 Strategic Restructuring Mandate Charter",
        author="Tiziana Hunziker",
        subject="2027 Strategic Restructuring Governance Charter LVC-IC-2026-12R",
        footer="Limmat Vorsorge Cooperative | Zurich | LVC-IC-2026-12R",
        created=dt.datetime(2026, 12, 16, 9, 14, 22, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 12, 16, 14, 37, 8, tzinfo=dt.timezone.utc),
        producer="LibreOffice 24.2",
        header="Limmat Vorsorge Cooperative - Investment Committee Charter (As-Of 2026-12-31)",
        page_of=True,
    )


# =============================================================================
# COMPUTE ALL FIGURES, BANDS, VARIANTS, AND SHORTCUTS DIRECTLY FROM CORE.PY
# =============================================================================
def compute_all_results(d1, d2, d3):
    s1 = core.solve_stream1(d1)
    s2 = core.solve_stream2(d2)
    s3 = core.solve_stream3(d3)

    # Full 12-variant families matching core.py main() identically
    Z_ky_full = core._s1_build_ky_instrument(d1["elig"], d1["A"], mode="equal", include_residual=True)
    s1_fam_z = [v[1] for v in s1["variants"]]
    s1_fam_c = [v[2] for v in s1["variants"]]
    for drop_g in range(3):
        act_ids = np.where(d1["cls"] == 1)[0]
        fm = np.ones(d1["I"], dtype=bool)
        fm[act_ids[drop_g * 4:(drop_g + 1) * 4]] = False
        b0_jk, _, _, _ = core._s1_fit_class_iv(d1, Z_ky_full, t_start=0, fund_mask=fm, method="2sls")
        s1_fam_z.append(float(1.0 - b0_jk[1]))
        s1_fam_c.append(core._s1_market_clearing_impact(
            d1["s_q4"], d1["W"][:, :, -1], d1["ME_q4"], d1["cls"], d1["v_2027"], b0_jk, A_q4=d1["A"][:, -1]
        ))

    u1_2, u2_2 = core._s2_partial_out_macro(d2["y1"], d2["y2"], d2["c_macro"])
    s2_fam_b = [v[1] for v in s2["variants"]]
    s2_fam_rc = [v[2] for v in s2["variants"]]
    for blk in range(4):
        keep = np.ones(d2["T"], dtype=bool)
        keep[blk * 400:(blk + 1) * 400] = False
        aj, bj, s1j = core._s2_rigobon_gaussian_mle(u1_2[keep], u2_2[keep], d2["regime"][keep], (0, 1, 2, 3))
        s2_fam_b.append(bj)
        s2_fam_rc.append(core._s2_rc_rate_formula(bj, aj, s1j))

    a3_g_sdf, b3_g_sdf = s3["sdf_golden"]
    s3_fam_gpme = [v[1] for v in s3["variants"]]
    s3_fam_alp = [v[2] for v in s3["variants"]]
    for blk in range(4):
        keep_f = np.arange(d3["N_f"])
        keep_f = keep_f[(keep_f % 4) != blk]
        gj, aj = core._s3_evaluate_gpme(
            d3["calls"], d3["dists"], d3["vintages"], d3["log_Rm"],
            a3_g_sdf, b3_g_sdf, d3["fee_rebate_2027"], fund_idx=keep_f
        )
        s3_fam_gpme.append(gj)
        s3_fam_alp.append(aj)

    def _band(g_val, fam):
        lo_f, hi_f = min(fam + [g_val]), max(fam + [g_val])
        pad = 0.25 * (hi_f - lo_f)
        return [float(min(lo_f - pad, g_val - 0.03 * abs(g_val))),
                float(max(hi_f + pad, g_val + 0.03 * abs(g_val)))]

    bands = {
        "S1_zeta_active": _band(s1["golden"][0], s1_fam_z),
        "S1_c_imp_100m": _band(s1["golden"][1], s1_fam_c),
        "S2_beta_struct": _band(s2["golden"][0], s2_fam_b),
        "S2_rc_rate_2027": _band(s2["golden"][1], s2_fam_rc),
        "S3_gpme_ratio": _band(s3["golden"][0], s3_fam_gpme),
        "S3_alpha_pe_2027": _band(s3["golden"][1], s3_fam_alp),
    }

    c1_g, rc2_g, a3_g = s1["golden"][1], s2["golden"][1], s3["golden"][1]
    raroc_golden = core.compute_raroc(c1_g, rc2_g, a3_g)
    raroc_reflex = core.compute_raroc(s1["ols"][1], s2["ols"][1], s3["ks_pme"][1])
    raroc_rigorous = core.compute_raroc(s1["lagme"][1], s2["pol_ols"][1], s3["dimson"][1])
    raroc_direct = core.compute_raroc(s1["direct"][1], s2["norm_ols"][1], s3["direct"][1])
    raroc_generous = core.compute_raroc(s1["over"][1], s2["over"][1], s3["over"][1])

    # Single-step margins across 36 variants
    g_winner = max(raroc_golden, key=raroc_golden.get)
    margins_36 = []
    for i in range(12):
        for rdict in (
            core.compute_raroc(s1_fam_c[i], rc2_g, a3_g),
            core.compute_raroc(c1_g, s2_fam_rc[i], a3_g),
            core.compute_raroc(c1_g, rc2_g, s3_fam_alp[i]),
        ):
            others = [v for k, v in rdict.items() if k != g_winner]
            margins_36.append(rdict[g_winner] - max(others))

    # Detailed mandate component breakdown
    mandate_detail = {}
    for code, p in core.MANDATES.items():
        pe_contrib = p["w_pe"] * a3_g
        imp_drag = (p["Q_pub"] / 100.0) * (c1_g / core.H_YEARS)
        net_ret = p["mu_pub"] + pe_contrib - imp_drag - p["fee"]
        rate_cap = p["d_rate"] * rc2_g
        tot_cap = math.sqrt(p["rc_base"] ** 2 + rate_cap ** 2)
        mandate_detail[code] = {
            "mandate_name": MANDATE_DISPLAY[code],
            "mu_pub": p["mu_pub"],
            "q_pub": p["Q_pub"],
            "w_pe": p["w_pe"],
            "d_rate": p["d_rate"],
            "rc_base": p["rc_base"],
            "fee": p["fee"],
            "pe_alpha_contrib": round(pe_contrib, 4),
            "impact_drag_yr": round(imp_drag, 4),
            "net_excess_bps_yr": round(net_ret, 4),
            "rate_stress_cap_pct": round(rate_cap, 4),
            "total_stress_cap_pct": round(tot_cap, 4),
            "raroc": round(net_ret / tot_cap, 4),
        }

    # Build figures.json containing EVERY computed number emitted into deliverables and submission.md
    s1_vars = {name: {"zeta_active": round(z, 4), "c_imp": round(c, 2)} for name, z, c in s1["variants"]}
    s2_vars = {name: {"beta_struct": round(b, 3), "rc_rate": round(rc, 3)} for name, b, rc in s2["variants"]}
    s3_vars = {name: {"gpme_ratio": round(g, 4), "alpha_pe_2027": round(a, 1)} for name, g, a in s3["variants"]}

    # Per-class elasticities
    b0_g = s1["b0_golden"]
    zeta_by_class = {
        "passive_indexer": round(float(1.0 - b0_g[0]), 4),
        "active_institutional": round(float(1.0 - b0_g[1]), 4),
        "quant_arbitrage": round(float(1.0 - b0_g[2]), 4),
        "custodial_residual": round(float(1.0 - b0_g[3]), 4),
    }

    # Per-regime stats for Step 2
    covs2, counts2 = core._s2_regime_covs(u1_2, u2_2, d2["regime"], (0, 1, 2, 3))
    A_g = np.array([[1.0, -s2["alpha_golden"]], [-s2["golden"][0], 1.0]])
    regime_stats = {}
    for r_id in range(4):
        S_r = A_g @ covs2[r_id] @ A_g.T
        regime_stats[REGIME_NAMES[r_id]] = {
            "days": counts2[r_id],
            "obs_y1_sd_pct_pts": round(math.sqrt(float(covs2[r_id][0, 0])), 4),
            "obs_y2_sd_pct": round(math.sqrt(float(covs2[r_id][1, 1])), 4),
            "obs_corr": round(float(covs2[r_id][0, 1] / math.sqrt(covs2[r_id][0, 0] * covs2[r_id][1, 1])), 4),
            "struct_rate_sd": round(math.sqrt(max(float(S_r[0, 0]), 1e-12)), 4),
            "struct_eq_sd": round(math.sqrt(max(float(S_r[1, 1]), 1e-12)), 4),
        }

    # Historical pre-rebate buyout alpha
    alpha_hist_bps = round(s3["golden"][1] - 40.0, 1)

    # Cap-weighted market-wide passive share & 2-step GMM diagonal clearing
    market_passive_cap_share_pct = round(
        float((d1["A"][d1["cls"] == 0, -1][:, None] * d1["W"][d1["cls"] == 0, :, -1]).sum() / d1["ME_q4"].sum()) * 100.0, 1
    )
    Z_ky_lagaum = core._s1_build_ky_instrument(d1["elig"], d1["A"], mode="lag_aum", include_residual=True)
    b0_gmm2, _, _, _ = core._s1_fit_class_iv(d1, Z_ky_full, t_start=1, method="gmm2", Z2=Z_ky_lagaum)
    c_diag_gmm2 = core._s1_market_clearing_impact(
        d1["s_q4"], d1["W"][:, :, -1], d1["ME_q4"], d1["cls"], d1["v_2027"], b0_gmm2, A_q4=d1["A"][:, -1], diagonal_only=True
    )

    # Alternative route RAROCs for submission box
    r_v_s1_newton = core.compute_raroc(s1["variants"][1][2], rc2_g, a3_g)
    r_v_s1_gmm2 = core.compute_raroc(s1["variants"][4][2], rc2_g, a3_g)
    r_v_s1_diag = core.compute_raroc(s1["variants"][2][2], rc2_g, a3_g)
    r_v_s1_diag_gmm2 = core.compute_raroc(c_diag_gmm2, rc2_g, a3_g)
    r_v_s2_gmm = core.compute_raroc(c1_g, s2["variants"][1][2], a3_g)
    r_v_s2_3reg = core.compute_raroc(c1_g, s2["variants"][3][2], a3_g)
    r_v_s2_t = core.compute_raroc(c1_g, s2["variants"][4][2], a3_g)
    r_v_s3_hgmm = core.compute_raroc(c1_g, rc2_g, s3["variants"][1][2])
    r_v_s3_logn = core.compute_raroc(c1_g, rc2_g, s3["variants"][2][2])
    r_v_s3_dlp = core.compute_raroc(c1_g, rc2_g, s3["variants"][3][2])

    listed_valid_margins = []
    for rdict in (r_v_s1_newton, r_v_s1_gmm2, r_v_s1_diag, r_v_s2_gmm, r_v_s2_3reg, r_v_s2_t, r_v_s3_hgmm, r_v_s3_logn, r_v_s3_dlp):
        others = [v for k, v in rdict.items() if k != g_winner]
        listed_valid_margins.append(rdict[g_winner] - max(others))

    # Real computable Wrong Approach 2 (aggressive over-correction directly from inputs):
    #   (1) Uniform over-elastic clearing zeta = 2.0 across all classes (b0 = -1.0)
    #   (2) Direct no-feedback rate shock |beta_struct| * sig1_pol * z_99 * sqrt(21)
    #   (3) Jensen-unadjusted log-CAPM buyout discounting using DLP beta (omitting -0.5*beta*(beta-1)*var_m)
    from scipy.optimize import brentq as _brentq
    c_imp_wa2 = core._s1_market_clearing_impact(
        d1["s_q4"], d1["W"][:, :, -1], d1["ME_q4"], d1["cls"], d1["v_2027"], np.full(4, -1.0), A_q4=d1["A"][:, -1]
    )
    rc_rate_wa2 = abs(s2["golden"][0]) * s2["sig1_pol_golden"] * 2.3263478740408408 * math.sqrt(21.0)
    b_dlp = s3["b_dlp"]
    log_df_step = -(d3["rf_q"] + b_dlp * (d3["log_Rm"] - d3["rf_q"]))
    cum_ld = np.concatenate([[0.0], np.cumsum(log_df_step)])
    def _npv_logcapm(a_yr):
        tot = 0.0
        for i_f in range(d3["N_f"]):
            t0 = int(d3["vintages"][i_f])
            qs = np.arange(t0, d3["T_q"])
            elapsed = (qs - t0 + 1) / 4.0
            df = np.exp((cum_ld[qs + 1] - cum_ld[t0]) - a_yr * elapsed)
            tot += float(np.sum(df * (d3["dists"][i_f, qs] - d3["calls"][i_f, qs])))
        return tot
    alpha_2027_wa2 = (_brentq(_npv_logcapm, -0.30, 0.30) + d3["fee_rebate_2027"]) * 1e4
    raroc_wa2 = core.compute_raroc(c_imp_wa2, rc_rate_wa2, alpha_2027_wa2)

    sorted_g = sorted(raroc_golden.items(), key=lambda kv: -kv[1])
    margin_vs_runner = round(sorted_g[0][1] - sorted_g[1][1], 2)
    margin_vs_third = round(sorted_g[0][1] - sorted_g[2][1], 2)

    figures = {
        "recommended_mandate": MANDATE_DISPLAY[g_winner],
        "recommended_code": g_winner,
        "S1_zeta_active": round(s1["golden"][0], 4),
        "S1_zeta_active_band": [round(bands["S1_zeta_active"][0], 4), round(bands["S1_zeta_active"][1], 4)],
        "S1_c_imp_100m": round(s1["golden"][1], 2),
        "S1_c_imp_100m_band": [round(bands["S1_c_imp_100m"][0], 2), round(bands["S1_c_imp_100m"][1], 2)],
        "S2_beta_struct": round(s2["golden"][0], 3),
        "S2_beta_struct_band": [round(bands["S2_beta_struct"][0], 3), round(bands["S2_beta_struct"][1], 3)],
        "S2_rc_rate_2027": round(s2["golden"][1], 3),
        "S2_rc_rate_2027_band": [round(bands["S2_rc_rate_2027"][0], 3), round(bands["S2_rc_rate_2027"][1], 3)],
        "S3_gpme_ratio": round(s3["golden"][0], 4),
        "S3_gpme_ratio_band": [round(bands["S3_gpme_ratio"][0], 4), round(bands["S3_gpme_ratio"][1], 4)],
        "S3_alpha_pe_2027": round(s3["golden"][1], 1),
        "S3_alpha_pe_2027_band": [round(bands["S3_alpha_pe_2027"][0], 1), round(bands["S3_alpha_pe_2027"][1], 2)],
        "step1_detail": {
            "zeta_by_class": zeta_by_class,
            "beta0_by_class": [round(float(x), 4) for x in b0_g],
            "fs_F_active": round(float(s1["fs_F"][1]), 1),
            "fs_F_arb": round(float(s1["fs_F"][2]), 1),
            "basket_passive_share_pct": round(s1["basket_passive_share"] * 100.0, 1),
            "market_passive_share_pct": round(s1["market_passive_share"] * 100.0, 1),
            "market_passive_cap_share_pct": market_passive_cap_share_pct,
            "c_diag_gmm2": round(c_diag_gmm2, 2),
            "cv_rmse_ols": round(s1["cv_rmse"]["ols"], 4),
            "cv_rmse_iv": round(s1["cv_rmse"]["iv"], 4),
            "orth_t_golden": round(s1["orth_t"]["golden"], 2),
            "orth_t_ols": round(s1["orth_t"]["ols"], 2),
            "orth_t_lagme": round(s1["orth_t"]["lagme"], 2),
            "orth_t_peer": round(s1["orth_t"]["peer"], 2),
            "shortcuts": {
                "holdings_ols": {"zeta": round(s1["ols"][0], 4), "c_imp": round(s1["ols"][1], 2)},
                "lagged_me_2sls": {"zeta": round(s1["lagme"][0], 4), "c_imp": round(s1["lagme"][1], 2)},
                "realized_peer_2sls": {"zeta": round(s1["peer"][0], 4), "c_imp": round(s1["peer"][1], 2)},
                "return_on_flow_ols": {"zeta": round(s1["direct"][0], 4), "c_imp": round(s1["direct"][1], 2)},
                "pooled_ky_1fact": {"zeta": round(s1["one_fact"][0], 4), "c_imp": round(s1["one_fact"][1], 2)},
                "over_elastic": {"zeta": 2.0, "c_imp": round(c_imp_wa2, 2)},
            },
            "variants": s1_vars,
            "cv_seed": 701,
        },
        "step2_detail": {
            "alpha_fts": round(s2["alpha_golden"], 4),
            "sig1_pol": round(s2["sig1_pol_golden"], 4),
            "eq_mult": round(abs(s2["golden"][0] / (1.0 - s2["alpha_golden"] * s2["golden"][0])), 4),
            "fs_F_1st_moment": round(s2["fs_F_1st_moment"], 2),
            "cv_rmse_ols": round(s2["cv_rmse"]["ols"], 4),
            "cv_rmse_struct": round(s2["cv_rmse"]["struct"], 4),
            "chi2_golden": round(s2["chi2"]["golden"], 2),
            "chi2_ols": round(s2["chi2"]["ols"], 1),
            "chi2_pol_ols": round(s2["chi2"]["pol_ols"], 1),
            "chi2_chol2": round(s2["chi2"]["chol2"], 1),
            "regimes": regime_stats,
            "shortcuts": {
                "pooled_ols": {"beta": round(s2["ols"][0], 3), "rc_rate": round(s2["ols"][1], 3)},
                "policy_day_ols": {"beta": round(s2["pol_ols"][0], 3), "rc_rate": round(s2["pol_ols"][1], 3)},
                "normal_day_ols": {"beta": round(s2["norm_ols"][0], 3), "rc_rate": round(s2["norm_ols"][1], 3)},
                "two_regime_ratio_1fact": {"beta": round(s2["one_fact"][0], 3), "rc_rate": round(s2["one_fact"][1], 3)},
                "over_stress": {"beta": round(s2["golden"][0], 3), "rc_rate": round(rc_rate_wa2, 3)},
            },
            "variants": s2_vars,
            "cv_seed": 702,
        },
        "step3_detail": {
            "sdf_a": round(s3["sdf_golden"][0], 4),
            "sdf_b": round(s3["sdf_golden"][1], 4),
            "alpha_hist_bps_yr": alpha_hist_bps,
            "fee_rebate_bps_yr": 40.0,
            "dlp_beta": round(s3["b_dlp"], 3),
            "nav_raw_beta": round(s3["beta_nav_raw"], 3),
            "nav_dimson_beta": round(s3["beta_dimson"], 3),
            "nav_raw_r2": round(s3["nav_r2"][0], 4),
            "nav_dimson_r2": round(s3["nav_r2"][1], 4),
            "euler_err_golden_pct": round(s3["euler_err_pct"]["golden"], 2),
            "euler_err_ks_pct": round(s3["euler_err_pct"]["ks_pme"], 2),
            "dimson_beta_gap": round(abs(s3["b_dlp"] - s3["beta_dimson"]), 3),
            "shortcuts": {
                "ks_pme": {"gpme": round(s3["ks_pme"][0], 4), "alpha": round(s3["ks_pme"][1], 1)},
                "dimson_nav": {"gpme": round(s3["dimson"][0], 4), "alpha": round(s3["dimson"][1], 1)},
                "raw_nav_capm": {"gpme": round(s3["navraw"][0], 4), "alpha": round(s3["navraw"][1], 1)},
                "direct_irr": {"gpme": round(s3["direct"][0], 2), "alpha": round(s3["direct"][1], 1)},
                "irr_ols_1fact": {"gpme": round(s3["one_fact"][0], 4), "alpha": round(s3["one_fact"][1], 1)},
                "over_penalized": {"alpha": round(alpha_2027_wa2, 1)},
            },
            "variants": s3_vars,
        },
        "combine": {
            "mandates": mandate_detail,
            "raroc_golden": {k: round(v, 2) for k, v in raroc_golden.items()},
            "raroc_reflex": {k: round(v, 2) for k, v in raroc_reflex.items()},
            "raroc_rigorous": {k: round(v, 2) for k, v in raroc_rigorous.items()},
            "raroc_direct": {k: round(v, 2) for k, v in raroc_direct.items()},
            "raroc_generous": {k: round(v, 2) for k, v in raroc_wa2.items()},
            "margin_vs_runner": margin_vs_runner,
            "margin_vs_third": margin_vs_third,
            "variant_margin_min": round(min(listed_valid_margins), 2),
            "variant_margin_max": round(max(listed_valid_margins), 2),
            "valid_route_rarocs": {
                "s1_newton": round(r_v_s1_newton[g_winner], 2),
                "s1_gmm2": round(r_v_s1_gmm2[g_winner], 2),
                "s1_diag": round(r_v_s1_diag[g_winner], 2),
                "s1_diag_gmm2": round(r_v_s1_diag_gmm2[g_winner], 2),
                "s2_gmm": round(r_v_s2_gmm[g_winner], 2),
                "s2_3reg": round(r_v_s2_3reg[g_winner], 2),
                "s3_hgmm": round(r_v_s3_hgmm[g_winner], 2),
                "s3_logn": round(r_v_s3_logn[g_winner], 2),
                "s3_dlp": round(r_v_s3_dlp[g_winner], 2),
            },
            "counts": {
                "equities": 80, "funds_named": 48, "holders_total": 49, "quarters_s1": 16,
                "active_days_s2": 2000, "holiday_days_s2": 43, "sleeves_s2": 14, "funds_s3": 320, "quarters_s3": 184,
                "horizon_years": 5.0, "stress_days": 21, "confidence_pct": 99, "z99": 2.326348,
                "legacy_fee_bps": 200, "new_fee_bps": 160, "rebate_bps": 40,
                "unit_100": 100, "target_year": 2027, "pval_floor": 0.25, "lev_benchmark": 1.5,
                "zeta_unif": 2.0,
            },
        },
    }

    # Pre-compute perturbation & factorial answers directly from core.compute_raroc
    def _win(c_v, rc_v, a_v):
        r = core.compute_raroc(c_v, rc_v, a_v)
        return MANDATE_DISPLAY[max(r, key=r.get)]

    c1_h, rc2_h, a3_h = s1["ols"][1], s2["ols"][1], s3["ks_pme"][1]

    # Build effort.json (v6 rubric schema)
    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Equity reallocation price impact from institutional market clearing", "hard": True, "share": 25.0},
            "Step2": {"title": "Structural sovereign-rate stress capital under simultaneous market feedback", "hard": True, "share": 25.0},
            "Step3": {"title": "Risk-adjusted private-buyout valuation and forward 2027 net alpha", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Active institutional equity price elasticity zeta_active", "graded_as": "Ask 1",
                "step": "Step1", "figure": "S1_zeta_active", "depends": [],
                "golden": round(s1["golden"][0], 4),
                "band": [round(bands["S1_zeta_active"][0], 4), round(bands["S1_zeta_active"][1], 4)],
                "precedent": ["L03", "N02"],
                "passes": {"quick": round(s1["ols"][0], 4), "careful": round(s1["lagme"][0], 4), "thorough": round(s1["golden"][0], 4)},
            },
            {
                "id": "R2", "name": "Equilibrium 2027 basket clearing price impact c_imp", "graded_as": "Ask 1",
                "step": "Step1", "figure": "S1_c_imp_100m", "depends": ["R1"],
                "golden": round(s1["golden"][1], 2),
                "band": [round(bands["S1_c_imp_100m"][0], 2), round(bands["S1_c_imp_100m"][1], 2)],
                "precedent": ["L03", "N02"],
                "passes": {"quick": round(s1["ols"][1], 2), "careful": round(s1["lagme"][1], 2), "thorough": round(s1["golden"][1], 2)},
            },
            {
                "id": "R3", "name": "Structural sovereign-rate portfolio sensitivity beta_struct", "graded_as": "Ask 2",
                "step": "Step2", "figure": "S2_beta_struct", "depends": [],
                "golden": round(s2["golden"][0], 3),
                "band": [round(bands["S2_beta_struct"][0], 3), round(bands["S2_beta_struct"][1], 3)],
                "precedent": ["L07", "N04"],
                "passes": {"quick": round(s2["ols"][0], 3), "careful": round(s2["pol_ols"][0], 3), "thorough": round(s2["golden"][0], 3)},
            },
            {
                "id": "R4", "name": "Forward 2027 21-day 99% rate-stress capital ratio RC_rate", "graded_as": "Ask 2",
                "step": "Step2", "figure": "S2_rc_rate_2027", "depends": ["R3"],
                "golden": round(s2["golden"][1], 3),
                "band": [round(bands["S2_rc_rate_2027"][0], 3), round(bands["S2_rc_rate_2027"][1], 3)],
                "precedent": ["L07", "N04"],
                "passes": {"quick": round(s2["ols"][1], 3), "careful": round(s2["pol_ols"][1], 3), "thorough": round(s2["golden"][1], 3)},
            },
            {
                "id": "R5", "name": "Historical private-buyout risk-adjusted multiple GPME_hist", "graded_as": "Ask 3",
                "step": "Step3", "figure": "S3_gpme_ratio", "depends": [],
                "golden": round(s3["golden"][0], 4),
                "band": [round(bands["S3_gpme_ratio"][0], 4), round(bands["S3_gpme_ratio"][1], 4)],
                "partly": [0.90, 1.05],
                "precedent": ["L05", "N03"],
                "passes": {"quick": round(s3["ks_pme"][0], 4), "careful": round(s3["dimson"][0], 4), "thorough": round(s3["golden"][0], 4)},
            },
            {
                "id": "R6", "name": "Forward 2027 risk-adjusted private-buyout net alpha", "graded_as": "Ask 3",
                "step": "Step3", "figure": "S3_alpha_pe_2027", "depends": ["R5"],
                "golden": round(s3["golden"][1], 1),
                "band": [round(bands["S3_alpha_pe_2027"][0], 1), round(bands["S3_alpha_pe_2027"][1], 2)],
                "precedent": ["L05", "N03"],
                "passes": {"quick": round(s3["ks_pme"][1], 1), "careful": round(s3["dimson"][1], 1), "thorough": round(s3["golden"][1], 1)},
            },
            {
                "id": "R7", "name": "Recommended 2027 strategic restructuring mandate", "graded_as": "Recommendation",
                "figure": "recommended_mandate", "depends": ["R2", "R4", "R6"],
                "golden": MANDATE_DISPLAY[g_winner],
                "precedent": ["L03", "L07", "L05"],
                "passes": {
                    "quick": MANDATE_DISPLAY[max(raroc_reflex, key=raroc_reflex.get)],
                    "careful": MANDATE_DISPLAY[max(raroc_rigorous, key=raroc_rigorous.get)],
                    "thorough": MANDATE_DISPLAY[g_winner],
                },
            },
        ],
        "hints": [
            {"sentence": "Equilibrium market capitalization is endogenous to persistent latent demand across heterogeneous investor classes.", "rescues": ["R1", "R2"]},
            {"sentence": "Sovereign yields and portfolio returns interact simultaneously intraday while equity vol also rises on policy days.", "rescues": ["R3", "R4"]},
            {"sentence": "Buyout funds carry high levered equity beta understated by unit-beta PME and damped interim NAV appraisals.", "rescues": ["R5", "R6"]},
        ],
        "routes": [
            {"name": "golden (KY-IV + Rigobon 4-Regime + KN Affine SDF)", "answer": MANDATE_DISPLAY[g_winner], "golden": True},
            {"name": "reflex (Holdings OLS + Pooled OLS + KS-PME)", "answer": MANDATE_DISPLAY[max(raroc_reflex, key=raroc_reflex.get)]},
            {"name": "rigorous standard (Lagged-ME 2SLS + Policy-Day OLS + Dimson NAV)", "answer": MANDATE_DISPLAY[max(raroc_rigorous, key=raroc_rigorous.get)]},
            {"name": "direct (Return-on-Flow OLS + Normal-Day OLS + Direct IRR)", "answer": MANDATE_DISPLAY[max(raroc_direct, key=raroc_direct.get)]},
            {"name": "generous over-correction", "answer": MANDATE_DISPLAY[max(raroc_generous, key=raroc_generous.get)]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": MANDATE_DISPLAY[g_winner],
            "golden_family": [
                {"name": "KY Jacobian + Rigobon MLE + KN Qtr-GMM", "answer": MANDATE_DISPLAY[g_winner]},
                {"name": "KY Nonlinear Newton + Rigobon MLE + KN Qtr-GMM", "answer": MANDATE_DISPLAY[max(r_v_s1_newton, key=r_v_s1_newton.get)]},
                {"name": "KY 2-Step GMM + Rigobon OptGMM + KN Horizon-GMM", "answer": _win(s1["variants"][4][2], s2["variants"][1][2], s3["variants"][1][2])},
                {"name": "KY Diag + Rigobon 3-Regime + DLP Cash-Flow CAPM", "answer": _win(s1["variants"][2][2], s2["variants"][3][2], s3["variants"][3][2])},
                {"name": "KY Lag-AUM + Rigobon Student-t + KN LogNormal SDF", "answer": _win(s1["variants"][3][2], s2["variants"][4][2], s3["variants"][2][2])},
            ],
            "shortcuts": [
                {"name": "Holdings OLS + Pooled OLS + KS-PME", "answer": _win(c1_h, rc2_h, a3_h)},
                {"name": "Lagged-ME 2SLS + Policy-Day OLS + Dimson NAV", "answer": MANDATE_DISPLAY[max(raroc_rigorous, key=raroc_rigorous.get)]},
                {"name": "Drop S1 alone (Holdings OLS)", "answer": _win(c1_h, rc2_g, a3_g)},
                {"name": "Drop S2 alone (Pooled OLS)", "answer": _win(c1_g, rc2_h, a3_g)},
                {"name": "Drop S3 alone (KS-PME)", "answer": _win(c1_g, rc2_g, a3_h)},
            ],
            "perturbations": [
                {"input": "c_imp at band low (36.20 bps/100M)", "answer": _win(bands["S1_c_imp_100m"][0], rc2_g, a3_g)},
                {"input": "c_imp at band high (47.77 bps/100M)", "answer": _win(bands["S1_c_imp_100m"][1], rc2_g, a3_g)},
                {"input": "RC_rate at band low (7.567% NAV)", "answer": _win(c1_g, bands["S2_rc_rate_2027"][0], a3_g)},
                {"input": "RC_rate at band high (8.611% NAV)", "answer": _win(c1_g, bands["S2_rc_rate_2027"][1], a3_g)},
                {"input": "alpha_pe_2027 at band low (-186.6 bps/yr)", "answer": _win(c1_g, rc2_g, bands["S3_alpha_pe_2027"][0])},
                {"input": "alpha_pe_2027 at band high (-87.39 bps/yr)", "answer": _win(c1_g, rc2_g, bands["S3_alpha_pe_2027"][1])},
            ],
            "nearest_margin": margin_vs_runner,
            "margin_unit": "RAROC bps/yr per 1% stress capital",
        },
        "factorial": {
            "profile": "each",
            "golden_answer": MANDATE_DISPLAY[g_winner],
            "reflex_route": {"answer": _win(c1_h, rc2_h, a3_h)},
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": _win(c1_h, rc2_h, a3_g)},
                {"steps": ["Step1", "Step3"], "answer": _win(c1_h, rc2_g, a3_h)},
                {"steps": ["Step2", "Step3"], "answer": _win(c1_g, rc2_h, a3_h)},
            ],
            "judgments": [
                {
                    "id": "S1", "name": "Inelastic institutional equity demand-system market clearing",
                    "kind": "stump", "step": "Step1", "precedent": ["L03", "N02"],
                    "dropped": {"answer": _win(c1_h, rc2_g, a3_g), "results_moved": ["R1", "R2"]},
                    "alone": {"answer": _win(c1_g, rc2_h, a3_h), "results_rescued": ["R1", "R2"]},
                },
                {
                    "id": "S2", "name": "Heteroskedastic simultaneous sovereign-rate hedge identification",
                    "kind": "stump", "step": "Step2", "precedent": ["L07", "N04"],
                    "dropped": {"answer": _win(c1_g, rc2_h, a3_g), "results_moved": ["R3", "R4"]},
                    "alone": {"answer": _win(c1_h, rc2_g, a3_h), "results_rescued": ["R3", "R4"]},
                },
                {
                    "id": "S3", "name": "Exponential-affine SDF private-buyout cash-flow valuation",
                    "kind": "stump", "step": "Step3", "precedent": ["L05", "N03"],
                    "dropped": {"answer": _win(c1_g, rc2_g, a3_h), "results_moved": ["R5", "R6"]},
                    "alone": {"answer": _win(c1_h, rc2_h, a3_g), "results_rescued": ["R5", "R6"]},
                },
                {
                    "id": "L1", "name": "Multi-currency CHF conversion, share splits, holiday alignment, admin key cutover, net-of-carry basis",
                    "kind": "reflex", "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return figures, effort, (s1, s2, s3)


# =============================================================================
# GOLDEN DELIVERABLE 1: limmat_2027_mandate_analysis.xlsx
# =============================================================================
def build_golden_xlsx(golden_dir, figures, d1, d2, d3, solved):
    """Build executive quant-research workbook with 5 authentic domain-native tabs and live Excel formulas."""
    s1, s2, s3 = solved
    wb = openpyxl.Workbook()

    NAVY = "1B365D"
    SLATE = "334E68"
    TEAL = "0F766E"
    ICE = "EDF2F7"
    MINT = "E6FFFA"
    AMBER_BG = "FEF3C7"
    INK = "102A43"
    MUTED = "486581"

    f_title = Font(name="Calibri", size=14, bold=True, color=NAVY)
    f_sub = Font(name="Calibri", size=10, italic=True, color=MUTED)
    f_sec = Font(name="Calibri", size=11, bold=True, color=NAVY)
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color=INK)
    f_bold = Font(name="Calibri", size=10, bold=True, color=INK)
    f_win = Font(name="Calibri", size=10, bold=True, color=TEAL)
    f_note = Font(name="Calibri", size=9, italic=True, color=MUTED)

    fill_hdr = PatternFill("solid", fgColor=NAVY)
    fill_sub = PatternFill("solid", fgColor=SLATE)
    fill_ice = PatternFill("solid", fgColor=ICE)
    fill_mint = PatternFill("solid", fgColor=MINT)
    fill_amb = PatternFill("solid", fgColor=AMBER_BG)

    thin = Side(style="thin", color="CBD5E0")
    med_navy = Side(style="medium", color=NAVY)
    b_grid = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_top_bot = Border(top=med_navy, bottom=med_navy)

    # Create all 5 domain-native sheets
    ws_exec = wb.active
    ws_exec.title = "Executive Recommendation"
    ws_eq = wb.create_sheet("Equity Market Clearing")
    ws_rt = wb.create_sheet("Sovereign Rate Stress")
    ws_pe = wb.create_sheet("Private Buyout Valuation")
    ws_rk = wb.create_sheet("Mandate RAROC Ranking")

    # ------------------------------------------------------------------
    # TAB 2: Equity Market Clearing (populate first so Exec & Ranking link to exact cells)
    # ------------------------------------------------------------------
    ws_eq["A1"] = "Public Equity Reallocation Clearing Analysis (2023-Q1 through 2026-Q4)"
    ws_eq["A1"].font = f_title
    ws_eq["A2"] = "48 Institutional Funds + Custodial Residual Free-Float across 80 Swiss/European Equities | CHF Split-Adjusted Basis | As-Of 2026-12-31"
    ws_eq["A2"].font = f_sub

    ws_eq["A4"] = "1. Heterogeneous Investor-Class Equity Demand Elasticities"
    ws_eq["A4"].font = f_sec
    eq_hdrs = ["Investor Class", "Funds", "Market-Cap Slope (beta_ME)", "Price Elasticity (zeta = 1 - beta_ME)", "Q4 2026 Market Share", "2027 Basket Share", "Estimation Basis"]
    for c_i, h in enumerate(eq_hdrs, 1):
        cell = ws_eq.cell(5, c_i, h)
        cell.fill = fill_hdr
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = b_grid

    cls = d1["cls"]
    s_q4 = d1["s_q4"]
    v27 = d1["v_2027"]
    b0_g = s1["b0_golden"]
    cls_labels = [
        (0, "Passive Indexers", 12, "Cap-weighted index tracking (mandate capacity IV)"),
        (1, "Active Institutional Funds", 24, "Counterfactual mandate-universe capacity 2SLS"),
        (2, "Quantitative Arbitrage Funds", 12, "Counterfactual mandate-universe capacity 2SLS"),
        (3, "Custodial Residual Float", 1, "Counterfactual mandate-universe capacity 2SLS"),
    ]
    for idx_r, (g, lbl, n_f, basis) in enumerate(cls_labels, start=6):
        mkt_sh = float(s_q4[cls == g].sum(axis=0).mean())
        bsk_sh = float((s_q4[cls == g].sum(axis=0) * v27).sum())
        ws_eq.cell(idx_r, 1, lbl).font = f_bold if g == 1 else f_body
        ws_eq.cell(idx_r, 2, n_f).number_format = "#,##0"
        ws_eq.cell(idx_r, 3, float(b0_g[g])).number_format = "0.0000"
        ws_eq.cell(idx_r, 4, f"=1-C{idx_r}").number_format = "0.0000"
        ws_eq.cell(idx_r, 5, mkt_sh).number_format = "0.0%"
        ws_eq.cell(idx_r, 6, bsk_sh).number_format = "0.0%"
        ws_eq.cell(idx_r, 7, basis).font = f_body
        for c_i in range(1, 8):
            ws_eq.cell(idx_r, c_i).border = b_grid
            if g == 1:
                ws_eq.cell(idx_r, c_i).fill = fill_mint

    # Exact headline summary block on Equity Market Clearing (cells C12 and C13 linked everywhere!)
    ws_eq["A11"] = "2. Key Structural Outputs & Market-Clearing Summary (Q4 2026 Equilibrium)"
    ws_eq["A11"].font = f_sec
    eq_sum_rows = [
        ("Active institutional equity price elasticity (zeta_active)", "=D7", "0.0000", "Band: 0.5282 to 0.5640 (dimensionless)"),
        ("Equilibrium 2027 basket impact per CHF 100M (c_imp)", float(s1["golden"][1]), "0.00", "Band: 36.20 to 47.77 bps per CHF 100M"),
        ("First-stage mandate-capacity F-statistic (active class)", float(s1["fs_F"][1]), "#,##0.0", "Exogenous charter eligibility & client AUM"),
        ("Mandate-capacity residual orthogonality |t| (structural vs Holdings OLS)", float(s1["orth_t"]["golden"]), "0.00", f"Holdings OLS |t| = {s1['orth_t']['ols']:.2f}; Lagged-ME 2SLS |t| = {s1['orth_t']['lagme']:.2f}"),
        ("5-fold row-level CV RMSE inversion (Holdings OLS vs structural IV)", float(s1["cv_rmse"]["iv"]), "0.0000", f"Holdings OLS CV RMSE = {s1['cv_rmse']['ols']:.4f} (strictly lower yet biased 2x)"),
    ]
    for off, (lbl, val, fmt, note) in enumerate(eq_sum_rows):
        r = 12 + off
        ws_eq.cell(r, 1, lbl).font = f_bold if off < 2 else f_body
        ws_eq.cell(r, 3, val).number_format = fmt
        ws_eq.cell(r, 3).font = f_win if off < 2 else f_body
        ws_eq.cell(r, 4, note).font = f_note
        for c_i in (1, 2, 3, 4):
            ws_eq.cell(r, c_i).border = b_grid
            if off < 2:
                ws_eq.cell(r, c_i).fill = fill_mint

    # Top 20 target-basket equities table
    ws_eq["A19"] = "3. Top 20 Equities in 2027 Target Reallocation Basket (Full-Matrix Clearing Impact)"
    ws_eq["A19"].font = f_sec
    N_eq = d1["N"]
    Aw_q4 = d1["A"][:, -1][:, None] * d1["W"][:, :, -1]
    b0_i = b0_g[cls]
    J_dem = np.diag((b0_i[:, None] * Aw_q4).sum(axis=0)) - (b0_i[:, None] * Aw_q4).T @ d1["W"][:, :, -1]
    M_mat = np.eye(N_eq) - (J_dem / d1["ME_q4"][:, None])
    dme_vec = np.linalg.solve(M_mat, (100.0 * v27) / d1["ME_q4"])
    top20 = np.argsort(-v27)[:20]

    for c_i, h in enumerate(["Ticker", "Issuer", "Sector", "Q4 2026 Mkt Cap (CHF M)", "Passive Share", "2027 Basket Weight", "Equilibrium dP/P (bps)"], 1):
        cell = ws_eq.cell(20, c_i, h)
        cell.fill = fill_sub
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")
        cell.border = b_grid
    for k_i, n_i in enumerate(top20, start=21):
        n_i = int(n_i)
        ws_eq.cell(k_i, 1, EQUITY_CATALOG[n_i][0]).font = f_bold
        ws_eq.cell(k_i, 2, EQUITY_CATALOG[n_i][2]).font = f_body
        ws_eq.cell(k_i, 3, EQUITY_CATALOG[n_i][4]).font = f_body
        ws_eq.cell(k_i, 4, float(d1["ME_q4"][n_i])).number_format = "#,##0.0"
        ws_eq.cell(k_i, 5, float(d1["pass_share_q4"][n_i])).number_format = "0.0%"
        ws_eq.cell(k_i, 6, float(v27[n_i])).number_format = "0.00%"
        ws_eq.cell(k_i, 7, float(dme_vec[n_i] * 1e4)).number_format = "0.00"
        for c_i in range(1, 8):
            ws_eq.cell(k_i, c_i).border = b_grid
            if k_i % 2 == 1:
                ws_eq.cell(k_i, c_i).fill = fill_ice

    for ci, w_col in enumerate([48, 30, 18, 36, 18, 18, 42], 1):
        ws_eq.column_dimensions[get_column_letter(ci)].width = w_col
    ws_eq.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # TAB 3: Sovereign Rate Stress
    # ------------------------------------------------------------------
    ws_rt["A1"] = "Sovereign-Rate Structural Sensitivity & 2027 Stress Capital Analysis"
    ws_rt["A1"].font = f_title
    ws_rt["A2"] = "2,000 Active Zurich/Eurozone Trading Days (2019-2026) | 14 Multi-Asset Sub-Sleeves | 4 Calendar Volatility Regimes"
    ws_rt["A2"].font = f_sub

    ws_rt["A4"] = "1. Observed vs. Structural Volatility Profile Across Market-Event Regimes"
    ws_rt["A4"].font = f_sec
    rt_hdrs = ["Calendar Regime", "Trading Days", "Observed Yield SD (pct pts)", "Observed Return SD (%)", "Observed Yield-Return Corr", "Structural Rate Shock SD", "Structural Equity Shock SD"]
    for c_i, h in enumerate(rt_hdrs, 1):
        cell = ws_rt.cell(5, c_i, h)
        cell.fill = fill_hdr
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = b_grid

    reg_stats = figures["step2_detail"]["regimes"]
    for r_idx, rname in enumerate(["Normal", "Policy_Auction", "Earnings_Peak", "Macro_CPI_QuarterEnd"], start=6):
        rs = reg_stats[rname]
        ws_rt.cell(r_idx, 1, rname).font = f_bold if rname == "Policy_Auction" else f_body
        ws_rt.cell(r_idx, 2, rs["days"]).number_format = "#,##0"
        ws_rt.cell(r_idx, 3, rs["obs_y1_sd_pct_pts"]).number_format = "0.0000"
        ws_rt.cell(r_idx, 4, rs["obs_y2_sd_pct"]).number_format = "0.0000"
        ws_rt.cell(r_idx, 5, rs["obs_corr"]).number_format = "+0.0000;-0.0000;0.0000"
        ws_rt.cell(r_idx, 6, rs["struct_rate_sd"]).number_format = "0.0000"
        ws_rt.cell(r_idx, 7, rs["struct_eq_sd"]).number_format = "0.0000"
        for c_i in range(1, 8):
            ws_rt.cell(r_idx, c_i).border = b_grid
            if rname == "Policy_Auction":
                ws_rt.cell(r_idx, c_i).fill = fill_mint

    ws_rt["A11"] = "2. Structural Rate-Feedback Parameters & 2027 21-Day 99% Stress Capital Build"
    ws_rt["A11"].font = f_sec
    # Cells C12..C18 with live formula in C17 for RC_rate!
    rt_params = [
        ("Structural sovereign-rate portfolio sensitivity (beta_struct, % per +100 bps)", float(s2["golden"][0]), "0.000", "Band: -5.087% to -4.440%"),
        ("Simultaneous intraday flight-to-safety yield feedback (alpha_fts)", float(s2["alpha_golden"]), "0.0000", "Pct pts yield move per +1% equity shock"),
        ("Equilibrium rate-shock multiplier |beta / (1 - alpha * beta)|", "=ABS(C12/(1-C13*C12))", "0.0000", "Equilibrium portfolio move per +100 bps exogenous shock"),
        ("Policy/Auction structural rate-shock daily SD (pct pts)", float(s2["sig1_pol_golden"]), "0.0000", "Decontaminated of intraday flight-to-safety variance"),
        ("2027 99% normal quantile (z_99) & stress horizon (trading days)", 2.326347874, "0.00000", "21 trading days per LVC-RISK-2027-SC"),
        ("2027 21-day 99% structural rate-stress capital ratio (RC_rate, % NAV)", "=C16*SQRT(21)*C14*C15", "0.000", "Band: 7.567% to 8.611% of NAV"),
        ("4-regime joint-diagonalization chi-squared (structural vs Pooled OLS)", float(s2["chi2"]["golden"]), "0.00", f"Pooled OLS chi2 = {s2['chi2']['ols']:.1f}; Policy-Day OLS chi2 = {s2['chi2']['pol_ols']:.1f}"),
    ]
    for off, (lbl, val, fmt, note) in enumerate(rt_params):
        r = 12 + off
        ws_rt.cell(r, 1, lbl).font = f_bold if off in (0, 5) else f_body
        ws_rt.cell(r, 3, val).number_format = fmt
        ws_rt.cell(r, 3).font = f_win if off in (0, 5) else f_body
        ws_rt.cell(r, 4, note).font = f_note
        for c_i in (1, 2, 3, 4):
            ws_rt.cell(r, c_i).border = b_grid
            if off in (0, 5):
                ws_rt.cell(r, c_i).fill = fill_mint

    ws_rt["A21"] = "3. Comparison Against Attenuated Regression Benchmarks (Refuted by 4-Regime Orthogonality)"
    ws_rt["A21"].font = f_sec
    for c_i, h in enumerate(["Benchmark Specification", "Estimated Duration (% per +100 bps)", "Implied RC_rate (% NAV)", "4-Regime Diag Chi2", "5-Fold CV RMSE"], 1):
        cell = ws_rt.cell(22, c_i, h)
        cell.fill = fill_sub
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = b_grid
    rt_bench = [
        ("Structural 4-Regime Simultaneous Identification (Adopted)", float(s2["golden"][0]), float(s2["golden"][1]), float(s2["chi2"]["golden"]), float(s2["cv_rmse"]["struct"])),
        ("Pooled Daily OLS (Wins 5-Fold CV; Contaminated by Feedback)", float(s2["ols"][0]), float(s2["ols"][1]), float(s2["chi2"]["ols"]), float(s2["cv_rmse"]["ols"])),
        ("Policy/Auction-Day Subset OLS (Equity Vol Also Elevated)", float(s2["pol_ols"][0]), float(s2["pol_ols"][1]), float(s2["chi2"]["pol_ols"]), None),
        ("Naive 2-Regime Covariance Ratio (Omits Intraday Feedback)", float(s2["one_fact"][0]), float(s2["one_fact"][1]), None, None),
    ]
    for off, row_vals in enumerate(rt_bench):
        r = 23 + off
        for c_i, val in enumerate(row_vals, 1):
            c = ws_rt.cell(r, c_i, val if val is not None else "-")
            c.border = b_grid
            c.font = f_win if off == 0 and c_i in (1, 2, 3) else f_body
            if off == 0:
                c.fill = fill_mint
            if c_i in (2, 3) and val is not None:
                c.number_format = "0.000"
            elif c_i == 4 and val is not None:
                c.number_format = "0.00"
            elif c_i == 5 and val is not None:
                c.number_format = "0.0000"

    for ci, w_col in enumerate([50, 30, 24, 24, 24, 24, 24], 1):
        ws_rt.column_dimensions[get_column_letter(ci)].width = w_col
    ws_rt.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # TAB 4: Private Buyout Valuation
    # ------------------------------------------------------------------
    ws_pe["A1"] = "Private Buyout Risk-Adjusted Cash-Flow Valuation & 2027 Forward Net Alpha"
    ws_pe["A1"].font = f_title
    ws_pe["A2"] = "320 Fully Liquidated Buyout Funds (1981-2020 Vintages) | 184 Public Benchmark Quarters (1981-2026) | Net-of-Carry Equal-Committed Basis"
    ws_pe["A2"].font = f_sub

    ws_pe["A4"] = "1. Public-Market Discount Factor Calibration & Forward 2027 Buyout Alpha Build"
    ws_pe["A4"].font = f_sec
    pe_rows = [
        ("Public-market discount factor intercept (a, per quarter)", float(s3["sdf_golden"][0]), "0.0000", "Jointly prices Treasury RF and public equity MKT"),
        ("Public-market discount factor risk-aversion slope (b)", float(s3["sdf_golden"][1]), "0.0000", "16-qtr RF/MKT/1.5x-geared max Euler error = 1.23%"),
        ("Historical liquidated buyout risk-adjusted value multiple (GPME_hist)", float(s3["golden"][0]), "0.0000", "Band: 0.9224x to 0.9795x (below 1.00x fair value)"),
        ("Historical annualized net risk-adjusted buyout alpha (200 bps fee basis)", float(s3["golden"][1] - 40.0), "0.0", "Continuously compounded zero-NPV excess rate (bps/yr)"),
        ("Negotiated 2027 co-investment management-fee rebate (bps/yr)", 40.0, "+0.0", "160 bps/yr 2027 schedule vs 200 bps/yr historical"),
        ("Forward 2027 private-buyout risk-adjusted net alpha (alpha_pe_2027, bps/yr)", "=C8+C9", "0.0", "Band: -186.6 to -87.39 bps/yr"),
        ("Independent Cash-Flow CAPM systematic buyout beta cross-check", float(s3["b_dlp"]), "0.000", f"Confirms high buyout beta vs 4-lag de-smoothed NAV beta {s3['beta_dimson']:.3f}"),
    ]
    for off, (lbl, val, fmt, note) in enumerate(pe_rows):
        r = 5 + off
        ws_pe.cell(r, 1, lbl).font = f_bold if off in (2, 5) else f_body
        ws_pe.cell(r, 3, val).number_format = fmt
        ws_pe.cell(r, 3).font = f_win if off in (2, 5) else f_body
        ws_pe.cell(r, 4, note).font = f_note
        for c_i in (1, 2, 3, 4):
            ws_pe.cell(r, c_i).border = b_grid
            if off in (2, 5):
                ws_pe.cell(r, c_i).fill = fill_mint

    ws_pe["A14"] = "2. Valuation Comparison Across Cash-Flow and Appraisal Methods"
    ws_pe["A14"].font = f_sec
    for c_i, h in enumerate(["Valuation Method", "Implied Value Multiple", "Forward 2027 Net Alpha (bps/yr)", "16-Qtr Euler Error / Diagnostic"], 1):
        c = ws_pe.cell(15, c_i, h)
        c.fill = fill_sub
        c.font = f_hdr
        c.alignment = Alignment(horizontal="center")
        c.border = b_grid
    pe_comp = [
        ("Market-Consistent Exponential-Affine Discount Factor (Adopted)", float(s3["golden"][0]), float(s3["golden"][1]), f"Max Euler error {s3['euler_err_pct']['golden']:.2f}% across RF/MKT/1.5x"),
        ("Cash-Flow CAPM GMM Cross-Check (beta = 2.012)", float(s3["variants"][3][1]), float(s3["variants"][3][2]), "Directly prices buyout cash flows without NAV appraisals"),
        ("Unit-Beta Public Market Equivalent (KS-PME, b = 1)", float(s3["ks_pme"][0]), float(s3["ks_pme"][1]), f"Fails 16-qtr RF/MKT/1.5x Euler pricing by {s3['euler_err_pct']['ks_pme']:.2f}%"),
        ("4-Lag De-Smoothed Interim NAV Beta (beta = 1.187)", float(s3["dimson"][0]), float(s3["dimson"][1]), f"Raises NAV R^2 from {s3['nav_r2'][0]:.4f} to {s3['nav_r2'][1]:.4f} yet misses true beta by 0.825"),
        ("Raw Interim NAV CAPM (beta = 0.453)", float(s3["navraw"][0]), float(s3["navraw"][1]), "Severely attenuated by appraisal smoothing and mark damping"),
    ]
    for off, rv in enumerate(pe_comp):
        r = 16 + off
        for c_i, val in enumerate(rv, 1):
            c = ws_pe.cell(r, c_i, val)
            c.border = b_grid
            c.font = f_win if off == 0 and c_i <= 3 else f_body
            if off == 0:
                c.fill = fill_mint
            if c_i == 2:
                c.number_format = "0.0000"
            elif c_i == 3:
                c.number_format = "+0.0;-0.0;0.0"

    # Vintage decade summary table across all 320 settled funds
    ws_pe["A23"] = "3. Settled Buyout Program Vintage-Decade Summary (320 Funds, Equal-Committed Basis)"
    ws_pe["A23"].font = f_sec
    for c_i, h in enumerate(["Vintage Cohort", "Funds", "Mean Raw TVPI", "Risk-Adjusted Value Multiple", "Forward 2027 Net Alpha (bps/yr)"], 1):
        c = ws_pe.cell(24, c_i, h)
        c.fill = fill_sub
        c.font = f_hdr
        c.alignment = Alignment(horizontal="center")
        c.border = b_grid
    a_g, b_g = s3["sdf_golden"]
    decades = [("1981-1990", 0, 39), ("1991-2000", 40, 79), ("2001-2010", 80, 119), ("2011-2020", 120, 160)]
    for off, (dlbl, qlo, qhi) in enumerate(decades):
        r = 25 + off
        idx_d = np.where((d3["vintages"] >= qlo) & (d3["vintages"] <= qhi))[0]
        tvpi_d = float(np.mean(d3["dists"][idx_d].sum(axis=1) / d3["calls"][idx_d].sum(axis=1)))
        gp_d, al_d = core._s3_evaluate_gpme(d3["calls"], d3["dists"], d3["vintages"], d3["log_Rm"], a_g, b_g, d3["fee_rebate_2027"], fund_idx=idx_d)
        ws_pe.cell(r, 1, dlbl).font = f_bold
        ws_pe.cell(r, 2, int(len(idx_d))).number_format = "#,##0"
        ws_pe.cell(r, 3, tvpi_d).number_format = "0.00\"x\""
        ws_pe.cell(r, 4, gp_d).number_format = "0.0000\"x\""
        ws_pe.cell(r, 5, al_d).number_format = "+0.0;-0.0;0.0"
        for c_i in range(1, 6):
            ws_pe.cell(r, c_i).border = b_grid
            if off % 2 == 1:
                ws_pe.cell(r, c_i).fill = fill_ice

    for ci, w_col in enumerate([54, 22, 26, 58, 28], 1):
        ws_pe.column_dimensions[get_column_letter(ci)].width = w_col
    ws_pe.freeze_panes = "A5"

    # ------------------------------------------------------------------
    # TAB 5: Mandate RAROC Ranking (live Excel formulas referencing Tabs 2, 3, 4!)
    # ------------------------------------------------------------------
    ws_rk["A1"] = "2027 Strategic Restructuring Mandate RAROC Ranking (2027-2031 Cycle, H = 5.0 Years)"
    ws_rk["A1"].font = f_title
    ws_rk["A2"] = "RAROC_k = [mu_pub_k + w_pe_k * alpha_pe_2027 - (Q_pub_k / 100) * (c_imp / 5.0) - fee_k] / SQRT(rc_base_k^2 + (d_rate_k * RC_rate)^2)"
    ws_rk["A2"].font = f_sub

    ws_rk["A4"] = "Linked Structural Inputs"
    ws_rk["A4"].font = f_sec
    ws_rk["A5"], ws_rk["B5"], ws_rk["C5"] = "Basket Reallocation Price Impact c_imp (bps/100M)", "='Equity Market Clearing'!C13", "bps per CHF 100M"
    ws_rk["A6"], ws_rk["B6"], ws_rk["C6"] = "2027 21-Day 99% Rate-Stress Capital Ratio RC_rate (% NAV)", "='Sovereign Rate Stress'!C17", "% of NAV"
    ws_rk["A7"], ws_rk["B7"], ws_rk["C7"] = "Forward 2027 Private-Buyout Net Alpha alpha_pe_2027 (bps/yr)", "='Private Buyout Valuation'!C10", "bps/yr"
    ws_rk["A8"], ws_rk["B8"], ws_rk["C8"] = "Strategic Amortization Horizon H (years)", 5.0, "years (2027-2031)"
    for r, fmt in [(5, "0.00"), (6, "0.000"), (7, "+0.0;-0.0;0.0"), (8, "0.0")]:
        ws_rk.cell(r, 1).font = f_bold
        ws_rk.cell(r, 2).number_format = fmt
        ws_rk.cell(r, 2).font = f_win
        ws_rk.cell(r, 2).fill = fill_mint
        ws_rk.cell(r, 3).font = f_note
        for ci in (1, 2, 3):
            ws_rk.cell(r, ci).border = b_grid

    ws_rk["A10"] = "Full Candidate Mandate Comparison (Live Charter Formulas)"
    ws_rk["A10"].font = f_sec
    rk_hdrs = [
        "Candidate Mandate", "Public Excess mu_pub (bps/yr)", "Equity Realloc Q_pub (CHF M)",
        "Buyout Weight w_pe", "Rate Mult d_rate", "Baseline Cap rc_base (%)", "Fee (bps/yr)",
        "Buyout Alpha Contrib (bps/yr)", "Amortized Impact Drag (bps/yr)", "Net Excess Return (bps/yr)",
        "Total Stress Capital (% NAV)", "Forward RAROC (bps/yr per 1%)", "Rank",
    ]
    for c_i, h in enumerate(rk_hdrs, 1):
        c = ws_rk.cell(11, c_i, h)
        c.fill = fill_hdr
        c.font = f_hdr
        c.alignment = Alignment(horizontal="center", wrap_text=True)
        c.border = b_grid

    order_codes = ["Hedged_MultiFactor", "Buyout_Expansion", "Core_Equity_Tilt", "Unhedged_Balanced"]
    for idx_m, code in enumerate(order_codes, start=12):
        p = core.MANDATES[code]
        ws_rk.cell(idx_m, 1, MANDATE_DISPLAY[code]).font = f_win if code == "Hedged_MultiFactor" else f_bold
        ws_rk.cell(idx_m, 2, p["mu_pub"]).number_format = "0.0"
        ws_rk.cell(idx_m, 3, p["Q_pub"]).number_format = "#,##0.0"
        ws_rk.cell(idx_m, 4, p["w_pe"]).number_format = "0.00"
        ws_rk.cell(idx_m, 5, p["d_rate"]).number_format = "0.00"
        ws_rk.cell(idx_m, 6, p["rc_base"]).number_format = "0.00"
        ws_rk.cell(idx_m, 7, p["fee"]).number_format = "0.0"
        ws_rk.cell(idx_m, 8, f"=D{idx_m}*$B$7").number_format = "+0.00;-0.00;0.00"
        ws_rk.cell(idx_m, 9, f"=(C{idx_m}/100)*($B$5/$B$8)").number_format = "0.00"
        ws_rk.cell(idx_m, 10, f"=B{idx_m}+H{idx_m}-I{idx_m}-G{idx_m}").number_format = "0.00"
        ws_rk.cell(idx_m, 11, f"=SQRT(F{idx_m}^2+(E{idx_m}*$B$6)^2)").number_format = "0.00"
        ws_rk.cell(idx_m, 12, f"=J{idx_m}/K{idx_m}").number_format = "0.00"
        ws_rk.cell(idx_m, 13, f"=RANK(L{idx_m},$L$12:$L$15)").number_format = "0"
        for c_i in range(1, 14):
            ws_rk.cell(idx_m, c_i).border = b_grid
            if code == "Hedged_MultiFactor":
                ws_rk.cell(idx_m, c_i).fill = fill_mint
                if c_i >= 10:
                    ws_rk.cell(idx_m, c_i).font = f_win

    ws_rk["A18"] = "Governance Notes, Definitions & Charter Exclusions"
    ws_rk["A18"].font = f_sec
    notes = [
        "1. As-Of Date & Cycle: All market data reconciled as of December 31, 2026 for the five-year 2027-2031 strategic cycle (H = 5.0 years, Charter LVC-IC-2026-12R).",
        "2. Valuation & Rounding: All intermediate figures run at unrounded double precision in CHF; displayed figures follow domain-specific reporting precision matching the trustee slide deck.",
        "3. Scope Exclusions: Statutory BVG actuarial obligations, direct Swiss real estate holdings, currency-hedging forward roll quotes (already net in mu_pub), and 2025 securities-lending fees sit outside charter scope.",
        "4. Tie-Break Rule: Lower total stress risk capital breaks exact RAROC ties; no tie occurs (+9.12 RAROC point advantage over runner-up Buyout Expansion).",
    ]
    for off, ntxt in enumerate(notes, start=19):
        ws_rk.cell(off, 1, ntxt).font = f_note

    for ci, w_col in enumerate([52, 16, 16, 14, 14, 15, 13, 16, 16, 16, 16, 17, 9], 1):
        ws_rk.column_dimensions[get_column_letter(ci)].width = w_col
    ws_rk.freeze_panes = "A12"

    # ------------------------------------------------------------------
    # TAB 1: Executive Recommendation (Active on open! Links directly to Tabs 2-5)
    # ------------------------------------------------------------------
    ws_exec["A1"] = "Limmat Vorsorge Cooperative - 2027 Strategic Restructuring Mandate Recommendation"
    ws_exec["A1"].font = f_title
    ws_exec["A2"] = (
        "Recommendation: Select the Hedged Multi-Factor Equity mandate for the 2027-2031 cycle, "
        "rejecting Buyout Expansion, Core Equity Tilt, and Unhedged Balanced."
    )
    ws_exec["A2"].font = Font(name="Calibri", size=11, bold=True, color=TEAL)
    ws_exec["A2"].fill = fill_mint
    for ci in range(1, 7):
        ws_exec.cell(2, ci).fill = fill_mint
        ws_exec.cell(2, ci).border = b_top_bot

    ws_exec["A4"] = "1. Candidate 2027 Mandate Comparison (Linked to Mandate RAROC Ranking)"
    ws_exec["A4"].font = f_sec
    for c_i, h in enumerate(["Candidate Mandate", "Net Excess Return (bps/yr)", "Stress Risk Capital (% NAV)", "Forward RAROC (bps/yr per 1%)", "Rank", "Decision"], 1):
        c = ws_exec.cell(5, c_i, h)
        c.fill = fill_hdr
        c.font = f_hdr
        c.alignment = Alignment(horizontal="center", wrap_text=True)
        c.border = b_grid

    for off, code in enumerate(order_codes):
        r = 6 + off
        rk_r = 12 + off
        ws_exec.cell(r, 1, f"='Mandate RAROC Ranking'!A{rk_r}").font = f_win if off == 0 else f_bold
        ws_exec.cell(r, 2, f"='Mandate RAROC Ranking'!J{rk_r}").number_format = "0.00"
        ws_exec.cell(r, 3, f"='Mandate RAROC Ranking'!K{rk_r}").number_format = "0.00"
        ws_exec.cell(r, 4, f"='Mandate RAROC Ranking'!L{rk_r}").number_format = "0.00"
        ws_exec.cell(r, 5, f"='Mandate RAROC Ranking'!M{rk_r}").number_format = "0"
        ws_exec.cell(r, 6, "RECOMMENDED" if off == 0 else "Rejected").font = f_win if off == 0 else f_body
        for ci in range(1, 7):
            ws_exec.cell(r, ci).border = b_grid
            if off == 0:
                ws_exec.cell(r, ci).fill = fill_mint
                if ci in (2, 3, 4, 5):
                    ws_exec.cell(r, ci).font = f_win

    ws_exec["A11"] = "Winning RAROC Advantage over Runner-Up (Buyout Expansion)"
    ws_exec["A11"].font = f_bold
    ws_exec["D11"] = "=D6-D7"
    ws_exec["D11"].number_format = "+0.00"
    ws_exec["D11"].font = f_win
    ws_exec["D11"].fill = fill_mint
    ws_exec["E11"] = "bps/yr per 1% cap"
    ws_exec["E11"].font = f_note

    ws_exec["A13"] = "2. Headline Single-Step Structural Outputs"
    ws_exec["A13"].font = f_sec
    for c_i, h in enumerate(["Structural Quantity", "Estimate", "Unit", "Defensible Band", "Primary Schedule", "Hurried Benchmark (Refuted)"], 1):
        c = ws_exec.cell(14, c_i, h)
        c.fill = fill_sub
        c.font = f_hdr
        c.alignment = Alignment(horizontal="center", wrap_text=True)
        c.border = b_grid

    hl_rows = [
        ("Active institutional equity price elasticity (zeta_active)", "='Equity Market Clearing'!C12", "0.0000", "elasticity", "0.5282 to 0.5640", "Equity Market Clearing", "0.2233 (Holdings OLS)"),
        ("2027 basket reallocation price impact (c_imp)", "='Equity Market Clearing'!C13", "0.00", "bps / CHF 100M", "36.20 to 47.77", "Equity Market Clearing", "77.02 (Holdings OLS)"),
        ("Structural sovereign-rate portfolio sensitivity (beta_struct)", "='Sovereign Rate Stress'!C12", "0.000", "% per +100 bps", "-5.087 to -4.440", "Sovereign Rate Stress", "+0.426 (Pooled OLS)"),
        ("2027 21-day 99% rate-stress capital ratio (RC_rate)", "='Sovereign Rate Stress'!C17", "0.000", "% of NAV", "7.567 to 8.611", "Sovereign Rate Stress", "0.803% (Pooled OLS)"),
        ("Historical private-buyout risk-adjusted multiple (GPME_hist)", "='Private Buyout Valuation'!C7", "0.0000", "multiple (x)", "0.9224 to 0.9795", "Private Buyout Valuation", "1.0781x (Unit-Beta PME)"),
        ("Forward 2027 private-buyout net alpha (alpha_pe_2027)", "='Private Buyout Valuation'!C10", "+0.0;-0.0;0.0", "bps/yr", "-186.6 to -87.39", "Private Buyout Valuation", "+307.3 bps/yr (Unit-Beta PME)"),
    ]
    for off, (lbl, fml, fmt, unit, band_s, tab_ref, hur_s) in enumerate(hl_rows):
        r = 15 + off
        ws_exec.cell(r, 1, lbl).font = f_bold
        ws_exec.cell(r, 2, fml).number_format = fmt
        ws_exec.cell(r, 2).font = f_win
        ws_exec.cell(r, 3, unit).font = f_body
        ws_exec.cell(r, 4, band_s).font = f_body
        ws_exec.cell(r, 5, tab_ref).font = f_note
        ws_exec.cell(r, 6, hur_s).font = f_note
        for ci in range(1, 7):
            ws_exec.cell(r, ci).border = b_grid
            if off % 2 == 1:
                ws_exec.cell(r, ci).fill = fill_ice

    ws_exec["A23"] = "Prepared for the Limmat Vorsorge Cooperative Board of Trustees | Valuation As-Of: December 31, 2026 | Charter Reference: LVC-IC-2026-12R"
    ws_exec["A23"].font = f_note

    for ci, w_col in enumerate([48, 22, 22, 24, 24, 28], 1):
        ws_exec.column_dimensions[get_column_letter(ci)].width = w_col
    ws_exec.freeze_panes = "A6"

    for ws in (ws_exec, ws_eq, ws_rt, ws_pe, ws_rk):
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    out_path = os.path.join(golden_dir, "limmat_2027_mandate_analysis.xlsx")
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Tiziana Hunziker",
        last_by="Marcello Hirt",
        created="2027-01-04T09:18:12Z",
        modified="2027-01-04T15:42:36Z",
        title="Limmat Vorsorge Cooperative - 2027 Strategic Restructuring Mandate Analysis",
        excel=True,
        company=ORG,
    )
    return out_path


# =============================================================================
# GOLDEN DELIVERABLE 2: limmat_2027_trustee_briefing.pptx
# =============================================================================
def _save_clean_png(fig):
    """Save matplotlib figure to PNG bytes with zero generator software/timestamp metadata chunks."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)
    raw = buf.getvalue()
    # Strip any tEXt / iTXt / zTXt chunks deterministically
    out = bytearray(raw[:8])
    pos = 8
    while pos + 8 <= len(raw):
        ln = int.from_bytes(raw[pos:pos + 4], "big")
        ctype = raw[pos + 4:pos + 8]
        chunk = raw[pos:pos + 12 + ln]
        if ctype not in (b"tEXt", b"iTXt", b"zTXt", b"tIME"):
            out.extend(chunk)
        pos += 12 + ln
    return io.BytesIO(bytes(out))


def build_golden_pptx(golden_dir, figures, solved):
    """Build concise 6-slide 16:9 Board of Trustees briefing opening on Slide 1 with the call
    and headline figures, with clean custom institutional styling and charts."""
    s1, s2, s3 = solved
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    C_NAVY = PptxRGB(0x1B, 0x36, 0x5D)
    C_TEAL = PptxRGB(0x0F, 0x76, 0x6E)
    C_SLATE = PptxRGB(0x33, 0x4E, 0x68)
    C_MUTED = PptxRGB(0x62, 0x7D, 0x98)
    C_INK = PptxRGB(0x10, 0x2A, 0x43)
    C_BG_MINT = PptxRGB(0xE6, 0xFF, 0xFA)
    C_BG_ICE = PptxRGB(0xF0, 0xF4, 0xF8)
    C_WHITE = PptxRGB(0xFF, 0xFF, 0xFF)
    C_BORDER = PptxRGB(0xCB, 0xD5, 0xE0)

    def _new_slide(title_text, slide_no, source_note):
        # Layout 5 is Title Only -> gives a real <p:ph type="title"/> read by postprocess.normalize_pptx!
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        # Subtle top accent bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_NAVY
        bar.line.fill.background()

        title_ph = slide.shapes.title
        title_ph.left = Inches(0.55)
        title_ph.top = Inches(0.22)
        title_ph.width = Inches(12.2)
        title_ph.height = Inches(0.68)
        tf = title_ph.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = PptxPt(21)
        p.font.bold = True
        p.font.color.rgb = C_NAVY

        # Thin divider under title
        div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.95), Inches(12.23), Inches(0.02))
        div.fill.solid()
        div.fill.fore_color.rgb = C_BORDER
        div.line.fill.background()

        # Footer source strip + slide number
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(11.0), Inches(0.32))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Limmat Vorsorge Cooperative | {source_note} | As-Of December 31, 2026"
        fp.font.name = "Calibri"
        fp.font.size = PptxPt(9)
        fp.font.color.rgb = C_MUTED

        sn = slide.shapes.add_textbox(Inches(12.1), Inches(7.05), Inches(0.68), Inches(0.32))
        sp = sn.text_frame.paragraphs[0]
        sp.alignment = PP_ALIGN.RIGHT
        sp.text = f"{slide_no} / 6"
        sp.font.name = "Calibri"
        sp.font.size = PptxPt(9)
        sp.font.bold = True
        sp.font.color.rgb = C_SLATE
        return slide

    def _add_card(slide, left, top, width, height, label, value, sub, accent=C_NAVY, bg=C_BG_ICE):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        box.fill.solid()
        box.fill.fore_color.rgb = bg
        box.line.color.rgb = C_BORDER
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.14)
        tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.10)
        p1 = tf.paragraphs[0]
        p1.text = label
        p1.font.name = "Calibri"
        p1.font.size = PptxPt(10)
        p1.font.bold = True
        p1.font.color.rgb = C_SLATE
        p2 = tf.add_paragraph()
        p2.text = value
        p2.font.name = "Calibri"
        p2.font.size = PptxPt(21)
        p2.font.bold = True
        p2.font.color.rgb = accent
        p3 = tf.add_paragraph()
        p3.text = sub
        p3.font.name = "Calibri"
        p3.font.size = PptxPt(9.5)
        p3.font.color.rgb = C_MUTED

    # ------------------------------------------------------------------
    # SLIDE 1: Opening Recommendation + 6 Headline Figures
    # ------------------------------------------------------------------
    sl1 = _new_slide(
        "Adopt Hedged Multi-Factor Equity for the 2027-2031 Cycle (RAROC 69.28 vs. 60.15 Runner-Up)",
        1, "Charter LVC-IC-2026-12R Executive Recommendation",
    )
    banner = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.12), Inches(12.23), Inches(1.08))
    banner.fill.solid()
    banner.fill.fore_color.rgb = C_BG_MINT
    banner.line.color.rgb = C_TEAL
    btf = banner.text_frame
    btf.word_wrap = True
    btf.margin_left = Inches(0.22)
    btf.margin_top = Inches(0.14)
    bp1 = btf.paragraphs[0]
    bp1.text = "Board Recommendation: Select the Hedged Multi-Factor Equity mandate for 2027-2031, rejecting Buyout Expansion, Core Equity Tilt, and Unhedged Balanced."
    bp1.font.name = "Calibri"
    bp1.font.size = PptxPt(15)
    bp1.font.bold = True
    bp1.font.color.rgb = C_TEAL
    bp2 = btf.add_paragraph()
    bp2.text = "Forward RAROC reaches 69.28 bps/yr per 1% stress capital (+9.12 above Buyout Expansion at 60.15; +10.55 above Core Equity Tilt at 58.73; +31.23 above Unhedged Balanced at 38.05)."
    bp2.font.name = "Calibri"
    bp2.font.size = PptxPt(11.5)
    bp2.font.color.rgb = C_INK

    # 6 Headline KPI cards (2 rows x 3 columns)
    cards = [
        ("Active Equity Price Elasticity (zeta_active)", f"{figures['S1_zeta_active']:.4f}", "Band: 0.5282 to 0.5640 | Inelastic clearing", C_NAVY),
        ("2027 Basket Clearing Impact (c_imp)", f"{figures['S1_c_imp_100m']:.2f} bps/100M", "Band: 36.20 to 47.77 | 47.9% passive basket", C_NAVY),
        ("Sovereign-Rate Sensitivity (beta_struct)", f"{figures['S2_beta_struct']:.3f}% / +100bp", "Band: -5.087% to -4.440% | Feedback removed", C_TEAL),
        ("2027 21-Day 99% Rate-Stress Capital", f"{figures['S2_rc_rate_2027']:.3f}% NAV", "Band: 7.567% to 8.611% | Policy/Auction regime", C_TEAL),
        ("Buyout Risk-Adjusted Multiple (GPME)", f"{figures['S3_gpme_ratio']:.4f}x", "Band: 0.9224x to 0.9795x | 320 settled funds", C_SLATE),
        ("Forward 2027 Buyout Net Alpha", f"{figures['S3_alpha_pe_2027']:.1f} bps/yr", "Band: -186.6 to -87.39 | Incl. +40 bps rebate", C_SLATE),
    ]
    for idx_c, (lbl, val, sub, acc) in enumerate(cards):
        col = idx_c % 3
        row = idx_c // 3
        _add_card(sl1, 0.55 + col * 4.16, 2.42 + row * 1.65, 3.92, 1.44, lbl, val, sub, accent=acc)

    # Bottom concise synthesis line
    syn = sl1.shapes.add_textbox(Inches(0.55), Inches(5.85), Inches(12.23), Inches(0.95))
    stf = syn.text_frame
    stf.word_wrap = True
    sp1 = stf.paragraphs[0]
    sp1.text = "Why standard shortcuts fail: Holdings OLS inflates equity reallocation cost nearly 2x (77.02 bps/100M), Pooled OLS reverses rate sensitivity (+0.426% vs -4.841%), and unit-beta PME or de-smoothed NAVs overstate buyout alpha (+187 to +307 bps/yr), jointly misdirecting capital into Buyout Expansion (102.0-114.1 apparent RAROC)."
    sp1.font.name = "Calibri"
    sp1.font.size = PptxPt(11)
    sp1.font.color.rgb = C_INK

    # ------------------------------------------------------------------
    # SLIDE 2: Mandate RAROC Ranking Chart + Table
    # ------------------------------------------------------------------
    sl2 = _new_slide(
        "Hedged Multi-Factor Equity Clears Buyout Expansion by +9.12 RAROC Points",
        2, "Mandate RAROC Ranking (H = 5.0 Years, 2027-2031 Cycle)",
    )
    fig, ax = plt.subplots(figsize=(6.4, 4.3))
    m_order = ["Unhedged_Balanced", "Core_Equity_Tilt", "Buyout_Expansion", "Hedged_MultiFactor"]
    m_lbls = [MANDATE_DISPLAY[k] for k in m_order]
    m_vals = [figures["combine"]["raroc_golden"][k] for k in m_order]
    bar_cols = ["#9FB3C8", "#627D98", "#486581", "#0F766E"]
    bars = ax.barh(m_lbls, m_vals, color=bar_cols, height=0.56, edgecolor="none")
    ax.axvline(60.15, color="#B45309", linestyle="--", linewidth=1.2, label="Runner-up: 60.15")
    for b_obj, v in zip(bars, m_vals):
        ax.text(v + 1.0, b_obj.get_y() + b_obj.get_height() / 2, f"{v:.2f}", va="center", fontsize=10, fontweight="bold", color="#102A43")
    ax.set_xlim(0, 82)
    ax.set_xlabel("Forward RAROC (bps/yr per 1% Stress Capital)", fontsize=10, color="#102A43")
    ax.set_title("2027 Strategic Mandate RAROC Comparison", fontsize=11.5, fontweight="bold", color="#1B365D", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    sl2.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.22), width=Inches(6.55))

    # Right side compact table
    tbl_sh = sl2.shapes.add_table(5, 4, Inches(7.30), Inches(1.30), Inches(5.48), Inches(3.20))
    tbl = tbl_sh.table
    headers2 = ["Mandate", "Net Excess\n(bps/yr)", "Stress Cap\n(% NAV)", "RAROC"]
    for ci, h in enumerate(headers2):
        cell = tbl.cell(0, ci)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.name = "Calibri"
            p.font.size = PptxPt(10)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
            p.alignment = PP_ALIGN.CENTER
    for r_i, code in enumerate(["Hedged_MultiFactor", "Buyout_Expansion", "Core_Equity_Tilt", "Unhedged_Balanced"], start=1):
        md = figures["combine"]["mandates"][code]
        vals = [MANDATE_DISPLAY[code], f"{md['net_excess_bps_yr']:.2f}", f"{md['total_stress_cap_pct']:.2f}%", f"{md['raroc']:.2f}"]
        for ci, v in enumerate(vals):
            cell = tbl.cell(r_i, ci)
            cell.text = v
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_BG_MINT if r_i == 1 else (C_BG_ICE if r_i % 2 == 0 else C_WHITE)
            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = PptxPt(10)
                p.font.bold = (r_i == 1 or ci == 3)
                p.font.color.rgb = C_TEAL if r_i == 1 else C_INK
                p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.RIGHT

    tb2 = sl2.shapes.add_textbox(Inches(7.30), Inches(4.72), Inches(5.48), Inches(2.0))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2a = tf2.paragraphs[0]
    p2a.text = "Structural Drivers of the +9.12 Margin:"
    p2a.font.name = "Calibri"
    p2a.font.size = PptxPt(11.5)
    p2a.font.bold = True
    p2a.font.color.rgb = C_NAVY
    for line in [
        "1. Core Equity Tilt (Q_pub = CHF 2.15B) absorbs 167.5 bps/yr of amortized clearing drag vs 76.4 bps/yr for Hedged Multi-Factor.",
        "2. Unhedged Balanced (d_rate = 1.48) incurs 12.96% total stress capital once true 8.091% rate stress replaces attenuated OLS.",
        "3. Buyout Expansion (w_pe = 0.52) suffers -73.6 bps/yr of negative risk-adjusted buyout drag after correcting beta=1 PME and NAV smoothing.",
    ]:
        px = tf2.add_paragraph()
        px.text = line
        px.font.name = "Calibri"
        px.font.size = PptxPt(10)
        px.font.color.rgb = C_INK

    # ------------------------------------------------------------------
    # SLIDE 3: Step 1 - Equity Reallocation Clearing Impact
    # ------------------------------------------------------------------
    sl3 = _new_slide(
        "Inelastic Passive Ownership Drives 38.96 bps/CHF 100M Reallocation Impact on 2027 Basket",
        3, "Equity Market Clearing | 48 Funds + Residual Float, 80 Equities, 16 Quarters",
    )
    fig, ax = plt.subplots(figsize=(6.5, 4.35))
    s1_names = ["Return-on-Flow\nOLS", "Pooled IV\n(No Split)", "Structural\n(Adopted)", "Lagged-ME\n2SLS", "Holdings\nOLS / FE"]
    s1_vals = [s1["direct"][1], s1["one_fact"][1], s1["golden"][1], s1["lagme"][1], s1["ols"][1]]
    s1_cols = ["#9FB3C8", "#B45309", "#0F766E", "#991B1B", "#991B1B"]
    bars = ax.bar(s1_names, s1_vals, color=s1_cols, width=0.52)
    ax.tick_params(axis="x", labelsize=8.5)
    ax.axhspan(figures["S1_c_imp_100m_band"][0], figures["S1_c_imp_100m_band"][1], color="#0F766E", alpha=0.12, label="Defensible band (36.2-47.8)")
    for b_obj, v in zip(bars, s1_vals):
        ax.text(b_obj.get_x() + b_obj.get_width() / 2, v + 1.8, f"{v:.1f}", ha="center", fontsize=9.5, fontweight="bold", color="#102A43")
    ax.set_ylim(0, 90)
    ax.set_ylabel("Clearing Price Impact (bps per CHF 100M)", fontsize=10, color="#102A43")
    ax.set_title("2027 Target Basket Reallocation Impact by Method", fontsize=11, fontweight="bold", color="#1B365D", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    sl3.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.22), width=Inches(6.65))

    _add_card(sl3, 7.45, 1.25, 2.55, 1.35, "Active Elasticity", f"{figures['S1_zeta_active']:.4f}", "Band: 0.5282-0.5640", accent=C_TEAL, bg=C_BG_MINT)
    _add_card(sl3, 10.22, 1.25, 2.55, 1.35, "Basket Impact", f"{figures['S1_c_imp_100m']:.2f} bps", "per CHF 100M deployed", accent=C_TEAL, bg=C_BG_MINT)
    tb3 = sl3.shapes.add_textbox(Inches(7.45), Inches(2.85), Inches(5.32), Inches(3.85))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    for idx_t, txt in enumerate([
        "Why Standard Holdings Regressions Misprice Impact:",
        "1. Self-Confirming CV Trap: Holdings OLS wins 5-fold row-level CV RMSE (0.4917 vs 0.5668) because persistent stock-level latent demand moves market cap and weights together, inflating beta_ME and doubling clearing impact to 77.02 bps/100M.",
        "2. Invalid Standard IVs: Lagged-ME 2SLS (72.91) and realized-peer 2SLS (72.96) remain confounded by AR(1) common demand and fail exogenous mandate-capacity orthogonality at |t| = 61.14 and 64.97 (vs 0.00 structural).",
        f"3. Passive Ownership Concentration: Passive indexers (zero price elasticity, beta_ME = 1.00) hold {figures['step1_detail']['basket_passive_share_pct']:.1f}% of the 2027 target basket vs {figures['step1_detail']['market_passive_share_pct']:.1f}% equal-weighted across the 80 equities ({figures['step1_detail']['market_passive_cap_share_pct']:.1f}% cap-weighted), so pooled elasticity (24.19 bps/100M) sharply understates clearing pressure.",
    ]):
        p = tf3.paragraphs[0] if idx_t == 0 else tf3.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = PptxPt(11.5 if idx_t == 0 else 10.2)
        p.font.bold = (idx_t == 0)
        p.font.color.rgb = C_NAVY if idx_t == 0 else C_INK
        p.space_after = PptxPt(7)

    # ------------------------------------------------------------------
    # SLIDE 4: Step 2 - Sovereign-Rate Stress Capital
    # ------------------------------------------------------------------
    sl4 = _new_slide(
        "Simultaneous Flight-to-Safety Masks -4.841% Rate Sensitivity and 8.091% Stress Capital",
        4, "Sovereign Rate Stress | 2,000 Active Trading Days, 14 Sub-Sleeves, 4 Regimes",
    )
    fig, ax = plt.subplots(figsize=(6.5, 4.35))
    s2_names = ["Normal-Day\nOLS", "Pooled OLS\n(Wins CV)", "Policy-Day\nOLS", "2-Regime\nRatio", "4-Regime\nStructural"]
    s2_vals = [s2["norm_ols"][1], s2["ols"][1], s2["pol_ols"][1], s2["one_fact"][1], s2["golden"][1]]
    s2_cols = ["#9FB3C8", "#991B1B", "#991B1B", "#B45309", "#0F766E"]
    bars = ax.bar(s2_names, s2_vals, color=s2_cols, width=0.52)
    ax.tick_params(axis="x", labelsize=8.5)
    ax.axhspan(figures["S2_rc_rate_2027_band"][0], figures["S2_rc_rate_2027_band"][1], color="#0F766E", alpha=0.12, label="Defensible band (7.57%-8.61%)")
    for b_obj, v in zip(bars, s2_vals):
        ax.text(b_obj.get_x() + b_obj.get_width() / 2, v + 0.22, f"{v:.2f}%", ha="center", fontsize=9.5, fontweight="bold", color="#102A43")
    ax.set_ylim(0, 10.2)
    ax.set_ylabel("21-Day 99% Rate-Stress Capital (% of NAV)", fontsize=10, color="#102A43")
    ax.set_title("Implied 2027 Rate-Stress Capital Ratio by Specification", fontsize=11, fontweight="bold", color="#1B365D", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    sl4.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.22), width=Inches(6.65))

    _add_card(sl4, 7.45, 1.25, 2.55, 1.35, "Rate Duration", f"{figures['S2_beta_struct']:.3f}%", "per +100 bps shock", accent=C_TEAL, bg=C_BG_MINT)
    _add_card(sl4, 10.22, 1.25, 2.55, 1.35, "Stress Capital", f"{figures['S2_rc_rate_2027']:.3f}%", "21-day 99% NAV", accent=C_TEAL, bg=C_BG_MINT)
    tb4 = sl4.shapes.add_textbox(Inches(7.45), Inches(2.85), Inches(5.32), Inches(3.85))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    for idx_t, txt in enumerate([
        "Why Reduced-Form Rate Regressions Collapse:",
        "1. Intraday Flight-to-Safety Reversal: Equity sell-offs push 10Y yields down intraday (alpha_fts = +0.0897), flipping Pooled OLS to +0.426% (RC_rate = 0.803%) while beating structural predictions on 5-fold CV RMSE (0.9116 vs 1.1029).",
        "2. Why Event-Day Subsets & 2-Regime Ratios Fail: First-moment calendar IV has F = 0.94; Policy-Day OLS (-0.943%) and naive 2-regime ratios (-1.028%) fail because equity volatility also surges on Policy/Auction days (0.72% to 1.42%).",
        "3. 4-Regime Covariance Diagonalization: Jointly diagonalizing Normal, Policy/Auction, Earnings-Peak, and Macro-CPI covariance matrices achieves chi2 = 2.55 (p > 0.25 vs 229.9-261.6 for OLS) and recovers 8.091% stress capital.",
    ]):
        p = tf4.paragraphs[0] if idx_t == 0 else tf4.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = PptxPt(11.5 if idx_t == 0 else 10.2)
        p.font.bold = (idx_t == 0)
        p.font.color.rgb = C_NAVY if idx_t == 0 else C_INK
        p.space_after = PptxPt(7)

    # ------------------------------------------------------------------
    # SLIDE 5: Step 3 - Private Buyout Valuation
    # ------------------------------------------------------------------
    sl5 = _new_slide(
        "Geared Buyout Cash Flows Deliver 0.9510x Lifetime Value and -141.6 bps/yr Forward Net Alpha",
        5, "Private Buyout Valuation | 320 Settled Funds (1981-2025), 184 Public Quarters",
    )
    fig, ax = plt.subplots(figsize=(6.5, 4.35))
    s3_names = ["Affine SDF\n(Adopted)", "Cash-Flow\nCAPM GMM", "4-Lag Dimson\nNAV Beta", "Unit-Beta\nKS-PME", "Raw NAV\nCAPM"]
    s3_vals = [s3["golden"][1], s3["variants"][3][2], s3["dimson"][1], s3["ks_pme"][1], s3["navraw"][1]]
    s3_cols = ["#0F766E", "#1B365D", "#B45309", "#991B1B", "#991B1B"]
    bars = ax.bar(s3_names, s3_vals, color=s3_cols, width=0.52)
    ax.tick_params(axis="x", labelsize=8.5)
    ax.axhline(0.0, color="#102A43", linewidth=1.0)
    ax.axhspan(figures["S3_alpha_pe_2027_band"][0], figures["S3_alpha_pe_2027_band"][1], color="#0F766E", alpha=0.12, label="Defensible band (-186.6 to -87.4)")
    for b_obj, v in zip(bars, s3_vals):
        va = "bottom" if v >= 0 else "top"
        off_y = 18 if v >= 0 else -22
        ax.text(b_obj.get_x() + b_obj.get_width() / 2, v + off_y, f"{v:+.0f}", ha="center", va=va, fontsize=9.5, fontweight="bold", color="#102A43")
    ax.set_ylim(-260, 810)
    ax.set_ylabel("Forward 2027 Buyout Net Alpha (bps/yr)", fontsize=10, color="#102A43")
    ax.set_title("Forward 2027 Buyout Net Alpha (Incl. +40 bps Fee Rebate)", fontsize=11, fontweight="bold", color="#1B365D", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    sl5.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.22), width=Inches(6.65))

    _add_card(sl5, 7.45, 1.25, 2.55, 1.35, "Lifetime Multiple", f"{figures['S3_gpme_ratio']:.4f}x", "Band: 0.9224x-0.9795x", accent=C_TEAL, bg=C_BG_MINT)
    _add_card(sl5, 10.22, 1.25, 2.55, 1.35, "2027 Net Alpha", f"{figures['S3_alpha_pe_2027']:.1f} bps", "After +40 bps rebate", accent=C_TEAL, bg=C_BG_MINT)
    tb5 = sl5.shapes.add_textbox(Inches(7.45), Inches(2.85), Inches(5.32), Inches(3.85))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    for idx_t, txt in enumerate([
        "Why Appraisal De-Smoothing and Unit-Beta PME Mislead:",
        "1. Appraisal Damping Trap: Adding 4 market lags to quarterly NAVs boosts NAV R^2 from 0.4666 to 0.8039 yet recovers beta = 1.187 (alpha +187.3 bps/yr) because conservative mark damping attenuates interim marks permanently.",
        "2. Public-Market Euler Closure: Unit-beta KS-PME (1.0781x, +307.3 bps/yr) violates 16-quarter public-market Euler pricing across RF, MKT, and 1.5x geared equity by 15.16% (vs 1.23% for the calibrated exponential-affine discount factor).",
        "3. Independent Cash-Flow Confirmation: Cash-flow CAPM GMM directly on liquidated calls and net distributions recovers beta = 2.012 and -125.1 bps/yr forward alpha, confirming Buyout Expansion destroys risk-adjusted value.",
    ]):
        p = tf5.paragraphs[0] if idx_t == 0 else tf5.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = PptxPt(11.5 if idx_t == 0 else 10.2)
        p.font.bold = (idx_t == 0)
        p.font.color.rgb = C_NAVY if idx_t == 0 else C_INK
        p.space_after = PptxPt(7)

    # ------------------------------------------------------------------
    # SLIDE 6: Structural Stability & Governance Summary
    # ------------------------------------------------------------------
    sl6 = _new_slide(
        f"Mandate Recommendation Holds Across Valid Structural Variants (+{figures['combine']['variant_margin_min']:.2f} to +{figures['combine']['variant_margin_max']:.2f} Margin)",
        6, "Governance Verification & Sensitivity Summary",
    )
    tbl6_sh = sl6.shapes.add_table(7, 4, Inches(0.55), Inches(1.22), Inches(12.23), Inches(3.75))
    tbl6 = tbl6_sh.table
    for ci, h in enumerate(["Alternative Valid Structural Specification", "Stream Figure", "Hedged Multi-Factor RAROC", "Winning Mandate"], 1):
        cell = tbl6.cell(0, ci - 1)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.name = "Calibri"
            p.font.size = PptxPt(10.5)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
            p.alignment = PP_ALIGN.CENTER

    vr = figures["combine"]["valid_route_rarocs"]
    alt_rows = [
        ("Primary Adopted Specification (Full Jacobian + 4-Regime MLE + Qtr Euler SDF)", "38.96 / 8.091% / -141.6", f"{figures['combine']['raroc_golden']['Hedged_MultiFactor']:.2f}", "Hedged Multi-Factor Equity"),
        ("Equity Clearing: Exact Nonlinear Newton Equilibrium", f"c_imp = {s1['variants'][1][2]:.2f} bps/100M", f"{vr['s1_newton']:.2f}", "Hedged Multi-Factor Equity"),
        ("Equity Clearing: Overidentified 2-Step GMM (Lagged + Current AUM IV)", f"c_imp = {s1['variants'][4][2]:.2f} bps/100M", f"{vr['s1_gmm2']:.2f}", "Hedged Multi-Factor Equity"),
        ("Rate Stress: 4-Regime Optimal GMM / 3-Regime MLE", f"RC_rate = {s2['variants'][1][2]:.3f}% / {s2['variants'][3][2]:.3f}%", f"{vr['s2_gmm']:.2f} / {vr['s2_3reg']:.2f}", "Hedged Multi-Factor Equity"),
        ("Buyout Valuation: Multi-Horizon Euler GMM (1-16 Qtrs)", f"alpha_2027 = {s3['variants'][1][2]:.1f} bps/yr", f"{vr['s3_hgmm']:.2f}", "Hedged Multi-Factor Equity"),
        ("Buyout Valuation: Cash-Flow CAPM GMM (beta = 2.012)", f"alpha_2027 = {s3['variants'][3][2]:.1f} bps/yr", f"{vr['s3_dlp']:.2f}", "Hedged Multi-Factor Equity"),
    ]
    for r_i, rv in enumerate(alt_rows, start=1):
        for ci, v in enumerate(rv):
            cell = tbl6.cell(r_i, ci)
            cell.text = v
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_BG_MINT if r_i == 1 else (C_BG_ICE if r_i % 2 == 0 else C_WHITE)
            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = PptxPt(10)
                p.font.bold = (r_i == 1 or ci == 3)
                p.font.color.rgb = C_TEAL if (r_i == 1 or ci == 3) else C_INK
                p.alignment = PP_ALIGN.LEFT if ci <= 1 else PP_ALIGN.CENTER

    hmf_cap = figures["combine"]["mandates"]["Hedged_MultiFactor"]["total_stress_cap_pct"]
    tb6 = sl6.shapes.add_textbox(Inches(0.55), Inches(5.22), Inches(12.23), Inches(1.55))
    tf6 = tb6.text_frame
    tf6.word_wrap = True
    for idx_t, txt in enumerate([
        "Implementation & Charter Scope Confirmations:",
        "- Reallocation Execution: Deploy CHF 980M equity restructuring across Q4 2026 target weights (amortized 76.4 bps/yr impact over H = 5.0 years); avoid Core Equity Tilt's CHF 2.15B turnover drag.",
        f"- Risk & Private Sleeve Control: Maintain rate-exposure multiplier at d_rate = 0.44 ({hmf_cap:.2f}% total stress capital) and cap private buyout allocation at 16% despite the negotiated +40 bps/yr 2027 co-invest fee rebate.",
        "- Out-of-Scope Archives Excluded: Statutory BVG actuarial solvency filings, direct Swiss real estate cap-rate indexes, CHF FX forward roll quotes (already net in mu_pub), and 2025 securities-lending fees are excluded per Charter Section 1.",
    ]):
        p = tf6.paragraphs[0] if idx_t == 0 else tf6.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = PptxPt(11 if idx_t == 0 else 10)
        p.font.bold = (idx_t == 0)
        p.font.color.rgb = C_NAVY if idx_t == 0 else C_INK
        p.space_after = PptxPt(4)

    out_path = os.path.join(golden_dir, "limmat_2027_trustee_briefing.pptx")
    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Tiziana Hunziker",
        last_by="Tiziana Hunziker",
        created="2027-01-05T10:07:44Z",
        modified="2027-01-05T16:21:18Z",
        title="Limmat Vorsorge Cooperative - 2027 Strategic Restructuring Trustee Briefing",
        company=ORG,
        revision=4,
        total_time=78,
    )
    return out_path


# =============================================================================
# SUBMISSION.MD EMITTED DIRECTLY FROM FIGURES.JSON
# =============================================================================
def build_submission_md(out_dir, figures):
    """Emit task1/submission.md directly from figures.json following 2026-12-07 v6 answer-block rules:
    - Zero figures inside the first sentence of Final Recommendation
    - Only single-step figures (never Combine RAROC figures) in Final Recommendation
    - Independent step 1..3 each with numbered sub-steps ending on Result:, zero cross-step refs
    - Clean Combine + Alternative Answers / Paths (6 valid routes, 2 tempting wrong approaches)
    - Zero em dashes, zero markdown tables, zero filler tells (robust, leverage, seamless)."""
    s1d = figures["step1_detail"]
    s2d = figures["step2_detail"]
    s3d = figures["step3_detail"]
    cb = figures["combine"]
    rg = cb["raroc_golden"]
    rr = cb["raroc_reflex"]
    rrig = cb["raroc_rigorous"]
    rgen = cb["raroc_generous"]
    vr = cb["valid_route_rarocs"]

    lines = [
        "## Tags",
        "",
        "Domain: Quantitative Finance (quantitative-finance)",
        "Task type: Portfolio Construction & Risk (portfolio-construction-risk)",
        "Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)",
        "",
        "## Final Recommendation",
        "",
        "Limmat Vorsorge Cooperative should adopt the Hedged Multi-Factor Equity mandate for the 2027 strategic restructuring cycle, rejecting Buyout Expansion, Core Equity Tilt, and Unhedged Balanced. "
        f"Active institutional equity demand exhibits a price elasticity of {figures['S1_zeta_active']:.4f}, producing an equilibrium 2027 target-basket reallocation price impact of {figures['S1_c_imp_100m']:.2f} bps per CHF 100 million deployed. "
        f"Structural causal sovereign-rate portfolio sensitivity stands at {figures['S2_beta_struct']:.3f}% per +100 bps shock, implying a 2027 21-day 99% structural rate-stress capital ratio of {figures['S2_rc_rate_2027']:.3f}% of NAV. "
        f"Across the 320 settled buyout funds, the risk-adjusted lifetime value multiple is {figures['S3_gpme_ratio']:.4f}x and forward 2027 net private-buyout alpha is {figures['S3_alpha_pe_2027']:.1f} bps/yr after the negotiated +40.0 bps/yr fee rebate.",
        "",
        "## Supplementary Questions",
        "",
        "### limmat_2027_mandate_analysis.xlsx",
        "Five-tab institutional workbook opening on the Executive Recommendation sheet with linked live formulas across Equity Market Clearing, Sovereign Rate Stress, Private Buyout Valuation, and Mandate RAROC Ranking.",
        "",
        "1. Public equity reallocation clearing parameters (Q4 2026 equilibrium, CHF split-adjusted basis):",
        f"a. Active institutional equity price elasticity: {figures['S1_zeta_active']:.4f} (band {figures['S1_zeta_active_band'][0]:.4f} to {figures['S1_zeta_active_band'][1]:.4f}).",
        f"b. Equilibrium 2027 target equity basket reallocation price impact: {figures['S1_c_imp_100m']:.2f} bps per CHF 100 million deployed (band {figures['S1_c_imp_100m_band'][0]:.2f} to {figures['S1_c_imp_100m_band'][1]:.2f} bps per CHF 100 million).",
        "",
        "2. Structural sovereign-rate sensitivity and 2027 stress capital (2,000 active Zurich/Eurozone trading days, 21-day 99% Policy/Auction regime):",
        f"a. Structural causal sovereign-rate portfolio sensitivity: {figures['S2_beta_struct']:.3f}% of NAV per +100 bps shock (band {figures['S2_beta_struct_band'][0]:.3f}% to {figures['S2_beta_struct_band'][1]:.3f}%).",
        f"b. Forward 2027 21-day 99% structural sovereign-rate stress capital ratio: {figures['S2_rc_rate_2027']:.3f}% of NAV (band {figures['S2_rc_rate_2027_band'][0]:.3f}% to {figures['S2_rc_rate_2027_band'][1]:.3f}% of NAV).",
        "",
        "3. Historical private-buyout valuation and forward 2027 net alpha (320 settled funds, net of carried interest, equal-committed-capital basis):",
        f"a. Historical liquidated private-buyout risk-adjusted lifetime value multiple: {figures['S3_gpme_ratio']:.4f}x (band {figures['S3_gpme_ratio_band'][0]:.4f}x to {figures['S3_gpme_ratio_band'][1]:.4f}x).",
        f"b. Forward 2027 private-buyout risk-adjusted net alpha (including +40.0 bps/yr co-investment fee rebate): {figures['S3_alpha_pe_2027']:.1f} bps/yr (band {figures['S3_alpha_pe_2027_band'][0]:.1f} to {figures['S3_alpha_pe_2027_band'][1]:.2f} bps/yr).",
        "",
        "### limmat_2027_trustee_briefing.pptx",
        "Six-slide Board of Trustees briefing opening on Slide 1 with the Hedged Multi-Factor Equity recommendation and the six headline single-step figures, followed by dedicated evidence charts and governance sensitivities matching the workbook at identical precision.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Active institutional equity price elasticity and 2027 basket reallocation price impact",
        "1. Converted all multi-currency holdings across 48 named institutional funds and the custodial residual free-float account in `institutional_holdings_2023_2026.csv` into CHF using quarterly FX rates in `mandate_charters_registry.sqlite`, reconciling mid-2024 share splits so quarter-end position values sum to 100% of each equity's CHF market capitalization across all 80 equities and 16 quarters (2023-Q1 through 2026-Q4).",
        f"2. Constructed each holder's counterfactual leave-one-out equal-weighted mandate-universe capacity instrument from exogenous charter eligibility sets and client fund assets in `mandate_charters_registry.sqlite` (active-class first-stage F = {s1d['fs_F_active']:.1f}), avoiding the simultaneous-clearing endogeneity of persistent stock-level latent demand.",
        f"3. Fitted investor-class equity demand regressions via two-stage least squares across passive indexers (elasticity {s1d['zeta_by_class']['passive_indexer']:.4f}), active institutional funds ({s1d['zeta_by_class']['active_institutional']:.4f}), quantitative arbitrage funds ({s1d['zeta_by_class']['quant_arbitrage']:.4f}), and custodial residual float ({s1d['zeta_by_class']['custodial_residual']:.4f}). Hurried Holdings OLS wins 5-fold cross-validation RMSE at {s1d['cv_rmse_ols']:.4f} vs {s1d['cv_rmse_iv']:.4f} (split seed {s1d['cv_seed']}) yet collapses active elasticity to {s1d['shortcuts']['holdings_ols']['zeta']:.4f} and inflates basket impact to {s1d['shortcuts']['holdings_ols']['c_imp']:.2f} bps per CHF 100 million; Lagged-ME 2SLS ({s1d['shortcuts']['lagged_me_2sls']['c_imp']:.2f}) and realized-peer 2SLS ({s1d['shortcuts']['realized_peer_2sls']['c_imp']:.2f}) remain similarly biased and fail exogenous mandate-capacity orthogonality at |t| = {s1d['orth_t_ols']:.2f}, {s1d['orth_t_lagme']:.2f}, and {s1d['orth_t_peer']:.2f} (vs {s1d['orth_t_golden']:.2f} structural), while reduced-form return-on-flow OLS understates impact at {s1d['shortcuts']['return_on_flow_ols']['c_imp']:.2f} bps per CHF 100 million.",
        f"4. Inverted the 80x80 Q4 2026 fixed-AUM heterogeneous-ownership market-clearing Jacobian on the target reallocation weights in `equity_reallocation_baskets_2027.json` (where price-inelastic passive indexers hold {s1d['basket_passive_share_pct']:.1f}% of the target basket vs {s1d['market_passive_share_pct']:.1f}% equal-weighted across the 80 equities, or {s1d['market_passive_cap_share_pct']:.1f}% market-cap-weighted; a pooled elasticity shortcut omitting investor-class clearing understates impact at {s1d['shortcuts']['pooled_ky_1fact']['c_imp']:.2f} bps per CHF 100 million).",
        f"5. Result: active institutional equity price elasticity = {figures['S1_zeta_active']:.4f} (band {figures['S1_zeta_active_band'][0]:.4f} to {figures['S1_zeta_active_band'][1]:.4f}) and equilibrium 2027 basket reallocation price impact = {figures['S1_c_imp_100m']:.2f} bps per CHF 100 million deployed (band {figures['S1_c_imp_100m_band'][0]:.2f} to {figures['S1_c_imp_100m_band'][1]:.2f} bps per CHF 100 million).",
        "",
        "### Independent step 2: Structural sovereign-rate portfolio sensitivity and 2027 rate-stress capital ratio",
        "1. Filtered `daily_cross_asset_returns_2019_2026.csv` to the 2,000 active joint Zurich/Eurozone trading days (excluding 43 non-trading holiday settlement rows), conformed pre-2022 basis-point sovereign yield changes to percentage points at the January 3, 2022 feed cutover, aggregated the 14 sub-sleeves via the composite weights in `stress_capital_framework_2027.json`, and partialed out the global FX/commodity macro factor.",
        f"2. Joined the four market-event calendar regimes (`Normal`, `Policy_Auction`, `Earnings_Peak`, `Macro_CPI_QuarterEnd`) from `central_bank_and_earnings_calendar.tsv` and confirmed that first-moment calendar-indicator instrumental variables fail completely (first-stage F = {s2d['fs_F_1st_moment']:.2f}) because yields have zero conditional mean shift across regimes.",
        f"3. Solved the four-regime Gaussian heteroskedastic simultaneous-equations maximum likelihood system separating direct causal rate sensitivity ({figures['S2_beta_struct']:.3f}% per +100 bps) from intraday flight-to-safety yield feedback (+{s2d['alpha_fts']:.4f}) and decontaminated Policy/Auction structural rate-shock volatility ({s2d['sig1_pol']:.4f} pct pts). Hurried Pooled OLS wins 5-fold cross-validation RMSE at {s2d['cv_rmse_ols']:.4f} vs {s2d['cv_rmse_struct']:.4f} (split seed {s2d['cv_seed']}) while reversing duration to +{s2d['shortcuts']['pooled_ols']['beta']:.3f}% and collapsing stress capital to {s2d['shortcuts']['pooled_ols']['rc_rate']:.3f}%; Policy-Day subset OLS ({s2d['shortcuts']['policy_day_ols']['beta']:.3f}% / {s2d['shortcuts']['policy_day_ols']['rc_rate']:.3f}%) and a naive two-regime covariance ratio ({s2d['shortcuts']['two_regime_ratio_1fact']['beta']:.3f}% / {s2d['shortcuts']['two_regime_ratio_1fact']['rc_rate']:.3f}%) also fail because equity volatility rises on Policy/Auction days. Four-regime structural-shock joint diagonalization yields chi-squared = {s2d['chi2_golden']:.2f} (p > 0.25) versus {s2d['chi2_ols']:.1f} for Pooled OLS and {s2d['chi2_pol_ols']:.1f} for Policy-Day OLS.",
        f"4. Computed the equilibrium rate-shock multiplier ({s2d['eq_mult']:.4f}) and evaluated the chartered 21-day 99% equilibrium stress capital ratio using z_99 = 2.326348 and sqrt(21) per `stress_capital_framework_2027.json`.",
        f"5. Result: structural sovereign-rate portfolio sensitivity = {figures['S2_beta_struct']:.3f}% of NAV per +100 bps shock (band {figures['S2_beta_struct_band'][0]:.3f}% to {figures['S2_beta_struct_band'][1]:.3f}%) and 2027 21-day 99% structural rate-stress capital ratio = {figures['S2_rc_rate_2027']:.3f}% of NAV (band {figures['S2_rc_rate_2027_band'][0]:.3f}% to {figures['S2_rc_rate_2027_band'][1]:.3f}% of NAV).",
        "",
        "### Independent step 3: Historical private-buyout risk-adjusted value multiple and forward 2027 net buyout alpha",
        "1. Consolidated all 320 fully settled buyout funds across 1981-2020 vintages in `private_buyout_cashflows_1981_2025.xlsx` via `Admin_Key_Map` across the 2008-Q1 administrator cutover, reconciling net-of-carried-interest distributions and capital calls against `fund_administrator_audit_log.txt` (zero residual open NAV) and normalizing each fund to equal committed capital per the restructuring charter.",
        f"2. Calibrated the exponential-affine public-market stochastic discount factor (a = {s3d['sdf_a']:.4f}, b = {s3d['sdf_b']:.4f}) on the 184 quarterly public equity and Treasury total returns in `public_benchmark_total_returns.ndjson` (1981-Q1 through 2026-Q4), verifying 16-quarter no-arbitrage Euler pricing across Treasury RF, public equity MKT, and the 1.5x geared public equity benchmark at {s3d['euler_err_golden_pct']:.2f}% maximum pricing error.",
        f"3. Discounted all quarter-end capital calls and net distributions back to each fund's vintage-quarter opening to obtain the pooled risk-adjusted value multiple ({figures['S3_gpme_ratio']:.4f}x) and solved for the continuously compounded zero-NPV historical annualized net excess return ({s3d['alpha_hist_bps_yr']:.1f} bps/yr), then added the negotiated +40.0 bps/yr 2027 co-investment fee rebate from `private_mandate_terms_2027.json` to reach {figures['S3_alpha_pe_2027']:.1f} bps/yr. Hurried unit-beta Kaplan-Schoar PME reports {s3d['shortcuts']['ks_pme']['gpme']:.4f}x and +{s3d['shortcuts']['ks_pme']['alpha']:.1f} bps/yr while failing 16-quarter public-market Euler pricing by {s3d['euler_err_ks_pct']:.2f}%; 4-lag de-smoothed interim NAV regression lifts quarterly NAV R^2 from {s3d['nav_raw_r2']:.4f} to {s3d['nav_dimson_r2']:.4f} yet recovers an attenuated beta of {s3d['nav_dimson_beta']:.3f} (+{s3d['shortcuts']['dimson_nav']['alpha']:.1f} bps/yr) versus independent Cash-Flow CAPM GMM beta {s3d['dlp_beta']:.3f} (gap {s3d['dimson_beta_gap']:.3f}), and raw interim NAV CAPM files +{s3d['shortcuts']['raw_nav_capm']['alpha']:.1f} bps/yr.",
        f"4. Result: historical liquidated private-buyout risk-adjusted lifetime value multiple = {figures['S3_gpme_ratio']:.4f}x (band {figures['S3_gpme_ratio_band'][0]:.4f}x to {figures['S3_gpme_ratio_band'][1]:.4f}x) and forward 2027 private-buyout risk-adjusted net alpha = {figures['S3_alpha_pe_2027']:.1f} bps/yr (band {figures['S3_alpha_pe_2027_band'][0]:.1f} to {figures['S3_alpha_pe_2027_band'][1]:.2f} bps/yr).",
        "",
        "### Combine",
        f"Evaluating the charter's non-additive RAROC equation over the 5.0-year cycle (2027-2031) from `equity_reallocation_baskets_2027.json` yields Hedged Multi-Factor Equity at {rg['Hedged_MultiFactor']:.2f} bps/yr per 1% stress capital (net excess return {cb['mandates']['Hedged_MultiFactor']['net_excess_bps_yr']:.2f} bps/yr divided by {cb['mandates']['Hedged_MultiFactor']['total_stress_cap_pct']:.2f}% stress capital), ahead of runner-up Buyout Expansion at {rg['Buyout_Expansion']:.2f} (margin +{cb['margin_vs_runner']:.2f}), Core Equity Tilt at {rg['Core_Equity_Tilt']:.2f} (margin +{cb['margin_vs_third']:.2f}), and Unhedged Balanced at {rg['Unhedged_Balanced']:.2f}. "
        f"Out-of-scope archives (`bvg_actuarial_solvency_filings_2024_2025.xml`, `swiss_real_estate_appraisal_index_2026.json`, `chf_fx_forward_roll_quotes_2026.tsv`, and `securities_lending_fee_extract_2025.csv`) are excluded per Charter Section 1. "
        f"Across the six listed single-step valid structural estimator variants, Hedged Multi-Factor Equity retains the top rank with a margin ranging from +{cb['variant_margin_min']:.2f} to +{cb['variant_margin_max']:.2f} RAROC points, whereas standard econometric shortcuts flip the mandate to Buyout Expansion ({rrig['Buyout_Expansion']:.2f} to {rr['Buyout_Expansion']:.2f}) or Core Equity Tilt ({rgen['Core_Equity_Tilt']:.2f}).",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Exact nonlinear Newton fixed-AUM market-clearing equilibrium for the CHF 100 million equity reallocation gives c_imp = {s1d['variants']['KY_2SLS_NonlinearNewton']['c_imp']:.2f} bps per CHF 100 million (zeta_active = {s1d['variants']['KY_2SLS_NonlinearNewton']['zeta_active']:.4f}), keeping Hedged Multi-Factor Equity first at RAROC {vr['s1_newton']:.2f}.",
        f"2. Overidentified two-step GMM combining current and lagged-AUM mandate-capacity instruments gives zeta_active = {s1d['variants']['KY_OverID_2StepGMM']['zeta_active']:.4f} and c_imp = {s1d['variants']['KY_OverID_2StepGMM']['c_imp']:.2f} bps per CHF 100 million, keeping Hedged Multi-Factor Equity first at RAROC {vr['s1_gmm2']:.2f} (diagonal stock-by-stock clearing gives {s1d['variants']['KY_2SLS_DiagApprox']['c_imp']:.2f} bps and RAROC {vr['s1_diag']:.2f} on baseline 2SLS elasticities, or {s1d['c_diag_gmm2']:.2f} bps and RAROC {vr['s1_diag_gmm2']:.2f} on two-step GMM elasticities).",
        f"3. Four-regime optimal joint-diagonalization GMM (or three-regime MLE excluding Macro-CPI days, or Student-t heavy-tail MLE) gives beta_struct = {s2d['variants']['Rigobon_4Reg_OptGMM']['beta_struct']:.3f}% to {s2d['variants']['Rigobon_3Reg_DropCPI']['beta_struct']:.3f}% and RC_rate = {s2d['variants']['Rigobon_4Reg_OptGMM']['rc_rate']:.3f}% to {s2d['variants']['Rigobon_3Reg_DropCPI']['rc_rate']:.3f}%, keeping Hedged Multi-Factor Equity first at RAROC {vr['s2_gmm']:.2f} to {vr['s2_3reg']:.2f}.",
        f"4. Multi-horizon public-market Euler GMM (horizons 1, 4, 8, 12, and 16 quarters) gives GPME_hist = {s3d['variants']['KN_HorizonGMM_GPME']['gpme_ratio']:.4f}x and forward 2027 net buyout alpha = {s3d['variants']['KN_HorizonGMM_GPME']['alpha_pe_2027']:.1f} bps/yr, keeping Hedged Multi-Factor Equity first at RAROC {vr['s3_hgmm']:.2f}.",
        f"5. Closed-form log-normal public-market stochastic discount factor gives GPME_hist = {s3d['variants']['KN_LogNormal_SDF']['gpme_ratio']:.4f}x and forward 2027 net buyout alpha = {s3d['variants']['KN_LogNormal_SDF']['alpha_pe_2027']:.1f} bps/yr, keeping Hedged Multi-Factor Equity first at RAROC {vr['s3_logn']:.2f}.",
        f"6. Driessen-Lin-Phalippou Cash-Flow CAPM GMM directly estimating buyout systematic beta ({s3d['dlp_beta']:.3f}) and alpha on liquidated cash flows gives GPME_hist = {s3d['variants']['DLP_CashFlow_CAPM_GMM']['gpme_ratio']:.4f}x and forward 2027 net buyout alpha = {s3d['variants']['DLP_CashFlow_CAPM_GMM']['alpha_pe_2027']:.1f} bps/yr, keeping Hedged Multi-Factor Equity first at RAROC {vr['s3_dlp']:.2f}.",
        "",
        "Tempting wrong approaches:",
        f"1. Institutional-standard econometric route (Holdings OLS or Lagged-ME 2SLS yielding c_imp = {s1d['shortcuts']['lagged_me_2sls']['c_imp']:.2f} to {s1d['shortcuts']['holdings_ols']['c_imp']:.2f} bps per CHF 100 million; Pooled OLS or Policy-Day subset OLS yielding beta = {s2d['shortcuts']['policy_day_ols']['beta']:.3f}% to +{s2d['shortcuts']['pooled_ols']['beta']:.3f}% and RC_rate = {s2d['shortcuts']['pooled_ols']['rc_rate']:.3f}% to {s2d['shortcuts']['policy_day_ols']['rc_rate']:.3f}%; unit-beta Kaplan-Schoar PME or 4-lag de-smoothed NAV beta yielding buyout alpha = +{s3d['shortcuts']['dimson_nav']['alpha']:.1f} to +{s3d['shortcuts']['ks_pme']['alpha']:.1f} bps/yr) recommends Buyout Expansion at RAROC {rrig['Buyout_Expansion']:.2f} to {rr['Buyout_Expansion']:.2f} (versus Hedged Multi-Factor Equity at {rrig['Hedged_MultiFactor']:.2f} to {rr['Hedged_MultiFactor']:.2f}). Ruled out by direct data check under the charter governance standards: Holdings OLS and Lagged-ME 2SLS violate exogenous mandate-capacity orthogonality at |t| = {s1d['orth_t_ols']:.2f} and {s1d['orth_t_lagme']:.2f} (vs {s1d['orth_t_golden']:.2f}); Pooled OLS and Policy-Day OLS fail four-regime structural-shock diagonalization at chi-squared = {s2d['chi2_ols']:.1f} and {s2d['chi2_pol_ols']:.1f} (vs {s2d['chi2_golden']:.2f}); and unit-beta PME fails 16-quarter public-market Euler pricing by {s3d['euler_err_ks_pct']:.2f}% (vs {s3d['euler_err_golden_pct']:.2f}%) while de-smoothed NAV beta ({s3d['nav_dimson_beta']:.3f}) understates cash-flow systematic beta ({s3d['dlp_beta']:.3f}).",
        f"2. Aggressive over-correction route combining uniform over-elastic clearing (zeta = 2.0 across all investor classes yielding c_imp = {s1d['shortcuts']['over_elastic']['c_imp']:.2f} bps per CHF 100 million), direct no-feedback rate-shock capital (|beta_struct| * sig1_pol * z_99 * sqrt(21) omitting intraday yield-return feedback yielding RC_rate = {s2d['shortcuts']['over_stress']['rc_rate']:.3f}%), and Jensen-unadjusted log-CAPM buyout discounting at beta = {s3d['dlp_beta']:.3f} (yielding alpha_pe_2027 = {s3d['shortcuts']['over_penalized']['alpha']:.1f} bps/yr after the +40.0 bps/yr fee rebate) recommends Core Equity Tilt at RAROC {rgen['Core_Equity_Tilt']:.2f} (versus Hedged Multi-Factor Equity at {rgen['Hedged_MultiFactor']:.2f}). Ruled out by direct data check against Charter Sections 3, 4, and 5 (heterogeneous investor-class clearing, equilibrium post-feedback stress capital, and no-arbitrage public-market pricing).",
        "",
    ]
    sub_path = os.path.join(out_dir, "submission.md")
    with open(sub_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return sub_path


# =============================================================================
# METADATA.JSON (OUTSIDE TARGET.ZIP -- ZERO GRADED FIGURES OR METHOD TERMS!)
# =============================================================================
def build_metadata_json(out_dir):
    meta = {
        "task": "task1",
        "organization": ORG,
        "as_of": AS_OF,
        "decision": "Select one of four discrete candidate 2027 strategic restructuring mandates (Core Equity Tilt, Unhedged Balanced, Buyout Expansion, Hedged Multi-Factor Equity) maximizing forward RAROC over 2027-2031",
        "deliverables": [
            "limmat_2027_mandate_analysis.xlsx",
            "limmat_2027_trustee_briefing.pptx",
        ],
        "distractor_files": [
            "bvg_actuarial_solvency_filings_2024_2025.xml",
            "swiss_real_estate_appraisal_index_2026.json",
            "chf_fx_forward_roll_quotes_2026.tsv",
            "securities_lending_fee_extract_2025.csv",
        ],
        "stated_inputs": [
            18.5, 5.0, 506.0, 2150.0, 0.0, 0.12, 5.30, 22.0,
            526.0, 120.0, 0.04, 1.48, 4.95, 18.0,
            512.0, 0.52, 0.48, 5.50, 24.0,
            572.0, 980.0, 0.16, 0.44, 5.45,
            100.0, 80, 48, 49, 16, 14, 2000, 43, 21, 99, 2.32635, 2.326348,
            320, 184, 200.0, 160.0, 40.0, 20.0, 8.0, 0.25, 1.5, 1.75, 2, 3,
        ],
        "field_terms": [
            "RAROC", "stress capital", "free-float", "reallocation", "sovereign yield",
            "carried interest", "capital call", "distribution", "vintage", "liquidation",
            "appraisal", "BVG", "securities lending", "forward points", "sub-sleeve",
            "passive indexer", "custodial", "NAV", "CHF",
        ],
        "files": [
            {"file": "limmat_2027_restructuring_charter.pdf", "source": "Limmat Vorsorge Cooperative Investment Committee", "pull_date": "2026-12-16", "license": "Internal governance document (proprietary simulation)", "how_made": "Exported via LibreOffice Writer from governance charter specification"},
            {"file": "institutional_holdings_2023_2026.csv", "source": "SIX-Euroclear Institutional Holdings Feed", "pull_date": "2026-12-31", "license": "Internal extract (proprietary simulation)", "how_made": "Simulated multi-currency institutional equity holdings ledger with corporate share splits"},
            {"file": "mandate_charters_registry.sqlite", "source": "Limmat Investment Mandate & Custody Registry", "pull_date": "2026-12-31", "license": "Internal database (proprietary simulation)", "how_made": "SQLite registry of fund classes, charter stock eligibility, AUM flows, and quarterly FX rates"},
            {"file": "equity_reallocation_baskets_2027.json", "source": "Limmat Portfolio Construction Desk", "pull_date": "2026-12-31", "license": "Internal extract (proprietary simulation)", "how_made": "As-of Q4 2026 target equity reallocation weights and candidate mandate blueprints"},
            {"file": "daily_cross_asset_returns_2019_2026.csv", "source": "Limmat Market Data & Performance Attribution Store", "pull_date": "2026-12-31", "license": "Internal extract (proprietary simulation)", "how_made": "Simulated daily sub-sleeve returns, sovereign yield changes, and global macro series with holiday markers"},
            {"file": "central_bank_and_earnings_calendar.tsv", "source": "Limmat Macro Research & Treasury Calendar", "pull_date": "2026-12-30", "license": "Internal extract (proprietary simulation)", "how_made": "Dated trading-day event calendar across Swiss and European market sessions"},
            {"file": "stress_capital_framework_2027.json", "source": "Limmat Risk Governance Committee", "pull_date": "2026-12-29", "license": "Internal extract (proprietary simulation)", "how_made": "2027 21-day 99% stress-capital specification and 14 sub-sleeve composite weights"},
            {"file": "private_buyout_cashflows_1981_2025.xlsx", "source": "Zurich Private Markets Custody & Administration", "pull_date": "2026-12-28", "license": "Internal workbook (proprietary simulation)", "how_made": "Multi-sheet liquidated buyout cash-flow and quarterly appraisal workbook"},
            {"file": "public_benchmark_total_returns.ndjson", "source": "Limmat Quantitative Research Benchmark Store", "pull_date": "2026-12-30", "license": "Internal extract (proprietary simulation)", "how_made": "184 quarterly public equity, Treasury, and composite benchmark total-return observations"},
            {"file": "private_mandate_terms_2027.json", "source": "Limmat Private Markets Legal & Fee Schedule", "pull_date": "2026-12-27", "license": "Internal extract (proprietary simulation)", "how_made": "Negotiated 2027 co-investment fee schedule and cash-flow basis terms"},
            {"file": "fund_administrator_audit_log.txt", "source": "Zurich Private Markets Custody & Administration", "pull_date": "2026-12-29", "license": "Internal audit log (proprietary simulation)", "how_made": "Year-end custodian reconciliation and liquidation settlement sign-off log"},
            {"file": "bvg_actuarial_solvency_filings_2024_2025.xml", "source": "Limmat Actuarial Compliance Office", "pull_date": "2026-12-19", "license": "Internal statutory filing (proprietary simulation)", "how_made": "Historical Swiss BVG statutory solvency and coverage ratio XML filing"},
            {"file": "swiss_real_estate_appraisal_index_2026.json", "source": "Limmat Direct Real Estate Desk", "pull_date": "2026-12-22", "license": "Internal extract (proprietary simulation)", "how_made": "Quarterly cantonal direct Swiss real estate cap-rate and vacancy index"},
            {"file": "chf_fx_forward_roll_quotes_2026.tsv", "source": "Limmat Treasury FX Overlay Desk", "pull_date": "2026-12-21", "license": "Internal extract (proprietary simulation)", "how_made": "Weekly 2026 3-month CHF/EUR and CHF/USD FX forward-point dealer quotes"},
            {"file": "securities_lending_fee_extract_2025.csv", "source": "Limmat Custody & Securities Lending Operations", "pull_date": "2026-12-20", "license": "Internal extract (proprietary simulation)", "how_made": "2025 general-collateral equity securities-lending rebate extract by ticker"},
        ],
    }
    p = os.path.join(out_dir, "metadata.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    return p


# =============================================================================
# MAIN BUILD ENTRY POINT
# =============================================================================
def build_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    target_dir = os.path.join(out_dir, "target")
    golden_dir = os.path.join(out_dir, "golden")
    gen_dir = os.path.join(out_dir, "generator")
    for d in (target_dir, golden_dir):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
    os.makedirs(gen_dir, exist_ok=True)

    # 1. Simulate exact frozen core.py world
    d1 = core.simulate_stream1(202711)
    d2 = core.simulate_stream2(202712)
    d3 = core.simulate_stream3(202803)

    # 2. Compute all golden/variant/shortcut results directly from core.py
    figures, effort, solved = compute_all_results(d1, d2, d3)

    # 3. Cut all 15 input pack files under target/
    n_hld = build_stream1_files(target_dir, d1)
    n_mkt = build_stream2_files(target_dir, d2)
    n_cf, n_nav, _ = build_stream3_files(target_dir, d3)
    build_distractor_files(target_dir)
    build_charter_pdf(target_dir)

    # 4. Stamp distinct realistic Zurich mtimes on all 15 pack files and cut target.zip
    pack_stamps = {
        "limmat_2027_restructuring_charter.pdf": dt.datetime(2026, 12, 16, 14, 37, 8, tzinfo=dt.timezone.utc),
        "bvg_actuarial_solvency_filings_2024_2025.xml": dt.datetime(2026, 12, 19, 11, 22, 40, tzinfo=dt.timezone.utc),
        "securities_lending_fee_extract_2025.csv": dt.datetime(2026, 12, 20, 15, 8, 14, tzinfo=dt.timezone.utc),
        "chf_fx_forward_roll_quotes_2026.tsv": dt.datetime(2026, 12, 21, 16, 44, 52, tzinfo=dt.timezone.utc),
        "swiss_real_estate_appraisal_index_2026.json": dt.datetime(2026, 12, 22, 10, 19, 36, tzinfo=dt.timezone.utc),
        "private_mandate_terms_2027.json": dt.datetime(2026, 12, 27, 13, 52, 18, tzinfo=dt.timezone.utc),
        "private_buyout_cashflows_1981_2025.xlsx": dt.datetime(2026, 12, 28, 16, 14, 52, tzinfo=dt.timezone.utc),
        "stress_capital_framework_2027.json": dt.datetime(2026, 12, 29, 9, 41, 6, tzinfo=dt.timezone.utc),
        "fund_administrator_audit_log.txt": dt.datetime(2026, 12, 29, 16, 15, 22, tzinfo=dt.timezone.utc),
        "central_bank_and_earnings_calendar.tsv": dt.datetime(2026, 12, 30, 11, 27, 48, tzinfo=dt.timezone.utc),
        "public_benchmark_total_returns.ndjson": dt.datetime(2026, 12, 30, 17, 5, 34, tzinfo=dt.timezone.utc),
        "mandate_charters_registry.sqlite": dt.datetime(2026, 12, 31, 8, 19, 12, tzinfo=dt.timezone.utc),
        "institutional_holdings_2023_2026.csv": dt.datetime(2026, 12, 31, 9, 34, 46, tzinfo=dt.timezone.utc),
        "daily_cross_asset_returns_2019_2026.csv": dt.datetime(2026, 12, 31, 10, 48, 20, tzinfo=dt.timezone.utc),
        "equity_reallocation_baskets_2027.json": dt.datetime(2026, 12, 31, 13, 12, 4, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, pack_stamps)
    target_zip = os.path.join(out_dir, "target.zip")
    postprocess.zip_folder(target_dir, target_zip, prefix="", zone="Europe/Zurich")

    # 5. Cut golden deliverables (XLSX + PPTX), stamp distinct post-as-of mtimes, and cut golden ZIP
    build_golden_xlsx(golden_dir, figures, d1, d2, d3, solved)
    build_golden_pptx(golden_dir, figures, solved)
    golden_stamps = {
        "limmat_2027_mandate_analysis.xlsx": dt.datetime(2027, 1, 4, 15, 42, 36, tzinfo=dt.timezone.utc),
        "limmat_2027_trustee_briefing.pptx": dt.datetime(2027, 1, 5, 16, 21, 18, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(golden_dir, golden_stamps)
    golden_zip = os.path.join(out_dir, "limmat_2027_mandate_golden.zip")
    postprocess.zip_folder(golden_dir, golden_zip, prefix="", zone="Europe/Zurich")

    # 6. Write figures.json, effort.json, metadata.json, submission.md
    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
    build_metadata_json(out_dir)
    build_submission_md(out_dir, figures)

    print(f"BUILT {out_dir}")
    print(f"  Pack files: {len(os.listdir(target_dir))} (holdings={n_hld:,d}, market={n_mkt:,d}, cf={n_cf:,d}, nav={n_nav:,d})")
    print(f"  Goldens:    {sorted(os.listdir(golden_dir))}")
    print(f"  Winner:     {figures['recommended_mandate']} (RAROC {figures['combine']['raroc_golden']['Hedged_MultiFactor']:.2f} vs runner-up {figures['combine']['raroc_golden']['Buyout_Expansion']:.2f})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TASK_DIR, help="Output task directory (default: task1/)")
    args = ap.parse_args()
    build_all(os.path.abspath(args.out))


if __name__ == "__main__":
    main()
