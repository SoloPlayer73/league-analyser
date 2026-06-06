import streamlit as st
import requests
import pandas as pd 
import time

st.set_page_config(page_title="League Pro Analyser", layout="wide")
st.title("📈 League Performance Dashboard")


with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Riot API Key", type="password")
    game_name = st.text_input("Summoner Name")
    tag_line = st.text_input("Tag")
    
  
    num_games = st.slider("Number of games to analyze", 5, 50, 20)
    
    st.divider() 
    
    st.warning("""
    **⚠️ Troubleshooting**  
    If the analysis fails:
    1. Ensure your **API Key** is not expired (Regenerate it on the Riot Developer Portal).
    2. Check that the **Summoner Name** and **Tag** are correct.
    3. Try **refreshing** the page.
    """)

if st.button("Run Full Analysis"):
    with st.spinner("Analyzing match history..."):
        # 1. Get PUUID
        id_url = f"https://americas.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}?api_key={api_key}"
        user_data = requests.get(id_url).json()
        puuid = user_data['puuid']

        # 2. Get Match IDs
        match_url = f"https://americas.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?start=0&count={num_games}&api_key={api_key}"
        match_ids = requests.get(match_url).json()

        # 3. Data Storage
        kda_history = []
        champ_stats = {} 

        for m_id in match_ids:
            url = f"https://americas.api.riotgames.com/lol/match/v5/matches/{m_id}?api_key={api_key}"
            game = requests.get(url).json()
            
            for p in game['info']['participants']:
                if p['puuid'] == puuid:
                 
                    kda = (p['kills'] + p['assists']) / max(1, p['deaths'])
                    kda_history.append(round(kda, 2))
                    
                   
                    champ = p['championName']
                    if champ not in champ_stats:
                        champ_stats[champ] = [0, 0] 
                    
                    champ_stats[champ][1] += 1
                    if p['win']:
                        champ_stats[champ][0] += 1
            
            time.sleep(0.8) 

        # --- DISPLAY RESULTS ---
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("KDA Performance Trend")
            chart_data = pd.DataFrame(kda_history, columns=["KDA"])
            st.line_chart(chart_data)
            st.caption("Higher is better. 0 is the oldest game.")

        with col2:
            st.subheader("Champion Breakdown")
            for champ, stats in champ_stats.items():
                win_rate = (stats[0] / stats[1]) * 100
                st.write(f"**{champ}**: {win_rate:.0f}% WR ({stats[1]} games)")
                st.progress(win_rate / 100)

        st.success("Analysis Complete!")
