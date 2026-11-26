from google import genai
from google.genai import types
import config
from brain.memory import MemoryStore
from skills.registry import AVAILABLE_TOOLS


class AssistantBrain:
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)
        self.memory = MemoryStore()

        # Load recent past messages from SQLite so FRIDAY remembers previous sessions
        past_history = self._load_history(limit=10)

        # Create a persistent chat session equipped with your persona and Python tools
        self.chat = self.client.chats.create(
            model=config.LLM_MODEL,
            history=past_history,
            config=types.GenerateContentConfig(
                system_instruction=config.SYSTEM_PROMPT,
                tools=AVAILABLE_TOOLS,
                temperature=0.4,  # Lower temperature = more reliable tool calling
            ),
        )

    def _load_history(self, limit=10) -> list:
        """Converts saved SQLite rows into Gemini Content objects."""
        formatted = []
        for role, content in self.memory.get_recent(limit=limit):
            # Gemini expects the role 'model' instead of 'assistant'
            gemini_role = "model" if role == "assistant" else "user"
            formatted.append(
                types.Content(
                    role=gemini_role,
                    parts=[types.Part.from_text(text=content)],
                )
            )
        return formatted

    def think(self, user_text: str) -> str:
        """Sends user input to Gemini, executes any needed tools, and saves to memory."""
        if not user_text or not user_text.strip():
            return ""

        self.memory.save("user", user_text)

        try:
            response = self.chat.send_message(user_text)
            reply = response.text.strip() if response.text else "Done."
        except Exception as e:
            print(f"[Brain Error]: {e}")
            reply = "I ran into a glitch connecting to my core servers. Please try again."

        self.memory.save("assistant", reply)
        return reply


# Standalone interactive text test (test the brain & tools before connecting voice)
if __name__ == "__main__":
    brain = AssistantBrain()
    print(f"[{config.ASSISTANT_NAME} Brain Test] Type a message (or 'quit' to exit).")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        answer = brain.think(user_input)
        print(f"{config.ASSISTANT_NAME}: {answer}")