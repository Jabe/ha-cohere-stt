"""Startet den Wyoming-Server."""

import argparse
import asyncio
import logging
from functools import partial

from wyoming.server import AsyncServer

from . import __version__
from .engine import LANGUAGES, CohereEngine
from .handler import CohereHandler, build_info

_LOGGER = logging.getLogger("wyoming_cohere")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(prog="wyoming_cohere")
    parser.add_argument("--uri", default="tcp://0.0.0.0:10300")
    parser.add_argument("--llama", default="http://127.0.0.1:8085")
    parser.add_argument("--vad", required=True, help="Pfad zu silero_vad.onnx")
    parser.add_argument("--language", default="de", choices=LANGUAGES)
    parser.add_argument("--vad-threshold", type=float, default=0.35)
    parser.add_argument("--replace", action="append", default=[], metavar="falsch=richtig")
    parser.add_argument("--debug", action="store_true")
    return parser.parse_args(argv)


async def main():
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    engine = CohereEngine(args.llama, args.vad, args.vad_threshold, args.replace)
    engine.wait_ready()
    engine.warmup()
    server = AsyncServer.from_uri(args.uri)
    _LOGGER.info("Cohere STT %s bereit auf %s (Sprache %s)", __version__, args.uri, args.language)
    await server.run(partial(
        CohereHandler, engine, build_info().event(), args.language, asyncio.Lock()))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
