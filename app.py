import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.stats import poisson
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

st.set_page_config(page_title="AlgoFoot World Pro AI", page_icon="🌍", layout="wide")

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0b132b 0%, #1c2541 50%, #0b132b 100%);
        color: #ffffff;
    }
    h1 {
        background: -webkit-linear-gradient(45deg, #00f5d4, #00bbf9, #fee440);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        text-align: center;
        font-size: clamp(1.4rem, 4vw, 2.4rem) !important;
        padding-bottom: 8px;
    }
    .stTabs [data-baseweb="tab-list"] {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        background-color: rgba(255, 255, 255, 0.05);
        padding: 6px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        flex: 1 1 auto;
        min-height: 40px;
        border-radius: 8px;
        color: #e0e1dd;
        font-weight: 600;
        font-size: clamp(0.78rem, 2.5vw, 0.95rem) !important;
        padding: 6px 10px !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #00bbf9 0%, #00f5d4 100%) !important;
        color: #0b132b !important;
        font-weight: 800 !important;
    }
    div[data-testid="stExpander"] {
        background-color: rgba(28, 37, 65, 0.85);
        border: 1px solid rgba(0, 245, 212, 0.35);
        border-radius: 14px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
        margin-bottom: 10px;
    }
    div.stButton > button {
        background: linear-gradient(90deg, #00bbf9 0%, #00f5d4 100%);
        color: #0b132b;
        font-weight: 700;
        border: none;
        border-radius: 10px;
        padding: 10px 16px;
        width: 100%;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
            padding-top: 2rem !important;
        }
        div[data-testid="column"] {
            margin-bottom: 8px;
        }
    }
</style>
""", unsafe_allow_html=True)

st.title("🌍 ALGOFOOT WORLD PRO (D1 à D5+)")

st.sidebar.header("📲 Alertes Telegram")
tg_token = st.sidebar.text_input("Token Bot Telegram", type="password")
tg_chat_id = st.sidebar.text_input("Ton Chat ID Telegram")

def envoyer_telegram(message):
    if tg_token and tg_chat_id:
        base_tg = "https://api." + "telegram.org/bot"
        url = f"{base_tg}{tg_token}/sendMessage"
        requests.post(url, data={"chat_id": tg_chat_id, "text": message, "parse_mode": "Markdown"})
        st.toast("✅ Pronostic envoyé sur ton Telegram !")
    else:
        st.sidebar.warning("⚠️ Renseigne ton Token et Chat ID Telegram à gauche.")

base_site = "https://www.football-data." + "co.uk/mmz4281/2627/"
championnats = {
    "🌍 TOUS LES MATCHS DU MONDE (D1, D2, D3, D4, D5 & Coupes)": {"csv": base_site + "E0.csv", "espn": "all"},
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — Premier League (D1)": {"csv": base_site + "E0.csv", "espn": "eng.1"},
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — Championship (D2)": {"csv": base_site + "E1.csv", "espn": "eng.2"},
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — League One (D3)": {"csv": base_site + "E2.csv", "espn": "eng.3"},
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — League Two (D4)": {"csv": base_site + "E3.csv", "espn": "eng.4"},
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — National League (D5)": {"csv": base_site + "EC.csv", "espn": "eng.5"},
    "🇫🇷 France — Ligue 1 (D1)": {"csv": base_site + "F1.csv", "espn": "fra.1"},
    "🇫🇷 France — Ligue 2 (D2)": {"csv": base_site + "F2.csv", "espn": "fra.2"},
    "🇫🇷 France — Coupe de France": {"csv": base_site + "F1.csv", "espn": "fra.coupe_de_france"},
    "🇪🇸 Espagne — La Liga (D1)": {"csv": base_site + "SP1.csv", "espn": "esp.1"},
    "🇪🇸 Espagne — La Liga 2 (D2)": {"csv": base_site + "SP2.csv", "espn": "esp.2"},
    "🇮🇹 Italie — Serie A (D1)": {"csv": base_site + "I1.csv", "espn": "ita.1"},
    "🇮🇹 Italie — Serie B (D2)": {"csv": base_site + "I2.csv", "espn": "ita.2"},
    "🇩🇪 Allemagne — Bundesliga (D1)": {"csv": base_site + "D1.csv", "espn": "ger.1"},
    "🇩🇪 Allemagne — 2. Bundesliga (D2)": {"csv": base_site + "D2.csv", "espn": "ger.2"},
    "🇵🇹 Portugal — Liga Portugal (D1)": {"csv": base_site + "P1.csv", "espn": "por.1"},
    "🇳🇱 Pays-Bas — Eredivisie (D1)": {"csv": base_site + "N1.csv", "espn": "ned.1"},
    "🇧🇪 Belgique — Jupiler Pro League (D1)": {"csv": base_site + "B1.csv", "espn": "bel.1"},
    "🇹🇷 Turquie — Süper Lig (D1)": {"csv": base_site + "T1.csv", "espn": "tur.1"},
    "🇬🇷 Grèce — Super League (D1)": {"csv": base_site + "G1.csv", "espn": "gre.1"},
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — Premiership (D1)": {"csv": base_site + "SC0.csv", "espn": "sco.1"},
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — Championship (D2)": {"csv": base_site + "SC1.csv", "espn": "sco.2"},
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — League One (D3)": {"csv": base_site + "SC2.csv", "espn": "sco.3"},
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — League Two (D4)": {"csv": base_site + "SC3.csv", "espn": "sco.4"},
    "🏆 UEFA — Ligue des Champions": {"csv": base_site + "E0.csv", "espn": "uefa.champions"},
    "🏆 UEFA — Europa League": {"csv": base_site + "E0.csv", "espn": "uefa.europa"},
    "🏆 UEFA — Conference League": {"csv": base_site + "E0.csv", "espn": "uefa.europa.conf"}
}

choix_ligue = st.sidebar.selectbox("🏆 Compétition / Division", list(championnats.keys()))
poids_forme = st.sidebar.slider("🔥 Poids de la forme récente", 0.001, 0.020, 0.006, step=0.001)
fraction_kelly = st.sidebar.slider("🛡️ Sécurité mise (Kelly)", 0.1, 0.5, 0.25)

MAPPING_EQUIPES = {
    "Paris Saint-Germain": "Paris SG", "Lyon": "Lyon", "Marseille": "Marseille",
    "AS Monaco": "Monaco", "Lille": "Lille", "Nice": "Nice", "Lens": "Lens",
    "Stade Rennais": "Rennes", "Brest": "Brest", "Strasbourg": "Strasbourg",
    "Nantes": "Nantes", "Toulouse": "Toulouse", "Montpellier": "Montpellier",
    "Reims": "Reims", "Auxerre": "Auxerre", "Angers": "Angers",
    "St Etienne": "St Etienne", "Le Havre": "Le Havre",
    "Manchester City": "Man City", "Manchester United": "Man United", "Newcastle United": "Newcastle",
    "Tottenham Hotspur": "Tottenham", "West Ham United": "West Ham", "Wolverhampton Wanderers": "Wolves",
    "Brighton & Hove Albion": "Brighton", "Nottingham Forest": "Nott'm Forest", "Leicester City": "Leicester",
    "Ipswich Town": "Ipswich", "Atlético Madrid": "Ath Madrid", "Atletico Madrid": "Ath Madrid",
    "Athletic Club": "Ath Bilbao", "Real Betis": "Betis", "Real Sociedad": "Sociedad", "Celta Vigo": "Celta",
    "Internazionale": "Inter", "Inter Milan": "Inter", "AC Milan": "Milan", "AS Roma": "Roma", "Hellas Verona": "Verona",
    "Bayer Leverkusen": "Leverkusen", "Bayern Munich": "Bayern Munich", "Borussia Dortmund": "Dortmund",
    "RB Leipzig": "RB Leipzig", "Eintracht Frankfurt": "Ein Frankfurt", "VfB Stuttgart": "Stuttgart"
}

def normaliser_nom(nom):
    return MAPPING_EQUIPES.get(nom, nom)
TOUTES_LIGUES_ESPN = [
    ("eng.1", "Angleterre - Premier League (D1)"),
    ("eng.2", "Angleterre - Championship (D2)"),
    ("eng.3", "Angleterre - League One (D3)"),
    ("eng.4", "Angleterre - League Two (D4)"),
    ("eng.5", "Angleterre - National League (D5)"),
    ("fra.1", "France - Ligue 1 (D1)"),
    ("fra.2", "France - Ligue 2 (D2)"),
    ("fra.coupe_de_france", "France - Coupe de France"),
    ("esp.1", "Espagne - La Liga (D1)"),
    ("esp.2", "Espagne - La Liga 2 (D2)"),
    ("ita.1", "Italie - Serie A (D1)"),
    ("ita.2", "Italie - Serie B (D2)"),
    ("ger.1", "Allemagne - Bundesliga (D1)"),
    ("ger.2", "Allemagne - 2. Bundesliga (D2)"),
    ("por.1", "Portugal - Liga Portugal (D1)"),
    ("ned.1", "Pays-Bas - Eredivisie (D1)"),
    ("bel.1", "Belgique - Jupiler Pro League (D1)"),
    ("tur.1", "Turquie - Süper Lig (D1)"),
    ("gre.1", "Grèce - Super League (D1)"),
    ("sco.1", "Écosse - Premiership (D1)"),
    ("sco.2", "Écosse - Championship (D2)"),
    ("sco.3", "Écosse - League One (D3)"),
    ("sco.4", "Écosse - League Two (D4)"),
    ("uefa.champions", "UEFA - Ligue des Champions"),
    ("uefa.europa", "UEFA - Europa League"),
    ("uefa.europa.conf", "UEFA - Conference League")
]

def _fetch_une_ligue(args):
    code, label_ligue, date_compacte = args
    domaine = "espn" + ".com"
    url = f"https://site.api.{domaine}/apis/site/v2/sports/soccer/{code}/scoreboard?dates={date_compacte}"
    res_list = []
    try:
        res = requests.get(url, timeout=8)
        if res.status_code == 200:
            for ev in res.json().get('events', []):
                comp = ev['competitions'][0]
                statut = ev['status']['type']['description']
                minute_str = ev['status'].get('displayClock', '')
                try:
                    minute_int = int(str(minute_str).split(':')[0].replace("'", "").replace("+", ""))
                except Exception:
                    minute_int = 45

                equipes = comp['competitors']
                dom = next(e for e in equipes if e['homeAway'] == 'home')
                ext = next(e for e in equipes if e['homeAway'] == 'away')

                def extraire_stat(equipe_obj, nom_stat):
                    for s in equipe_obj.get('statistics', []):
                        if s.get('name') == nom_stat:
                            try:
                                return int(float(s.get('displayValue', 0)))
                            except Exception:
                                return 0
                    return 0

                res_list.append({
                    'ligue': label_ligue,
                    'date': ev['date'][:16].replace('T', ' '),
                    'statut': f"{statut} ({minute_str})" if minute_str else statut,
                    'etat': ev['status']['type']['state'],
                    'minute': max(1, minute_int),
                    'dom_raw': dom['team']['displayName'],
                    'ext_raw': ext['team']['displayName'],
                    'dom': normaliser_nom(dom['team']['displayName']),
                    'ext': normaliser_nom(ext['team']['displayName']),
                    'score_d': int(dom.get('score', 0) or 0),
                    'score_e': int(ext.get('score', 0) or 0),
                    'tirs_tot': extraire_stat(dom, 'totalShots') + extraire_stat(ext, 'totalShots'),
                    'tcad_d': extraire_stat(dom, 'shotsOnTarget'),
                    'tcad_e': extraire_stat(ext, 'shotsOnTarget'),
                    'corn_tot': extraire_stat(dom, 'wonCorners') + extraire_stat(ext, 'wonCorners'),
                    'faut_tot': extraire_stat(dom, 'foulsCommitted') + extraire_stat(ext, 'foulsCommitted'),
                    'jaun_tot': extraire_stat(dom, 'yellowCards') + extraire_stat(ext, 'yellowCards'),
                    'roug_d': extraire_stat(dom, 'redCards'),
                    'roug_e': extraire_stat(ext, 'redCards')
                })
    except Exception:
        pass
    return res_list

@st.cache_data(ttl=60)
def charger_matchs_espn_monde(espn_code, date_choisie_str):
    date_compacte = date_choisie_str.replace("-", "")
    if espn_code == "all":
        taches = [(c, lbl, date_compacte) for c, lbl in TOUTES_LIGUES_ESPN]
    else:
        lbl = next((l for c, l in TOUTES_LIGUES_ESPN if c == espn_code), espn_code)
        taches = [(espn_code, lbl, date_compacte)]
    
    matchs = []
    with ThreadPoolExecutor(max_workers=12) as ex:
        for sous_liste in ex.map(_fetch_une_ligue, taches):
            matchs.extend(sous_liste)
    return matchs

@st.cache_data(ttl=1800)
def charger_modele_v4(url_csv, decay):
    try:
        df = pd.read_csv(url_csv)
        cols = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'HS', 'AS', 'HST', 'AST', 'HF', 'AF', 'HC', 'AC', 'HY', 'AY']
        df = df[cols].dropna()
        df['Date'] = pd.to_datetime(df['Date'], dayfirst=True)
        df['jours'] = (df['Date'].max() - df['Date']).dt.days
        df['poids'] = np.exp(-decay * df['jours'])
        
        moy = {
            'buts_d': np.average(df['FTHG'], weights=df['poids']), 'buts_e': np.average(df['FTAG'], weights=df['poids']),
            'tirs_d': np.average(df['HS'], weights=df['poids']),   'tirs_e': np.average(df['AS'], weights=df['poids']),
            'tcad_d': np.average(df['HST'], weights=df['poids']),  'tcad_e': np.average(df['AST'], weights=df['poids']),
            'faut_d': np.average(df['HF'], weights=df['poids']),   'faut_e': np.average(df['AF'], weights=df['poids']),
            'corn_d': np.average(df['HC'], weights=df['poids']),   'corn_e': np.average(df['AC'], weights=df['poids']),
            'jaun_d': np.average(df['HY'], weights=df['poids']),   'jaun_e': np.average(df['AY'], weights=df['poids'])
        }
        
        equipes = set(df['HomeTeam']).union(set(df['AwayTeam']))
        stats = {}
        for eq in equipes:
            md = df[df['HomeTeam'] == eq]
            me = df[df['AwayTeam'] == eq]
            stats[eq] = {
                'att_d': np.average(md['FTHG'], weights=md['poids']) / moy['buts_d'] if len(md) > 0 else 1.0,
                'def_d': np.average(md['FTAG'], weights=md['poids']) / moy['buts_e'] if len(md) > 0 else 1.0,
                'att_e': np.average(me['FTAG'], weights=me['poids']) / moy['buts_e'] if len(me) > 0 else 1.0,
                'def_e': np.average(me['FTHG'], weights=me['poids']) / moy['buts_d'] if len(me) > 0 else 1.0,
                'tirs_obt_d': np.average(md['HS'], weights=md['poids']) / moy['tirs_d'] if len(md) > 0 else 1.0,
                'tirs_con_d': np.average(md['AS'], weights=md['poids']) / moy['tirs_e'] if len(md) > 0 else 1.0,
                'tirs_obt_e': np.average(me['AS'], weights=me['poids']) / moy['tirs_e'] if len(me) > 0 else 1.0,
                'tirs_con_e': np.average(me['HS'], weights=me['poids']) / moy['tirs_d'] if len(me) > 0 else 1.0,
                'tcad_obt_d': np.average(md['HST'], weights=md['poids']) / moy['tcad_d'] if len(md) > 0 else 1.0,
                'tcad_con_d': np.average(md['AST'], weights=md['poids']) / moy['tcad_e'] if len(md) > 0 else 1.0,
                'tcad_obt_e': np.average(me['AST'], weights=me['poids']) / moy['tcad_e'] if len(me) > 0 else 1.0,
                'tcad_con_e': np.average(me['HST'], weights=me['poids']) / moy['tcad_d'] if len(me) > 0 else 1.0,
                'faut_com_d': np.average(md['HF'], weights=md['poids']) / moy['faut_d'] if len(md) > 0 else 1.0,
                'faut_sub_d': np.average(md['AF'], weights=md['poids']) / moy['faut_e'] if len(md) > 0 else 1.0,
                'faut_com_e': np.average(me['AF'], weights=me['poids']) / moy['faut_e'] if len(me) > 0 else 1.0,
                'faut_sub_e': np.average(me['HF'], weights=me['poids']) / moy['faut_d'] if len(me) > 0 else 1.0,
                'corn_obt_d': np.average(md['HC'], weights=md['poids']) / moy['corn_d'] if len(md) > 0 else 1.0,
                'corn_con_d': np.average(md['AC'], weights=md['poids']) / moy['corn_e'] if len(md) > 0 else 1.0,
                'corn_obt_e': np.average(me['AC'], weights=me['poids']) / moy['corn_e'] if len(me) > 0 else 1.0,
                'corn_con_e': np.average(me['HC'], weights=me['poids']) / moy['corn_d'] if len(me) > 0 else 1.0,
                'jaun_rec_d': np.average(md['HY'], weights=md['poids']) / moy['jaun_d'] if len(md) > 0 else 1.0,
                'jaun_pro_d': np.average(md['AY'], weights=md['poids']) / moy['jaun_e'] if len(md) > 0 else 1.0,
                'jaun_rec_e': np.average(me['AY'], weights=me['poids']) / moy['jaun_e'] if len(me) > 0 else 1.0,
                'jaun_pro_e': np.average(me['HY'], weights=me['poids']) / moy['jaun_d'] if len(me) > 0 else 1.0,
            }
        return stats, moy
    except Exception:
        moy_defaut = {'buts_d':1.45,'buts_e':1.15,'tirs_d':13.0,'tirs_e':11.0,'tcad_d':4.5,'tcad_e':3.8,'faut_d':11.5,'faut_e':12.0,'corn_d':5.2,'corn_e':4.5,'jaun_d':1.9,'jaun_e':2.1}
        return {}, moy_defaut
def dixon_coles_adj(x, y, lx, ly, rho=-0.11):
    if x == 0 and y == 0: return 1 - (lx * ly * rho)
    elif x == 0 and y == 1: return 1 + (lx * rho)
    elif x == 1 and y == 0: return 1 + (ly * rho)
    elif x == 1 and y == 1: return 1 - rho
    return 1.0

def calculer_avant_match_v4(eq_d, eq_e, stats, moy):
    s_d = stats.get(eq_d, {'att_d':1,'def_d':1,'tirs_obt_d':1,'tirs_con_d':1,'tcad_obt_d':1,'tcad_con_d':1,'faut_com_d':1,'faut_sub_d':1,'corn_obt_d':1,'corn_con_d':1,'jaun_rec_d':1,'jaun_pro_d':1})
    s_e = stats.get(eq_e, {'att_e':1,'def_e':1,'tirs_obt_e':1,'tirs_con_e':1,'tcad_obt_e':1,'tcad_con_e':1,'faut_com_e':1,'faut_sub_e':1,'corn_obt_e':1,'corn_con_e':1,'jaun_rec_e':1,'jaun_pro_e':1})

    ld = s_d['att_d'] * s_e['def_e'] * moy['buts_d']
    le = s_e['att_e'] * s_d['def_d'] * moy['buts_e']
    mat = np.zeros((8, 8))
    for i in range(8):
        for j in range(8):
            mat[i, j] = poisson.pmf(i, ld) * poisson.pmf(j, le) * dixon_coles_adj(i, j, ld, le)
    mat /= mat.sum()
    idx = np.unravel_index(np.argmax(mat), mat.shape)

    tirs_d = s_d['tirs_obt_d'] * s_e['tirs_con_e'] * moy['tirs_d']
    tirs_e = s_e['tirs_obt_e'] * s_d['tirs_con_d'] * moy['tirs_e']
    tcad_d = s_d['tcad_obt_d'] * s_e['tcad_con_e'] * moy['tcad_d']
    tcad_e = s_e['tcad_obt_e'] * s_d['tcad_con_d'] * moy['tcad_e']
    faut_d = s_d['faut_com_d'] * s_e['faut_sub_e'] * moy['faut_d']
    faut_e = s_e['faut_com_e'] * s_d['faut_sub_d'] * moy['faut_e']
    corn_d = s_d['corn_obt_d'] * s_e['corn_con_e'] * moy['corn_d']
    corn_e = s_e['corn_obt_e'] * s_d['corn_con_d'] * moy['corn_e']
    jaun_d = s_d['jaun_rec_d'] * s_e['jaun_pro_e'] * moy['jaun_d']
    jaun_e = s_e['jaun_rec_e'] * s_d['jaun_pro_d'] * moy['jaun_e']

    return {
        'p_dom': np.sum(np.tril(mat, -1)), 'p_nul': np.sum(np.diag(mat)), 'p_ext': np.sum(np.triu(mat, 1)),
        'p_ov25': sum(mat[i, j] for i in range(8) for j in range(8) if (i + j) > 2.5),
        'p_btts': sum(mat[i, j] for i in range(1, 8) for j in range(1, 8)),
        'score': f"{idx[0]}-{idx[1]}",
        'tot_tirs': tirs_d + tirs_e, 'p_tirs_245': 1 - poisson.cdf(24, tirs_d + tirs_e),
        'tot_tcad': tcad_d + tcad_e, 'p_tcad_85': 1 - poisson.cdf(8, tcad_d + tcad_e),
        'tot_faut': faut_d + faut_e, 'p_faut_225': 1 - poisson.cdf(22, faut_d + faut_e),
        'tot_corn': corn_d + corn_e, 'p_corn_95': 1 - poisson.cdf(9, corn_d + corn_e),
        'tot_jaun': jaun_d + jaun_e, 'p_jaun_35': 1 - poisson.cdf(3, jaun_d + jaun_e)
    }

def calculer_live_v4(sc_d, sc_e, minute, tirs_tot, tcad_d, tcad_e, faut_act, corn_act, jaun_act, hj_act, touches_act, r_d, r_e):
    t_rest = max(1, 90 - minute) / 90.0
    boost_fin = 1.15 if (minute >= 65 and abs(sc_d - sc_e) <= 1) else 1.0

    fact_d = 0.5 + 0.5 * (((tcad_d / max(1, minute)) * 90) / 4.5)
    fact_e = 0.5 + 0.5 * (((tcad_e / max(1, minute)) * 90) / 4.5)
    lam_d = 1.40 * t_rest * fact_d * (0.75 ** r_d) * (1.25 ** r_e)
    lam_e = 1.15 * t_rest * fact_e * (0.75 ** r_e) * (1.25 ** r_d)
    p_but = 1 - (poisson.pmf(0, lam_d) * poisson.pmf(0, lam_e))

    p_d_fin, p_n_fin, p_e_fin = 0, 0, 0
    for bd in range(6):
        for be in range(6):
            pr = poisson.pmf(bd, lam_d) * poisson.pmf(be, lam_e)
            if (sc_d + bd) > (sc_e + be): p_d_fin += pr
            elif (sc_d + bd) == (sc_e + be): p_n_fin += pr
            else: p_e_fin += pr
    tot_p = max(0.001, p_d_fin + p_n_fin + p_e_fin)

    def projeter(actuel, moyenne_90, boost=1.0):
        rythme_90 = (actuel / max(1, minute)) * 90
        restant = ((0.5 * rythme_90 + 0.5 * moyenne_90) * t_rest) * boost
        return actuel + restant, restant

    tirs_fin, _ = projeter(tirs_tot, 24.5, boost_fin)
    tcad_fin, _ = projeter(tcad_d + tcad_e, 8.5, boost_fin)
    faut_fin, _ = projeter(faut_act, 22.5, 1.15 if minute >= 60 else 1.0)
    corn_fin, corn_rest = projeter(corn_act, 9.8, boost_fin)
    jaun_fin, jaun_rest = projeter(jaun_act, 4.1, 1.30 if minute >= 45 else 0.9)
    hj_fin, hj_rest     = projeter(hj_act, 3.8, 1.0)
    tou_fin, _          = projeter(touches_act, 42.0, 1.0)

    return {
        'p_d': p_d_fin/tot_p, 'p_n': p_n_fin/tot_p, 'p_e': p_e_fin/tot_p,
        'p_but': p_but, 'tirs_fin': tirs_fin, 'tcad_fin': tcad_fin, 'faut_fin': faut_fin,
        'corn_fin': corn_fin, 'p_corn_2': 1 - poisson.cdf(1, corn_rest),
        'jaun_fin': jaun_fin, 'p_jaun_2': 1 - poisson.cdf(1, jaun_rest),
        'hj_fin': hj_fin,     'p_hj_1': 1 - poisson.cdf(0, hj_rest),
        'tou_fin': tou_fin
    }
stats, moy = charger_modele_v4(championnats[choix_ligue]["csv"], poids_forme)

onglet_live_auto, onglet_cal, onglet_manuel = st.tabs([
    "🔴 EN DIRECT", 
    "📅 PAR DATE", 
    "🎛️ LIVE MANUEL"
])

with onglet_live_auto:
    col_t1, col_t2 = st.columns([3, 1])
    col_t1.subheader("🔴 Matchs en cours maintenant")
    with col_t2:
        if st.button("🔄 Actualiser Live", key="btn_live_refresh"):
            st.cache_data.clear()
            st.rerun()

    aujourdhui_str = datetime.now().strftime('%Y-%m-%d')
    tous_matchs_auj = charger_matchs_espn_monde(championnats[choix_ligue]["espn"], aujourdhui_str)
    brut_en_cours = [m for m in tous_matchs_auj if m['etat'] == 'in']

    ligues_live_dispo = sorted(list(set(m['ligue'] for m in brut_en_cours)))
    f_l1, f_l2, f_l3 = st.columns([2, 2, 2])
    choix_div_live = f_l1.multiselect("🏆 Filtrer par Division / Ligue :", ligues_live_dispo, placeholder="Toutes les divisions", key="div_live")
    choix_opp_live = f_l2.selectbox("🎯 Filtrer par Opportunité Live :", [
        "Tous les matchs en cours",
        "🔥 But imminent (+0.5 but > 65%)",
        "⏱️ Fin de match (65e minute et +)",
        "🚩 Pluie de corners (+1.5 restants > 60%)",
        "🟨 Match tendu (+1.5 cartons restants > 55%)"
    ], key="opp_live")
    filtre_live = f_l3.text_input("🔍 Rechercher une équipe :", key="search_live").lower()

    matchs_en_cours = []
    for m in brut_en_cours:
        if choix_div_live and m['ligue'] not in choix_div_live:
            continue
        if filtre_live and not (filtre_live in m['ligue'].lower() or filtre_live in m['dom_raw'].lower() or filtre_live in m['ext_raw'].lower()):
            continue
        res_l = calculer_live_v4(
            m['score_d'], m['score_e'], m['minute'], m['tirs_tot'],
            m['tcad_d'], m['tcad_e'], m['faut_tot'], m['corn_tot'],
            m['jaun_tot'], 2, 20, m['roug_d'], m['roug_e']
        )
        if choix_opp_live == "🔥 But imminent (+0.5 but > 65%)" and res_l['p_but'] <= 0.65:
            continue
        if choix_opp_live == "⏱️ Fin de match (65e minute et +)" and m['minute'] < 65:
            continue
        if choix_opp_live == "🚩 Pluie de corners (+1.5 restants > 60%)" and res_l['p_corn_2'] <= 0.60:
            continue
        if choix_opp_live == "🟨 Match tendu (+1.5 cartons restants > 55%)" and res_l['p_jaun_2'] <= 0.55:
            continue
        matchs_en_cours.append((m, res_l))

    if not matchs_en_cours:
        st.info("Aucun match en cours ne correspond à ces filtres pour l'instant. Vérifie l'onglet **📅 PAR DATE** pour voir les matchs à venir aujourd'hui.")
    else:
        st.success(f"⚡ {len(matchs_en_cours)} matchs en direct affichés !")
        for idx_l, (m, res_l) in enumerate(matchs_en_cours):
            titre_live = f"🔴 {m['statut']} | {m['dom_raw']} [{m['score_d']}-{m['score_e']}] {m['ext_raw']} ({m['ligue']})"
            with st.expander(titre_live, expanded=(idx_l < 15)):
                st.caption(f"Terrain : Tirs {m['tirs_tot']} (Cadrés {m['tcad_d']}-{m['tcad_e']}) | Corners {m['corn_tot']} | Fautes {m['faut_tot']} | Cartons {m['jaun_tot']}")
                lc1, lc2, lc3 = st.columns(3)
                with lc1:
                    st.markdown(f"""
                    <div style="background: rgba(255, 75, 75, 0.15); border-left: 4px solid #ff4b4b; padding: 10px; border-radius: 10px;">
                        <b style="color:#ff8fa3;">⚽ FIN DE MATCH</b><br>
                        • Prochain but (+0.5) : <b>{res_l['p_but']*100:.0f}%</b> (Min {1/max(0.01, res_l['p_but']):.2f})<br>
                        • 1 ({m['dom']}) : {res_l['p_d']*100:.0f}% | N : {res_l['p_n']*100:.0f}% | 2 ({m['ext']}) : {res_l['p_e']*100:.0f}%
                    </div>
                    """, unsafe_allow_html=True)
                with lc2:
                    st.markdown(f"""
                    <div style="background: rgba(0, 245, 212, 0.12); border-left: 4px solid #00f5d4; padding: 10px; border-radius: 10px;">
                        <b style="color:#00f5d4;">🎯 TIRS & CORNERS FIN</b><br>
                        • Tirs fin : <b>{res_l['tirs_fin']:.1f}</b> (Cadrés : {res_l['tcad_fin']:.1f})<br>
                        • Corners fin : <b>{res_l['corn_fin']:.1f}</b> (+1.5 rest. : {res_l['p_corn_2']*100:.0f}%)
                    </div>
                    """, unsafe_allow_html=True)
                with lc3:
                    st.markdown(f"""
                    <div style="background: rgba(254, 228, 64, 0.12); border-left: 4px solid #fee440; padding: 10px; border-radius: 10px;">
                        <b style="color:#fee440;">🟨 FAUTES & CARTONS FIN</b><br>
                        • Fautes fin : <b>{res_l['faut_fin']:.1f}</b><br>
                        • Cartons fin : <b>{res_l['jaun_fin']:.1f}</b> (+1.5 rest. : {res_l['p_jaun_2']*100:.0f}%)
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
                    if st.button("📲 Alerte Telegram", key=f"tg_live_{idx_l}"):
                        msg_l = (f"🔴 *LIVE {m['statut']} | {m['dom_raw']} {m['score_d']}-{m['score_e']} {m['ext_raw']}*\n"
                                 f"• Prochain but (+0.5) : {res_l['p_but']*100:.0f}%\n"
                                 f"• Corners fin : {res_l['corn_fin']:.1f} | Cartons fin : {res_l['jaun_fin']:.1f}")
                        envoyer_telegram(msg_l)
with onglet_cal:
    col_date, col_btn = st.columns([3, 1])
    jours_noms = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    options_dates = {}
    for d in range(-1, 14):
        dt = datetime.now() + timedelta(days=d)
        code_date = dt.strftime('%Y-%m-%d')
        prefixe = "Aujourd'hui" if d == 0 else ("Demain" if d == 1 else ("Hier" if d == -1 else jours_noms[dt.weekday()]))
        label = f"{prefixe} — {dt.strftime('%d/%m/%Y')}"
        options_dates[label] = code_date

    choix_label_date = col_date.selectbox("📆 Choisis la date :", list(options_dates.keys()), index=1)
    date_selectionnee = options_dates[choix_label_date]

    with col_btn:
        st.write("")
        if st.button("🔄 Actualiser", key="btn_cal_refresh"):
            st.cache_data.clear()
            st.rerun()

    tous_matchs_date = charger_matchs_espn_monde(championnats[choix_ligue]["espn"], date_selectionnee)
    ligues_dispo = sorted(list(set(m['ligue'] for m in tous_matchs_date)))

    with st.expander("🎛️ FILTRES AVANCÉS (Divisions, Confiance, Statut, Recherche)", expanded=True):
        fc1, fc2 = st.columns(2)
        choix_divisions = fc1.multiselect("🏆 Divisions / Compétitions du jour :", ligues_dispo, placeholder="Toutes les divisions affichées", key="div_cal")
        choix_confiance = fc2.selectbox("🔥 Filtrer par Pronostic Fort :", [
            "Tous les matchs",
            "🏆 Favori solide (1 ou 2 > 60%)",
            "⚽ Pluie de buts (+2.5 buts > 60%)",
            "🤝 Les 2 équipes marquent (BTTS > 60%)",
            "🚩 Spécial Corners (+9.5 corners > 60%)",
            "🟨 Spécial Cartons (+3.5 cartons > 60%)"
        ], key="conf_cal")

        fc3, fc4 = st.columns(2)
        choix_statut = fc3.selectbox("⏱️ Statut du match :", ["Tous", "🔥 À venir uniquement", "🔴 En direct uniquement", "✅ Terminés uniquement"], key="stat_cal")
        filtre_cal = fc4.text_input("🔍 Rechercher une équipe ou un pays :", key="search_cal").lower()

    matchs_filtres = []
    for m in tous_matchs_date:
        if choix_divisions and m['ligue'] not in choix_divisions:
            continue
        if choix_statut == "🔥 À venir uniquement" and m['etat'] != 'pre':
            continue
        if choix_statut == "🔴 En direct uniquement" and m['etat'] != 'in':
            continue
        if choix_statut == "✅ Terminés uniquement" and m['etat'] != 'post':
            continue
        if filtre_cal and not (filtre_cal in m['ligue'].lower() or filtre_cal in m['dom_raw'].lower() or filtre_cal in m['ext_raw'].lower()):
            continue

        av = calculer_avant_match_v4(m['dom'], m['ext'], stats, moy)
        if choix_confiance == "🏆 Favori solide (1 ou 2 > 60%)" and max(av['p_dom'], av['p_ext']) <= 0.60:
            continue
        if choix_confiance == "⚽ Pluie de buts (+2.5 buts > 60%)" and av['p_ov25'] <= 0.60:
            continue
        if choix_confiance == "🤝 Les 2 équipes marquent (BTTS > 60%)" and av['p_btts'] <= 0.60:
            continue
        if choix_confiance == "🚩 Spécial Corners (+9.5 corners > 60%)" and av['p_corn_95'] <= 0.60:
            continue
        if choix_confiance == "🟨 Spécial Cartons (+3.5 cartons > 60%)" and av['p_jaun_35'] <= 0.60:
            continue

        matchs_filtres.append((m, av))
    
    if not matchs_filtres:
        st.info(f"Aucun match trouvé le {choix_label_date} avec ces filtres.")
    else:
        st.caption(f"📊 **{len(matchs_filtres)} matchs** sélectionnés sur {len(tous_matchs_date)} au total.")
        for idx_row, (m, av) in enumerate(matchs_filtres):
            dom, ext = m['dom'], m['ext']
            badge = "🔴 LIVE" if m['etat'] == 'in' else ("✅ FINI" if m['etat'] == 'post' else "🔥 À VENIR")
            score_txt = f" [{m['score_d']}-{m['score_e']}]" if m['etat'] != 'pre' else ""
            titre = f"{badge} | {m['date'][11:]} UTC | {m['dom_raw']}{score_txt} 🆚 {m['ext_raw']} ({m['ligue']})"
            
            with st.expander(titre, expanded=(idx_row < 10)):
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f"""
                    <div style="background: rgba(0, 187, 249, 0.15); border-left: 4px solid #00bbf9; padding: 10px; border-radius: 10px;">
                        <b style="color:#00f5d4;">⚽ BUTS & 1N2 (Score : {av['score']})</b><br>
                        • 1 ({dom}) : {av['p_dom']*100:.1f}% <span style="color:#fee440;">(Min {1/av['p_dom']:.2f})</span><br>
                        • N : {av['p_nul']*100:.1f}% | 2 ({ext}) : {av['p_ext']*100:.1f}%<br>
                        • +2.5 buts : {av['p_ov25']*100:.0f}% | BTTS : {av['p_btts']*100:.0f}%
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""
                    <div style="background: rgba(0, 245, 212, 0.12); border-left: 4px solid #00f5d4; padding: 10px; border-radius: 10px;">
                        <b style="color:#00f5d4;">🎯 TIRS & CORNERS</b><br>
                        • Tirs : <b>{av['tot_tirs']:.1f}</b> (+24.5 : {av['p_tirs_245']*100:.0f}%)<br>
                        • Cadrés : <b>{av['tot_tcad']:.1f}</b> (+8.5 : {av['p_tcad_85']*100:.0f}%)<br>
                        • Corners : <b>{av['tot_corn']:.1f}</b> (+9.5 : {av['p_corn_95']*100:.0f}%)
                    </div>
                    """, unsafe_allow_html=True)
                with c3:
                    st.markdown(f"""
                    <div style="background: rgba(254, 228, 64, 0.12); border-left: 4px solid #fee440; padding: 10px; border-radius: 10px;">
                        <b style="color:#fee440;">🟨 FAUTES & CARTONS</b><br>
                        • Fautes : <b>{av['tot_faut']:.1f}</b> (+22.5 : {av['p_faut_225']*100:.0f}%)<br>
                        • Cartons : <b>{av['tot_jaun']:.1f}</b> (+3.5 : {av['p_jaun_35']*100:.0f}%)
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
                    if st.button("📲 Envoyer Telegram", key=f"tg_{idx_row}"):
                        msg = (f"⚽ *{m['dom_raw']} vs {m['ext_raw']}* ({m['date']})\n"
                               f"• Score : {av['score']} | +2.5 buts : {av['p_ov25']*100:.0f}%\n"
                               f"• 1N2 : {av['p_dom']*100:.0f}% / {av['p_nul']*100:.0f}% / {av['p_ext']*100:.0f}%\n"
                               f"• Tirs : {av['tot_tirs']:.1f} | Corners : {av['tot_corn']:.1f} | Cartons : {av['tot_jaun']:.1f}")
                        envoyer_telegram(msg)

with onglet_manuel:
    st.subheader("🎛️ Calculateur Live Manuel")
    r1_c1, r1_c2 = st.columns(2)
    min_j = r1_c1.slider("⏱️ Minute actuelle", 1, 90, 55)
    tirs_t = r1_c2.number_input("Tirs totaux", 0, 60, 16)

    r2_c1, r2_c2 = st.columns(2)
    sc_d = r2_c1.number_input("Buts Domicile", 0, 15, 1)
    sc_e = r2_c2.number_input("Buts Extérieur", 0, 15, 0)

    r3_c1, r3_c2 = st.columns(2)
    tc_d = r3_c1.number_input("Tirs cadrés Dom.", 0, 30, 4)
    tc_e = r3_c2.number_input("Tirs cadrés Ext.", 0, 30, 2)

    r4_c1, r4_c2 = st.columns(2)
    faut_a = r4_c1.number_input("Fautes actuelles", 0, 60, 14)
    corn_a = r4_c2.number_input("Corners actuels", 0, 30, 6)

    r5_c1, r5_c2 = st.columns(2)
    jaun_a = r5_c1.number_input("Cartons Jaunes", 0, 15, 2)
    hj_a = r5_c2.number_input("Hors-jeu actuels", 0, 20, 2)

    r6_c1, r6_c2 = st.columns(2)
    tou_a = r6_c1.number_input("Touches actuelles", 0, 80, 25)
    r_d = r6_c2.number_input("Cartons Rouges", 0, 6, 0)

    res = calculer_live_v4(sc_d, sc_e, min_j, tirs_t, tc_d, tc_e, faut_a, corn_a, jaun_a, hj_a, tou_a, r_d, 0)

    st.markdown("#### 📈 Projections Fin de Match :")
    st.info(f"⚽ **Prochain but (+0.5) :** {res['p_but']*100:.1f}% (Min : {1/res['p_but']:.2f}) | **Tirs fin :** {res['tirs_fin']:.1f} (Cadrés : {res['tcad_fin']:.1f})")
    st.warning(f"🚩 **Corners fin :** {res['corn_fin']:.1f} | **Hors-jeu fin :** {res['hj_fin']:.1f} | **Touches fin :** {res['tou_fin']:.1f}")
    st.error(f"🟨 **Fautes fin :** {res['faut_fin']:.1f} | **Cartons fin :** {res['jaun_fin']:.1f}")
