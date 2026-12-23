# Claude Code mit Gedächtnis: das Minimum

Ein Ordner, ein privates Git-Repo, ein paar Markdown-Dateien. Damit weiss dein Agent morgen noch, was ihr heute
entschieden habt, und du kannst jeden gesicherten Stand nachlesen und zurückholen.

[![Video ansehen](gedaechtnis.jpg)](https://cdn.jsdelivr.net/gh/philipp-schumacher/aus-dem-homelab@main/claude-code-minimum/gedaechtnis.mp4)<br>
▶ [Video ansehen](https://cdn.jsdelivr.net/gh/philipp-schumacher/aus-dem-homelab@main/claude-code-minimum/gedaechtnis.mp4) (33 Sekunden)

**Am einfachsten:** Gib diese Seite deinem Claude Code und sag:
> Lies das mit mir durch, Abschnitt für Abschnitt, und frag mich bei jeder Entscheidung.

## Was wohin gehört

| Datei | Frage, die sie beantwortet | Wer schreibt | Beim Start geladen |
|---|---|---|---|
| `CLAUDE.md` | Was gilt immer? | du, bewusst | ja |
| `LAGE.md` | Wo stehen wir, was ist der nächste Schritt? | Claude, du liest mit | ja, über `@LAGE.md` in `CLAUDE.md` |
| `memory/` | Was haben wir gelernt? | Claude | nur der Index `MEMORY.md` |
| `ledger/` | Was ist wann passiert? | ein Hook, nach jeder Antwort | nein, nur zum Nachschlagen |

Der Unterschied ist wichtig: Regeln sind kurz und stabil, das Lagebild wird überschrieben, das Gedächtnis wächst
langsam, das Ledger wächst immer. Wer alles in eine Datei schreibt, füttert den Agenten bei jedem Start mit Ballast.

## Das Gedächtnis: was wir gelernt haben

Im Index `memory/MEMORY.md` steht eine Zeile, die Claude bei jedem Start liest:

```markdown
- [Backup erst nach Rückspielprobe](backup-rueckspielprobe.md): «Backup läuft» heisst nicht, dass es brauchbar ist
```

Die Details stehen in der verlinkten Datei. Claude öffnet sie erst, wenn das Thema drankommt:

```markdown
Ein Backup gilt erst als vorhanden, wenn eine Datei daraus zurückgespielt und geöffnet wurde.

**Warum:** Der Job meldete wochenlang «erfolgreich», gesichert war ein leerer Ordner.
**Anwenden:** nach jedem neuen Backup-Job und nach jeder Änderung am Pfad.
```

Und so wirkt es, in einer neuen Session ausprobiert:

> **Frage:** Ich habe gestern einen neuen Backup-Job für die Fotos eingerichtet, er meldet erfolgreich. Kann ich das Thema abhaken?
>
> **Claude:** Noch nicht. Nach deiner eigenen Regel gilt ein Backup erst als vorhanden, wenn du eine Datei daraus
> zurückgespielt und geöffnet hast.

Das «Warum» ist der wichtigste Teil: Damit erkennt Claude auch einen ähnlichen Fall. In der [Vorlage](vorlage/memory/) liegen
drei erfundene Beispiele: eine Vorliebe, eine Lehre aus einem Fehler und ein Entscheid. Gut hineinpassen Dinge, die du sonst zweimal
erklären würdest. Was schon im Code oder in der Lage steht, gehört nicht hinein.

Jede Datei trägt oben eine Art und ein paar Stichworte, damit man sie später wiederfindet:

| Art | Beispiel |
|---|---|
| Vorliebe | Antworten kurz, Ergebnis zuerst |
| Lehre aus einem Fehler | Backup gilt erst nach der Rückspielprobe |
| Entscheid | Git statt Wiki, mit Grund und verworfener Alternative |
| Fundstelle | Wo die Anleitung zum Router liegt |

Halte den Index kurz: Geladen werden höchstens 200 Zeilen oder 25 KB. Veraltetes löschen, Doppeltes zusammenlegen.

## Das Ledger: was wann passiert ist

Das Ledger ist das Protokoll. Niemand muss daran denken: Ein [Hook](vorlage/hooks/ledger.py) hängt nach jeder Antwort eine
Zeile an, pro Monat eine Datei. Sie enthält Zeit, Session, Schlagwort und die erste Zeile der Antwort:

```markdown
- 2026-12-21 20:14 [3f9a1c2] #DIENST Der Fotodienst läuft auf der neuen Version, der Container ist neu gestartet.
- 2026-12-21 20:31 [3f9a1c2] #FEHLER Ursache gefunden: Der Backup-Job sicherte einen leeren Ordner.
- 2026-12-22 08:05 [b71e04d] #ENTSCHEID Entschieden: Ein Backup gilt erst nach der Rückspielprobe.
```

**Schlagworte vergibt der Hook selbst**, anhand von Suchwörtern in dieser Zeile. Vorbereitet sind `ENTSCHEID`, `FEHLER`,
`SICHERHEIT`, `BACKUP`, `DIENST`, `GIT` und `DOKU`, alles andere heisst `NOTIZ`. Die Liste steht oben im Hook, dort passt du sie
an deine Themen an. Das ist eine einfache Wortsuche und liegt manchmal daneben, zum Wiederfinden reicht es.

**Nachschlagen**, im Terminal oder indem du Claude fragst («Wann hatten wir zuletzt ein Problem mit dem Backup?»):

```bash
grep '#ENTSCHEID' ledger/*.md              # alle Entscheide
grep '#FEHLER' ledger/2026-12.md | tail    # die letzten Fehler im Dezember
```

**Vom Ledger ins Gedächtnis:** Das Ledger wird nie beim Start geladen, es würde den Agenten nur belasten. Wertvoll wird es,
wenn du einmal pro Woche daraus lernst:

> Lies das Ledger der letzten sieben Tage. Was davon war ein Fehler, den wir nicht wiederholen wollen, oder ein Entscheid, der
> noch nicht in memory/ steht? Schlag mir höchstens drei Einträge vor.

So hängen die Teile zusammen: Das Ledger hält alles fest, das Gedächtnis nur das Wichtige, die Lage den Stand von heute, und was
sich dauerhaft bewährt, wird zur Regel in `CLAUDE.md`.

## Einrichten

Du brauchst Linux oder macOS mit `git` und `python3`, dazu ein Claude-Konto mit bezahltem Abo oder API-Guthaben.

1. **Claude Code installieren:** siehe [offizielle Kurzanleitung](https://code.claude.com/docs/en/quickstart).
2. **Leeres privates Repo anlegen**, auf GitHub oder selbst gehostet (Gitea, Forgejo). Der Rest ist identisch.
3. **Vorlage holen und hineinkopieren.** Die Adresse deines Repos einsetzen; der Ordner heisst hier `~/mein-agent`:
   ```bash
   git clone https://github.com/philipp-schumacher/aus-dem-homelab.git ~/aus-dem-homelab
   git clone <Adresse deines privaten Repos> ~/mein-agent
   cp -R ~/aus-dem-homelab/claude-code-minimum/vorlage/. ~/mein-agent/
   cd ~/mein-agent
   ```
   Der Punkt am Ende von `vorlage/.` ist wichtig: Ohne ihn fehlen leicht die versteckten Dateien `.claude/` und `.gitignore`.
4. **Gedächtnis ins Repo legen:** die Datei `.claude/settings.local.json` anlegen, mit deinem Pfad:
   ```json
   { "autoMemoryDirectory": "~/mein-agent/memory" }
   ```
   Der Pfad muss absolut sein oder mit `~/` beginnen. Die Datei gilt nur auf diesem Rechner und bleibt aus dem Repo.
5. **Vorlage füllen lassen.** Im Ordner `claude` starten, dem Ordner vertrauen und sagen:
   > Lies CLAUDE.md, LAGE.md und memory/. Stell mir der Reihe nach höchstens acht Fragen zu Aufgabe, Umgebung, Vorlieben
   > und Freigaben. Ersetze dann die Platzhalter und Beispiele durch meine Antworten und zeig mir das Ergebnis.

   Lies danach `CLAUDE.md` selbst durch. Der wichtigste Teil ist, was der Agent ohne Rückfrage darf. Das ist eine Anweisung, keine
   Sperre. Für `git push` und `rm` fragt Claude Code dank `.claude/settings.json` zusätzlich nach, aber nur in der
   üblichen Schreibweise. Was wirklich nie passieren darf, löst du über Rechte: ein eigener Benutzer, eingeschränkte Tokens.
6. **Prüfen**, drei kurze Kontrollen:
   - `/memory` zeigt `CLAUDE.md` und `LAGE.md`, und das automatische Gedächtnis ist eingeschaltet.
   - Nach der ersten Antwort gibt es eine Datei unter `ledger/`.
   - Sag «Merk dir: Termine immer mit Wochentag nennen». Danach liegt eine neue Datei in `memory/`.
7. **Zum ersten Mal sichern**, im Terminal:
   ```bash
   git add -A && git status      # .claude/settings.local.json darf hier nicht auftauchen
   git commit -m "Grundstruktur" && git push -u origin HEAD
   ```

Sag am Ende eines Arbeitstags «Lage nachführen und committen», dann startet die nächste
Session mit dem Stand von gestern. Die letzte Ledger-Zeile entsteht erst nach dem Commit und kommt beim nächsten Mal mit.

## Zugangsdaten

- Nie ins Repo, auch nicht in ein privates. Ein privates Repo auf GitHub liegt immer noch bei einem Anbieter.
- Eine Datei ausserhalb des Repos, nur für dich lesbar (`chmod 600`), oder ein Passwort-Manager mit Kommandozeile.
- Kein `export $(grep … | xargs)` und kein blindes `source`: Das erste zerlegt Werte mit Leerzeichen, das zweite
  führt den Rest als Befehl aus, und dann steht das Passwort in einer Fehlermeldung.
- Das Ledger lässt Zeilen aus, die nach Zugangsdaten aussehen. Das ist eine Bremse, keine Garantie. Vor dem
  Commit kurz hineinschauen (`git diff`): Was einmal committet ist, bleibt in der Versionsgeschichte.

## Obsidian und Git

Das eine schliesst das andere nicht aus: Obsidian ist ein Editor über einem Ordner mit Markdown-Dateien, Git ist die Versionsgeschichte dieses
Ordners. Wer gern stöbert und verknüpft, öffnet das Repo einfach zusätzlich in Obsidian.
