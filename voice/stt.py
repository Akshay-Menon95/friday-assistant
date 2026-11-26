import io
import time
import wave
from collections import deque
import pyaudio
import numpy as np
from groq import Groq
import config


class SpeechToText:
    def __init__(self):
        self.client = Groq(api_key=config.GROQ_API_KEY)
        self.sample_rate = 16000
        self.chunk_size = 1024

    def listen_and_transcribe(
        self,
        silence_limit=0.8,
        threshold=400,
        start_timeout=5.0,
        max_seconds=15,
    ) -> str:
        """Records speech into RAM (with a pre-roll buffer) and transcribes via Groq."""
        pa = pyaudio.PyAudio()
        stream = pa.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size,
        )

        frames = []
        pre_roll = deque(maxlen=5)  # Keeps ~320ms of audio before speech triggers
        silent_chunks = 0
        idle_chunks = 0
        has_spoken = False

        chunks_per_sec = self.sample_rate / self.chunk_size
        max_silent_chunks = int(silence_limit * chunks_per_sec)
        max_idle_chunks = int(start_timeout * chunks_per_sec)
        max_total_chunks = int(max_seconds * chunks_per_sec)

        print("[Listening...]")
        try:
            for _ in range(max_total_chunks):
                raw_data = stream.read(self.chunk_size, exception_on_overflow=False)
                volume = np.abs(np.frombuffer(raw_data, dtype=np.int16)).mean()

                if volume > threshold:
                    if not has_spoken:
                        frames.extend(pre_roll)  # Capture the start of the first word
                        has_spoken = True
                    silent_chunks = 0
                    frames.append(raw_data)
                elif has_spoken:
                    frames.append(raw_data)
                    silent_chunks += 1
                    if silent_chunks > max_silent_chunks:
                        break
                else:
                    pre_roll.append(raw_data)
                    idle_chunks += 1
                    if idle_chunks > max_idle_chunks:
                        break
        finally:
            stream.stop_stream()
            stream.close()
            pa.terminate()

        if not has_spoken:
            return ""

        t0 = time.perf_counter()

        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(b"".join(frames))

        result = self.client.audio.transcriptions.create(
            file=("audio.wav", wav_buffer.getvalue()),
            model=config.STT_MODEL,
            language="en",
        )
        print(f"[STT took {time.perf_counter() - t0:.2f}s]")
        return result.text.strip()


if __name__ == "__main__":
    stt = SpeechToText()
    text = stt.listen_and_transcribe()
    print(f"[You said]: {text}")