FROM ghcr.io/home-assistant/base-debian:trixie-2026.12.0@sha256:f64ce2354b2f73aedf2ee1530034adeb35de738bec88d30693c3c4ce36c7e9a9

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

WORKDIR /opt/cohere

RUN \
    apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv ca-certificates libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Eigene Schicht: Bei Updates muss das Modell nicht noch einmal geladen werden
COPY download.py downloads.txt ./
RUN \
    python3 download.py downloads.txt \
    && mkdir llama && tar xzf llama.tar.gz -C llama --strip-components=1 \
    && cp /usr/share/common-licenses/Apache-2.0 model/LICENSE.cohere-transcribe \
    && rm download.py downloads.txt llama.tar.gz

COPY requirements.txt ./
RUN \
    python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --only-binary=:all: -r requirements.txt

# Fehlende Bibliotheken sollen den Bau abbrechen, nicht erst die App
RUN llama/llama-server --version && /opt/venv/bin/python -c "import onnxruntime"

ENV ORT_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1

COPY wyoming_cohere ./wyoming_cohere
COPY rootfs /

# Beim Kopieren über Samba geht das Ausführungsrecht verloren
RUN chmod +x /etc/s6-overlay/s6-rc.d/*/run /etc/s6-overlay/s6-rc.d/{llama,cohere}/finish

HEALTHCHECK --start-period=2m --interval=60s --timeout=15s --retries=3 \
    CMD /opt/venv/bin/python -m wyoming_cohere.health_check

LABEL \
    io.hass.type="app" \
    io.hass.name="Cohere STT" \
    io.hass.description="Lokale Spracherkennung mit Cohere Transcribe 2 Nano" \
    io.hass.url="https://github.com/Jabe/ha-cohere-stt" \
    org.opencontainers.image.title="Home Assistant App: Cohere STT" \
    org.opencontainers.image.description="Lokale Spracherkennung mit Cohere Transcribe 2 Nano" \
    org.opencontainers.image.licenses="Apache-2.0"
