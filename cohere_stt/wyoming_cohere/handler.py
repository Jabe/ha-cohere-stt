"""Wyoming-Protokoll: beantwortet Describe und Transcribe."""

import asyncio
import logging
import time

from wyoming.asr import Transcribe, Transcript
from wyoming.audio import AudioChunk, AudioChunkConverter, AudioStart, AudioStop
from wyoming.event import Event
from wyoming.info import AsrModel, AsrProgram, Attribution, Describe, Info
from wyoming.server import AsyncEventHandler

from . import __version__
from .engine import LANGUAGES
from .vad import RATE

_LOGGER = logging.getLogger(__name__)


def build_info():
    attribution = Attribution(
        name="Cohere Labs (Apache-2.0)",
        url="https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano",
    )
    return Info(asr=[AsrProgram(
        name="Cohere STT",
        description="Spracherkennung mit Cohere Transcribe 2 Nano",
        attribution=attribution,
        installed=True,
        version=__version__,
        models=[AsrModel(
            name="cohere-transcribe-2.0-nano",
            description="Cohere Transcribe 2 Nano",
            attribution=attribution,
            installed=True,
            version=None,
            languages=list(LANGUAGES),
        )],
    )])


class CohereHandler(AsyncEventHandler):
    def __init__(self, engine, info_event, language, lock, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._engine = engine
        self._info_event = info_event
        self._default = self._language = language
        self._lock = lock
        self._start()

    def _start(self):
        self._pcm = bytearray()
        self._converter = AudioChunkConverter(rate=RATE, width=2, channels=1)

    async def handle_event(self, event: Event) -> bool:
        if Describe.is_type(event.type):
            await self.write_event(self._info_event)
        elif Transcribe.is_type(event.type):
            # Kommt vor dem Audio. Home Assistant schickt auch "de-DE".
            language = (Transcribe.from_event(event).language or "").split("-")[0].lower()
            self._language = language if language in LANGUAGES else self._default
        elif AudioStart.is_type(event.type):
            self._start()
        elif AudioChunk.is_type(event.type):
            self._pcm += self._converter.convert(AudioChunk.from_event(event)).audio
        elif AudioStop.is_type(event.type):
            await self._finish()
        return True

    async def _finish(self):
        pcm = bytes(self._pcm)
        self._start()
        started = time.monotonic()
        text = ""
        try:
            async with self._lock:
                text = await asyncio.to_thread(self._engine.transcribe, pcm, self._language)
            _LOGGER.info("%.2f s Audio in %.2f s%s", len(pcm) / 2 / RATE,
                         time.monotonic() - started, "" if text else ": keine Sprache erkannt")
            _LOGGER.debug("Text (%s): %s", self._language, text)
        except Exception:  # pylint: disable=broad-except
            # Home Assistant braucht immer eine Antwort, sonst hängt der Assistent.
            _LOGGER.exception("Erkennung fehlgeschlagen")
        await self.write_event(Transcript(text=text, language=self._language).event())
