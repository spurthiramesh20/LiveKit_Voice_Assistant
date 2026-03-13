import os
from langfuse import Langfuse, propagate_attributes
from dotenv import load_dotenv
import os

load_dotenv()

langfuse = Langfuse(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv("LANGFUSE_HOST")
)

current_session_id = "default-session"

def set_session(session_id: str):
    global current_session_id
    current_session_id = session_id

def log_interaction(input_text: str, output_text: str, model_name: str = "gemini-flash"):
    try:
        with propagate_attributes(
            trace_name=f"voice-agent-{model_name}",
            session_id=current_session_id,
        ):
            with langfuse.start_as_current_observation(
                as_type="span",
                name=f"voice-agent-{model_name}",
                input=input_text,
            ) as span:
                span.update(output=output_text)
        langfuse.flush()
        print(f" Langfuse logged: {input_text[:40]}...")
    except Exception as e:
        print(f"Langfuse error: {e}")