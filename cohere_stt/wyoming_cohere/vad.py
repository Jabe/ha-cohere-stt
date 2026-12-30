"""Silero-VAD: findet Sprache, kürzt Ränder und teilt lange Aufnahmen."""

import numpy as np
import onnxruntime

RATE = 16000
FRAME = 512
_CONTEXT = 64
_PAD = int(0.3 * RATE)
_MAX = 30 * RATE  # Das Modell verarbeitet höchstens 35 s am Stück.
_MIN = 10 * RATE


class Vad:
    def __init__(self, path, threshold=0.35):
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        self._session = onnxruntime.InferenceSession(
            path, options, providers=["CPUExecutionProvider"])
        self._threshold = threshold

    def probabilities(self, audio):
        """Sprachwahrscheinlichkeit je 32 ms; audio als float32 in [-1, 1]."""
        padded = np.pad(audio, (_CONTEXT, -len(audio) % FRAME)).astype(np.float32)
        state = np.zeros((2, 1, 128), np.float32)
        rate = np.array(RATE, np.int64)
        result = []
        for start in range(0, len(padded) - _CONTEXT, FRAME):
            window = padded[None, start:start + _CONTEXT + FRAME]
            output, state = self._session.run(None, {"input": window, "state": state, "sr": rate})
            result.append(float(output[0, 0]))
        return np.array(result)

    def speech(self, audio):
        """Stücke mit Sprache. Pausen im Satz bleiben erhalten; leer heißt: keine Sprache."""
        chance = self.probabilities(audio)
        spoken = np.flatnonzero(chance >= self._threshold)
        if not len(spoken):
            return []
        start = max(0, spoken[0] * FRAME - _PAD)
        end = min(len(audio), (spoken[-1] + 1) * FRAME + _PAD)
        pieces = []
        while end - start > _MAX:
            # An der ruhigsten Stelle (über rund 0,3 s gemittelt) trennen.
            low, high = (start + _MIN) // FRAME, (start + _MAX) // FRAME
            calm = np.convolve(chance, np.ones(9) / 9, "same")[low:high]
            cut = int(low + np.argmin(calm)) * FRAME
            pieces.append(audio[start:cut])
            start = cut
        return pieces + [audio[start:end]]
