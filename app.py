import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.stats import poisson
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

st.set_page_config(page_title="AlgoFoot Elite AI", page_icon="🏆", layout="wide")

FUSEAU_BENIN = timezone(timedelta(hours=1))

def maintenant_benin():
    return datetime.now(FUSEAU_BENIN)

def convertir_utc_vers_benin(date_iso_str):
    try:
        dt_utc = datetime.strptime(date_iso_str[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        dt_benin = dt_utc.astimezone(FUSEAU_BENIN)
        return dt_benin.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return date_iso_str[:16].replace("T", " ")

st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top right, #16213e 0%, #0a0f1d 60%, #050811 100%);
        color: #f8fafc;
    }
    h1 {
        background: linear-gradient(90deg, #00f5d4 0%, #38bdf8 50%, #fbbf24 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        text-align: center;
        font-size: clamp(1.5rem, 4vw, 2.5rem) !important;
        letter-spacing: -0.5px;
        margin-bottom: 0.2rem !important;
    }
    .subtitle-top {
        text-align: center;
        color: #94a3b8;
        font-size: 0.9rem;
        margin-bottom: 1.2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 6px;
        border-radius: 14px;
    }
    .stTabs [data-baseweb="tab"] {
        flex: 1 1 auto;
        min-height: 42px;
        border-radius: 10px;
        color: #cbd5e1;
        font-weight: 600;
        font-size: clamp(0.8rem, 2.3vw, 0.95rem) !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00f5d4 0%, #0284c7 100%) !important;
        color: #040814 !important;
        font-weight: 800 !important;
        box-shadow: 0 4px 15px rgba(0, 245, 212, 0.3);
    }
    div[data-testid="stExpander"] {
        background: rgba(30, 41, 59, 0.55);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 16px;
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.35);
        margin-bottom: 12px;
    }
    div.stButton > button {
        background: linear-gradient(135deg, #00f5d4 0%, #0ea5e9 100%);
        color: #040814;
        font-weight: 800;
        border: none;
        border-radius: 12px;
        padding: 10px 18px;
        width: 100%;
        box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
    }
    .safe-card {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.16), rgba(6, 78, 59, 0.25));
        border: 1px solid rgba(16, 185, 129, 0.45);
        border-left: 5px solid #10b981;
        border-radius: 14px;
        padding: 14px;
        margin-bottom: 10px;
    }
    .fun-card {
        background: linear-gradient(145deg, rgba(245, 158, 11, 0.16), rgba(120, 53, 15, 0.25));
        border: 1px solid rgba(245, 158, 11, 0.45);
        border-left: 5px solid #f59e0b;
        border-radius: 14px;
        padding: 14px;
        margin-bottom: 10px;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.7rem !important;
            padding-right: 0.7rem !important;
            padding-top: 1.8rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)

st.title("🏆 ALGOFOOT ELITE AI — MULTI-LIGUES AUTHENTIQUE")
st.markdown('<div class="subtitle-top">Base Statistique Réelle 18 Divisions • Dixon-Coles • Heure Bénin (WAT)</div>', unsafe_allow_html=True)

st.sidebar.header("📲 Alertes Telegram")
tg_token = st.sidebar.text_input("Token Bot Telegram", type="password")
tg_chat_id = st.sidebar.text_input("Ton Chat ID Telegram")

def envoyer_telegram(message):
    if tg_token and tg_chat_id:
        base_tg = "https://api." + "telegram.org/bot"
        url = f"{base_tg}{tg_token}/sendMessage"
        requests.post(url, data={"chat_id": tg_chat_id, "text": message, "parse_mode": "Markdown"})
        st.toast("✅ Envoyé sur ton Telegram !")
    else:
        st.sidebar.warning("⚠️ Renseigne ton Token et Chat ID Telegram à gauche.")

championnats = {
    "🌍 TOUS LES MATCHS DU MONDE (Base Réelle 18 Divisions)": "all",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — Premier League (D1)": "eng.1",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — Championship (D2)": "eng.2",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — League One (D3)": "eng.3",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — League Two (D4)": "eng.4",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Angleterre — National League (D5)": "eng.5",
    "🇫🇷 France — Ligue 1 (D1)": "fra.1",
    "🇫🇷 France — Ligue 2 (D2)": "fra.2",
    "🇫🇷 France — Coupe de France": "fra.coupe_de_france",
    "🇪🇸 Espagne — La Liga (D1)": "esp.1",
    "🇪🇸 Espagne — La Liga 2 (D2)": "esp.2",
    "🇮🇹 Italie — Serie A (D1)": "ita.1",
    "🇮🇹 Italie — Serie B (D2)": "ita.2",
    "🇩🇪 Allemagne — Bundesliga (D1)": "ger.1",
    "🇩🇪 Allemagne — 2. Bundesliga (D2)": "ger.2",
    "🇵🇹 Portugal — Liga Portugal (D1)": "por.1",
    "🇳🇱 Pays-Bas — Eredivisie (D1)": "ned.1",
    "🇧🇪 Belgique — Jupiler Pro League (D1)": "bel.1",
    "🇹🇷 Turquie — Süper Lig (D1)": "tur.1",
    "🇬🇷 Grèce — Super League (D1)": "gre.1",
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — Premiership (D1)": "sco.1",
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — Championship (D2)": "sco.2",
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — League One (D3)": "sco.3",
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Écosse — League Two (D4)": "sco.4",
    "🏆 UEFA — Ligue des Champions": "uefa.champions",
    "🏆 UEFA — Europa League": "uefa.europa",
    "🏆 UEFA — Conference League": "uefa.europa.conf"
}

choix_ligue = st.sidebar.selectbox("🏆 Compétition / Division", list(championnats.keys()))
poids_forme = st.sidebar.slider("🔥 Poids de la forme récente", 0.001, 0.020, 0.006, step=0.001)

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
    "Ipswich Town": "Ipswich", "Sheffield United": "Sheffield United", "Leeds United": "Leeds",
    "West Bromwich Albion": "West Brom", "Blackburn Rovers": "Blackburn", "Norwich City": "Norwich",
    "Coventry City": "Coventry", "Middlesbrough": "Middlesbrough", "Sunderland": "Sunderland",
    "Atlético Madrid": "Ath Madrid", "Atletico Madrid": "Ath Madrid",
    "Athletic Club": "Ath Bilbao", "Real Betis": "Betis", "Real Sociedad": "Sociedad", "Celta Vigo": "Celta",
    "Rayo Vallecano": "Vallecano", "Deportivo Alavés": "Alaves", "RCD Mallorca": "Mallorca",
    "RCD Espanyol": "Espanol", "Real Valladolid": "Valladolid", "UD Las Palmas": "Las Palmas",
    "Internazionale": "Inter", "Inter Milan": "Inter", "AC Milan": "Milan", "AS Roma": "Roma", "Hellas Verona": "Verona",
    "Bayer Leverkusen": "Leverkusen", "Bayern Munich": "Bayern Munich", "Borussia Dortmund": "Dortmund",
    "RB Leipzig": "RB Leipzig", "Eintracht Frankfurt": "Ein Frankfurt", "VfB Stuttgart": "Stuttgart",
    "Borussia Mönchengladbach": "M'gladbach", "SC Freiburg": "Freiburg", "VfL Wolfsburg": "Wolfsburg",
    "1. FSV Mainz 05": "Mainz", "FC Augsburg": "Augsburg", "1. FC Union Berlin": "Union Berlin",
    "1. FC Heidenheim 1846": "Heidenheim", "VfL Bochum": "Bochum", "FC St. Pauli": "St Pauli",
    "Sporting CP": "Sp Lisbon", "SL Benfica": "Benfica", "FC Porto": "Porto", "SC Braga": "Sp Braga",
    "Ajax Amsterdam": "Ajax", "PSV Eindhoven": "PSV", "Feyenoord Rotterdam": "Feyenoord", "AZ Alkmaar": "AZ Alkmaar",
    "Club Brugge": "Club Brugge", "RSC Anderlecht": "Anderlecht", "KRC Genk": "Genk", "KAA Gent": "Gent",
    "Galatasaray": "Galatasaray", "Fenerbahçe": "Fenerbahce", "Besiktas": "Besiktas"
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

CODES_CSV_SAISON = [
    "E0", "E1", "E2", "E3", "EC",
    "F1", "F2", "SP1", "SP2", "I1", "I2",
    "D1", "D2", "P1", "N1", "B1", "T1", "G1",
    "SC0", "SC1", "SC2", "SC3"
]
def _charger_un_csv(args):
    code_csv, decay = args
    base_site = "https://www.football-data." + "co.uk/mmz4281/2627/"
    url = f"{base_site}{code_csv}.csv"
    stats_ligue = {}
    moy_ligue = {}
    try:
        df = pd.read_csv(url)
        cols_req = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG']
        if not all(c in df.columns for c in cols_req):
            return {}, {}
        df = df.dropna(subset=cols_req).copy()
        if len(df) < 5:
            return {}, {}
        df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
        df = df.dropna(subset=['Date'])
        df['jours'] = (df['Date'].max() - df['Date']).dt.days
        df['poids'] = np.exp(-decay * df['jours'])

        def moy_col(col, defaut):
            if col in df.columns and df[col].notna().sum() > 5:
                sub = df.dropna(subset=[col])
                return np.average(sub[col], weights=sub['poids'])
            return defaut

        moy_ligue = {
            'buts_d': moy_col('FTHG', 1.45), 'buts_e': moy_col('FTAG', 1.15),
            'tirs_d': moy_col('HS', 13.0),   'tirs_e': moy_col('AS', 11.0),
            'tcad_d': moy_col('HST', 4.5),   'tcad_e': moy_col('AST', 3.8),
            'faut_d': moy_col('HF', 11.5),   'faut_e': moy_col('AF', 12.0),
            'corn_d': moy_col('HC', 5.2),    'corn_e': moy_col('AC', 4.5),
            'jaun_d': moy_col('HY', 1.9),    'jaun_e': moy_col('AY', 2.1)
        }

        def force_eq(sub_df, col, moy_val):
            if len(sub_df) > 0 and col in sub_df.columns and sub_df[col].notna().sum() > 0:
                s = sub_df.dropna(subset=[col])
                return np.average(s[col], weights=s['poids']) / max(0.1, moy_val)
            return 1.0

        equipes = set(df['HomeTeam']).union(set(df['AwayTeam']))
        for eq in equipes:
            md = df[df['HomeTeam'] == eq]
            me = df[df['AwayTeam'] == eq]
            stats_ligue[eq] = {
                'moy': moy_ligue,
                'nb_matchs': len(md) + len(me),
                'att_d': force_eq(md, 'FTHG', moy_ligue['buts_d']),
                'def_d': force_eq(md, 'FTAG', moy_ligue['buts_e']),
                'att_e': force_eq(me, 'FTAG', moy_ligue['buts_e']),
                'def_e': force_eq(me, 'FTHG', moy_ligue['buts_d']),
                'tirs_obt_d': force_eq(md, 'HS', moy_ligue['tirs_d']),
                'tirs_con_d': force_eq(md, 'AS', moy_ligue['tirs_e']),
                'tirs_obt_e': force_eq(me, 'AS', moy_ligue['tirs_e']),
                'tirs_con_e': force_eq(me, 'HS', moy_ligue['tirs_d']),
                'tcad_obt_d': force_eq(md, 'HST', moy_ligue['tcad_d']),
                'tcad_con_d': force_eq(md, 'AST', moy_ligue['tcad_e']),
                'tcad_obt_e': force_eq(me, 'AST', moy_ligue['tcad_e']),
                'tcad_con_e': force_eq(me, 'HST', moy_ligue['tcad_d']),
                'faut_com_d': force_eq(md, 'HF', moy_ligue['faut_d']),
                'faut_sub_d': force_eq(md, 'AF', moy_ligue['faut_e']),
                'faut_com_e': force_eq(me, 'AF', moy_ligue['faut_e']),
                'faut_sub_e': force_eq(me, 'HF', moy_ligue['faut_d']),
                'corn_obt_d': force_eq(md, 'HC', moy_ligue['corn_d']),
                'corn_con_d': force_eq(md, 'AC', moy_ligue['corn_e']),
                'corn_obt_e': force_eq(me, 'AC', moy_ligue['corn_e']),
                'corn_con_e': force_eq(me, 'HC', moy_ligue['corn_d']),
                'jaun_rec_d': force_eq(md, 'HY', moy_ligue['jaun_d']),
                'jaun_pro_d': force_eq(md, 'AY', moy_ligue['jaun_e']),
                'jaun_rec_e': force_eq(me, 'AY', moy_ligue['jaun_e']),
                'jaun_pro_e': force_eq(me, 'HY', moy_ligue['jaun_d']),
            }
    except Exception:
        pass
    return stats_ligue, moy_ligue

@st.cache_data(ttl=1800)
def charger_base_mondiale_reelle(decay):
    stats_globales = {}
    moy_defaut = {'buts_d':1.45,'buts_e':1.15,'tirs_d':13.0,'tirs_e':11.0,'tcad_d':4.5,'tcad_e':3.8,'faut_d':11.5,'faut_e':12.0,'corn_d':5.2,'corn_e':4.5,'jaun_d':1.9,'jaun_e':2.1}
    taches = [(c, decay) for c in CODES_CSV_SAISON]
    with ThreadPoolExecutor(max_workers=12) as ex:
        for st_l, _ in ex.map(_charger_un_csv, taches):
            stats_globales.update(st_l)
    return stats_globales, moy_defaut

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
                    'date': convertir_utc_vers_benin(ev['date']),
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
    matchs.sort(key=lambda x: x['date'])
    return matchs

def dixon_coles_adj(x, y, lx, ly, rho=-0.11):
    if x == 0 and y == 0: return 1 - (lx * ly * rho)
    elif x == 0 and y == 1: return 1 + (lx * rho)
    elif x == 1 and y == 0: return 1 + (ly * rho)
    elif x == 1 and y == 1: return 1 - rho
    return 1.0

def trouver_equipe_dans_base(nom_eq, stats):
    if nom_eq in stats:
        return stats[nom_eq], True
    nom_clean = nom_eq.replace("FC ", "").replace(" FC", "").replace("CF ", "").replace(" CF", "").strip()
    if nom_clean in stats:
        return stats[nom_clean], True
    for k in stats.keys():
        if len(nom_clean) >= 4 and (nom_clean in k or k in nom_clean):
            return stats[k], True
    return None, False

def calculer_avant_match_v4(eq_d, eq_e, stats, moy_defaut):
    data_d, ok_d = trouver_equipe_dans_base(eq_d, stats)
    data_e, ok_e = trouver_equipe_dans_base(eq_e, stats)
    est_authentique = ok_d and ok_e

    moy = data_d['moy'] if ok_d else (data_e['moy'] if ok_e else moy_defaut)
    defaut_s = {'att_d':1,'def_d':1,'tirs_obt_d':1,'tirs_con_d':1,'tcad_obt_d':1,'tcad_con_d':1,'faut_com_d':1,'faut_sub_d':1,'corn_obt_d':1,'corn_con_d':1,'jaun_rec_d':1,'jaun_pro_d':1,
                'att_e':1,'def_e':1,'tirs_obt_e':1,'tirs_con_e':1,'tcad_obt_e':1,'tcad_con_e':1,'faut_com_e':1,'faut_sub_e':1,'corn_obt_e':1,'corn_con_e':1,'jaun_rec_e':1,'jaun_pro_e':1}
    s_d = data_d if ok_d else defaut_s
    s_e = data_e if ok_e else defaut_s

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

    p_dom = np.sum(np.tril(mat, -1))
    p_nul = np.sum(np.diag(mat))
    p_ext = np.sum(np.triu(mat, 1))
    p_ov15 = sum(mat[i, j] for i in range(8) for j in range(8) if (i + j) > 1.5)
    p_ov25 = sum(mat[i, j] for i in range(8) for j in range(8) if (i + j) > 2.5)
    p_btts = sum(mat[i, j] for i in range(1, 8) for j in range(1, 8))

    return {
        'authentique': est_authentique,
        'p_dom': p_dom, 'p_nul': p_nul, 'p_ext': p_ext,
        'p_1x': p_dom + p_nul, 'p_x2': p_ext + p_nul,
        'p_ov15': p_ov15, 'p_ov25': p_ov25, 'p_btts': p_btts,
        'score': f"{idx[0]}-{idx[1]}",
        'tot_tirs': tirs_d + tirs_e, 'p_tirs_245': 1 - poisson.cdf(24, tirs_d + tirs_e),
        'tot_tcad': tcad_d + tcad_e, 'p_tcad_85': 1 - poisson.cdf(8, tcad_d + tcad_e),
        'tot_faut': faut_d + faut_e, 'p_faut_225': 1 - poisson.cdf(22, faut_d + faut_e),
        'tot_corn': corn_d + corn_e, 'p_corn_95': 1 - poisson.cdf(9, corn_d + corn_e),
        'tot_jaun': jaun_d + jaun_e, 'p_jaun_35': 1 - poisson.cdf(3, jaun_d + jaun_e)
    }

def generer_tickets_du_jour(matchs_liste, stats, moy):
    a_venir = [m for m in matchs_liste if m['etat'] == 'pre']
    if not a_venir:
        a_venir = matchs_liste
    
    candidats_safe = []
    candidats_fun = []

    for m in a_venir:
        av = calculer_avant_match_v4(m['dom'], m['ext'], stats, moy)
        if not av['authentique']:
            continue

        options_s = [
            (f"1X (Double Chance {m['dom_raw']})", av['p_1x']),
            (f"X2 (Double Chance {m['ext_raw']})", av['p_x2']),
            (f"Victoire {m['dom_raw']}", av['p_dom']),
            (f"+1.5 Buts dans le match", av['p_ov15'])
        ]
        meilleur_safe = max(options_s, key=lambda x: x[1])
        if meilleur_safe[1] >= 0.72:
            candidats_safe.append({
                'match': f"{m['dom_raw']} vs {m['ext_raw']}",
                'ligue': m['ligue'],
                'date_tri': m['date'],
                'heure': m['date'][11:],
                'pari': meilleur_safe[0],
                'prob': meilleur_safe[1],
                'cote_est': round(1 / max(0.05, meilleur_safe[1]), 2)
            })

        options_f = [
            (f"Victoire {m['dom_raw']} & +1.5 buts", av['p_dom'] * 0.85),
            (f"Victoire Extérieur ({m['ext_raw']})", av['p_ext']),
            (f"+2.5 Buts dans le match", av['p_ov25']),
            (f"Les 2 équipes marquent (BTTS)", av['p_btts']),
            (f"+9.5 Corners dans le match", av['p_corn_95'])
        ]
        valides_f = [o for o in options_f if 0.36 <= o[1] <= 0.58]
        if valides_f:
            choix_f = max(valides_f, key=lambda x: x[1])
            candidats_fun.append({
                'match': f"{m['dom_raw']} vs {m['ext_raw']}",
                'ligue': m['ligue'],
                'date_tri': m['date'],
                'heure': m['date'][11:],
                'pari': choix_f[0],
                'prob': choix_f[1],
                'cote_est': round(1 / max(0.05, choix_f[1]), 2)
            })

    top_safe = sorted(
        sorted(candidats_safe, key=lambda x: x['prob'], reverse=True)[:3],
        key=lambda x: x['date_tri']
    )
    top_fun = sorted(
        sorted(candidats_fun, key=lambda x: x['prob'], reverse=True)[:5],
        key=lambda x: x['date_tri']
    )
    return top_safe, top_fun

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

stats, moy = charger_base_mondiale_reelle(poids_forme)

onglet_prono_jour, onglet_live_auto, onglet_cal, onglet_manuel = st.tabs([
    "🌟 PRONO DU JOUR (Safe & Fun)",
    "🔴 EN DIRECT", 
    "📅 TOUS LES MATCHS", 
    "🎛️ LIVE MANUEL"
])

aujourdhui_str = maintenant_benin().strftime('%Y-%m-%d')
tous_matchs_auj = charger_matchs_espn_monde(championnats[choix_ligue], aujourdhui_str)

with onglet_prono_jour:
    c_top1, c_top2 = st.columns([3, 1])
    c_top1.subheader(f"🌟 Sélection Authentique du Jour ({maintenant_benin().strftime('%d/%m/%Y')})")
    with c_top2:
        if st.button("🔄 Recalculer Tickets", key="btn_safe_refresh"):
            st.cache_data.clear()
            st.rerun()

    st.caption(f"📚 Base statistique active : **{len(stats)} équipes** analysées sur leurs matchs réels de la saison 2026-2027 • Horaires : **Bénin (GMT+1)**.")

    if not tous_matchs_auj:
        st.info("Aucun match programmé aujourd'hui dans cette sélection.")
    else:
        top_safe, top_fun = generer_tickets_du_jour(tous_matchs_auj, stats, moy)
        col_safe, col_fun = st.columns(2)

        with col_safe:
            st.markdown("### 🛡️ TICKET SAFE DU JOUR (Top 3 Authentique)")
            st.caption("Sélectionné exclusivement parmi les équipes avec données réelles vérifiées.")
            cote_tot_safe = 1.0
            txt_tg_safe = f"🛡️ *TICKET SAFE DU JOUR ({maintenant_benin().strftime('%d/%m')})*\n\n"
            for i, s in enumerate(top_safe, 1):
                cote_tot_safe *= s['cote_est']
                txt_tg_safe += f"{i}. *{s['match']}* ({s['heure']} Bénin)\n   👉 {s['pari']} (Prob: {s['prob']*100:.0f}% | Cote min: {s['cote_est']})\n"
                st.markdown(f"""
                <div class="safe-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="color:#34d399; font-weight:800;">#{i} • {s['ligue']}</span>
                        <span style="background:#10b981; color:#040814; padding:2px 8px; border-radius:8px; font-weight:800; font-size:0.8rem;">Confiance {s['prob']*100:.0f}%</span>
                    </div>
                    <h4 style="margin:6px 0 4px 0; color:#ffffff;">⚽ {s['match']} <small style="color:#94a3b8;">({s['heure']} Bénin)</small></h4>
                    <div style="color:#a7f3d0; font-weight:700;">👉 {s['pari']} <span style="color:#fbbf24;">(Cote min : {s['cote_est']})</span></div>
                </div>
                """, unsafe_allow_html=True)
            
            st.success(f"💎 **Cote Combinée Safe Estimée : {cote_tot_safe:.2f}**")
            if st.button("📲 Envoyer le Ticket SAFE sur Telegram", key="send_safe_tg"):
                txt_tg_safe += f"\n💎 *Cote Combinée Est. : {cote_tot_safe:.2f}*"
                envoyer_telegram(txt_tg_safe)

        with col_fun:
            st.markdown("### 🎰 TICKET FUN DU JOUR (5 Belles Cotes)")
            st.caption("5 affiches vérifiées sélectionnées pour leur fort potentiel de gain.")
            cote_tot_fun = 1.0
            txt_tg_fun = f"🎰 *TICKET FUN 5 MATCHS ({maintenant_benin().strftime('%d/%m')})*\n\n"
            for i, f_item in enumerate(top_fun, 1):
                cote_tot_fun *= f_item['cote_est']
                txt_tg_fun += f"{i}. *{f_item['match']}* ({f_item['heure']} Bénin)\n   🔥 {f_item['pari']} (Cote est: {f_item['cote_est']})\n"
                st.markdown(f"""
                <div class="fun-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="color:#fbbf24; font-weight:800;">#{i} • {f_item['ligue']}</span>
                        <span style="background:#f59e0b; color:#040814; padding:2px 8px; border-radius:8px; font-weight:800; font-size:0.8rem;">Cote ~{f_item['cote_est']}</span>
                    </div>
                    <h4 style="margin:6px 0 4px 0; color:#ffffff;">⚽ {f_item['match']} <small style="color:#94a3b8;">({f_item['heure']} Bénin)</small></h4>
                    <div style="color:#fde68a; font-weight:700;">🔥 {f_item['pari']} <span style="color:#94a3b8;">(Prob : {f_item['prob']*100:.0f}%)</span></div>
                </div>
                """, unsafe_allow_html=True)

            st.warning(f"🚀 **Cote Combinée Fun (5 Matchs) : {cote_tot_fun:.2f}**")
            if st.button("📲 Envoyer le Ticket FUN sur Telegram", key="send_fun_tg"):
                txt_tg_fun += f"\n🚀 *Cote Combinée Fun : {cote_tot_fun:.2f}*"
                envoyer_telegram(txt_tg_fun)

with onglet_live_auto:
    col_t1, col_t2 = st.columns([3, 1])
    col_t1.subheader("🔴 Matchs en cours maintenant")
    with col_t2:
        if st.button("🔄 Actualiser Live", key="btn_live_refresh"):
            st.cache_data.clear()
            st.rerun()

    brut_en_cours = [m for m in tous_matchs_auj if m['etat'] == 'in']
    ligues_live_dispo = sorted(list(set(m['ligue'] for m in brut_en_cours)))
    f_l1, f_l2, f_l3 = st.columns([2, 2, 2])
    choix_div_live = f_l1.multiselect("🏆 Division / Ligue :", ligues_live_dispo, placeholder="Toutes les divisions", key="div_live")
    choix_opp_live = f_l2.selectbox("🎯 Opportunité Live :", [
        "Tous les matchs en cours",
        "🔥 But imminent (+0.5 but > 65%)",
        "⏱️ Fin de match (65e minute et +)",
        "🚩 Pluie de corners (+1.5 restants > 60%)",
        "🟨 Match tendu (+1.5 cartons restants > 55%)"
    ], key="opp_live")
    filtre_live = f_l3.text_input("🔍 Équipe :", key="search_live").lower()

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
        st.info("Aucun match en cours ne correspond à ces filtres pour l'instant.")
    else:
        st.success(f"⚡ {len(matchs_en_cours)} matchs en direct affichés !")
        for idx_l, (m, res_l) in enumerate(matchs_en_cours):
            titre_live = f"🔴 {m['statut']} | {m['dom_raw']} [{m['score_d']}-{m['score_e']}] {m['ext_raw']} ({m['ligue']})"
            with st.expander(titre_live, expanded=(idx_l < 15)):
                st.caption(f"Terrain : Tirs {m['tirs_tot']} (Cadrés {m['tcad_d']}-{m['tcad_e']}) | Corners {m['corn_tot']} | Fautes {m['faut_tot']} | Cartons {m['jaun_tot']}")
                lc1, lc2, lc3 = st.columns(3)
                with lc1:
                    st.markdown(f"""
                    <div style="background: rgba(244, 63, 94, 0.15); border-left: 4px solid #f43f5e; padding: 10px; border-radius: 10px;">
                        <b style="color:#fda4af;">⚽ FIN DE MATCH</b><br>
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
                    <div style="background: rgba(251, 191, 36, 0.12); border-left: 4px solid #fbbf24; padding: 10px; border-radius: 10px;">
                        <b style="color:#fbbf24;">🟨 FAUTES & CARTONS FIN</b><br>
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
        dt = maintenant_benin() + timedelta(days=d)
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

    tous_matchs_date = charger_matchs_espn_monde(championnats[choix_ligue], date_selectionnee)
    ligues_dispo = sorted(list(set(m['ligue'] for m in tous_matchs_date)))

    nb_avenir = sum(1 for m in tous_matchs_date if m['etat'] == 'pre')
    nb_direct = sum(1 for m in tous_matchs_date if m['etat'] == 'in')
    nb_finis  = sum(1 for m in tous_matchs_date if m['etat'] == 'post')

    choix_statut = st.radio(
        "⚡ Catégorie / Statut du match :",
        [
            f"📋 Tous ({len(tous_matchs_date)})",
            f"🔥 À venir ({nb_avenir})",
            f"🔴 En direct ({nb_direct})",
            f"✅ Matchs finis ({nb_finis})"
        ],
        horizontal=True,
        key="radio_statut"
    )

    with st.expander("🎛️ FILTRES AVANCÉS (Divisions, Confiance, Fiabilité, Recherche)", expanded=False):
        fc1, fc2, fc3 = st.columns(3)
        choix_divisions = fc1.multiselect("🏆 Divisions :", ligues_dispo, placeholder="Toutes", key="div_cal")
        choix_confiance = fc2.selectbox("🔥 Pronostic Fort :", [
            "Tous les matchs",
            "✅ Uniquement Stats Réelles Vérifiées (100%)",
            "🏆 Favori solide (1 ou 2 > 60%)",
            "⚽ Pluie de buts (+2.5 buts > 60%)",
            "🤝 Les 2 marquent (BTTS > 60%)",
            "🚩 Spécial Corners (+9.5 > 60%)",
            "🟨 Spécial Cartons (+3.5 > 60%)"
        ], key="conf_cal")
        filtre_cal = fc3.text_input("🔍 Équipe ou pays :", key="search_cal").lower()

    matchs_filtres = []
    for m in tous_matchs_date:
        if "À venir" in choix_statut and m['etat'] != 'pre':
            continue
        if "En direct" in choix_statut and m['etat'] != 'in':
            continue
        if "Matchs finis" in choix_statut and m['etat'] != 'post':
            continue
        if choix_divisions and m['ligue'] not in choix_divisions:
            continue
        if filtre_cal and not (filtre_cal in m['ligue'].lower() or filtre_cal in m['dom_raw'].lower() or filtre_cal in m['ext_raw'].lower()):
            continue

        av = calculer_avant_match_v4(m['dom'], m['ext'], stats, moy)
        if choix_confiance == "✅ Uniquement Stats Réelles Vérifiées (100%)" and not av['authentique']:
            continue
        if choix_confiance == "🏆 Favori solide (1 ou 2 > 60%)" and max(av['p_dom'], av['p_ext']) <= 0.60:
            continue
        if choix_confiance == "⚽ Pluie de buts (+2.5 buts > 60%)" and av['p_ov25'] <= 0.60:
            continue
        if choix_confiance == "🤝 Les 2 marquent (BTTS > 60%)" and av['p_btts'] <= 0.60:
            continue
        if choix_confiance == "🚩 Spécial Corners (+9.5 > 60%)" and av['p_corn_95'] <= 0.60:
            continue
        if choix_confiance == "🟨 Spécial Cartons (+3.5 > 60%)" and av['p_jaun_35'] <= 0.60:
            continue

        matchs_filtres.append((m, av))
    
    if not matchs_filtres:
        st.info(f"Aucun match trouvé dans cette catégorie pour le {choix_label_date}.")
    else:
        for idx_row, (m, av) in enumerate(matchs_filtres):
            dom, ext = m['dom'], m['ext']
            badge = "🔴 LIVE" if m['etat'] == 'in' else ("✅ FINI" if m['etat'] == 'post' else "🔥 À VENIR")
            fiab_badge = "✅ Stats Réelles" if av['authentique'] else "⚠️ Stats Ligue Moy."
            score_txt = f" [{m['score_d']}-{m['score_e']}]" if m['etat'] != 'pre' else ""
            titre = f"{badge} | {m['date'][11:]} Bénin | {m['dom_raw']}{score_txt} 🆚 {m['ext_raw']} ({m['ligue']} • {fiab_badge})"
            
            with st.expander(titre, expanded=(idx_row < 10)):
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f"""
                    <div style="background: rgba(56, 189, 248, 0.14); border-left: 4px solid #38bdf8; padding: 10px; border-radius: 10px;">
                        <b style="color:#7dd3fc;">⚽ BUTS & 1N2 (Score : {av['score']})</b><br>
                        • 1 ({dom}) : {av['p_dom']*100:.1f}% <span style="color:#fbbf24;">(Min {1/av['p_dom']:.2f})</span><br>
                        • N : {av['p_nul']*100:.1f}% | 2 ({ext}) : {av['p_ext']*100:.1f}%<br>
                        • +2.5 buts : {av['p_ov25']*100:.0f}% | BTTS : {av['p_btts']*100:.0f}%
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""
                    <div style="background: rgba(16, 185, 129, 0.14); border-left: 4px solid #10b981; padding: 10px; border-radius: 10px;">
                        <b style="color:#6ee7b7;">🎯 TIRS & CORNERS</b><br>
                        • Tirs : <b>{av['tot_tirs']:.1f}</b> (+24.5 : {av['p_tirs_245']*100:.0f}%)<br>
                        • Cadrés : <b>{av['tot_tcad']:.1f}</b> (+8.5 : {av['p_tcad_85']*100:.0f}%)<br>
                        • Corners : <b>{av['tot_corn']:.1f}</b> (+9.5 : {av['p_corn_95']*100:.0f}%)
                    </div>
                    """, unsafe_allow_html=True)
                with c3:
                    st.markdown(f"""
                    <div style="background: rgba(245, 158, 11, 0.14); border-left: 4px solid #f59e0b; padding: 10px; border-radius: 10px;">
                        <b style="color:#fcd34d;">🟨 FAUTES & CARTONS</b><br>
                        • Fautes : <b>{av['tot_faut']:.1f}</b> (+22.5 : {av['p_faut_225']*100:.0f}%)<br>
                        • Cartons : <b>{av['tot_jaun']:.1f}</b> (+3.5 : {av['p_jaun_35']*100:.0f}%)
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
                    if st.button("📲 Envoyer Telegram", key=f"tg_{idx_row}"):
                        msg = (f"⚽ *{m['dom_raw']} vs {m['ext_raw']}* ({m['date']} Bénin)\n"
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


