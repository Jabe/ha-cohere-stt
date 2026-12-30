"""Spricht den Server so an, wie es die Wyoming-Integration von Home Assistant tut."""

import asyncio
from functools import partial

from wyoming.asr import Transcribe, Transcript
from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.client import AsyncTcpClient
from wyoming.info import Describe, Info
from wyoming.server import AsyncServer

from wyoming_cohere.handler import CohereHandler, build_info

PORT = 10399


class FakeEngine:
    def __init__(self, fail=False):
        self.calls, self._fail = [], fail

    def transcribe(self, pcm, language):
        self.calls.append((len(pcm), language))
        if self._fail:
            raise RuntimeError("kaputt")
        return "Das Licht ist an."


def talk(engine, events, until):
    async def run():
        server = AsyncServer.from_uri(f"tcp://127.0.0.1:{PORT}")
        await server.start(partial(CohereHandler, engine, build_info().event(), "de", asyncio.Lock()))
        try:
            async with AsyncTcpClient("127.0.0.1", PORT) as client:
                for event in events:
                    await client.write_event(event.event())
                event = await asyncio.wait_for(client.read_event(), 10)
                assert until.is_type(event.type)
                return until.from_event(event)
        finally:
            await server.stop()
    return asyncio.run(run())


def audio(rate=16000, seconds=1):
    return [AudioStart(rate=rate, width=2, channels=1),
            *[AudioChunk(rate=rate, width=2, channels=1, audio=bytes(rate // 5))] * 10 * seconds, AudioStop()]


def test_info():
    model = talk(FakeEngine(), [Describe()], Info).asr[0].models[0]
    assert "de" in model.languages and len(model.languages) == 14


def test_transcribe():
    engine = FakeEngine()
    assert talk(engine, [Transcribe(language="de-DE"), *audio()], Transcript).text == "Das Licht ist an."
    assert engine.calls == [(32000, "de")]


def test_unknown_language_uses_default():
    engine = FakeEngine()
    talk(engine, [Transcribe(language="sv"), *audio()], Transcript)
    assert engine.calls[0][1] == "de"


def test_other_rate_is_converted():
    engine = FakeEngine()
    talk(engine, [Transcribe(), *audio(48000)], Transcript)
    assert abs(engine.calls[0][0] - 32000) < 200


def test_error_still_answers():
    assert talk(FakeEngine(fail=True), audio(), Transcript).text == ""
