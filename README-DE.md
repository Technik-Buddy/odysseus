# Odysseus – German Language Support

[English](README-EN.md) · [Änderungen](CHANGELOG-DE.md) · [Roadmap](ROADMAP-DE.md) · [Mitwirken](CONTRIBUTING-DE.md) · [Datenschutz](PRIVACY-DE.md)

Community-Erweiterung für deutschsprachige Agent-Anfragen in [Odysseus](https://github.com/odysseus-dev/odysseus). Kein offizieller Release des Originalprojekts und keine vollständige Übersetzung der Benutzeroberfläche.

## Version und Umfang

- Erweiterung: `technikbuddy-de-v1.2` (experimentell).
- Upstream-Basis: `e3d13f40dadc60c6f717389b26ab9a6de9914919` (`dev`).
- Erweiterungscommit: `dc34dcb1207ff1aa78d7dab9044c8a1426c82c09`.
- Lizenz: [AGPL-3.0](LICENSE); ursprüngliche Copyright- und Lizenzhinweise bleiben erhalten.

| Anfrage | Stand in V1.2 |
| --- | --- |
| `Zeige mir meine fünf neuesten E-Mails.` | Lesevertrag und Parameter-Regressionstests; numerische Anfrage im Agent getestet |
| `Zeige meine ungelesenen E-Mails.` | Lesevertrag und Parameter-Regressionstests; Agent-Test erfolgreich berichtet |
| `Letzte E-Mail von ExampleVendor.` | Begrenzte Freitextsuche im Posteingang; keine garantierte reine Absendersuche |
| `Zeige meine E-Mail-Konten.` | Lesevertrag getestet; Ergebnisdarstellung noch offen |
| Kalender, Aufgaben, Notizen, Dokumente, Kontakte, Skills und Erinnerungen anzeigen | Eng gefasste Leseverträge getestet; vollständige Laufzeitvalidierung offen |
| Relative Termine, freie Webrecherche, Dateien im Arbeitsbereich | Noch nicht vollständig unterstützt |
| Schreiboperationen, mehrsprachige Embeddings, UI-Übersetzung | Nicht Bestandteil von V1.2 |

Die Tests prüfen Verträge und Berechtigungen ohne echte Konten. Agent-Antworten allein belegen keinen neuen Live-Abruf. Die Erweiterung ersetzt keine Sicherheitsprüfung der gesamten Anwendung.

## Neuinstallation (separater Testordner)

Voraussetzungen: Git, Docker Engine bzw. Docker Desktop mit Compose v2; ausreichend Speicher für einen lokalen Build. Siehe [Upstream-Setup](website/setup.md).

Linux/macOS (Bash):

```bash
git clone --branch technikbuddy-de-v1.2 --single-branch https://github.com/Technik-Buddy/odysseus.git odysseus-german
cd odysseus-german
export ODYSSEUS_IMAGE=odysseus-german:v1.2
docker compose build odysseus
cp .env.example .env
docker compose pull chromadb searxng ntfy
docker compose up -d --no-build --pull never
```

Windows (PowerShell):

```powershell
git clone --branch technikbuddy-de-v1.2 --single-branch https://github.com/Technik-Buddy/odysseus.git odysseus-german
Set-Location odysseus-german
$env:ODYSSEUS_IMAGE = 'odysseus-german:v1.2'
docker compose build odysseus
Copy-Item .env.example .env
docker compose pull chromadb searxng ntfy
docker compose up -d --no-build --pull never
```

Führe den Build im frischen Checkout **vor** dem Erstellen der privaten Konfiguration aus. Der lokale Image-Name verhindert eine Verwechslung mit dem offiziellen Registry-Image. Für spätere Compose-Befehle denselben Image-Namen verwenden (oder lokal in `.env` setzen). Kein `docker compose pull odysseus` für dieses lokale Image. Keine vorhandene Installation überschreiben. Bei Parallelbetrieb andere Ports und eigene Datenverzeichnisse konfigurieren. Öffne standardmäßig `http://localhost:7011`. Das initiale Admin-Passwort kann in den Startlogs stehen; diese niemals veröffentlichen.

Modell und Mailkonto lokal einrichten. Für den ersten Test ein separates Konto mit synthetischen Nachrichten benutzen. Agent-Modus und Native Tool Calling (Tools: On) verwenden; Genehmigungen nicht deaktivieren. Externe Modellanbieter können Teile von Anfragen und Tool-Ergebnissen erhalten; siehe [Datenschutz](PRIVACY-DE.md).

## Testen

In einem Checkout der Erweiterung:

```bash
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
  --entrypoint python -w /app \
  --mount "type=bind,source=$PWD/tests/test_german_read_routing.py,target=/tmp/test_german_read_routing.py,readonly" \
  odysseus-german:v1.2 -c "import runpy; runpy.run_path('/tmp/test_german_read_routing.py', run_name='__main__')"
```

Unter PowerShell in einer Zeile ausführen und `$PWD` bei Bedarf durch den absoluten Checkout-Pfad ersetzen. Für die neueste Entwicklung den Branch `technikbuddy/german-support` verwenden, ein eigenes Image bauen und denselben Test ausführen. Die übrigen Upstream-Tests sind in [CONTRIBUTING.md](CONTRIBUTING.md) beschrieben.

## Hilfe und Beiträge

Beispiele und Testdaten müssen synthetisch sein. Keine produktiven Logs, Screenshots, Mailinhalte, Schlüssel oder Konfigurationsdateien anhängen. Details in [CONTRIBUTING-DE.md](CONTRIBUTING-DE.md) und [SECURITY.md](SECURITY.md).
