import os
import io
import time
import asyncio
import edge_tts

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame
import config

pygame.mixer.init()


async def _fetch_audio_bytes(text: str) -> bytes:
    """Streams MP3 bytes from Edge-TTS directly into memory (zero disk writes)."""
    communicate = edge_tts.Communicate(text, config.TTS_VOICE, rate="+8%")
    buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])
    return buffer.getvalue()


def speak(text: str):
    """Generates neural speech in RAM and plays it immediately."""
    if not text or not text.strip():
        return

    print(f"[{config.ASSISTANT_NAME}]: {text}")
    t0 = time.perf_counter()

    audio_bytes = asyncio.run(_fetch_audio_bytes(text))
    print(f"[TTS took {time.perf_counter() - t0:.2f}s]")

    # Play directly from the in-memory BytesIO stream
    pygame.mixer.music.load(io.BytesIO(audio_bytes), "mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(30)

    pygame.mixer.music.unload()


if __name__ == "__main__":
    speak(f"{config.ASSISTANT_NAME} speed optimizations are active.")