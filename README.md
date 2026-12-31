# Cohere STT für Home Assistant

App für lokale Spracherkennung mit Cohere Transcribe 2 Nano über Wyoming, nur auf der CPU. Bedienung: [DOCS.md](cohere_stt/DOCS.md).

## Installation

[![Repository zu Home Assistant hinzufügen](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FJabe%2Fha-cohere-stt)

Oder von Hand: Im Store im Menü oben rechts **Repositories** öffnen und `https://github.com/Jabe/ha-cohere-stt` eintragen. Danach **Cohere STT** installieren und starten.

Home Assistant lädt das fertige Image (`amd64` und `aarch64`) von ghcr.io. Danach läuft alles lokal.

## Aufbau

- `llama`: llama-server rechnet das Modell, nur innerhalb des Containers erreichbar
- `cohere`: Wyoming-Server mit Sprachfilter und Wortkorrekturen
- `discovery`: meldet den Server bei Home Assistant an

## Tests

```bash
cd cohere_stt
pip install -r requirements.txt pytest
PYTHONPATH=. python -m pytest tests
```

## Neue Version

GitHub Actions baut das Image, sobald ein Tag ankommt. `main` folgt erst danach, sonst bietet Home Assistant ein Update an, dessen Image es noch nicht gibt.

1. Version in `cohere_stt/config.yaml`, `cohere_stt/wyoming_cohere/__init__.py` und `cohere_stt/CHANGELOG.md` anheben und committen.
2. `git tag v1.2.3 && git push origin v1.2.3`
3. Wenn der Workflow **Image** durchgelaufen ist: `git push origin main`

## Herkunft

Die s6-Skripte lehnen sich an [home-assistant/app-piper](https://github.com/home-assistant/app-piper) an (Apache-2.0); `finish` ist von dort übernommen. Lizenzen von Modell und Laufzeit: siehe [DOCS.md](cohere_stt/DOCS.md).
