import os
from dotenv import load_dotenv
from livekit.agents import JobContext, WorkerOptions, cli, AgentSession, Agent
from livekit.plugins import deepgram, silero, cartesia, openai
from langfuse_tracker import set_session, log_interaction
import os

#######  AGENT LOGIC ###########
load_dotenv()

#  Prewarm the VAD model so it doesn't load during the call
def prewarm(proc):
    proc.userdata["vad"] = silero.VAD.load()

async def entrypoint(ctx: JobContext):
    print(f"--- AGENT {ctx.job.id} STARTED ---")
    await ctx.connect()
    set_session(ctx.room.name)
    print("Connected to room:", ctx.room.name)

    session = AgentSession(
        stt=deepgram.STT(),
        llm=openai.LLM(
            model="gemini-flash-lite",
            base_url=os.getenv("OPENAI_API_BASE"),
            api_key=os.getenv("OPENAI_API_KEY"),
        ),

        tts=cartesia.TTS(
            model="sonic-turbo", 
            api_key=os.getenv("CARTESIA_API_KEY")
        ),
        vad=ctx.proc.userdata["vad"],
        use_tts_aligned_transcript=True 
    )
    last_input = {"text": ""}
    @session.on("user_input_transcribed")
    def on_user_input(event):
        last_input["text"] = event.transcript
        print(f" User: {event.transcript}")

    @session.on("conversation_item_added")
    def on_conversation_item(event):
      item = event.item
      if item.role == "assistant" and not item.interrupted:
        output_text = item.content[0] if item.content else ""
        log_interaction(
            input_text=last_input.get("text", ""),
            output_text=output_text
        )

            
    await session.start( 
        room=ctx.room,
        agent=Agent(
            instructions="You are a helpful voice assistant. Keep responses VERY SHORT — maximum 1-2 short sentences. Never give long explanations. If asked a complex question, give a brief summary only."
        ),
    )
    
    await session.say("Hello! I am ready. How can I help you today?", allow_interruptions=True)

if __name__ == "__main__":
    cli.run_app(WorkerOptions(
        entrypoint_fnc=entrypoint,
        prewarm_fnc=prewarm,
        agent_name="voice-bot" # ✅ Crucial: Matches your FastAPI dispatch
    ))

