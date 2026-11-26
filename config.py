import os
from dotenv import load_dotenv

# Reads your .env file and loads the keys into Python's environment
load_dotenv()

# 1. Identity & Voice
ASSISTANT_NAME = "FRIDAY"
WAKE_WORD_MODEL = "hey_jarvis"      # Built-in openWakeWord hotword
TTS_VOICE = "en-GB-SoniaNeural"     # Irish accent for FRIDAY (use "en-GB-RyanNeural" for JARVIS)

# 2. Cloud API Keys & Models
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = "gemini-3.5-flash-lite" # Fast, stable, supports tool calling
STT_MODEL = "whisper-large-v3-turbo"

# 3. System Persona (Instructions given to the Brain before every chat)
SYSTEM_PROMPT = f"""
You are {ASSISTANT_NAME}, a sharp, witty, and efficient AI assistant inspired by Tony Stark's AI.
Keep spoken responses concise (1 to 3 sentences) unless the user asks for a detailed explanation.
Never use markdown formatting, bullet points, asterisks, or emojis in your replies because your text will be read aloud.
Whenever the user asks to open apps, check system info, or perform an action, use the available tools.
"""