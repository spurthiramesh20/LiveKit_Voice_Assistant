import streamlit as st
import os
from dotenv import load_dotenv  
from livekit import api

load_dotenv()

st.title("🤖  Quick-Connect")

# Use your .env variables to generate a link automatically
if st.button("Generate Playground Link"):
    # This creates a 1-hour token for your iGOT room
    token = api.AccessToken(os.getenv('LIVEKIT_API_KEY'), os.getenv('LIVEKIT_API_SECRET')) \
        .with_identity("python-user") \
        .with_grants(api.VideoGrants(room_join=True, room="igot-room")) \
        .to_jwt()
    
    url = os.getenv('LIVEKIT_URL')
    playground_link = f"https://agents-playground.livekit.io/?url={url}&token={token}"
    
    st.success("Link Generated!")
    st.markdown(f"[👉 Click here to open the iGOT Playground]({playground_link})")