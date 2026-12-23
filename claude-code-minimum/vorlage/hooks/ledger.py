#!/usr/bin/env python3
"""Stop-Hook: hängt nach jeder Antwort eine Zeile ans Ledger an (ledger/JJJJ-MM.md).

Festgehalten wird die erste Zeile der Antwort, höchstens 200 Zeichen, mit einem Schlagwort davor.
"""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# Schlagworte: Das erste passende Muster gewinnt, darum steht das Wichtigste oben. Hier anpassen und ergänzen.
SCHLAGWORTE = [
    ("ENTSCHEID",  r"entschieden|entscheid|beschlossen|wir nehmen|verworfen"),
    ("FEHLER",     r"fehler|fehlgeschlagen|gescheitert|ursache|defekt|ausfall"),
    ("SICHERHEIT", r"sicherheit|firewall|zertifikat|berechtigung|zugriff"),
    ("BACKUP",     r"backup|sicherung|wiederherstell|zurückgespielt"),
    ("DIENST",     r"dienst|container|docker|server|neu gestartet|update"),
    ("GIT",        r"commit|gepusht|branch|merge"),
    ("DOKU",       r"lage nachgeführt|notiert|dokumentiert|anleitung"),
]

# Bremse, keine Garantie: Was nach Zugangsdaten aussieht, kommt nicht ins Ledger.
GEHEIM = [
    r"(?i)(?:passwor[dt]|passwd|kennwort|_pass|pwd|token|secret|key)\w*\W{0,3}[:=]\s*\S",  # name = wert
    r"(?i)(?:passwor[dt]|kennwort|passphrase|token|secret|schlüssel|key)\b.{0,40}\b(?:ist|lautet|heisst|is)\b",  # im Satz
    r"(?i)bearer\s+\S{8,}|eyJ[\w-]{10,}\.|://[^/\s:@]*:[^@\s]+@",                         # Bearer, JWT, URL
    r"\b(?:gh[pousr]_|github_pat_|sk-|xox[abp]-|AKIA)[\w-]{8,}",              # bekannte Token-Anfänge
    r"\b(?=\w*\d)(?=\w*[A-Za-z])\w{32,}\b",                                    # lange Zeichenketten
]


def main():
    daten = json.load(sys.stdin)
    text = (daten.get("last_assistant_message") or "").strip()
    if not text:
        return
    zeile = text.splitlines()[0]
    if any(re.search(muster, zeile) for muster in GEHEIM):
        zeile = "(Zeile ausgelassen: sieht nach Zugangsdaten aus)"
    wort = next((w for w, muster in SCHLAGWORTE if re.search(muster, zeile, re.I)), "NOTIZ")
    jetzt = datetime.now()
    ordner = Path(os.environ["CLAUDE_PROJECT_DIR"]) / "ledger"
    ordner.mkdir(exist_ok=True)
    with open(ordner / f"{jetzt:%Y-%m}.md", "a", encoding="utf-8") as f:
        f.write(f"- {jetzt:%Y-%m-%d %H:%M} [{daten.get('session_id', '?')[:7]}] #{wort} {zeile[:200]}\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # nie die Arbeit stören, aber sichtbar bleiben
        print(f"ledger.py: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)      # 1 = Hinweis, hält Claude nicht auf
