# Bewusst kein "ARG BUILD_FROM": Ältere Supervisor-Versionen setzen dort ein
# Alpine-Image ein, für das es weder onnxruntime-Wheels noch passende
# llama.cpp-Binärdateien gibt.
FROM ghcr.io/home-assistant/base-debian:trixie-2026.12.0@sha256:f64ce2354b2f73aedf2ee1530034adeb35de738bec88d30693c3c4ce36c7e9a9

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

WORKDIR /opt/cohere

COPY requirements.txt download.py downloads.txt ./

RUN \
    apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv ca-certificates libgomp1 \
    && python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --only-binary=:all: -r requirements.txt \
    && /opt/venv/bin/python download.py downloads.txt \
    && mkdir llama && tar xzf llama.tar.gz -C llama --strip-components=1 \
    && rm -rf /var/lib/apt/lists/* download.py downloads.txt llama.tar.gz

ENV ORT_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1

COPY wyoming_cohere ./wyoming_cohere
COPY rootfs /

# Beim Kopieren über Samba geht das Ausführungsrecht verloren
RUN chmod +x /etc/s6-overlay/s6-rc.d/*/run /etc/s6-overlay/s6-rc.d/{llama,cohere}/finish

HEALTHCHECK --start-period=2m --interval=60s --timeout=15s --retries=3 \
    CMD /opt/venv/bin/python -m wyoming_cohere.health_check

LABEL \
    org.opencontainers.image.title="Home Assistant App: Cohere STT" \
    org.opencontainers.image.description="Lokale Spracherkennung mit Cohere Transcribe 2 Nano"
