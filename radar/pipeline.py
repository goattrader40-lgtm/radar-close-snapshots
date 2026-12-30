#!/usr/bin/env python3
"""Theme & Group Radar — nightly data build.

Usage: python3 -I pipeline.py <workdir> <out_dir> [owner/close-snapshot-repo]

Sources (all public GitHub, end-of-day):
  - rreichel3/US-Stock-Symbols  : nightly snapshot of every NASDAQ/NYSE/AMEX stock
                                  (last price, % change, volume, market cap, Nasdaq industry).
                                  Git history = one file per evening; since 2026-09-24 each
                                  evening's file holds the PREVIOUS session (see LAG_START).
  - optional owner/repo (3rd arg)  : the user's own GitHub Action snapshot taken ~4:10 PM ET,
                                  used for the newest session until the evening file catches up.
  - JerBouma/FinanceDatabase    : sector / industry classification per symbol.
  - datasets/s-and-p-500-companies : current S&P 500 members.
Writes <out_dir>/stocks.json, <out_dir>/themes.json, <out_dir>/build.json
"""
import csv, datetime, io, json, os, re, shutil, subprocess, sys, zoneinfo
from collections import Counter, defaultdict

WORK, OUT = sys.argv[1], sys.argv[2]
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
NY = zoneinfo.ZoneInfo("America/New_York")
MIN_MCAP = 300e6            # universe floor for group stats
G_PCT, G_MCAP, G_VOL = 4.0, 700e6, 700_000   # gainer rule (defaults; the portal's filter boxes can change them)
THEME_HEAVY_VOL, THEME_HEAVY_DVOL = 500_000, 50e6   # themes only: 500K+ shares is enough at $50M+ a day (Dec 4 2026)
G_PRICE, G_ADR, G_DVOL = 5.0, 3.5, 30e6       # price >= $5, ADR% >= 3.5, 20-day avg $ volume >= $30M; plus close > 200-day SMA
ADR_N, SMA_N, M3 = 20, 200, 63                 # ADR% = 20-day average of (high / low - 1), Qullamaggie's formula
AVG_N = 30                  # sessions for average volume

# ---------------- theme map: (category, theme, ETFs, members) ----------------
T = [
 # Baskets tested for co-movement (daily moves with the market's move removed, 120 sessions to Oct 22, 2026);
 # extra names and the Alt Managers / BDC / Industrial Automation / Agribusiness groups came from etf.net theme ETF holdings
 # AI chips split (Oct 26, 2026, with the SMH move taken out): the big three and the CPU makers each trade as a pack;
 # the old basket only moved with SMH (+0.06 beyond semis)
 # Nov 3, 2026 (your OK): merged again: with NVDA (and TSM) out of the scans by the $2T rule, AI Compute had too few names to
 # rank, and AVGO now trades with AMD / ARM / INTC as one pack (0.62 average pair, 120 sessions to Oct 30)
 ("AI & Semis", "AI Chips & CPUs", "SMH SOXX", "NVDA AVGO TSM AMD INTC ARM"),
 # Dec 3 2026 (the user: "skhy is the bellweather ... in that theme", "just add skhy"): SK Hynix's US shares (first day
 # Jul 10 2026), on the list with under 108 sessions by the named-stock rule below
 ("AI & Semis", "Memory & Storage", "DRAM", "MU SNDK WDC STX SKHY"),
 # Semi equipment split (tested Oct 24-26, 2026, 120 and 60 sessions, with the shared semi move removed):
 # the big four front-end toolmakers and the subsystem suppliers each trade as their own pack
 # Oct 26, 2026 review (your OK): MARA GLXY -> Neoclouds only; ROST BURL TJX -> Off-price only; TXRH DRI -> Casual Dining only;
 # P -> AI Servers; dropped (under 0.5, no better fit): BA GE FDX UPS AFRM AXP XYZ COF BWXT ARGX ALNY FIVE CAVA LNG IBM
 ("AI & Semis", "Wafer Fab Equipment", "SMH SOXX", "ASML AMAT LRCX KLAC"),
 ("AI & Semis", "Semi Subsystems", "SOXX", "UCTT ICHR MKSI"),
 ("AI & Semis", "Semi Test & Packaging", "SOXX", "TER FORM COHU AEHR ONTO NVMI CAMT AMKR ENTG ACMR"),
 ("AI & Semis", "GaN & SiC Power", "XSD", "NVTS WOLF VSH GFS"),
 # Dec 3 2026 (the user: "maybe these 130 need their own themes ... do it all"): packs found among the stocks with no theme
 # (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked; BHE, HLIT moved with it, left out
 # Dec 3 2026 theme-map audit (the user: "check everything ... map it right"; 120 sessions to Dec 1, market removed):
 # LSCC (0.84 here vs 0.78 Analog) and RMBS (0.84 vs 0.80) trade with this pack and with each other (0.78), FPGA / chip IP,
 # not analog; DIOD to Analog (theme_adds). ASX stays here: the dry run without it left it in no theme (under 0.6 with
 # Semi Test & Packaging, its business); it trades with the chip stocks (0.76)
 ("AI & Semis", "Small-cap Chips & Chip IP", "XSD", "AIP PDFS ACLS AMBQ AOSL ASX ADEA LSCC RMBS"),
 # Dec 3 2026 audit also: HPE out of AI Networking (tech move removed: AI Servers 0.59, Networking 0.32), PATH from AI
 # Software & Data to Enterprise SaaS (0.81 vs 0.67), TDG to Aerospace Supply Chain (0.58 vs 0.40), OC Building Products
 # only (0.74 vs 0.66), QNT on Quantum Computing's list (best fit 0.55, IPO: short history, the named-stock rule)
 ("AI & Semis", "Analog & Auto Semis", "SOXX", "TXN ADI NXPI MCHP ON STM QCOM SYNA MPWR ALGM POWI"),
 ("AI & Semis", "AI Servers & ODMs", "RACK", "DELL SMCI HPE CLS JBL FLEX SANM NTAP P"),
 ("AI & Semis", "AI Networking", "RACK", "ANET CSCO CRDO ALAB NOK AVGO MRVL CLS PENG"),
 ("AI & Semis", "Optics & CPO", "LYTE LUMA", "COHR LITE CIEN FN AAOI GLW MTSI AXTI POET SMTC VIAV TTMI TSEM MXL"),
 ("AI Infrastructure", "Data Center Power & Cooling", "GRID POWR", "VRT ETN GEV NVT HUBB MOD POWL TT CAT JCI CMI AMSC"),
 ("AI Infrastructure", "Data Center Builders & REITs", "DTCR PAVE", "EQIX DLR IRM FIX EME STRL MTZ PWR DY"),
 # Dec 3 2026 (the user: 'check other industries ... good adr ones, see what we have missed', 'all do it'): packs among the
 # tradable stocks with no theme (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked
 ("AI Infrastructure", "Power & Grid Contractors", "GRID", "IESC FLR TPC CTRI MWH AGX"),
 ("AI Infrastructure", "Power Generation (AI Power)", "XLU", "CEG VST NRG TLN"),
 ("AI Infrastructure", "Fuel Cells & On-site Power", "", "BE FCEL PLUG"),
 ("AI Infrastructure", "Nuclear & Uranium", "NLR URA URNM", "CCJ OKLO SMR LEU NNE UEC UUUU NXE DNN XE"),
 ("AI Infrastructure", "Neoclouds & AI Hosting", "NCLD WGMI", "CRWV NBIS IREN CIFR WULF APLD GLXY HUT BTDR CORZ KEEL CLSK RIOT MARA"),
 ("Software", "Enterprise SaaS", "IGV", "CRM NOW ADBE INTU WDAY ADSK TEAM HUBS SAP DOCU ASAN FRSH PEGA BOX GWRE RNG BSY PATH"),
 # Nov 20, 2026 (your OK): IT (Gartner: research subscriptions, not IT services) out of the core
 ("Software", "IT Services & Consulting", "IGV", "CTSH EPAM GLOB EXLS DXC INFY G ACN"),
 ("Software", "Payroll & HR Software", "IGV", "ADP PAYX PAYC PCTY"),
 # Dec 4 2026 (the user: "now doesnt really in same group with plts and zeta, they are different business lines"): NOW only in
 # Enterprise SaaS (workflow software; Finviz: Horizontal SaaS), out of AI Software & Data
 ("Software", "AI Software & Data", "AIQ IGV", "PLTR SNOW DDOG MDB ESTC AI GTLB PD NTNX DT"),
 ("Software", "Cybersecurity", "CIBR HACK BUG", "CRWD PANW FTNT ZS NET OKTA S RBRK TENB QLYS SAIL NTSK RPD"),
 # Dec 3 2026 (the user: FFIV / AKAM "not cyber security ... you have industry group for them, then you have theme"): the
 # Network & App Delivery pack, each 0.65-0.72 with the rest (0.55-0.64 with the tech move removed), no theme fits
 # (FFIV 0.52 Cybersecurity, AKAM 0.36); lines in theme_lines.json
 ("Software", "App Delivery & Edge Networks", "IGN", "FFIV AKAM FSLY NTCT ATEN RDWR"),
 # Dec 3 2026: industry-specific and financial-data software trading as one basket (not with CRM / NOW)
 ("Software", "Vertical & Financial Software", "IGV", "FDS MORN APPF QTWO BLKB VEEV PRGS AGYS PHR SSNC"),
 ("Internet", "Internet Platforms", "FDN", "UBER DASH ABNB BKNG EXPE LYFT"),
 ("Internet", "China Internet", "KWEB", "BABA JD PDD TCOM BILI TME BEKE VIPS"),
 # Dec 25 2026 (the user, CHTR: "it doesnt show under any theme at all", "you can have sub theme as we do have for others so we
 # can closely watch"): the Canadian carriers and the US cable companies on the theme's own list, not held to the 0.6 of an add
 # (120 sessions to Dec 18: VZ 0.77 CMCSA 0.76 T 0.73 BCE 0.73 RCI 0.68 TMUS 0.66 CHTR 0.57); its sub-themes Carriers / Cable &
 # broadband: radar/theme_lines.json. Not added: the Liberty companies (the theme's strength 0.56 -> 0.47), TU (0.35)
 ("Internet", "Telecom", "IYZ", "T VZ TMUS BCE RCI CMCSA CHTR"),
 ("Financials", "Crypto & Digital Assets", "IBIT BITQ", "COIN HOOD MSTR CRCL BMNR BLSH ASST BTGO XXI"),
 ("Financials", "Fintech & Payments", "FINX ARKF IPAY", "V MA PYPL FISV FIS TOST GPN"),
 # Dec 3 2026 (the user: 'check other industries ... good adr ones, see what we have missed', 'all do it'): packs among the
 # tradable stocks with no theme (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked
 ("Financials", "Fintech Lenders & BNPL", "ARKF", "UPST SOFI PGY AFRM"),
 ("Financials", "Brokers & Exchanges", "IAI", "SCHW CME ICE NDAQ CBOE LPLA RJF"),
 ("Financials", "Alt Asset Managers", "GPZ", "ARES KKR CG BX TPG APO BAM BN OWL"),
 ("Financials", "BDCs & Private Credit", "BIZD", "OBDC ARCC FSK GBDC OTF HTGC"),
 ("Financials", "Big Banks", "KBE XLF", "JPM BAC WFC C GS MS"),
 ("Financials", "LatAm Fintech & Banks", "EWZ", "XP BBD ITUB INTR PAGS STNE NU"),
 ("Financials", "Regional Banks", "KRE", "MTB FITB HBAN RF KEY CFG ZION WAL EWBC FHN USB PNC TFC FULT FNB ASB"),
 ("Industrial Frontier", "Aerospace & Defense", "ITA XAR", "LMT RTX NOC GD LHX HII"),
 # Dec 4 2026 (the user: "2,3,4,6 accepted"): the government IT / defense services pack, each 0.61-0.75 with the rest
 ("Industrial Frontier", "Government IT & Defense Services", "ITA", "LDOS BAH CACI SAIC KBR PSN"),
 ("Industrial Frontier", "Defense Tech & Drones", "SHLD", "KTOS AVAV ONDS RCAT UMAC MRCY BBAI"),
 # Dec 29 2026 (the user's ok): IRDM off, Rocket Lab bought it (closed Dec 17 2026, delisted)
 ("Industrial Frontier", "Space", "UFO ARKX", "SPCX RKLB ASTS PL LUNR FLY ECHO VSAT RDW BKSY VOYG MDA"),
 ("Industrial Frontier", "Industrial Automation", "AIRR", "AME TKR GTES ROK EMR TEX"),
 ("Industrial Frontier", "Quantum Computing", "QTUM", "IONQ RGTI QBTS QUBT ARQQ INFQ QNT"),
 # Dec 3 2026: robotaxi and air-taxi stocks trading as one speculative pack (QS, SOUN moved with JOBY, left out)
 ("Industrial Frontier", "Future Mobility (Robotaxi & Air Taxi)", "ARKQ", "JOBY ACHR WRD PONY"),
 # Dec 3 2026 (the user: 'check other industries ... good adr ones, see what we have missed', 'all do it'): packs among the
 # tradable stocks with no theme (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked
 ("Industrial Frontier", "Aerospace Supply Chain", "ITA XAR", "CRS ATI VSEC HXL WWD HWM LOAR AIR GE HEI SARO TDG"),
 ("Clean Energy", "Solar & Clean Energy", "TAN ICLN", "FSLR ENPH NXT SEDG RUN ARRY CSIQ SHLS"),
 # Oil split (tested Oct 23, 2026): shale/Permian, majors, offshore drillers, LatAm, refiners each move as their own pack
 ("Energy", "Shale & Permian E&P", "XOP", "CHRD PR EOG DVN APA OXY COP OVV SM MTDR FANG CRGY NOG TALO MUR"),
 ("Energy", "Oil Majors", "XLE", "BP CVX SHEL EQNR XOM TTE PBR"),
 ("Energy", "Offshore Drillers", "OIH", "RIG VAL NE BORR"),
 ("Energy", "LatAm Energy", "ARGT", "VIST YPF PBR"),
 ("Energy", "Crude & Product Tankers", "BWET SEA", "FRO DHT INSW ECO NAT TRMD HAFN STNG"),
 ("Energy", "Refiners", "CRAK", "VLO PBF DINO PSX MPC DK PARR CVI"),
 ("Energy", "Natural Gas Producers", "FCG", "EQT EXE AR RRC CNX"),
 # Dec 3 2026 (the user: 'check other industries ... good adr ones, see what we have missed', 'all do it'): packs among the
 # tradable stocks with no theme (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked
 ("Energy", "Coal", "XLE", "CNR BTU HCC"),
 ("Energy", "Oil Services", "OIH", "SLB HAL BKR NOV FTI WFRD"),
 ("Metals & Mining", "Gold Miners", "GDX GDXJ", "NEM AEM B WPM FNV KGC AU GFI IAG AGI OR EQX BTG HMY ARIS"),
 ("Metals & Mining", "Silver Miners", "SIL", "PAAS AG HL CDE EXK SSRM"),
 ("Metals & Mining", "Copper & Base Metals", "COPX XME", "FCX SCCO BHP RIO HBM ERO TECK"),
 # Dec 4 2026 (the user: "2,3,4,6 accepted"; 120 sessions to Dec 1, market removed): aluminum trades as its own pack,
 # each 0.66-0.73 with the rest; AA 0.53 with copper, so AA moves here
 ("Metals & Mining", "Aluminum", "XME", "AA CENX CSTM KALU"),
 ("Metals & Mining", "Steel", "SLX", "NUE STLD CLF CMC"),
 # Dec 23 2026 (the user: "why rare earth doesnt show under their theme"): NB (NioCorp) in; it tracks the theme at about 0.8
 # and is under the $500M floor, so THEME_SMALL_OK lets it be scored. The same day ("so many supposed to be in rare earth
 # but missing example alm", "you can make sub theme there as well for critical minerals and rare earth"): the theme is
 # Rare Earths & Critical Minerals (was Rare Earths) with ALM (tungsten), UAMY (antimony; under $500M too) and UUUU (rare
 # earth processing at White Mesa; it stays in Nuclear & Uranium as well); its two lines are in theme_lines.json
 ("Metals & Mining", "Rare Earths & Critical Minerals", "REMX", "MP USAR CRML NB UUUU ALM UAMY TMC"),
 ("Materials", "Agribusiness & Fertilizer", "MOO", "ADM BG CF NTR DAR"),
 ("Healthcare", "Biotech", "XBI IBB", "VRTX REGN AMGN GILD BIIB INCY RPRX"),
 ("Healthcare", "Pharma & GLP-1", "XPH PPH", "LLY NVO MRK PFE ABBV JNJ BMY AZN NVS GSK SNY"),
 ("Healthcare", "Medtech", "IHI", "ISRG BSX SYK MDT ABT EW DXCM PODD STE ZBH BDX"),
 ("Healthcare", "Gene Editing", "ARKG", "CRSP BEAM NTLA"),
 ("Healthcare", "Genomics & Diagnostics", "ARKG", "TEM NTRA CAI TXG GH TWST GRAL ILMN"),
 # Dec 3 2026 (the user: 'check other industries ... good adr ones, see what we have missed', 'all do it'): packs among the
 # tradable stocks with no theme (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked
 ("Healthcare", "AI Drug Discovery", "XBI", "RXRX ABSI SDGR ABCL GENB"),
 ("Healthcare", "Senior Care & Post-acute", "XLV", "BKD SNDA PNTG ENSG"),
 ("Healthcare", "Dental", "IHI", "ALGN NVST XRAY"),
 ("Healthcare", "Life Science Tools & CROs", "XLV", "TMO DHR A WAT IQV CRL ICLR RGEN RVTY FTRE"),
 ("Healthcare", "Drug Distributors", "XLV", "COR MCK CAH"),
 ("Healthcare", "Managed Care", "IHF", "UNH ELV CI HUM CNC MOH CVS OSCR"),
 ("Consumer", "Homebuilders & Housing", "ITB XHB", "DHI LEN PHM NVR TOL KBH BLDR HD LOW MTH MAS"),
 ("Consumer", "Building Products", "XHB", "BLDR MAS FBIN OC TREX"),
 ("Consumer", "Off-price Retail", "XRT", "ROST TJX BURL"),
 ("Consumer", "Hotels", "PEJ", "HLT MAR H"),
 ("Consumer", "Cruise Lines", "PEJ", "CCL NCLH RCL"),
 ("Consumer", "Apparel & Mall Retail", "XRT", "ANF AEO GAP URBN"),
 ("Consumer", "Casual Dining", "PEJ", "DRI CAKE TXRH BLMN"),
 # Dec 3 2026 (the user: 'check other industries ... good adr ones, see what we have missed', 'all do it'): packs among the
 # tradable stocks with no theme (120 sessions to Nov 20, market removed, each 0.6+ with the rest), the business checked
 ("Consumer", "Meat & Protein", "XLP", "PPC JBS TSN SFD"),
 ("Consumer", "RVs & Boats", "XLY", "THO PATK BC"),
 # Dec 4 2026 (the user: "Proposal accepted"): Finviz's "Data Generation, Sourcing & Providers" sub-theme is one pack on our
 # data (each 0.70-0.85 with the rest); EFX TRU VRSK RELX TRI were the automatic "Info Services & Staffing" group (no
 # staffing stock in it), MCO SPGI auto-added to Vertical & Financial Software at 0.61-0.62, MSCI in no theme
 ("Financials", "Data & Ratings Providers", "IYF", "EFX TRU VRSK RELX TRI MCO SPGI MSCI"),
 ("Consumer", "Retail", "XRT", "WMT COST TGT DG DLTR BJ"),
 ("Consumer", "Restaurants", "XLY", "MCD SBUX CMG YUM DPZ QSR"),
 ("Consumer", "Tobacco", "XLP", "PM MO BTI"),
 ("Consumer", "China EV", "KARS", "NIO XPEV LI"),
 ("Transports", "Airlines", "JETS", "DAL UAL AAL LUV ALK JBLU SKYW ULCC"),
 ("Transports", "Transports & Freight", "IYT", "UNP CSX NSC ODFL SAIA XPO JBHT CHRW SNDR KNX WERN"),
 # Dec 26 2026 (the user, on the review's point 2: 212 of the ~443 stocks that pass the list rules had no theme, 41 of the 118
 # up 20%+ on the month; "2# do it"): themes BY BUSINESS for the stocks with no theme, each company checked on Finviz. Six
 # themes that did not exist (below); the joins to themes that did are in radar/theme_adds.json "own" (not part of the
 # co-movement test). 30 of the 212 stay without a theme: no true peers (GME, RH, HIMS, EQPT, HPQ, RIVN ...).
 # Robotics (the user: "i think hsai is robotics related as aglt and etc"): AGLT Agility Robotics (humanoid robots), XTND,
 # SYM (warehouse robots); lidar HSAI AEVA (Finviz describes Hesai's lidar for cars first; robots are its second market:
 # the user's call), OUST by the "own" list (it stays in the pack the test finds it in). Lines: theme_lines.json
 ("Industrial Frontier", "Robotics", "", "AGLT XTND SYM HSAI AEVA"),
 # Ad Tech, Fast Casual Restaurants, Online Betting: the Dec 21 2026 review's themes (built and tested then on
 # claude/relaxed-fermi-ddkwjd, never live), here with JMKE, RSI and GENI by business. Ad tech is a loose pack (0.25
 # average pair over the 120 sessions to Dec 18): on its own list by business, not by the test
 ("Internet", "Ad Tech", "FDN", "APP TTD LFTO MGNI PUBM CRTO U APPS DSP"),
 ("Internet", "E-commerce", "", "AMZN SHOP EBAY MELI SE CPNG GLBE PTRN ETSY W CHWY RVLV REAL CVNA"),
 ("Financials", "Insurtech", "", "LMND LIFE NP PRCH ROOT HIPO"),
 ("Consumer", "Fast Casual Restaurants", "PEJ", "CAVA SHAK SG WING BROS CMG JMKE"),
 ("Consumer", "Online Betting", "BETZ", "DKNG FLUT RSI SGHC SRAD GENI"),
]
# themes made by business, not by the co-movement test (Dec 26 2026): their page says so, and a name under 0.4 gets no
# "no longer moves with this group" warning (it was never asked to)
BIZ_THEMES = {"Robotics", "Ad Tech", "E-commerce", "Insurtech", "Fast Casual Restaurants", "Online Betting"}
# Nasdaq-100 members (Wikipedia list as of Jun 2026; edit here when it changes)
NDX = set("""ADBE AMD ABNB ALNY GOOGL GOOG AMZN AEP AMGN ADI AAPL AMAT APP ARM ASML ALAB ADSK ADP AXON BKR BKNG AVGO
CDNS CTAS CSCO CCEP CMCSA CEG CPRT CRWV COST CRWD CSX DDOG DXCM FANG DASH EA EXC FAST FER FTNT GEHC GILD HON IDXX
INTC INTU ISRG KDP KLAC KHC LRCX LIN LITE MAR MRVL MELI META MCHP MU MSFT MSTR MDLZ MPWR MNST NBIS NFLX NVDA NXPI
ORLY ODFL PCAR PLTR PANW PAYX PYPL PDD PEP QCOM REGN RKLB ROP ROST SNDK STX SHOP SBUX SNPS TMUS TTWO TER TSLA TXN
TRI VRTX WMT WBD WDC WDAY XEL""".split())

def run(*a, cwd=None):
    subprocess.run(a, cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def fetch(url, dest):
    run("curl", "-sSfL", "-m", "120", "-o", dest, url)

# ---------------- 1. sources ----------------
uss = os.path.join(WORK, "uss")
if os.path.isdir(os.path.join(uss, ".git")):
    run("git", "fetch", "-q", "--shallow-since=330 days ago", "origin", "main", cwd=uss)
    run("git", "reset", "-q", "--hard", "origin/main", cwd=uss)
else:
    run("git", "clone", "-q", "--shallow-since=330 days ago", "--single-branch",
        "https://github.com/rreichel3/US-Stock-Symbols.git", uss)
fdb = os.path.join(WORK, "fdb")
if not os.path.isdir(os.path.join(fdb, ".git")):
    run("git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse",
        "https://github.com/JerBouma/FinanceDatabase.git", fdb)
    run("git", "sparse-checkout", "set", "database/equities", cwd=fdb)
else:
    run("git", "pull", "-q", cwd=fdb)
sp_csv = os.path.join(WORK, "sp500.csv")
fetch("https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv", sp_csv)

def clone_or_update(url, dest, depth):
    try:
        if os.path.isdir(os.path.join(dest, ".git")):
            run("git", "fetch", "-q", "--depth", str(depth), "origin", cwd=dest)
            run("git", "reset", "-q", "--hard", "FETCH_HEAD", cwd=dest)
        else:
            run("git", "clone", "-q", "--depth", str(depth), url, dest)
        return True
    except subprocess.CalledProcessError:
        print(f"warning: could not read {url}", file=sys.stderr)
        return False

# ozkanpakdil/top-us-stock-tickers: each weekday ~4-6 AM ET saves Yahoo's close (OHLC) for the previous session.
ozk = os.path.join(WORK, "ozk")
HAVE_OZK = clone_or_update("https://github.com/ozkanpakdil/top-us-stock-tickers.git", ozk, 40)   # 40 days: daily highs/lows for ADR%
# Optional: the user's own repo; its GitHub Action saves Yahoo closes + volume at ~4:10 PM ET (close/latest.json).
CLOSE_REPO = sys.argv[3] if len(sys.argv) > 3 else ""
close_dir = os.path.join(WORK, "close")

def clone_closes(url, dest, since):
    """The user's own repo, read by DATE (every commit since `since`), not by a number of commits: it gets many commits
    a day. Dec 22 2026: the last 40 commits were less than a day after a weekend of changes, and both outside sources had
    stopped on Dec 17, so the saved closes of Dec 17 and 18 were out of reach, the data stayed as of Dec 16 and the
    pre-market gaps were measured from that close. Commits and folders only: each saved close is downloaded when read."""
    for flt in (["--filter=blob:none"], []):
        try:
            shutil.rmtree(dest, ignore_errors=True)
            run("git", "clone", "-q", *flt, "--no-checkout", "--single-branch", f"--shallow-since={since}", url, dest)
            return True
        except subprocess.CalledProcessError:
            pass
    print(f"warning: could not read {url}", file=sys.stderr)
    return False

# ---------------- 2. one snapshot per trading session ----------------
HOLIDAYS = {datetime.date.fromisoformat(d) for d in (   # NYSE full-day closures; extend each year
    "2026-01-01 2026-01-19 2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03 2026-09-07 2026-11-26 2026-12-25 "
    "2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24").split()}
def trading(d): return d.weekday() < 5 and d not in HOLIDAYS
def prev_trading(d):
    d -= datetime.timedelta(days=1)
    while not trading(d): d -= datetime.timedelta(days=1)
    return d

# rreichel3 saves its file around 8:40 PM ET. Since 2026-09-24 each file holds the PREVIOUS session's close
# (that night's file was an exact copy of the night before). Checked against published closes:
# NVDA $217.09 = Mon Oct 19 close, saved the evening of Tue Oct 20; SPCX $160.95 IPO close (Jun 12) saved Jun 12.
LAG_START = datetime.date(2026, 9, 24)

def commits(repo, path=None):   # newest first; with a path, only the commits that changed it
    w = subprocess.run(["git", "log", "--format=%H %cI"] + (["--", path] if path else []), cwd=repo,
                       capture_output=True, text=True, check=True).stdout.split()
    return [(w[i], datetime.datetime.fromisoformat(w[i + 1]).astimezone(NY)) for i in range(0, len(w), 2)]

snap = {}   # session date -> (repo dir, commit, kind)
for sha, t in commits(uss):                                   # newest first
    d = t.date() if t.hour >= 16 else prev_trading(t.date())
    sess = prev_trading(d) if d >= LAG_START else (d if trading(d) else prev_trading(d))
    snap.setdefault(sess, (uss, sha, "evening file, next day"))
sessions = sorted(snap)[-215:]     # ~10 months: the 200-day SMA needs 200, 3M needs 63, the co-movement test 120

def num(s):
    s = (s or "").replace("$", "").replace(",", "").replace("%", "").strip()
    try: return float(s)
    except ValueError: return None

hist = defaultdict(dict)  # sym -> sess -> (price, pct, vol)
latest = {}
prev_sig, prev_px = None, {}
kept, breaks = [], []
CHECK = ("AAPL", "MSFT", "NVDA", "AMZN", "META", "TSLA", "GOOGL", "AVGO", "COST", "NFLX", "JPM", "XOM")
for sess in sessions:
    repo, sha, kind = snap[sess]
    rows = []
    for ex in ("nasdaq", "nyse", "amex"):
        txt = subprocess.run(["git", "show", f"{sha}:{ex}/{ex}_full_tickers.json"], cwd=repo,
                             capture_output=True, text=True, check=True).stdout
        for r in json.loads(txt):
            r["_ex"] = ex; rows.append(r)
    sig = tuple(sorted((r["symbol"], r["lastsale"]) for r in rows[:400]))
    if sig == prev_sig: continue          # same data saved twice -> keep one
    px = {r["symbol"]: (num(r["lastsale"]), num(r["pctchange"])) for r in rows if r["symbol"] in CHECK}
    if prev_px:   # does today's % change lead back to the previous file's price? (catches skipped or shifted days)
        good = [abs(p / (1 + c / 100) - prev_px[s][0]) / prev_px[s][0] < 0.003
                for s, (p, c) in px.items() if s in prev_px and p and c is not None and prev_px[s][0]]
        if good and sum(good) / len(good) < 0.8: breaks.append(str(sess))
    prev_sig, prev_px = sig, px
    kept.append(sess)
    for r in rows:
        hist[r["symbol"]][sess] = (num(r["lastsale"]), num(r["pctchange"]), num(r["volume"]))
        latest[r["symbol"]] = r
sessions = kept
kind_of = {d: snap[d][2] for d in sessions}

# ---- newer sessions the evening file doesn't have yet (Yahoo closes) ----
def git_show(repo, sha, path):
    r = subprocess.run(["git", "show", f"{sha}:{path}"], cwd=repo, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

extra = {}   # session -> (kind, {symbol: (close, prev_close or None, volume or None)})
hl = defaultdict(dict)    # symbol -> session -> (high, low), Yahoo daily bars (US-domiciled stocks)
snapf = {}                # symbol -> row of the user's close snapshot for the newest session (Yahoo, all listings)
snapc = defaultdict(dict)  # session -> symbol -> that day's close in any of the user's close snapshots (Yahoo)
if HAVE_OZK:
    for sha, t in commits(ozk):
        if t.hour >= 16: sess = t.date() if trading(t.date()) else prev_trading(t.date())
        elif (t.hour, t.minute) < (9, 30): sess = prev_trading(t.date())
        else: continue                                           # saved during market hours: partial day
        if sess in extra: continue
        txt = git_show(ozk, sha, "tickers/all.csv")
        if not txt: continue
        d = {}
        for r in csv.DictReader(io.StringIO(txt)):
            c, hi, lo = num(r.get("close")), num(r.get("high")), num(r.get("low"))
            if not c: continue
            d[r["symbol"]] = (c, None, None)
            if hi and lo and hi >= lo > 0 and lo * 0.999 <= c <= hi * 1.001: hl[r["symbol"]][sess] = (hi, lo)
        extra[sess] = ("Yahoo close, saved next morning (no volume yet)", d)
# every saved close from 10 days before the last evening file on: all the days the outside sources may be missing
if CLOSE_REPO and not clone_closes(f"https://github.com/{CLOSE_REPO}.git", close_dir,
                                   str(sessions[-1] - datetime.timedelta(days=10))):
    CLOSE_REPO = ""
if CLOSE_REPO:
    for sha, t in commits(close_dir, "close/latest.json"):
        txt = git_show(close_dir, sha, "close/latest.json")
        if not txt: continue
        rows = json.loads(txt).get("rows", [])
        dates = Counter(r.get("date") for r in rows)
        if not dates: continue
        sess = datetime.date.fromisoformat(dates.most_common(1)[0][0])
        # use it only if it was saved after that day's 4 PM close (a run during market hours is a partial day)
        if not trading(sess) or t < datetime.datetime.combine(sess, datetime.time(16, 0), NY): continue
        for r in rows:   # every after-close snapshot of the day: an evening re-run can lose a row (SNDK Nov 27 2026)
            if r.get("date") == str(sess) and r.get("close"): snapc[sess].setdefault(r["symbol"], num(str(r.get("close"))))
        if sess in extra and extra[sess][0].startswith("your close"): continue
        mine = [r for r in rows if r.get("date") == str(sess) and r.get("close")]
        extra[sess] = ("your close snapshot (Yahoo)",
                       {r["symbol"]: (num(str(r.get("close"))), num(str(r.get("prev_close"))), r.get("volume")) for r in mine})
        for r in mine:
            if r.get("high") and r.get("low"): hl[r["symbol"]].setdefault(sess, (float(r["high"]), float(r["low"])))
        if not snapf or sess > snapf["_sess"]:
            snapf = {r["symbol"]: r for r in mine}; snapf["_sess"] = sess

# ---- the second source: Alpaca's daily bars (the user, Dec 22 2026: "make sure prices comes from 2nd soucres as usual") ----
# Until Dec 16 2026 two outside repos gave every close a second time (the evening file, the morning file); both stopped
# when Nasdaq's service stopped answering them, and every newer session came from the Yahoo close snapshot alone. Alpaca's
# consolidated daily bars (the user's own account: ALPACA_KEY_ID / ALPACA_SECRET, the same feed as the parabolic list and
# the pre-market volume) are now read for every session after the last evening file:
#   a session with no saved close -> Alpaca's bars are that session ("Alpaca daily bars"): the chain does not stop there
#   a saved close                 -> stays exactly as it is, and is compared: build.json "second_source" has, per session,
#                                    how many closes were compared and the stocks over SECOND_TOL apart (a split day aside)
# Without the keys, or if Alpaca fails, nothing changes (a warning in the log).
# Test only: RADAR_TEST_NO_CLOSE=YYYY-MM-DD builds as if no close had been saved for that session.
SECOND_TOL = 0.005
second = {"source": "Alpaca daily bars", "ok": False, "sessions": {}}
_drop = os.environ.get("RADAR_TEST_NO_CLOSE")
if _drop:
    _dd = datetime.date.fromisoformat(_drop)
    extra.pop(_dd, None); snapc.pop(_dd, None); second["test_no_close"] = _drop
    if snapf.get("_sess") == _dd: snapf = {}

def alpaca_daily(syms, start, end, limit=180):
    """{session: {symbol: (close, high, low, volume)}}: Alpaca's daily bars, adjusted for splits; gives up after `limit`
    seconds in all (the build never waits on the second source)"""
    import urllib.parse, urllib.request, urllib.error, time
    t_end = time.time() + limit
    key, sec = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET")
    if not key or not sec: raise RuntimeError("no Alpaca keys in this job")
    hdr = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec, "Accept": "application/json"}
    back = {x.replace("/", "."): x for x in syms}
    names, out = sorted(back), defaultdict(dict)
    for k in range(0, len(names), 150):
        token = None
        while True:
            q = {"symbols": ",".join(names[k:k + 150]), "timeframe": "1Day", "feed": "sip", "adjustment": "split", "limit": 10000,
                 "start": start, "end": end}
            if token: q["page_token"] = token
            for attempt in range(5):
                if time.time() > t_end: raise RuntimeError(f"Alpaca too slow (over {limit} seconds)")
                try:
                    with urllib.request.urlopen(urllib.request.Request(
                            "https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=hdr), timeout=30) as r:
                        res = json.load(r)
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 429 or e.code >= 500: time.sleep(4 * (attempt + 1)); continue
                    raise RuntimeError(f"Alpaca refused ({e.code}): {e.read().decode(errors='replace')[:160]}")
                except Exception:
                    time.sleep(4 * (attempt + 1))
            else:
                raise RuntimeError("Alpaca kept failing")
            for a_, bs in (res.get("bars") or {}).items():
                for b_ in bs:
                    if b_.get("c"): out[datetime.date.fromisoformat(b_["t"][:10])][back[a_]] = (b_["c"], b_.get("h"), b_.get("l"), b_.get("v"))
            token = res.get("next_page_token")
            time.sleep(0.35)
            if not token: break
    return out

def second_source():
    global snapf
    now = datetime.datetime.now(NY)
    # the last finished session: today only from 4:30 PM on (the day's bar is final; newer data needs a paid plan)
    done = now.date() if trading(now.date()) and (now.hour, now.minute) >= (16, 30) else prev_trading(now.date())
    want, d = [], done
    while d > sessions[-1]: want.append(d); d = prev_trading(d)
    want.reverse()
    if not want: return
    syms = [x for x, r in latest.items() if (num(r.get("marketCap")) or 0) >= 0.8 * MIN_MCAP and re.fullmatch(r"[A-Z]+([/.][A-Z]+)?", x)]
    # a backup day (a session with no saved close) reads a year of bars: the averages the close snapshot would have saved
    backup = any(x not in extra for x in want)
    start = min(sessions[-1] - datetime.timedelta(days=7), done - datetime.timedelta(days=380 if backup else 0))
    alp = alpaca_daily(syms, f"{start}T00:00:00Z",
                       (now - datetime.timedelta(minutes=20)).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       limit=600 if backup else 180)
    days = sorted(alp)
    second["ok"] = True
    avg = lambda xs: sum(xs) / len(xs)
    for sess in want:
        bars = alp.get(sess) or {}
        i = days.index(sess) if sess in days else -1
        before = alp[days[i - 1]] if i > 0 else {}
        rec = {"alpaca": len(bars)}
        second["sessions"][str(sess)] = rec
        if len(bars) < 0.8 * len(syms):                            # a thin day: not a session to build on
            rec["note"] = "too few bars: not used"; continue
        if sess not in extra:
            extra[sess] = ("Alpaca daily bars (no close was saved)",
                           {x: (c, (before.get(x) or (None,))[0], v) for x, (c, h, l, v) in bars.items()})
            for x, (c, h, l, v) in bars.items():
                if h and l and h >= l > 0 and l * 0.999 <= c <= h * 1.001: hl[x].setdefault(sess, (h, l))
            rec["used"] = "all of it"
            if not snapf or sess > snapf["_sess"]:
                # the same figures as the close snapshot's rows (.github/workflows/snapshot.yml), from Alpaca's year of bars
                rows = {}
                for x in bars:
                    b = [alp[d_][x] for d_ in days[:i + 1] if x in alp[d_] and alp[d_][x][1] and alp[d_][x][2]]
                    if len(b) < 2: continue
                    closes = [y[0] for y in b]
                    rng = [y[1] / y[2] - 1 for y in b[-20:] if y[2]]
                    dv = [y[0] * y[3] for y in b if y[3]]
                    rows[x] = {"symbol": x, "date": str(sess), "close": b[-1][0], "prev_close": b[-2][0], "volume": b[-1][3],
                               "high": b[-1][1], "low": b[-1][2],
                               "sma200": avg(closes[-200:]) if len(closes) >= 200 else None,
                               "c200": closes[-200] if len(closes) >= 200 else None,
                               "adr_20": avg(rng) * 100 if len(rng) >= 15 else None,
                               "dvol_10": avg(dv[-10:]) if len(dv) >= 8 else None, "dvol_20": avg(dv[-20:]) if len(dv) >= 16 else None,
                               "low_52w": min(y[2] for y in b[-252:]), "high_52w": max(y[1] for y in b[-252:])}
                snapf = rows; snapf["_sess"] = sess; snapf["_from"] = "Alpaca daily bars"
        else:
            kind, saved = extra[sess]
            both = [(x, saved[x][0], bars[x][0]) for x in saved if x in bars and saved[x][0]]
            off = sorted(((abs(y / z - 1), x, y, z) for x, y, z in both if abs(y / z - 1) > SECOND_TOL and 1 / 1.4 < y / z < 1.4), reverse=True)
            rec.update({"saved": kind, "compared": len(both), "apart": len(off), "only_alpaca": sum(x not in saved for x in bars),
                        "names": " ".join(f"{x}:{y}/{z}" for _, x, y, z in off[:15])})

try:
    second_source()
except Exception as e:
    second["error"] = str(e)[:200]
    print(f"warning: the second price source (Alpaca) was not read: {e}", file=sys.stderr)

for sess in sorted(x for x in extra if x > sessions[-1]):
    kind, d = extra[sess]
    last = sessions[-1]
    if prev_trading(sess) != last:                                # a session in between is missing: stop here
        print(f"warning: no data for the session before {sess}; not adding it", file=sys.stderr); break
    upd, fill, moved = {}, {}, 0
    before = sessions[-2] if len(sessions) > 1 else None
    for s in latest:
        if s not in d: continue
        close, prev, vol = d[s]
        if last not in hist[s] and prev and before in hist[s] and hist[s][before][0]:
            # this listing is missing the previous day; this file's previous close fills it
            fill[s] = (prev, (prev / hist[s][before][0] - 1) * 100, None)
        p0 = fill[s][0] if s in fill else hist[s].get(last, (None,))[0]
        if not p0: continue
        # the file's previous close is Yahoo's last bar before this day (split-adjusted, so a split day reads right); when
        # Yahoo skipped days it is an older close (SNDK Nov 30 2026: Nov 19's 94.395, so -4.84% instead of +5.24%; the user,
        # Dec 1 2026: "simple fix"): then the previous day's close saved in our own close snapshot wins, unless the gap
        # looks like a split (40%+ either way)
        own = snapc.get(last, {}).get(s)
        if prev and own and abs(prev / own - 1) > 0.005 and 1 / 1.4 < prev / own < 1.4: prev = own
        upd[s] = (close, (close / (prev or p0) - 1) * 100, vol)
        moved += abs(close - p0) > 1e-9
    if not upd or moved / len(upd) < 0.5:                          # mostly unchanged prices: stale file
        print(f"warning: {kind} for {sess} looks stale; skipped", file=sys.stderr); break
    for s, v in fill.items(): hist[s][last] = v
    for s, (close, pct, vol) in upd.items():
        hist[s][sess] = (close, pct, vol)
        row = dict(latest[s]); old = num(row.get("lastsale")); row["lastsale"] = f"${close}"
        mc = num(row.get("marketCap"))
        if mc and old: row["marketCap"] = str(mc * close / old)
        latest[s] = row
    sessions.append(sess); kind_of[sess] = kind

asof = sessions[-1]
if breaks: print("warning: day-to-day prices don't chain at " + ", ".join(breaks), file=sys.stderr)

# ---------------- 3. classification + index membership ----------------
fd = {}
for f in ("NMS", "NYQ", "ASE", "NGM", "NCM", "PCX", "BTS"):
    p = os.path.join(fdb, "database", "equities", f + ".csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["industry"]: fd.setdefault(r["symbol"].replace("-", "/"), r)
sp500 = {r["Symbol"].replace(".", "/") for r in csv.DictReader(open(sp_csv, encoding="utf-8"))}

BAD = re.compile(r"warrant|\bright|\bunits?\b|preferred|\bnotes?\b|debenture|"
                 r"\bfund\b|\betf\b|\betn\b|trust units|municipal|%|subordinated|perpetual|strats", re.I)
FUNDLIKE = re.compile(r"clos(ed|e)[- ]?end(ed)?|unit investment trust|interval fund|management investment company", re.I)
def is_common(sym, name):
    if "^" in sym: return False
    if "/" in sym and not re.fullmatch(r"[A-Z]+/[A-C]", sym): return False
    if sym in fd and FUNDLIKE.search((fd[sym].get("summary") or "").split(". ")[0]): return False  # closed-end funds etc.
    return not BAD.search(re.sub(r"\([^)]*\)", "", name or ""))   # "(Each repstg 500 Preferred shares)" is an ADR note, not a preferred stock

def clean_name(n):
    n = re.sub(r"\s+(Class [A-C] )?(Common Stock|Ordinary Shares?|Common Shares|American Depositary Shares?|"
               r"Sponsored ADR|ADS|Registered Shares|Subordinate Voting Shares).*$", "", n or "", flags=re.I)
    return n.strip().rstrip(",")

# learn Nasdaq-industry -> FinanceDatabase-industry for names FD doesn't cover
votes = defaultdict(Counter)
for s, r in latest.items():
    if s in fd: votes[r["industry"]][(fd[s]["sector"], fd[s]["industry"])] += 1

# ---------------- 4. co-movement: auto-added members + auto groups (recomputed weekly) ----------------
# Same test used to approve the core baskets: daily % moves with the whole market's move removed (beta-adjusted),
# outliers clipped, over the 120 sessions ending at the most recent Friday. A stock joins when it tracks a group
# at >= 0.6, that group is its best fit, it shares a sector with the group and the business line of one of its core
# stocks (Nov 20, 2026), and it passes the liquidity floors.
THEME_SMALL_OK = {"NB", "UAMY"}      # names of a theme's own list scored although their market cap is under $500M (Dec 23 2026)
COH_WINDOW, COH_FLOOR = 120, 0.6
AUTO_ANCHORS = [   # names for the groups the test finds; a group takes the first label with 2+ of these tickers
    ("Refiners", "VLO MPC PSX PBF DINO"), ("Pipelines & Midstream", "KMI WMB OKE ENB EPD TRP ET MPLX"),
    ("P&C Insurance & Brokers", "CB TRV PGR ALL AON AJG BRO WRB HIG"), ("Life Insurers", "MET PRU LNC EQH CRBG"),
    ("Paints & Coatings", "SHW PPG RPM AXTA"), ("Commodity Chemicals", "DOW LYB OLN WLK HUN CE"),
    ("Electric Utilities", "SO DUK AEP XEL ED NEE"), ("Multi-Utilities", "PEG EXC SRE"),
    ("Packaged Food", "GIS CAG CPB KHC SJM HSY MDLZ"), ("Beverages", "KO PEP STZ TAP DEO"),
    ("Household Products", "PG CL KMB CHD CLX"), ("Online Listings & Marketplaces", "Z ZG YELP CARG NRDS EVER"),
    ("Staffing & HR Services", "RHI MAN KFY KELYA UPWK"), ("Waste Management", "WM RSG WCN"),
    ("International Banks", "HSBC UBS DB BCS ING SAN MUFG SMFG RY TD BNS"), ("Life Science Tools", "TMO DHR A WAT IQV"),
    ("Small-cap Oilfield Services", "LBRT PUMP AESI WTTR KGS"), ("Tankers & Dry Bulk", "STNG INSW NAT SBLK HAFN"),
    ("Packaging", "AMCR CCK BALL IP AVY SON"), ("Retail REITs", "KIM REG SPG O NNN BRX"),
    ("Net Lease & Diversified REITs", "WPC VICI GLPI FRT"), ("Towers & Self-Storage REITs", "AMT CCI SBAC EXR PSA"),
    ("Mortgage REITs", "NLY AGNC STWD BXMT"), ("Health Care REITs", "WELL VTR OHI DOC"),
    ("Hotel REITs", "HST PK PEB DRH XHR SHO"), ("Industrial REITs", "PLD REXR STAG FR TRNO"),
    ("Residential REITs", "MAA CPT UDR INVH AMH"), ("Office REITs", "BXP SLG HIW CUZ"),
    ("Flow Control & Machinery", "GGG ITW XYL IR OTIS PNR MWA"),
]
AUTO_FALLBACK = {"Biotechnology": "Small & Mid-cap Biotech"}   # otherwise the industry name
core = {th: mem.split() for _, th, _, mem in T}
ext, auto, scores, strength = {}, [], {}, {}   # ext: theme -> [(score, sym)]; auto: [(name, [(score, sym)])]
# industry groups by business line (the user, Nov 3 2026): radar/industry_groups.json hand lists, else Yahoo's industry
# (profiles.json in the work dir, from radar/profiles.py); pruned below by the same test as the themes
IG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "industry_groups.json")))
try:
    PROF = json.load(open(os.path.join(WORK, "profiles.json")))["rows"]
except Exception:
    PROF = {}
IG_HAND = {x: g for g, m in IG["hand"].items() for x in m.split()}
def home_line(x):
    """a stock's business line when it is outside the co-movement universe (under $500M, or too little history): the
    hand list, else Yahoo's industry; none for the catch-alls and the US banks (split by size in the test)"""
    if x in IG_HAND: return IG_HAND[x]
    ind = (PROF.get(x) or {}).get("industry")
    if not ind or ind == "Biotechnology" or ind.startswith("Software") or ind.startswith("Banks - "): return None
    return None if ind in IG["exclude"] else ind
def class_home(x):
    """a second share class's main ticker's business line (LEN.B -> LEN), None for a stock that is not one"""
    m = re.match(r"^([A-Z]+)[./-][A-Z]$", x)
    b = m.group(1) if m else None
    if not b or b == x or b not in latest: return None
    return grp_of[b][0] if b in grp_of else (home_of.get(b) or home_line(b))
_TA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme_adds.json")))
THEME_ADDS = _TA["adds"]
# by business (theme_adds.json "own", the user Dec 26 2026: "2# do it"): a stock in a theme because of what the company does,
# whether or not it moves with it. NOT part of the co-movement test: the theme's pack, its strength and the automatic adds
# are as they were without these names; only the name's score against the theme is worked out, for information
THEME_OWN = _TA.get("own") or {}
own, own_sc = defaultdict(list), {}            # theme -> [sym]; (theme, sym) -> its score against the theme (None: no history)
KEEP = defaultdict(set)                        # sym -> the themes the user kept it in (theme_adds.json "keep")
for _th, _m in (_TA.get("keep") or {}).items():
    for _x in _m.split(): KEEP[_x].add(_th)
# one company, one count (radar/share_classes.json, the user Dec 26 2026): the busiest ticker (20-day average $ volume)
# stands for the company in the co-movement test and in every count; the other class follows it (CLASS_OF: its ticker ->
# the company's main one) with the same group and themes. Two classes of one company move 0.95+ together and held each
# other up in the test ("Entertainment" = LLYVK LLYVA LYV; cable's six ranked stocks were four companies)
def _dv20(x):
    v = [hist[x][d][0] * hist[x][d][2] for d in sessions[-20:] if d in hist.get(x, {}) and hist[x][d][0] and hist[x][d][2] is not None]
    return sum(v) / len(v) if v else 0
CLASS_OF = {}
try:
    for _set in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "share_classes.json")))["sets"]:
        _m = [x for x in _set.split() if x in latest]
        if len(_m) > 1:
            _main = max(_m, key=_dv20)
            CLASS_OF.update({x: _main for x in _m if x != _main})
except (OSError, ValueError, KeyError):
    CLASS_OF = {}
# stocks under a cash takeover (radar/bought_out.json, the user Dec 26 2026, CRTO): pinned under the offer price; published
# as stocks.json bought_out (the deal in a few words) so that the ranks, the leader tags and the LEADERS list leave them out
try:
    BOUGHT_OUT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bought_out.json")))["stocks"]
except (OSError, ValueError, KeyError):
    BOUGHT_OUT = {}
igroups, grp_of = {}, {}                       # tight group -> [(score, sym)]; sym -> (group, score)
home_of = {}                                   # sym -> its business-line group even when it does not move with it (Dec 2 2026)
coh_anchor = None
try:
    import numpy as np
    fri = asof - datetime.timedelta(days=(asof.weekday() - 4) % 7)
    win = [d for d in sessions if d <= fri][-COH_WINDOW:]
    coh_anchor = win[-1] if win else None
    if len(win) < 60: raise RuntimeError(f"only {len(win)} sessions of history")
    univ = [s for s, r in latest.items() if is_common(s, r["name"]) and ((num(r["marketCap"]) or 0) >= 5e8 or s in THEME_SMALL_OK)]
    R = np.array([[hist[s][d][1] if d in hist[s] and hist[s][d][1] is not None else np.nan for s in univ] for d in win])
    # a stock the user named (a theme's own list or radar/theme_adds.json) needs 60 sessions of the window, every other 90%
    # (the user, Dec 3 2026, SKHY: listed Jul 10 2026, ~100 sessions, was left out of Memory & Storage); scored on the days it has
    named = {x for m in core.values() for x in m} | {x for v in THEME_ADDS.values() for x in v.split()}
    have = np.isfinite(R).sum(0)
    keep = np.array([h >= 0.9 * len(win) or (s in named and h >= 60) for s, h in zip(univ, have)], dtype=bool)
    univ = [s for s, k in zip(univ, keep) if k]
    R = np.clip(R[:, keep], -25, 25)
    mkt = np.nanmean(R, axis=1); mc = mkt - mkt.mean()
    cols = []
    for j in range(R.shape[1]):
        y = R[:, j]; f = np.isfinite(y)
        b = np.dot(y[f] - y[f].mean(), mc[f]) / max(1e-9, (mc[f] ** 2).sum())
        e = y - b * mkt; sd = np.nanstd(e) or 1.0; e = np.clip(e, -3 * sd, 3 * sd)
        cols.append(np.nan_to_num((e - np.nanmean(e)) / (np.nanstd(e) or 1.0)))
    Z = np.array(cols).T
    col = {s: j for j, s in enumerate(univ)}
    def corr(a, b):
        a = a - a.mean(); b = b - b.mean(); dd = np.sqrt((a * a).sum() * (b * b).sum())
        return float((a * b).sum() / dd) if dd else 0.0
    groups = {th: [x for x in m if x in col] for th, m in core.items()}
    groups = {th: m for th, m in groups.items() if len(m) >= 3}
    gsum = {th: Z[:, [col[x] for x in m]].sum(1) for th, m in groups.items()}
    def gcorr(x, th):
        m = groups[th]; v = Z[:, col[x]]
        return corr(v, (gsum[th] - v) / (len(m) - 1)) if x in m else corr(v, gsum[th] / len(m))
    def best_fit(x):
        sc = {th: gcorr(x, th) for th in groups}; th = max(sc, key=sc.get); return th, sc[th]
    sector = lambda x: (fd.get(x) or {}).get("sector", "")
    for th, m in groups.items():
        for x in m: scores[(th, x)] = round(gcorr(x, th), 2)
    def avgvol(x):
        v = [hist[x][d][2] for d in win[-30:] if d in hist[x] and hist[x][d][2] is not None]
        return sum(v) / len(v) if v else 0
    incore = {x for m in core.values() for x in m}
    # a heavily traded stock with fewer shares (the user, Dec 4 2026: "only for groups & themes purposes if name trades above
    # 50 million, we can drop share count to 500k ... so i see them, they wont be leader anyways"): 20-day averages, $50M+ a day
    # and 500K+ shares; the launch list, the Watchlist and the group ranks / leader tags keep the 700K rule
    def liq20(x):
        v = [(hist[x][d][0], hist[x][d][2]) for d in win[-20:] if d in hist[x] and hist[x][d][0] and hist[x][d][2] is not None]
        return (sum(b for _, b in v) / len(v), sum(a * b for a, b in v) / len(v)) if v else (0, 0)
    def heavy(x):
        sh, dv = liq20(x); return sh >= THEME_HEAVY_VOL and dv >= THEME_HEAVY_DVOL
    liquid = [x for x in univ if (num(latest[x]["marketCap"]) or 0) >= G_MCAP and (avgvol(x) >= G_VOL or heavy(x))]
    # AI & semis: everything there moves with SMH, so an auto-added name must also track its group with the
    # semi trade's move taken out (the average of all AI & semis basket names), at SEMI_FLOOR or better
    cat_of = {th: c for c, th, _, _ in T}
    semi_names = sorted({x for th, m in groups.items() if cat_of.get(th) == "AI & Semis" for x in m})
    semi_f = Z[:, [col[x] for x in semi_names]].mean(1) if semi_names else None
    def beyond(v):
        return v - (np.dot(v, semi_f) / np.dot(semi_f, semi_f)) * semi_f
    def beyond_fit(x, th):
        m = [y for y in groups[th] if y != x]
        return corr(beyond(Z[:, col[x]]), beyond(Z[:, [col[y] for y in m]].mean(1)))
    SEMI_FLOOR = 0.15
    def base_group(x):
        if x in IG_HAND: return IG_HAND[x]
        ind = (PROF.get(x) or {}).get("industry") or (fd.get(x) or {}).get("industry") or latest[x].get("industry") or "Other"
        if ind in ("Banks - Regional", "Banks - Diversified"):
            return "Banks: US Regional" if (num(latest[x]["marketCap"]) or 0) >= IG["regional_mid_b"] * 1e9 else "Banks: US Community"
        if ind == "Biotechnology": return "Biotech: Other"
        if ind.startswith("Software"): return "Software: Other"
        return ind
    # the business line of an auto-added name (the user, Nov 20 2026: "they cant be in same theme ... maybe they are in
    # different line of business and this pile up not accurate"; BR, TYL, DOX in IT Services; PG, PEP in Retail): moving
    # with a theme and sharing its sector is not enough, it must also be in the business-line group (base_group: the
    # industry groups' own lines) of one of the theme's core stocks. One that is not stays in its own industry group.
    # The names the user approved by hand (theme_adds.json, below) are not held to it
    def line_of(x):
        try: return base_group(x)
        except Exception: return None
    core_lines = {th: {line_of(y) for y in core[th]} - {None} for th in groups}
    # "keep" (theme_adds.json, the user Nov 20 2026): names the user kept in a theme though their line's label differs
    # (smaller regional banks, finance software in Enterprise SaaS, ...): they pass the business-line test for that
    # theme and still need every other test of an automatic add, the liquidity floors included ("as long as they meet
    # liquidity requirement")
    # (a name the user approved by hand for this theme, "adds", passes too: without it VNOM, UPWK, FA, AOS, SWK fell
    # into an automatic group before their hand-add was read)
    def line_ok(x, th):
        return line_of(x) in core_lines[th] or th in KEEP.get(x, ()) or x in THEME_ADDS.get(th, "").split()
    def joins(x, th, sc):
        if not (sc >= COH_FLOOR and sector(x) in {sector(y) for y in groups[th]} and line_ok(x, th)): return False
        return not (cat_of.get(th) == "AI & Semis" and semi_f is not None and beyond_fit(x, th) < SEMI_FLOOR)
    for x in liquid:
        if x in incore or x in CLASS_OF: continue
        th, sc = best_fit(x)
        if not joins(x, th, sc):
            # not its best fit's business: the theme of its own business line it tracks best, by the same tests (the
            # user, Nov 20 2026: "you would move them to correct themes right?"; CHKP from Enterprise SaaS to
            # Cybersecurity). No theme of its line, or under 0.6 with it: it stays in its industry group
            alt = sorted(((gcorr(x, t2), t2) for t2 in groups if t2 != th and line_ok(x, t2)), reverse=True)
            th, sc = next(((t2, s2) for s2, t2 in alt if joins(x, t2, s2)), (None, None))
        if th:
            ext.setdefault(th, []).append((round(sc, 2), x))
    taken = incore | {x for v in ext.values() for _, x in v}
    def prune(names, min_n=5):
        names = list(names)
        while len(names) >= min_n:
            Zm = Z[:, [col[x] for x in names]]; tot = Zm.sum(1)
            loo = {x: corr(Zm[:, i], (tot - Zm[:, i]) / (len(names) - 1)) for i, x in enumerate(names)}
            w = min(loo, key=loo.get)
            if loo[w] >= COH_FLOOR: return sorted(((round(v, 2), x) for x, v in loo.items()), reverse=True)
            names.remove(w)
        return []
    by_ind = defaultdict(list)
    for x in liquid:
        if x not in taken and x not in CLASS_OF: by_ind[(fd.get(x) or {}).get("industry") or latest[x].get("industry") or "Other"].append(x)
    used_names = set(core)
    for ind, names in sorted(by_ind.items(), key=lambda kv: -len(kv[1])):
        rest = names
        for _ in range(3):
            g = prune(rest)
            if not g: break
            mem = {x for _, x in g}
            label = next((lab for lab, anc in AUTO_ANCHORS if len(mem & set(anc.split())) >= 2), AUTO_FALLBACK.get(ind, ind))
            base, k = label, 2
            while label in used_names: label, k = f"{base} {k}", k + 1
            used_names.add(label); auto.append((label, g))
            rest = [x for x in rest if x not in mem]
    # names the user approved for a theme (radar/theme_adds.json, Nov 3 2026): each joins only while it tracks the
    # theme at COH_FLOOR+ (vs the theme's average; an auto group's label must exist that week); no sector / liquidity
    # filter; AI & semis themes keep the SEMI_FLOOR rule
    in_theme = incore | {x for v in ext.values() for _, x in v} | {x for _, g in auto for _, x in g}
    autod = dict(auto)
    for th, syms in THEME_ADDS.items():
        for x in syms.split():
            if x not in col or x in in_theme: continue
            if th in groups:
                sc = gcorr(x, th)
                if cat_of.get(th) == "AI & Semis" and semi_f is not None and beyond_fit(x, th) < SEMI_FLOOR: continue
                if sc >= COH_FLOOR: ext.setdefault(th, []).append((round(sc, 2), x)); in_theme.add(x)
            elif th in autod:
                m = [y for _, y in autod[th]]
                sc = corr(Z[:, col[x]], Z[:, [col[y] for y in m]].mean(1))
                if sc >= COH_FLOOR: autod[th].append((round(sc, 2), x)); autod[th].sort(reverse=True); in_theme.add(x)
    def avg_pair(names):          # group strength: average correlation between every pair of members
        names = [x for x in names if x in col]
        if len(names) < 2: return None
        C = np.corrcoef(Z[:, [col[x] for x in names]].T); n = len(names)
        return round(float((C.sum() - n) / (n * (n - 1))), 2)
    for th, m in groups.items(): strength[th] = avg_pair(m + [x for _, x in ext.get(th, [])])
    for label, g in auto: strength[label] = avg_pair([x for _, x in g])
    _auto_m = {label: [y for _, y in g if y in col] for label, g in auto}
    for th, _syms in THEME_OWN.items():           # the "own" names' scores (information only)
        for x in _syms.split():
            if x not in col: continue
            if th in groups: own_sc[(th, x)] = round(gcorr(x, th), 2)
            else:
                m = [y for y in _auto_m.get(th, []) if y != x]
                if m: own_sc[(th, x)] = round(corr(Z[:, col[x]], Z[:, [col[y] for y in m]].mean(1)), 2)
    # industry groups: every stock its business-line group, then each group pruned like the auto groups (the weakest
    # out until everyone tracks the rest at COH_FLOOR+, 3 stocks at least); the 2-year test (probe_rolling.py, pruned
    # month by month): Top / Strong launches ran 20%+ 36% vs 32% with the broad industries
    bg = defaultdict(list)
    for x in univ:
        g_ = base_group(x)
        if g_ not in IG["exclude"]:
            if x not in CLASS_OF: bg[g_].append(x)
            # its own business line, shown on the portal's Groups list even when it is not in the tight group (the user,
            # Dec 2 2026: "is there even a name software other industry group ... they should belong to real industry
            # group"); none for the catch-alls (Software: Other, Biotech: Other)
            if not g_.endswith(": Other"): home_of[x] = g_
    for g_, names in bg.items():
        if len(names) < 3: continue
        kept = prune(names, min_n=3)
        if len(kept) >= 3:
            igroups[g_] = kept
            for sc, x in kept: grp_of[x] = (g_, sc)
    # a list the user keeps ranked (industry_groups.json keep_ranked, Dec 26 2026: cable, when its two Liberty share classes
    # count once): the companies named there are the group when the test alone does not keep 3 of them; their scores
    # (each against the others) are still published
    for g_, _syms in (IG.get("keep_ranked") or {}).items():
        if g_ in igroups: continue
        ms_ = []
        for x in _syms.split():
            x = CLASS_OF.get(x, x)
            if x in col and x not in ms_: ms_.append(x)
        if len(ms_) >= 3:
            Zk = Z[:, [col[x] for x in ms_]]; tot_ = Zk.sum(1)
            kept = sorted(((round(corr(Zk[:, i], (tot_ - Zk[:, i]) / (len(ms_) - 1)), 2), x) for i, x in enumerate(ms_)), reverse=True)
            igroups[g_] = kept
            for sc, x in kept: grp_of[x] = (g_, sc)
    for g_, kept in igroups.items(): strength["group:" + g_] = avg_pair([x for _, x in kept])
    for x, main_ in CLASS_OF.items():             # the other class: its company's group, not counted in it (class_of)
        if main_ in grp_of: grp_of[x] = grp_of[main_]
        elif x in grp_of: del grp_of[x]
        if main_ in home_of: home_of[x] = home_of[main_]
    print(f"industry groups: {len(igroups)} tight, {len(grp_of)} stocks in them", file=sys.stderr)
    print(f"co-movement: window {win[0]}..{coh_anchor}, {len(univ)} stocks, {len(liquid)} liquid, "
          f"{sum(len(v) for v in ext.values())} auto-added to baskets, {len(auto)} auto groups", file=sys.stderr)
except Exception as e:   # the portal still works with the core baskets only
    print(f"warning: co-movement step skipped: {e}", file=sys.stderr)

theme_of = defaultdict(list)
for cat, th, etfs, mem in T:
    for s in mem.split(): theme_of[s].append(th)
for th, v in ext.items():
    for _, s in v: theme_of[s].append(th)
for label, g in auto:
    for _, s in g: theme_of[s].append(label)
for th, _syms in THEME_OWN.items():
    for s in _syms.split():
        if s in latest and th not in theme_of.get(s, []):
            own[th].append(s); theme_of[s].append(th)
for s, main_ in CLASS_OF.items():                 # a second share class: its company's themes, nothing of its own
    theme_of[s] = list(theme_of.get(main_, []))

def compound(series, n):
    """return over the last n sessions, compounding Nasdaq's daily % change (split-safe)."""
    if len(series) < n + 1: return None
    acc = 1.0
    for i in range(len(series) - n, len(series)):
        p, pct, _ = series[i]
        p0 = series[i - 1][0]
        if pct is None:
            if not p or not p0: return None
            pct = (p / p0 - 1) * 100
        acc *= 1 + pct / 100
    return (acc - 1) * 100

def adj_closes(series):
    """closes adjusted back from today's price with each day's % change (split-safe), oldest first; None past a gap."""
    a = [None] * len(series); a[-1] = series[-1][0]
    for i in range(len(series) - 1, 0, -1):
        p, pct, _ = series[i]; p0 = series[i - 1][0]
        r = 1 + pct / 100 if pct is not None else (p / p0 if p and p0 else None)
        if not r or r <= 0: break
        a[i - 1] = a[i] / r
    return a

def high_ago(adj, dates, n, stale):
    """the highest close of the last n sessions: {hcN_ago: sessions since it (0 = the last close), hcN_date[, close_high_N]}."""
    if stale or len(adj) < n or None in adj[-n:]: return {f"hc{n}_ago": None}
    w = adj[-n:]; m = max(w); ago = w[::-1].index(m)
    o = {f"hc{n}_ago": ago, f"hc{n}_date": str(dates[-1 - ago])}
    if n != 21: o[f"close_high_{n}"] = round(m, 4)
    return o

def ema_last(closes, n=50):
    """n-day EMA at the last close, from the unbroken run of closes at the end (seeded with their first n-day SMA)."""
    run = []
    for c in reversed(closes):
        if c is None: break
        run.append(c)
    run.reverse()
    if len(run) < 2 * n: return None
    e, k = sum(run[:n]) / n, 2 / (n + 1)
    for c in run[n:]: e += k * (c - e)
    return e

def ema_series(closes, n):
    """the n-day EMA for each close of the unbroken run at the end (None before it is seeded: 2n closes needed)"""
    run = []
    for c in reversed(closes):
        if c is None: break
        run.append(c)
    run.reverse()
    out = [None] * len(closes)
    if len(run) < 2 * n: return out
    off = len(closes) - len(run)
    e, k = sum(run[:n]) / n, 2 / (n + 1)
    out[off + n - 1] = e
    for j, c in enumerate(run[n:], start=n):
        e += k * (c - e); out[off + j] = e
    return out

TREND_ORDER = ["Negative", "Reclaim", "Turn up", "Up", "Resting"]

def trend_at(c, e5, e10, e21, e50, i):
    """your Trend (Nov 3 2026), first match wins: Negative (under the 21 EMA), Reclaim (back over the 21 after a close
    under it), Turn up (the 5 EMA crosses over the 10), Up (10 > 21 > 50, over the 21 and 50, the 10 and 21 rising),
    Resting (10 > 21 > 50, the 10 or 21 not rising); the base for the positive ones: the 21 over the 50 and the 50
    higher than the session before (the user, Nov 12 2026: "50 ema rising means today higher than yesterday not 5 days
    ago"; was 5 sessions ago), and the 10 over the 21. '' = none of them."""
    if i < 5 or None in (c[i], c[i - 1], e5[i], e5[i - 1], e10[i], e10[i - 1], e21[i], e21[i - 1], e50[i], e50[i - 1]):
        return None
    base = e10[i] > e21[i] > e50[i] and e50[i] > e50[i - 1]      # the 10 over the 21 too (the user, Nov 3 2026); the 50 up on the day (Nov 12)
    if c[i] < e21[i]: return "Negative"
    if not base: return ""
    if c[i - 1] < e21[i - 1]: return "Reclaim"
    if e5[i] > e10[i] and e5[i - 1] <= e10[i - 1]: return "Turn up"
    stack = e10[i] > e21[i] > e50[i]
    if stack and c[i] > e50[i] and e10[i] > e10[i - 1] and e21[i] > e21[i - 1]: return "Up"
    if stack: return "Resting"
    return ""

def trend_info(closes):
    """(the Trend at the last close, sessions in it, [5, 10, 21, 50 EMA at the last close, the 50 EMA the session before
    it (was 4 sessions before until Nov 12 2026), the last close]) - the portal moves the EMAs on with the live price during
    the session and compares the live 50 EMA with the last close's"""
    c = list(closes)
    if len(c) < 110: return None, None, None
    e5, e10, e21, e50 = ema_series(c, 5), ema_series(c, 10), ema_series(c, 21), ema_series(c, 50)
    i = len(c) - 1
    st = trend_at(c, e5, e10, e21, e50, i)
    if st is None: return None, None, None
    d = 1
    while d < 250 and trend_at(c, e5, e10, e21, e50, i - d) == st: d += 1
    r4 = lambda x: None if x is None else round(x, 4)
    return st, d, [r4(e5[i]), r4(e10[i]), r4(e21[i]), r4(e50[i]), r4(e50[i - 1]), r4(c[i])]

def dollar_vol(series, n):
    v = [p * vv for (p, _, vv) in series[-(n + 2):] if p and vv][-n:]
    return sum(v) / len(v) if len(v) >= n - 2 else None

def adr_pct(sym):
    x = [hl[sym][d] for d in sessions[-ADR_N:] if d in hl.get(sym, {})]
    return sum(h / l - 1 for h, l in x) / len(x) * 100 if len(x) >= ADR_N - 5 else None

def snap_val(sym, key):   # the user's 4:10 PM snapshot computes these from a year of Yahoo bars, today included
    r = snapf.get(sym) if snapf and snapf.get("_sess") == asof else None
    v = (r or {}).get(key)
    return float(v) if isinstance(v, (int, float)) else None

EXN = {"nasdaq": "NASDAQ", "nyse": "NYSE", "amex": "AMEX"}
out = []
for s, r in latest.items():
    if s not in hist: continue
    stale = asof not in hist[s]
    # the newest day came from a source that skips this listing (e.g. Yahoo file is US-only): keep the
    # stock, but show no change figures until the next file has it
    if stale and not (asof in extra and any(x in hist[s] for x in sessions[-3:])): continue
    mcap = num(r["marketCap"]) or 0
    if mcap < MIN_MCAP or not is_common(s, r["name"]): continue
    ser = [hist[s][d] for d in sessions if d in hist[s]]
    price, pct1, vol = ser[-1]
    if not price: continue
    vols = [v for (_, _, v) in ser[-AVG_N:] if v is not None]
    avg = sum(vols) / len(vols) if len(vols) >= 10 else None
    prev20 = [v for (_, _, v) in ser[-21:-1] if v is not None]
    avg20 = sum(prev20) / len(prev20) if len(prev20) >= 10 else None
    last20 = [v for (_, _, v) in ser[-20:] if v is not None]          # the next session's "previous 20" (live after 4:00)
    avg20_next = sum(last20) / len(last20) if len(last20) >= 10 else None
    if s in fd: sec, ind = fd[s]["sector"], fd[s]["industry"]
    elif votes[r["industry"]]: sec, ind = votes[r["industry"]].most_common(1)[0][0]
    else: sec, ind = (r["sector"] or "Other"), (r["industry"] or "Other")
    idx = [n for n, ok in (("S&P 500", s in sp500), ("Nasdaq-100", s in NDX)) if ok]
    c1 = pct1 if pct1 is not None else compound(ser, 1)
    if stale: c1 = None
    adj = adj_closes(ser)
    sdates = [d for d in sessions if d in hist[s]]
    sma = snap_val(s, "sma200")
    if sma is None and len(adj) >= SMA_N and None not in adj[-SMA_N:] and not stale: sma = sum(adj[-SMA_N:]) / SMA_N
    above = None if sma is None or stale else price > sma
    e50 = None if stale else ema_last(adj)
    tr_st, tr_d, tr_e = (None, None, None) if stale else trend_info(adj)
    adr = snap_val(s, "adr_20")
    if adr is None: adr = adr_pct(s)
    dv10 = snap_val(s, "dvol_10") or dollar_vol(ser, 10)
    dv20 = snap_val(s, "dvol_20") or dollar_vol(ser, 20)
    # a filter with no data for this stock (e.g. no ADR% for a foreign listing yet) doesn't drop it
    g = bool(c1 is not None and c1 >= G_PCT and mcap >= G_MCAP and avg is not None and avg >= G_VOL and price >= G_PRICE
             and (adr is None or adr >= G_ADR) and (dv20 is None or dv20 >= G_DVOL) and above is not False)
    rd = lambda x, k=2: None if x is None else round(x, k)
    out.append({
        "symbol": s, "name": clean_name(r["name"]), "exchange": EXN[r["_ex"]],
        "tv_symbol": EXN[r["_ex"]] + ":" + s.replace("/", "."),
        "price": rd(price), "chg_1d": rd(c1), "chg_1w": None if stale else rd(compound(ser, 5)),
        "chg_1m": None if stale else rd(compound(ser, 21)), "chg_3m": None if stale else rd(compound(ser, M3)),
        "mcap_b": rd(mcap / 1e9), "volume": None if vol is None else int(vol), "avg_vol_30d": None if avg is None else int(avg),
        "rel_vol": rd(vol / avg20) if (avg20 and vol) else None,   # full day vs the previous 20 sessions' average
        "avg_vol_20": None if avg20_next is None else int(avg20_next),
        "adr_20": rd(adr), "dvol_10_m": rd(dv10 / 1e6, 1) if dv10 else None, "dvol_20_m": rd(dv20 / 1e6, 1) if dv20 else None,
        "sma200": rd(sma), "c200": rd(snap_val(s, "c200")), "above_200": above, "vs_200": rd((price / sma - 1) * 100, 1) if sma and not stale else None,
        "ema50": rd(e50), "vs_50e": rd((price / e50 - 1) * 100, 1) if e50 else None,
        # your Trend at this close and the sessions in it; tr = [5, 10, 21, 50 EMA, the 50 EMA the session before, close]
        "trend": tr_st, "trend_days": tr_d, "tr": tr_e,
        "sector": sec, "industry": ind, "industry_detail": r["industry"] or "Other",
        "themes": " | ".join(theme_of.get(s, [])), "index": " | ".join(idx), "gainer": g,
        # its business-line group when it moves with it (score 0.6+), else none (it ranks under "<industry> · other")
        "group": grp_of[s][0] if s in grp_of else None, "group_score": grp_of[s][1] if s in grp_of else None,
        # a second share class: its company's main ticker (share_classes.json); it follows that ticker's group and themes
        # and is not counted again in them (scanner/launch.py group_rank)
        "class_of": CLASS_OF.get(s),
        "bought_out": BOUGHT_OUT.get(s),
        # the business-line group it belongs to by what it does, tight or not (display only: ranks and tiers use "group")
        # a second share class (LEN.B, UHAL.B, MOG.B, GEF.B, CIG.C, MKC.V) shows in its main ticker's group (the user, Dec 11
        # 2026: they sat alone as "<industry> · other"); display only, it does not count in that group's rank
        "group_home": grp_of[s][0] if s in grp_of else (class_home(s) or home_of.get(s) or home_line(s)),
        # a one-day move of 50%+ inside the 3M window is often a split or spin-off: check the chart
        "big_move": any(x[1] is not None and abs(x[1]) >= 50 for x in ser[-M3:]),
        "no_new_price": stale,
        # closes the 5-minute live job compares today's price with (next session's 1W / 1M / 3M)
        "ref_1w": None if stale or len(adj) < 5 else rd(adj[-5], 4),
        "ref_1m": None if stale or len(adj) < 21 else rd(adj[-21], 4),
        "ref_3m": None if stale or len(adj) < M3 else rd(adj[-M3], 4),
        "low_52w": rd(snap_val(s, "low_52w"), 4), "high_52w": rd(snap_val(s, "high_52w"), 4),
        # this session's regular-hours high: the pre-market scanner's "prev-day high" the next morning (the user, Nov 6 2026)
        "high_1d": None if stale or asof not in hl.get(s, {}) or hl[s][asof][0] < price * 0.999 else rd(hl[s][asof][0], 4),
        # the highest close of the last 21 sessions (this one included): the next session's "21-day closing high" in
        # + Filter (the user, Nov 9 2026: "highest close", as the EP rule)
        "close_high_21": None if stale or len(adj) < 21 or None in adj[-21:] else rd(max(adj[-21:]), 4),
        # how many sessions ago the highest close of the last 21 / 62 sessions was (0 = this close; the newest day on a
        # tie), with its date and, for 62, the close itself: the columns "Days 21H" / "Days 62H" (the user, Nov 13 2026:
        # "if its been 3 days since that day or 5 days", "highest closing price day is considered high day")
        **{k: v for n in (21, 62) for k, v in high_ago(adj, sdates, n, stale).items()},
    })
out.sort(key=lambda x: -x["mcap_b"])

syms = {o["symbol"] for o in out}
themes = [{"category": c, "theme": th, "kind": "core", "etfs": " ".join(e.split()),
           "members": " ".join(m.split() + own.get(th, [])), "n_members": len(m.split()) + len(own.get(th, [])),
           "own": " ".join(own.get(th, [])),
           "ext": " ".join(x for _, x in sorted(ext.get(th, []), reverse=True)),
           "scores": " ".join(f"{x}:{scores[(th, x)]}" for x in m.split() if (th, x) in scores)
                     + "".join(f" {x}:{own_sc[(th, x)]}" for x in own.get(th, []) if (th, x) in own_sc)
                     + "".join(f" {x}:{sc}" for sc, x in sorted(ext.get(th, []), reverse=True)),
           "strength": strength.get(th),
           "weak": "" if th in BIZ_THEMES else " ".join(f"{x}:{scores[(th, x)]}" for x in m.split() if (th, x) in scores and scores[(th, x)] < 0.4),
           "biz": th in BIZ_THEMES,
           "missing": " ".join(x for x in m.split() if x not in syms)} for c, th, e, m in T]
themes += [{"category": "Auto groups", "theme": label, "kind": "auto", "etfs": "",
            "members": " ".join([x for _, x in g] + own.get(label, [])), "n_members": len(g) + len(own.get(label, [])), "ext": "",
            "own": " ".join(own.get(label, [])),
            "scores": " ".join(f"{x}:{sc}" for sc, x in g) + "".join(f" {x}:{own_sc[(label, x)]}" for x in own.get(label, []) if (label, x) in own_sc),
            "strength": strength.get(label), "weak": "", "missing": ""} for label, g in auto]
# an "own" theme the test did not find this week (a pack it finds by itself, like Small & Mid-cap Biotech): its names by business
_named = {t_["theme"] for t_ in themes}
themes += [{"category": "By business", "theme": th, "kind": "core", "etfs": "", "members": " ".join(m), "n_members": len(m),
            "own": " ".join(m), "ext": "", "scores": "", "strength": None, "weak": "", "missing": ""}
           for th, m in own.items() if th not in _named and m]

json.dump(out, open(os.path.join(OUT, "stocks.json"), "w"), separators=(",", ":"))
json.dump(themes, open(os.path.join(OUT, "themes.json"), "w"), separators=(",", ":"))
json.dump([{"group": g_, "strength": strength.get("group:" + g_), "n": len(k_), "members": " ".join(x for _, x in k_),
            "scores": " ".join(f"{x}:{sc}" for sc, x in k_)} for g_, k_ in sorted(igroups.items(), key=lambda kv: -(strength.get("group:" + kv[0]) or 0))],
          open(os.path.join(OUT, "groups.json"), "w"), separators=(",", ":"))
_r = second["sessions"].get(str(asof)) or {}
second_note = (f" · checked against Alpaca: {_r['compared'] - _r['apart']:,} of {_r['compared']:,} closes agree" if _r.get("compared")
               else "" if _r.get("used") else " · second source (Alpaca) not read this time")
json.dump([{"asof": str(asof), "sessions": len(sessions), "first_session": str(sessions[0]),
           "stocks": len(out), "gainers": sum(o["gainer"] for o in out),
           "latest_source": kind_of[asof] + second_note, "chain_breaks": " ".join(breaks), "second_source": second,
           "groups_as_of": str(coh_anchor) if coh_anchor else "", "auto_added": sum(len(v) for v in ext.values()),
           "auto_groups": len(auto),
           "adr_source": ((snapf.get("_from") or "your close snapshot") if snapf and snapf.get("_sess") == asof else "Yahoo daily highs/lows (US-domiciled stocks)"),
           "built_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}],
          open(os.path.join(OUT, "build.json"), "w"))
print(json.dumps({"asof": str(asof), "latest_source": kind_of[asof] + second_note, "second_source": second, "chain_breaks": breaks,
                  "sessions": len(sessions), "stocks": len(out),
                  "gainers": sum(o["gainer"] for o in out),
                  "theme_missing": {t["theme"]: t["missing"] for t in themes if t["missing"]}}))
