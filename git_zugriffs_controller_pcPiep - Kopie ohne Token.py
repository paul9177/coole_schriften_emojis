# Build-Befehl für PyInstaller:
# pyinstaller --onefile '.\check_git_devices.py'

import os
import time
from pathlib import Path
import requests
import winsound  # Eingebautes Windows-Modul für Pieptöne

# sonst nur monitoring mail postfach
print("Genau, für normale Git-Aktionen über die Kommandozeile (Push, Pull, Clone) nutzt man auf dem eigenen PC meist einen SSH-Schlüssel – und sobald jemand einen weiteren SSH-Schlüssel hinzufügt, schlägt dein erstes Skript sofort Alarm.")

# --- GITHUB EINSTELLUNGEN ---
GITHUB_TOKEN = "HIER_DEIN_NEU_GENERIERTES_TOKEN_EINTRAGEN"

REPO_OWNER = "paul9177"
REPO_NAME = "tooools_ui_assets_funktionen"
BRANCH = "main"

# Dauerhafter Cache-Ordner unter Windows (%LOCALAPPDATA%\ToooolsCache)
CACHE_DIR = Path(os.getenv("LOCALAPPDATA", os.path.expanduser("~"))) / "ToooolsCache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def alarm_piep():
    """Gibt unter Windows drei deutliche Warntöne aus."""
    for _ in range(3):
        winsound.Beep(1000, 300)  # 1000 Hz Tonhöhe für 300 Millisekunden
        time.sleep(0.1)


def pruefe_git_geraete():
    """Fragt das verknüpfte Konto sowie alle hinterlegten SSH-Schlüssel (Computer) ab."""
    host = ".".join(["api", "github", "com"])

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    # 1. Konto-Verbindung prüfen
    try:
        user_res = requests.get(f"https://{host}/user", headers=headers, timeout=5)
        if user_res.status_code == 200:
            user_data = user_res.json()
            print(f"Angemeldetes Konto: {user_data.get('login')} ({user_data.get('name') or 'Kein Name'})")
        else:
            print(f"Konto-Abfrage -> Status: {user_res.status_code}")
    except requests.RequestException as e:
        print(f"Netzwerkfehler bei Konto-Abfrage: {e}")

    print("-" * 50)

    # 2. Hinterlegte SSH-Schlüssel (Computer) abfragen
    keys_url = f"https://{host}/user/keys"
    try:
        response = requests.get(keys_url, headers=headers, timeout=5)
        print(f"Abfrage verbundene Computer -> Status: {response.status_code}\n")

        if response.status_code == 200:
            keys = response.json()
            anzahl = len(keys)

            if anzahl == 0:
                print("OK: Keine SSH-Schlüssel (Computer) hinterlegt.")
                return

            # Warnung + Piepton, sobald mehr als 1 Rechner gefunden wird
            if anzahl > 1:
                print("!" * 55)
                print(f"⚠️ WARNUNG: Es sind {anzahl} Rechner (SSH-Schlüssel) angemeldet!")
                print("!" * 55 + "\n")
                alarm_piep()
            else:
                print("Info: Genau 1 Rechner (SSH-Schlüssel) hinterlegt.\n")

            for key in keys:
                print(f"- Name:            {key.get('title')}")
                print(f"  ID:              {key.get('id')}")
                print(f"  Erstellt am:     {key.get('created_at')}")
                print(f"  Zuletzt genutzt: {key.get('last_used') or 'Nie / Unbekannt'}\n")

        elif response.status_code == 403:
            print("Fehler 403: Dem Token fehlt unter 'Account' das Recht 'Git SSH keys' (Read-only).")
        elif response.status_code == 401:
            print("Fehler 401: Token ungültig oder abgelaufen.")
        else:
            print(f"Fehler: {response.status_code} - {response.text}")

    except requests.RequestException as e:
        print(f"Netzwerkfehler bei SSH-Abfrage: {e}")


if __name__ == '__main__':
    pruefe_git_geraete()
    input("\nDrücke Enter zum Beenden...")
