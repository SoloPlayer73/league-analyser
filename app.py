import streamlit as st # This is the Web Library
import requests
from datetime import datetime

# 1. THE UI (The 'Face' of the app)
st.set_page_config(page_title="League Tilt-O-Meter")
st.title("🎮 League Tilt-O-Meter")
st.write("Find out if you should keep playing or go to bed.")

# These are the inputs the user sees on the website
api_key = st.text_input("Enter Riot API Key", type="password")
game_name = st.text_input("Summoner Name (e.g. Reverend)")
tag_line = st.text_input("Tag (e.g. 2335)")

if st.button("Analyze My Games"):
    # 2. THE LOGIC (The stuff we already built)
    with st.spinner("Fetching data from Riot..."):
        # Step A: Get PUUID
        id_url = f"https://americas.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}?api_key={api_key}"
        user_data = requests.get(id_url).json()
        puuid = user_data['puuid']

        # Step B: Get Match IDs
        match_url = f"https://americas.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?start=0&count=10&api_key={api_key}"
        match_ids = requests.get(match_url).json()

        # Step C: Analyze
        wins = 0
        for m_id in match_ids:
            url = f"https://americas.api.riotgames.com/lol/match/v5/matches/{m_id}?api_key={api_key}"
            game = requests.get(url).json()
            
            for player in game['info']['participants']:
                if player['puuid'] == puuid:
                    if player['win']:
                        wins += 1
        
        # 3. THE RESULTS (Showing it to the user)
        wr = (wins / len(match_ids)) * 100
        st.metric(label="Win Rate (Last 10 games)", value=f"{wr}%")
        
        if wr < 50:
            st.error("🚨 TILT ALERT: You're losing more than winning. Take a break.")
        else:
            st.success("🔥 YOU'RE CRACKED: Keep playing.")