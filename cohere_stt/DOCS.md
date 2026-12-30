# Cohere STT

Lokale Spracherkennung mit [Cohere Transcribe 2 Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) über das Wyoming-Protokoll. Läuft nur auf der CPU, auf `amd64` und `aarch64`, und braucht nach der Installation kein Internet. Das Modell versteht 14 Sprachen, gedacht und getestet ist die App für Deutsch.

## Einrichten

1. App starten.
2. Unter **Einstellungen → Geräte & Dienste** den gefundenen Eintrag **Wyoming Protocol** hinzufügen.
3. Unter **Einstellungen → Sprachassistenten** beim Assistenten **Cohere STT** als Spracherkennung wählen.

Wird nichts gefunden: In den Netzwerkeinstellungen der App Port 10300 freigeben und die Integration „Wyoming Protocol“ mit der IP-Adresse von Home Assistant und diesem Port von Hand anlegen.

## Wortkorrekturen

Das Modell nimmt keine Wortlisten oder Hinweise an. Wörter, die es immer wieder gleich falsch schreibt, lassen sich nachträglich ersetzen, je Eintrag als `falsch=richtig`. Ersetzt werden nur ganze Wörter.

## „Kein Text erkannt“

Ein Sprachfilter (Silero VAD) prüft jede Aufnahme, bevor das Modell sie bekommt, denn bei Stille würde es Text erfinden. Im Protokoll steht dann `keine Sprache erkannt`. Passiert das bei leiser Sprache, die **Schwelle des Sprachfilters** etwas senken.

## Speicher und Geschwindigkeit

Die App belegt im Betrieb bis zu rund 1 GB RAM. Das Protokoll zeigt zu jeder Aufnahme die Rechenzeit, den Text nur mit **Ausführliches Protokoll**.

## Lizenz

Modell: Cohere Labs, Apache-2.0, als GGUF von [ggml-org](https://huggingface.co/ggml-org/cohere-transcribe-2.0-nano-GGUF). Laufzeit: [llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT). Sprachfilter: [Silero VAD](https://github.com/snakers4/silero-vad) (MIT). Alles wird beim Bauen des Images in einer festgelegten Version geladen und per Prüfsumme kontrolliert.
