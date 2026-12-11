<p align="center"><img src="web/icon-192.png" width="96" alt=""></p>
<h1 align="center">Kokon Musik</h1>
<p align="center">Eine Desktop-App für <a href="https://github.com/ACE-Music/ACE-Music-V1-Flash">ACE Music V1 Flash</a>: Song beschreiben, Lyrics dazu, und ihn hören, während er entsteht.<br>
Im Look von <a href="https://github.com/sebmue78/kokon-modal">Kokon Modal</a>.</p>

## Herunterladen

Unter [Releases](https://github.com/sebmue78/ACEMUSIC/releases/latest):

| System | Datei |
| --- | --- |
| macOS mit Apple Silicon (M1 bis M5) | `Kokon-Musik-macOS-AppleSilicon.dmg` |
| Windows 10/11 (x64) | `Kokon-Musik-Windows-x64.exe` |

Die App ist nicht von Apple oder Microsoft signiert.
**macOS:** DMG öffnen, die App in „Programme“ ziehen, dann beim ersten Start **Rechtsklick → Öffnen**. Hilft das nicht: `xattr -dr com.apple.quarantine "/Applications/Kokon Musik.app"`.
**Windows:** Bei „Der Computer wurde durch Windows geschützt“ auf „Weitere Informationen → Trotzdem ausführen“.

## Voraussetzung: ACE Music V1 Flash

Die App ist die Oberfläche, das Modell selbst kommt von ACE Music. Einmal installieren (etwa 13 GB, ab 8 GB GPU-Speicher):

```sh
curl -fsSL https://github.com/ACE-Music/ACE-Music-V1-Flash/releases/latest/download/install.sh | sh    # macOS, Linux
```
```powershell
irm https://github.com/ACE-Music/ACE-Music-V1-Flash/releases/latest/download/install.ps1 | iex         # Windows
```

Kokon Musik findet den Dienst von selbst (Ports 23765–23784) und startet ihn mit `acemusic service start`, wenn er noch nicht läuft. Liegt `acemusic` an einem ungewöhnlichen Ort, gib den Pfad in der Umgebungsvariable `ACEMUSIC_BIN` an. Ohne Dienst läuft die App im Demo-Modus mit einem synthetischen Klang.

## Was die App kann

- Beschreibung und Lyrics (zusammen höchstens 4096 Zeichen), mit Gesang oder instrumental
- Länge, Seed, bis zu 4 Varianten, Partitur (ABC) zuerst schreiben lassen
- Feinsteuerung: Tempo, Tonart, Takt, Musik-Temperatur, Top-k
- Hören, während der Song entsteht; Plan (Tempo, Tonart, Sprache) und Fortschritt im Kokon
- Pause, Fortsetzen, Stopp, „Neu ab hier“ (behält den Anfang und schreibt den Rest neu)
- Speichern als FLAC oder MP3, Bibliothek mit Suche, zufällige Beispiele aus den 200 eingebauten Prompts
- Einstellungen: Adresse des Dienstes, Durchläufe im Loop-Block (1–3), hell/dunkel

## Vom Handy aus (Android, iPhone)

Das Modell läuft auf dem Rechner, das Handy ist die Fernbedienung:

```sh
python app.py --lan        # oder: python server.py --lan
```

Dann am Handy im selben WLAN die angezeigte Adresse öffnen und „Zum Startbildschirm hinzufügen“. Es gibt kein Passwort, also nur in vertrauenswürdigen Netzen.

## Aus dem Quellcode

```sh
pip install -r requirements.txt
python app.py              # eigenes Fenster (pywebview); ohne pywebview öffnet sich der Browser
```

Ein Release entsteht unter Actions → Release → Run workflow mit einer Version wie `v0.2.0` (oder durch Pushen eines Tags `v*`): `.github/workflows/release.yml` baut die macOS- und die Windows-App mit PyInstaller und hängt sie an.

## Lizenz und Dank

GNU AGPL-3.0, wie Kokon Modal, aus dem Gestaltung, Zeichen und Icons stammen. Kokon Modal basiert auf [Kokon](https://github.com/GabrieleLozupone/kokon) von Gabriele Lozupone. Das Musikmodell ist [ACE Music V1 Flash](https://github.com/ACE-Music/ACE-Music-V1-Flash) (Code Apache-2.0, Gewichte unter der ACE Music v1 Flash Community License); es ist nicht Teil dieser App.
