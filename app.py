import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.stats import poisson
from datetime import datetime, timedelta

st.set_page_config(page_title="AlgoFoot Pro + Telegram", page_icon="⚽", layout="wide")
st.title("⚽ AlgoFoot Pro : Calendrier Auto, Live & Telegram")

st.sidebar.header("📲 Alertes Telegram (Optionnel)")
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
    "Premier League (Angleterre)": {"csv": base_site + "E0.csv", "espn": "eng.1"},
    "Ligue 1 (France)": {"csv": base_site + "F1.csv", "espn": "fra.1"},
    "La Liga (Espagne)": {"csv": base_site + "SP1.csv", "espn": "esp.1"},
    "Serie A (Italie)": {"csv": base_site + "I1.csv", "espn": "ita.1"},
    "Bundesliga (Allemagne)": {"csv": base_site + "D1.csv", "espn": "ger.1"},
    "Liga Portugal": {"csv": base_site + "P1.csv", "espn": "por.1"},
    "Eredivisie (Pays-Bas)": {"csv": base_site + "N1.csv", "espn": "ned.1"},
    "Jupiler League (Belgique)": {"csv": base_site + "B1.csv", "espn": "bel.1"}
}

choix_ligue = st.sidebar.selectbox("Championnat", list(championnats.keys()))
poids_forme = st.sidebar.slider("Poids de la forme récente", 0.001, 0.020, 0.006, step=0.001)
fraction_kelly = st.sidebar.slider("Sécurité mise (Kelly)", 0.1, 0.5, 0.25)

MAPPING_EQUIPES = {
    "Paris Saint-Germain FC": "Paris SG", "Paris Saint-Germain": "Paris SG",
    "Olympique Lyonnais": "Lyon", "Lyon": "Lyon",
    "Olympique de Marseille": "Marseille", "Marseille": "Marseille",
    "AS Monaco FC": "Monaco", "AS Monaco": "Monaco",
    "LOSC Lille": "Lille", "Lille": "Lille",
    "OGC Nice": "Nice", "Nice": "Nice",
    "RC Lens": "Lens", "Lens": "Lens",
    "Stade Rennais FC 1901": "Rennes", "Stade Rennais": "Rennes",
    "Stade Brestois 29": "Brest", "Brest": "Brest",
    "RC Strasbourg Alsace": "Strasbourg", "Strasbourg": "Strasbourg",
    "FC Nantes": "Nantes", "Nantes": "Nantes",
    "Toulouse FC": "Toulouse", "Toulouse": "Toulouse",
    "Montpellier HSC": "Montpellier", "Stade de Reims": "Reims",
    "AJ Auxerre": "Auxerre", "Angers SCO": "Angers",
    "AS Saint-Étienne": "St Etienne", "Le Havre AC": "Le Havre",
    "Manchester City FC": "Man City", "Manchester City": "Man City",
    "Manchester United FC": "Man United", "Manchester United": "Man United",
    "Newcastle United FC": "Newcastle", "Newcastle United": "Newcastle",
    "Tottenham Hotspur FC": "Tottenham", "Tottenham Hotspur": "Tottenham",
    "West Ham United FC": "West Ham", "West Ham United": "West Ham",
    "Wolverhampton Wanderers FC": "Wolves", "Wolverhampton Wanderers": "Wolves",
    "Brighton & Hove Albion FC": "Brighton", "Brighton & Hove Albion": "Brighton",
    "Nottingham Forest FC": "Nott'm Forest", "Nottingham Forest": "Nott'm Forest",
    "Leicester City FC": "Leicester", "Ipswich Town FC": "Ipswich",
    "Arsenal FC": "Arsenal", "Chelsea FC": "Chelsea", "Liverpool FC": "Liverpool",
    "Aston Villa FC": "Aston Villa", "Everton FC": "Everton", "Fulham FC": "Fulham",
    "Brentford FC": "Brentford", "Crystal Palace FC": "Crystal Palace",
    "AFC Bournemouth": "Bournemouth", "Southampton FC": "Southampton",
    "Club Atlético de Madrid": "Ath Madrid", "Atlético Madrid": "Ath Madrid",
    "Athletic Club": "Ath Bilbao", "Real Betis Balompié": "Betis",
    "Real Sociedad de Fútbol": "Sociedad", "RC Celta de Vigo": "Celta",
    "Real Madrid CF": "Real Madrid", "FC Barcelona": "Barcelona",
    "Sevilla FC": "Sevilla", "Valencia CF": "Valencia", "Villarreal CF": "Villarreal",
    "FC Internazionale Milano": "Inter", "Inter Milan": "Inter",
    "AC Milan": "Milan", "AS Roma": "Roma", "SS Lazio": "Lazio",
    "Juventus FC": "Juventus", "SSC Napoli": "Napoli", "Atalanta BC": "Atalanta",
    "Hellas Verona FC": "Verona", "ACF Fiorentina": "Fiorentina", "Bologna FC 1909": "Bologna",
    "Bayer 04 Leverkusen": "Leverkusen", "Bayer Leverkusen": "Leverkusen",
    "FC Bayern München": "Bayern Munich", "Bayern Munich": "Bayern Munich",
    "Borussia Dortmund": "Dortmund", "RB Leipzig": "RB Leipzig",
    "Eintracht Frankfurt": "Ein Frankfurt", "VfB Stuttgart": "Stuttgart"
}

def normaliser_nom(nom):
    return MAPPING_EQUIPES.get(nom, nom)
@st.cache_data(ttl=600)
def charger_calendrier_espn(espn_code):
    fichiers_saison = {
        "eng.1": "en.1.json",
        "fra.1": "fr.1.json",
        "esp.1": "es.1.json",
        "ita.1": "it.1.json",
        "ger.1": "de.1.json",
        "por.1": "pt.1.json",
        "ned.1": "nl.1.json",
        "bel.1": "be.1.json"
    }
    nom_fichier = fichiers_saison.get(espn_code, "en.1.json")
    hote_gh = "raw.githubusercontent" + ".com"
    url_json = f"https://{hote_gh}/openfootball/football.json/master/2026-27/{nom_fichier}"
    
    aujourdhui = datetime.now().strftime('%Y-%m-%d')
    dans_10_jours = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
    matchs = []
    
    try:
        res = requests.get(url_json, timeout=10)
        if res.status_code == 200:
            data = res.json()
            for m in data.get('matches', []):
                date_m = m.get('date', '')
                if aujourdhui <= date_m <= dans_10_jours:
                    score = m.get('score', {}).get('ft')
                    etat = 'post' if score else 'pre'
                    matchs.append({
                        'date': f"{date_m} {m.get('time', '')}",
                        'statut': "Terminé" if etat == 'post' else "Programmé",
                        'etat': etat,
                        'dom_raw': m.get('team1', ''),
                        'ext_raw': m.get('team2', ''),
                        'dom': normaliser_nom(m.get('team1', '')),
                        'ext': normaliser_nom(m.get('team2', '')),
                        'score_d': score[0] if score else 0,
                        'score_e': score[1] if score else 0
                    })
    except Exception:
        pass
    return matchs

@st.cache_data(ttl=3600)
def charger_modele_v4(url_csv, decay):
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
        'p_but': p_but, 'tirs_fin': tirs_fin, 'tcad_fin': tcad_fin, 'faut_fin': faut_fin,
        'corn_fin': corn_fin, 'p_corn_2': 1 - poisson.cdf(1, corn_rest),
        'jaun_fin': jaun_fin, 'p_jaun_2': 1 - poisson.cdf(1, jaun_rest),
        'hj_fin': hj_fin,     'p_hj_1': 1 - poisson.cdf(0, hj_rest),
        'tou_fin': tou_fin
    }
try:
    stats, moy = charger_modele_v4(championnats[choix_ligue]["csv"], poids_forme)
except Exception as e:
    st.error(f"Erreur de chargement des données de la saison : {e}")
    st.stop()

onglet_cal, onglet_live, onglet_manuel = st.tabs([
    "📅 MATCHS DU JOUR & SEMAINE", 
    "🔴 CALCULATEUR LIVE (En Direct)", 
    "🎛️ SIMULATEUR MANUEL"
])

with onglet_cal:
    st.subheader(f"📡 Matchs en cours & à venir (10 prochains jours) — {choix_ligue}")
    matchs_espn = charger_calendrier_espn(championnats[choix_ligue]["espn"])
    if not matchs_espn:
        st.info("Aucun match de championnat prévu dans les 10 prochains jours. Utilise le Simulateur Manuel ou change de championnat via la flèche `>>` en haut à gauche.")
    else:
        for idx_row, m in enumerate(matchs_espn):
            dom, ext = m['dom'], m['ext']
            av = calculer_avant_match_v4(dom, ext, stats, moy)
            badge = "🔴 EN DIRECT" if m['etat'] == 'in' else ("✅ TERMINÉ" if m['etat'] == 'post' else "🕒 À VENIR")
            score_txt = f" [{m['score_d']} - {m['score_e']}]" if m['etat'] != 'pre' else ""
            titre = f"{badge} | {m['date']} UTC | ⚽ {m['dom_raw']}{score_txt} vs {m['ext_raw']} ({m['statut']})"
            
            with st.expander(titre, expanded=(m['etat'] != 'post')):
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.info(f"⚽ **BUTS & 1N2 (Score : {av['score']})**")
                    st.write(f"• **1 ({dom}) :** {av['p_dom']*100:.1f}% (Min : {1/av['p_dom']:.2f})")
                    st.write(f"• **N (Nul) :** {av['p_nul']*100:.1f}% (Min : {1/av['p_nul']:.2f})")
                    st.write(f"• **2 ({ext}) :** {av['p_ext']*100:.1f}% (Min : {1/av['p_ext']:.2f})")
                    st.write(f"• **+2.5 buts :** {av['p_ov25']*100:.0f}% | **BTTS :** {av['p_btts']*100:.0f}%")
                with c2:
                    st.warning(f"🎯 **TIRS & CORNERS**")
                    st.write(f"• **Tirs totaux :** **{av['tot_tirs']:.1f}** (+24.5 : {av['p_tirs_245']*100:.0f}%)")
                    st.write(f"• **Tirs cadrés :** **{av['tot_tcad']:.1f}** (+8.5 : {av['p_tcad_85']*100:.0f}%)")
                    st.write(f"• **Corners :** **{av['tot_corn']:.1f}** (+9.5 : {av['p_corn_95']*100:.0f}%)")
                with c3:
                    st.error(f"🟨 **FAUTES & CARTONS**")
                    st.write(f"• **Fautes :** **{av['tot_faut']:.1f}** (+22.5 : {av['p_faut_225']*100:.0f}%)")
                    st.write(f"• **Cartons :** **{av['tot_jaun']:.1f}** (+3.5 : {av['p_jaun_35']*100:.0f}%)")
                    if st.button("📲 Envoyer sur Telegram", key=f"tg_{idx_row}"):
                        msg = (f"⚽ *{m['dom_raw']} vs {m['ext_raw']}* ({m['date']})\n"
                               f"• Score : {av['score']} | +2.5 buts : {av['p_ov25']*100:.0f}%\n"
                               f"• 1N2 : {av['p_dom']*100:.0f}% / {av['p_nul']*100:.0f}% / {av['p_ext']*100:.0f}%\n"
                               f"• Tirs : {av['tot_tirs']:.1f} (Cadrés : {av['tot_tcad']:.1f})\n"
                               f"• Corners : {av['tot_corn']:.1f} | Fautes : {av['tot_faut']:.1f} | Cartons : {av['tot_jaun']:.1f}")
                        envoyer_telegram(msg)

with onglet_live:
    st.subheader("🎛️ Calculateur Live Multi-Marchés (Au fur et à mesure du match)")
    r1_c1, r1_c2, r1_c3, r1_c4 = st.columns(4)
    min_j = r1_c1.slider("⏱️ Minute actuelle", 1, 90, 55)
    sc_d = r1_c2.number_input("Buts Domicile", 0, 15, 1)
    sc_e = r1_c3.number_input("Buts Extérieur", 0, 15, 0)
    tirs_t = r1_c4.number_input("Tirs totaux (vers le but)", 0, 60, 16)

    r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4)
    tc_d = r2_c1.number_input("Tirs cadrés Dom.", 0, 30, 4)
    tc_e = r2_c2.number_input("Tirs cadrés Ext.", 0, 30, 2)
    faut_a = r2_c3.number_input("Fautes actuelles", 0, 60, 14)
    corn_a = r2_c4.number_input("Corners actuels", 0, 30, 6)

    r3_c1, r3_c2, r3_c3, r3_c4 = st.columns(4)
    jaun_a = r3_c1.number_input("Cartons Jaunes actuels", 0, 15, 2)
    hj_a = r3_c2.number_input("Hors-jeu actuels", 0, 20, 2)
    tou_a = r3_c3.number_input("Touches actuelles", 0, 80, 25)
    r_d = r3_c4.number_input("Cartons Rouges (Total)", 0, 6, 0)

    res = calculer_live_v4(sc_d, sc_e, min_j, tirs_t, tc_d, tc_e, faut_a, corn_a, jaun_a, hj_a, tou_a, r_d, 0)

    st.markdown("### 📈 Projections Fin de Match & Opportunités Live :")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.info("⚽ **BUTS & TIRS**")
        st.write(f"• **Prochain but (+0.5) :** **{res['p_but']*100:.1f}%** (Cote min : {1/res['p_but']:.2f})")
        st.write(f"• **Total Tirs fin de match :** **{res['tirs_fin']:.1f}**")
        st.write(f"• **Total Tirs Cadrés fin :** **{res['tcad_fin']:.1f}**")
    with col_b:
        st.warning("🚩 **CORNERS, HORS-JEU & TOUCHES**")
        st.write(f"• **Corners fin de match :** **{res['corn_fin']:.1f}** (+1.5 restants : **{res['p_corn_2']*100:.0f}%**)")
        st.write(f"• **Hors-jeu fin de match :** **{res['hj_fin']:.1f}** (+0.5 restant : **{res['p_hj_1']*100:.0f}%**)")
        st.write(f"• **Touches fin de match :** **{res['tou_fin']:.1f}**")
    with col_c:
        st.error("🟨 **FAUTES & CARTONS**")
        st.write(f"• **Fautes fin de match :** **{res['faut_fin']:.1f}**")
        st.write(f"• **Cartons fin de match :** **{res['jaun_fin']:.1f}** (+1.5 restants : **{res['p_jaun_2']*100:.0f}%**)")

    if st.button("📲 Envoyer l'alerte Live sur Telegram"):
        msg_l = (f"🔴 *ALERTE LIVE ({min_j}' | Score {sc_d}-{sc_e})*\n"
                 f"• Prochain but (+0.5) : {res['p_but']*100:.0f}% (Cote min {1/res['p_but']:.2f})\n"
                 f"• Fin match est. -> Corners : {res['corn_fin']:.1f} | Cartons : {res['jaun_fin']:.1f}\n"
                 f"• Tirs : {res['tirs_fin']:.1f} | Fautes : {res['faut_fin']:.1f} | Hors-jeu : {res['hj_fin']:.1f}")
        envoyer_telegram(msg_l)

with onglet_manuel:
    st.subheader("🎛️ Tester n'importe quelle affiche manuellement")
    ca, cb = st.columns(2)
    eqs = sorted(list(stats.keys()))
    e1 = ca.selectbox("Équipe à Domicile", eqs, index=0)
    e2 = cb.selectbox("Équipe à l'Extérieur", eqs, index=1)

    if e1 != e2:
        av = calculer_avant_match_v4(e1, e2, stats, moy)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.info(f"⚽ **BUTS & 1N2 ({av['score']})**")
            st.write(f"• **1 ({e1}) :** {av['p_dom']*100:.1f}% (Min : {1/av['p_dom']:.2f})")
            st.write(f"• **N (Nul) :** {av['p_nul']*100:.1f}% (Min : {1/av['p_nul']:.2f})")
            st.write(f"• **2 ({e2}) :** {av['p_ext']*100:.1f}% (Min : {1/av['p_ext']:.2f})")
            st.write(f"• **+2.5 buts :** {av['p_ov25']*100:.0f}% | **BTTS :** {av['p_btts']*100:.0f}%")
        with c2:
            st.warning(f"🎯 **TIRS & CORNERS**")
            st.write(f"• **Tirs totaux :** **{av['tot_tirs']:.1f}** (+24.5 : {av['p_tirs_245']*100:.0f}%)")
            st.write(f"• **Tirs cadrés :** **{av['tot_tcad']:.1f}** (+8.5 : {av['p_tcad_85']*100:.0f}%)")
            st.write(f"• **Corners :** **{av['tot_corn']:.1f}** (+9.5 : {av['p_corn_95']*100:.0f}%)")
        with c3:
            st.error(f"🟨 **FAUTES & CARTONS**")
            st.write(f"• **Fautes :** **{av['tot_faut']:.1f}** (+22.5 : {av['p_faut_225']*100:.0f}%)")
            st.write(f"• **Cartons :** **{av['tot_jaun']:.1f}** (+3.5 : {av['p_jaun_35']*100:.0f}%)")
