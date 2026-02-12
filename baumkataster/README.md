# Baumkataster-Fachverfahren – Stadt Herten

Digitales Fachverfahren zur Umsetzung der Baumschutzsatzung der Stadt Herten als Web-Anwendung.

## Technischer Stack

- **Backend:** Python 3 mit Flask
- **Datenbank:** SQLite
- **Frontend:** HTML5 mit Bootstrap 5 (CDN), Bootstrap Icons
- **Authentifizierung:** Simulierte bundID-Integration

## Installation & Start

```bash
# Abhängigkeiten installieren
pip install flask

# Anwendung starten
cd baumkataster
python app.py
```

Die Anwendung ist dann unter **http://localhost:5000** erreichbar.

Beim ersten Start werden automatisch die Datenbanktabellen angelegt und Beispieldaten generiert (26 Bäume, 8 Anträge).

## Demo-Benutzer

| Rolle | Name | bundID-Pseudonym |
|-------|------|-----------------|
| Bürger | Max Mustermann | DE-BID-2024-MUSTER-001 |
| Bürger | Erika Beispiel | DE-BID-2024-BEISPIEL-002 |
| Sachbearbeiter | Sabine Grünwald | DE-BID-2024-AMT-UMWELT-001 |

## Funktionsumfang

### Öffentlich (ohne Login)
- Informationen zur Baumschutzsatzung
- Schutzstatus-Prüftool (Baumart + Stammumfang)

### Bürger (nach bundID-Login)
- Eigene Bäume im Kataster einsehen und registrieren
- Fäll-/Rückschnitt-/Wurzelschnittanträge stellen
- Antragsstatus verfolgen

### Sachbearbeiter (Umweltamt)
- Dashboard mit Statistik-Kacheln
- Alle Bäume verwalten (anlegen, bearbeiten)
- Pflegetermine eintragen
- Anträge prüfen und entscheiden

## Baumschutzsatzung – Kernregeln

- **Laubbäume:** geschützt ab 80 cm Stammumfang (1 m Höhe)
- **Nadelbäume:** geschützt ab 100 cm Stammumfang (1 m Höhe)
- **Obstbäume:** nicht geschützt (Ausnahmen: Walnuss, Esskastanie, Maulbeere)

## Projektstruktur

```
baumkataster/
├── app.py                  # Flask-App, Routen
├── database.py             # SQLite-Setup, DB-Funktionen
├── models.py               # Datenklassen, Demo-User
├── baumschutz_regeln.py    # Hertener Baumschutzsatzung als Code
├── seed_data.py            # Beispieldaten-Generator
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── dashboard_buerger.html
│   ├── dashboard_sachbearbeiter.html
│   ├── baum_detail.html
│   ├── baum_form.html
│   ├── antrag_form.html
│   ├── antrag_detail.html
│   └── error.html
├── static/
│   └── style.css
└── data/
    └── baumkataster.db     # SQLite-Datenbank (auto-generiert)
```

## Hinweis

Dies ist eine Demo-Anwendung. Die bundID-Integration ist simuliert. Keine rechtsverbindlichen Auskünfte.
