import threading
import winsound
import config
from voice.wake_word import WakeWordDetector
from voice.stt import SpeechToText
from voice.tts import speak
from brain.llm import AssistantBrain
from ui.hud import FridayHUD


def play_wake_chime():
    winsound.Beep(880, 100)
    winsound.Beep(1175, 130)


def assistant_loop(hud: FridayHUD):
    """Runs the voice wake-word, STT, LLM, and TTS loop in a background thread."""
    print(f"--- Booting {config.ASSISTANT_NAME} ---")

    wake = WakeWordDetector()
    stt = SpeechToText()
    brain = AssistantBrain()

    greeting = f"{config.ASSISTANT_NAME} systems online. Ready when you are."
    hud.update_status("SPEAKING", greeting)
    speak(greeting)

    exit_phrases = ("shut down", "go offline", "power down")
    standby_phrases = ("that's all", "nothing else", "stand by", "go to sleep")

    while True:
        hud.update_status("STANDBY", "Say 'Hey Jarvis' to activate...")

        if wake.listen_for_wake_word():
            play_wake_chime()
            first_turn = True

            while True:
                timeout = 6.0 if first_turn else 4.5
                prompt_msg = "Listening..." if first_turn else "Listening for follow-up..."
                hud.update_status("LISTENING", prompt_msg)

                user_command = stt.listen_and_transcribe(start_timeout=timeout)
                if not user_command:
                    break

                first_turn = False
                print(f"[You]: {user_command}")
                lower_cmd = user_command.lower()

                if any(phrase in lower_cmd for phrase in exit_phrases):
                    hud.update_status("SPEAKING", "Powering down. See you later.")
                    speak("Powering down. See you later.")
                    hud.shutdown()
                    return

                if any(phrase in lower_cmd for phrase in standby_phrases):
                    hud.update_status("SPEAKING", "Standing by.")
                    speak("Standing by.")
                    break

                hud.update_status("THINKING", f"You: \"{user_command}\"")
                reply = brain.think(user_command)

                hud.update_status("SPEAKING", reply)
                speak(reply)


def main():
    hud = FridayHUD()
    worker = threading.Thread(target=assistant_loop, args=(hud,), daemon=True)
    worker.start()
    hud.run()


if __name__ == "__main__":
    main()