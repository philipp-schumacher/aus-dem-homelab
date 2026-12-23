#!/usr/bin/env bash
# Ein Bild von Codex erzeugen lassen, über die normale Anmeldung.
#
#   ./bild.sh roboter.png "Zwei kleine Roboter prüfen ein Blatt mit der Lupe. Flache Illustration, kein Text im Bild."
#   ./bild.sh variante.png "Gleiche Szene, aber bei Nacht." roboter.png      (mit Vorlage)
#
# Rückgabe: 0 Bild liegt am Ziel · 2 Aufruf falsch · 4 kein Bild entstanden · sonst Fehler von Codex
set -euo pipefail

ZIEL="${1:-}"; BESCHREIBUNG="${2:-}"; VORLAGE="${3:-}"
[ -n "$ZIEL" ] && [ -n "$BESCHREIBUNG" ] || { echo "Aufruf: $0 ziel.png \"Beschreibung\" [vorlage.png]" >&2; exit 2; }
[ ! -e "$ZIEL" ] || { echo "$ZIEL gibt es schon, wird nicht überschrieben." >&2; exit 2; }
[ -z "$VORLAGE" ] || [ -f "$VORLAGE" ] || { echo "Vorlage $VORLAGE nicht gefunden." >&2; exit 2; }
ZIEL="$(realpath -m -- "$ZIEL")"; [ -z "$VORLAGE" ] || VORLAGE="$(realpath -- "$VORLAGE")"
PATH="$PATH:$HOME/.local/bin:$HOME/.npm-global/bin"
command -v codex >/dev/null || { echo "«codex» ist nicht installiert oder nicht im PATH." >&2; exit 2; }

ABLAGE="${CODEX_HOME:-$HOME/.codex}/generated_images"   # hier legt Codex erzeugte Bilder ab
ORDNER="$(mktemp -d)"; trap 'rm -rf -- "$ORDNER"' EXIT
cd "$ORDNER"                                              # Codex startet nicht in deinem Projekt
exec 9> "/tmp/bild-$(id -u).lock"; flock 9                # nacheinander, sonst sind die Bilder nicht zuzuordnen
touch marke
printf '$imagegen Erzeuge genau ein Bild: %s' "$BESCHREIBUNG" |
  timeout "${ZEITLIMIT:-600}" codex exec --sandbox read-only --skip-git-repo-check - ${VORLAGE:+--image "$VORLAGE"} >&2

BILD=""
[ ! -d "$ABLAGE" ] || BILD="$(find "$ABLAGE" -type f -newer marke -name '*.png' -printf '%T@ %p\n' | sort -n | tail -1 | cut -d' ' -f2-)"
[ -n "$BILD" ] || { echo "Codex hat kein Bild abgelegt." >&2; exit 4; }
cp -- "$BILD" "$ZIEL" && echo "$ZIEL"
