import pyaudio
import numpy as np
import openwakeword
from openwakeword.model import Model
import config


class WakeWordDetector:
    def __init__(self, threshold=0.35):
        openwakeword.utils.download_models(model_names=[config.WAKE_WORD_MODEL])

        self.model = Model(
            wakeword_models=[config.WAKE_WORD_MODEL],
            inference_framework="onnx",
        )
        self.threshold = threshold
        self.sample_rate = 16000
        self.chunk_size = 1280

    def listen_for_wake_word(self) -> bool:
        """Blocks and listens locally until the wake word is detected."""
        pa = pyaudio.PyAudio()
        stream = pa.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size,
        )

        print(f"[{config.ASSISTANT_NAME}] Standby... say 'Hey Jarvis' to wake me.")
        try:
            while True:
                raw_data = stream.read(self.chunk_size, exception_on_overflow=False)
                pcm = np.frombuffer(raw_data, dtype=np.int16)

                prediction = self.model.predict(pcm)

                for model_name, score in prediction.items():
                    if score >= self.threshold:
                        print(f"[Wake word detected! '{model_name}' confidence: {score:.2f}]")
                        self.model.reset()
                        return True
        finally:
            stream.stop_stream()
            stream.close()
            pa.terminate()


if __name__ == "__main__":
    detector = WakeWordDetector()
    detector.listen_for_wake_word()