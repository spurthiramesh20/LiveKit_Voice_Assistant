import os
from dotenv import load_dotenv
from livekit import api

load_dotenv()

# This generates a 24-hour token for your frontend
def generate_token():
    token = api.AccessToken(
        os.getenv('LIVEKIT_API_KEY'), 
        os.getenv('LIVEKIT_API_SECRET')
    ) \
        .with_identity("spurthi-user") \
        .with_grants(api.VideoGrants(
            room_join=True, 
            room="default-room" # Make sure this matches your agent's room
        ))
    
    print("\n--- COPY THE TOKEN BELOW ---")
    print(token.to_jwt())
    print("----------------------------\n")

if __name__ == "__main__":
    generate_token()