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

## Geschwindigkeit

Gemessen auf einem Raspberry Pi 5 (8 GB, offizielles Gehäuse, einige leichte Apps nebenher) mit Version 1.0.0, 4 Threads und 15 Aufnahmen aus dem Alltag:

| | Rechenzeit | Tempo gegenüber Echtzeit |
|---|---|---|
| Typische Aufnahme (Median) | 0,77 s | 5,3-fach |
| Kurze Befehle | 0,43 bis 0,61 s | rund 5-fach |
| Längste Rechenzeit | 1,39 s für 6,5 s Audio | 4,7-fach |

Die Rechenzeit hängt vor allem davon ab, wie viel gesprochen wird. Stille am Anfang und Ende kostet kaum etwas. Eigene Werte zeigt das Protokoll zu jeder Aufnahme, den erkannten Text nur mit **Ausführliches Protokoll**.

## Speicher

Die App belegt im Betrieb bis zu rund 1 GB RAM.

## Lizenz

Modell: Cohere Labs, Apache-2.0, als GGUF von [ggml-org](https://huggingface.co/ggml-org/cohere-transcribe-2.0-nano-GGUF). Laufzeit: [llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT). Sprachfilter: [Silero VAD](https://github.com/snakers4/silero-vad) (MIT). Alles wird beim Bauen des Images in einer festgelegten Version geladen und per Prüfsumme kontrolliert.
