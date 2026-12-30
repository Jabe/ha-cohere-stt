"""Erkennung: Sprachfilter, llama-server und Wortkorrekturen."""

import http.client
import io
import json
import re
import time
import urllib.parse
import wave

import numpy as np

from .vad import RATE, Vad

LANGUAGES = ("de", "en", "fr", "it", "es", "pt", "el", "nl", "pl", "zh", "ja", "ko", "vi", "ar")
_BOUNDARY = "wyoming-cohere-boundary"


def parse_replacements(pairs):
    """Aus "falsch=richtig" Ersetzungen für ganze Wörter machen."""
    result = []
    for pair in pairs:
        wrong, _, right = pair.partition("=")
        if not wrong.strip() or not right.strip():
            raise ValueError(f"Ersetzung muss 'falsch=richtig' lauten: {pair!r}")
        result.append((re.compile(rf"(?<!\w){re.escape(wrong.strip())}(?!\w)", re.IGNORECASE), right.strip()))
    return result


class CohereEngine:
    def __init__(self, llama, vad, threshold=0.35, replacements=()):
        self._address = urllib.parse.urlsplit(llama).netloc
        self._vad = Vad(vad, threshold)
        self._replacements = parse_replacements(replacements)

    def wait_ready(self, seconds=120):
        deadline = time.monotonic() + seconds
        while True:
            try:
                status, _ = self._request("GET", "/health", timeout=5)
                if status == 200:
                    return
            except OSError:
                pass
            if time.monotonic() > deadline:
                raise SystemExit("llama-server antwortet nicht")
            time.sleep(0.5)

    def warmup(self):
        """Eine Sekunde leises Rauschen direkt ans Modell, damit der erste Befehl schnell ist."""
        self._recognize((np.random.default_rng(0).normal(size=RATE) * 0.01).astype(np.float32), "de")

    def transcribe(self, pcm, language):
        """pcm: 16 kHz, mono, 16 Bit. Leerer Text heißt: keine Sprache gefunden."""
        audio = np.frombuffer(pcm[:len(pcm) // 2 * 2], "<i2").astype(np.float32) / 32768
        # Das Modell erfindet bei Stille Text, deshalb entscheidet zuerst der Sprachfilter.
        texts = [self._recognize(piece, language) for piece in self._vad.speech(audio)]
        text = " ".join(" ".join(texts).split())
        for pattern, right in self._replacements:
            text = pattern.sub(lambda _match, right=right: right, text)
        return text

    def _recognize(self, audio, language):
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(RATE)
            file.writeframes((audio.clip(-1, 32767 / 32768) * 32768).astype("<i2").tobytes())
        fields = {"language": language, "temperature": "0", "response_format": "json"}
        body = "".join(
            f'--{_BOUNDARY}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'
            for name, value in fields.items()).encode()
        body += (f'--{_BOUNDARY}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\n'
                 "Content-Type: audio/wav\r\n\r\n").encode()
        body += buffer.getvalue() + f"\r\n--{_BOUNDARY}--\r\n".encode()
        status, answer = self._request(
            "POST", "/v1/audio/transcriptions", body,
            {"Content-Type": f"multipart/form-data; boundary={_BOUNDARY}"})
        if status != 200:
            raise RuntimeError(f"llama-server: HTTP {status}: {answer[:200]!r}")
        return json.loads(answer)["text"].strip()

    def _request(self, method, path, body=None, headers=None, timeout=60):
        connection = http.client.HTTPConnection(self._address, timeout=timeout)
        try:
            connection.request(method, path, body, headers or {})
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()
