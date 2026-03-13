from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from livekit import api
import os
from dotenv import load_dotenv
from livekit import api
from livekit.api import LiveKitAPI
import uuid

load_dotenv() 
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/get-token")
def get_token():
    room_name = f"room-{uuid.uuid4().hex[:8]}"
    user_id = f"user-{uuid.uuid4().hex[:6]}"
    #  Token now includes agent dispatch permission
    token = (
        api.AccessToken(
            os.getenv("LIVEKIT_API_KEY"),
            os.getenv("LIVEKIT_API_SECRET")
        )
        .with_identity(user_id)
        .with_grants(
            api.VideoGrants(
                room_join=True,
                can_publish=True,
                room=room_name,
                can_publish_data=True,
                can_subscribe=True,
            
            )
        )
    )
    return {"token": token.to_jwt(), "livekit_url": os.getenv("LIVEKIT_URL"), "room": room_name}

@app.get("/join-room")
async def join_room(room: str):
    lk = LiveKitAPI(
        url=os.getenv("LIVEKIT_URL"),
        api_key=os.getenv("LIVEKIT_API_KEY"),
        api_secret=os.getenv("LIVEKIT_API_SECRET"),
    )
    await lk.agent_dispatch.create_dispatch(
        api.CreateAgentDispatchRequest(
            agent_name="voice-bot",
            room=room
        )
    )
    await lk.aclose()
    return {"status": "dispatched"}

# Serve index.html at root 
app.mount("/", StaticFiles(directory=".", html=True), name="static")