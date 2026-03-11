import os
from dotenv import load_dotenv
from livekit.agents import JobContext, WorkerOptions, cli, AgentSession, Agent
from livekit.plugins import deepgram, silero, cartesia, openai

load_dotenv()

# ✅ Prewarm the VAD model so it doesn't load during the call
def prewarm(proc):
    proc.userdata["vad"] = silero.VAD.load()

async def entrypoint(ctx: JobContext):
    print(f"--- AGENT {ctx.job.id} STARTED ---")
    await ctx.connect()
    print("Connected to room:", ctx.room.name)

    session = AgentSession(
        stt=deepgram.STT(),
        llm=openai.LLM(
            model="gemini-flash",
            base_url="https://litellm.tarento.dev/v1",
            api_key=os.getenv("OPENAI_API_KEY"),
        ),
        tts=cartesia.TTS(
            model="sonic-turbo", # Turbo is significantly faster for lower latency
            api_key=os.getenv("CARTESIA_API_KEY")
        ),
        vad=ctx.proc.userdata["vad"],
    )

    await session.start(
        room=ctx.room,
        agent=Agent(
            instructions="You are a helpful voice assistant. Keep responses SHORT — max 2 sentences."
        ),
    )

    # ✅ SPEED HACK: Immediate Greeting
    # bypasses LLM thinking time to fix the 20s lag
    await session.say("Hello! I am ready. How can I help you today?", allow_interruptions=True)

if __name__ == "__main__":
    cli.run_app(WorkerOptions(
        entrypoint_fnc=entrypoint,
        prewarm_fnc=prewarm,
        agent_name="voice-bot" # ✅ Crucial: Matches your FastAPI dispatch
    ))