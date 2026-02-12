"""
Baumschutzsatzung der Stadt Herten - als Code implementiert.

Grundlage: Baumschutzsatzung der Stadt Herten
Kernregeln:
- Laubbäume mit Stammumfang >= 80cm (gemessen in 1m Höhe) sind geschützt
- Nadelbäume mit Stammumfang >= 100cm (gemessen in 1m Höhe) sind geschützt
- Obstbäume sind NICHT geschützt (Ausnahme: Walnuss, Esskastanie, Maulbeere)
- Mehrstämmige Bäume: mindestens ein Stamm muss Grenzwert erreichen
"""

from datetime import datetime, timedelta

# Geschützte Obstbaumsorten (Ausnahmen von der Obstbaum-Regel)
GESCHUETZTE_OBSTBAEUME = {"Walnuss", "Esskastanie", "Maulbeere"}

# Grenzwerte für Stammumfang in cm
GRENZWERT_LAUBBAUM = 80
GRENZWERT_NADELBAUM = 100

# Genehmigungspflichtige Maßnahmen
GENEHMIGUNGSPFLICHTIG = [
    "Fällung",
    "Rückschnitt >25%",
    "Wurzelschnitt",
]

# Ausnahmen (keine Genehmigung erforderlich)
AUSNAHMEN = [
    {"titel": "Gefahr in Verzug", "beschreibung": "Sofortige Meldepflicht nachträglich innerhalb von 3 Werktagen."},
    {"titel": "Verkehrssicherungsmaßnahmen", "beschreibung": "Bei akuter Gefahr für die öffentliche Sicherheit."},
    {"titel": "Krankheit/Schädlinge", "beschreibung": "Nachweis durch anerkannten Sachverständigen erforderlich."},
]

# Bekannte Baumarten und ihre Kategorien
BAUMARTEN = {
    "Laubbaum": [
        "Eiche", "Buche", "Birke", "Linde", "Ahorn", "Esche", "Ulme",
        "Platane", "Kastanie (Rosskastanie)", "Pappel", "Weide", "Erle",
        "Hainbuche", "Robinie",
    ],
    "Nadelbaum": [
        "Fichte", "Kiefer", "Tanne", "Lärche", "Douglasie", "Zeder",
        "Eibe", "Thuja", "Zypresse",
    ],
    "Obstbaum": [
        "Apfelbaum", "Birnbaum", "Kirschbaum", "Pflaumenbaum", "Zwetschgenbaum",
        "Walnuss", "Esskastanie", "Maulbeere", "Mirabelle", "Quitte",
    ],
}

# Zustandsstufen
ZUSTAENDE = ["Sehr gut", "Gut", "Ausreichend", "Schlecht", "Kritisch"]

# Antragstypen
ANTRAGSTYPEN = ["Fällung", "Rückschnitt >25%", "Wurzelschnitt"]

# Antragsstatus
ANTRAGSSTATUS = [
    "Eingereicht", "In Prüfung", "Gutachten erforderlich", "Genehmigt", "Abgelehnt"
]


def ist_geschuetzt(baumart: str, kategorie: str, stammumfang_cm: int) -> tuple:
    """
    Prüft ob ein Baum nach der Hertener Baumschutzsatzung geschützt ist.

    Args:
        baumart: Name der Baumart (z.B. "Eiche", "Fichte")
        kategorie: Kategorie des Baums ("Laubbaum", "Nadelbaum", "Obstbaum")
        stammumfang_cm: Stammumfang in cm, gemessen in 1m Höhe

    Returns:
        Tuple (ist_geschützt: bool, begründung: str)
    """
    # Obstbaum-Sonderregel
    if kategorie == "Obstbaum":
        if baumart in GESCHUETZTE_OBSTBAEUME:
            # Geschützte Obstbaumsorten unterliegen den Laubbaum-Regeln
            if stammumfang_cm >= GRENZWERT_LAUBBAUM:
                return (
                    True,
                    f"{baumart} ist als Sonderobstbaum geschützt. "
                    f"Stammumfang {stammumfang_cm} cm erreicht den Grenzwert von {GRENZWERT_LAUBBAUM} cm."
                )
            return (
                False,
                f"{baumart} ist zwar eine geschützte Obstbaumart, aber der Stammumfang "
                f"von {stammumfang_cm} cm unterschreitet den Grenzwert von {GRENZWERT_LAUBBAUM} cm."
            )
        return (
            False,
            f"Obstbäume der Sorte \"{baumart}\" sind nicht geschützt "
            f"(Ausnahmen: Walnuss, Esskastanie, Maulbeere)."
        )

    # Laubbaum
    if kategorie == "Laubbaum":
        if stammumfang_cm >= GRENZWERT_LAUBBAUM:
            return (
                True,
                f"Laubbaum ({baumart}) mit Stammumfang {stammumfang_cm} cm ist geschützt "
                f"(Grenzwert: {GRENZWERT_LAUBBAUM} cm, gemessen in 1 m Höhe)."
            )
        return (
            False,
            f"Laubbaum ({baumart}) mit Stammumfang {stammumfang_cm} cm ist nicht geschützt. "
            f"Der Grenzwert von {GRENZWERT_LAUBBAUM} cm wird nicht erreicht."
        )

    # Nadelbaum
    if kategorie == "Nadelbaum":
        if stammumfang_cm >= GRENZWERT_NADELBAUM:
            return (
                True,
                f"Nadelbaum ({baumart}) mit Stammumfang {stammumfang_cm} cm ist geschützt "
                f"(Grenzwert: {GRENZWERT_NADELBAUM} cm, gemessen in 1 m Höhe)."
            )
        return (
            False,
            f"Nadelbaum ({baumart}) mit Stammumfang {stammumfang_cm} cm ist nicht geschützt. "
            f"Der Grenzwert von {GRENZWERT_NADELBAUM} cm wird nicht erreicht."
        )

    return (False, f"Unbekannte Kategorie: {kategorie}")


def ist_genehmigungspflichtig(massnahme: str, baumart: str, kategorie: str,
                               stammumfang_cm: int) -> tuple:
    """
    Prüft ob eine Maßnahme genehmigungspflichtig ist.

    Returns:
        Tuple (genehmigungspflichtig: bool, begründung: str)
    """
    geschuetzt, grund = ist_geschuetzt(baumart, kategorie, stammumfang_cm)

    if not geschuetzt:
        return (
            False,
            f"Keine Genehmigung erforderlich. {grund}"
        )

    if massnahme in GENEHMIGUNGSPFLICHTIG:
        return (
            True,
            f"Die Maßnahme \"{massnahme}\" ist für diesen geschützten Baum genehmigungspflichtig. {grund}"
        )

    return (
        False,
        f"Die Maßnahme \"{massnahme}\" ist nicht genehmigungspflichtig."
    )


def berechne_naechsten_pflegetermin(pflanzjahr: int, letzter_termin_str: str = None) -> str:
    """
    Berechnet den nächsten Pflegetermin basierend auf dem Baumalter.

    Regeln:
    - Jungbaum (<10 Jahre): jährlich
    - Erwachsen (10-40 Jahre): alle 2-3 Jahre (30 Monate)
    - Alt (>40 Jahre): alle 2 Jahre

    Args:
        pflanzjahr: Jahr der Pflanzung
        letzter_termin_str: Letzter Pflegetermin als String (YYYY-MM-DD)

    Returns:
        Nächster Pflegetermin als String (YYYY-MM-DD)
    """
    if letzter_termin_str:
        try:
            letzter_termin = datetime.strptime(letzter_termin_str.split(" ")[0], "%Y-%m-%d")
        except (ValueError, AttributeError):
            letzter_termin = datetime.now()
    else:
        letzter_termin = datetime.now()

    alter = datetime.now().year - pflanzjahr

    if alter < 10:
        interval_tage = 365  # Jährlich
    elif alter < 40:
        interval_tage = 30 * 30  # Alle ~2,5 Jahre
    else:
        interval_tage = 730  # Alle 2 Jahre

    naechster = letzter_termin + timedelta(days=interval_tage)
    return naechster.strftime("%Y-%m-%d")


def pflege_dringlichkeit(naechster_pflegetermin_str: str) -> dict:
    """
    Berechnet die Dringlichkeit eines Pflegetermins.

    Returns:
        Dict mit 'tage_bis', 'dringlichkeit' ('überfällig', 'dringend', 'bald', 'ok'),
        und 'css_klasse' für Bootstrap-Styling
    """
    if not naechster_pflegetermin_str:
        return {"tage_bis": None, "dringlichkeit": "unbekannt", "css_klasse": "secondary"}

    try:
        naechster = datetime.strptime(naechster_pflegetermin_str.split(" ")[0], "%Y-%m-%d")
    except (ValueError, AttributeError):
        return {"tage_bis": None, "dringlichkeit": "unbekannt", "css_klasse": "secondary"}

    tage_bis = (naechster - datetime.now()).days

    if tage_bis < 0:
        return {"tage_bis": tage_bis, "dringlichkeit": "überfällig", "css_klasse": "danger"}
    elif tage_bis <= 30:
        return {"tage_bis": tage_bis, "dringlichkeit": "dringend", "css_klasse": "warning"}
    elif tage_bis <= 90:
        return {"tage_bis": tage_bis, "dringlichkeit": "bald", "css_klasse": "info"}
    else:
        return {"tage_bis": tage_bis, "dringlichkeit": "ok", "css_klasse": "success"}


def get_baumalter_kategorie(pflanzjahr: int) -> str:
    """Gibt die Alterskategorie eines Baums zurück."""
    alter = datetime.now().year - pflanzjahr
    if alter < 10:
        return f"Jungbaum ({alter} Jahre) – jährliche Pflege empfohlen"
    elif alter < 40:
        return f"Erwachsener Baum ({alter} Jahre) – Pflege alle 2-3 Jahre"
    else:
        return f"Altbaum ({alter} Jahre) – intensivere Pflege alle 2 Jahre empfohlen"
