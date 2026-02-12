"""Generiert Beispieldaten für das Baumkataster."""

import uuid
from datetime import datetime, timedelta
import random

from database import (
    init_db, baum_erstellen, genehmigung_erstellen, genehmigung_aktualisieren,
    get_db_connection
)
from baumschutz_regeln import berechne_naechsten_pflegetermin


def is_db_empty():
    """Prüft ob die Datenbank leer ist."""
    with get_db_connection() as conn:
        row = conn.execute("SELECT COUNT(*) as c FROM baeume").fetchone()
        return row["c"] == 0


def seed():
    """Füllt die Datenbank mit Beispieldaten."""
    if not is_db_empty():
        return

    # Hertener Straßen für realistische Adressen
    strassen = [
        "Ewaldstraße 12, 45699 Herten",
        "Kaiserstraße 45, 45699 Herten",
        "Kurt-Schumacher-Str. 2, 45699 Herten",
        "Resser Weg 88, 45699 Herten",
        "Im Schlosspark 1, 45699 Herten",
        "Feldstraße 23, 45699 Herten",
        "Gartenstraße 7, 45699 Herten",
        "Hertener Straße 56, 45699 Herten",
        "Langenbochumer Str. 14, 45699 Herten",
        "Josefstraße 33, 45699 Herten",
        "Am Katzenbusch 5, 45699 Herten",
        "Scherlebecker Str. 99, 45699 Herten",
        "Paschenbergstraße 8, 45699 Herten",
        "Vinckestraße 17, 45699 Herten",
        "Herner Straße 42, 45699 Herten",
        "Wilhelmstraße 61, 45699 Herten",
        "Jahnstraße 3, 45699 Herten",
        "Theodor-Heuss-Str. 15, 45699 Herten",
        "Westerholt, Am Dorfteich 4, 45699 Herten",
        "Disteln, Hauptstraße 78, 45699 Herten",
        "Süder Feldmark 10, 45699 Herten",
        "Am Stadion 22, 45699 Herten",
        "Konrad-Adenauer-Str. 30, 45699 Herten",
        "Beethovenstraße 9, 45699 Herten",
        "Mozartstraße 11, 45699 Herten",
    ]

    # Beispiel-Bäume: Mix aus geschützten und nicht geschützten
    baeume_daten = [
        # Geschützte Laubbäume (Stammumfang >= 80cm)
        ("Eiche", "Laubbaum", 150, 1960, "Sehr gut", "Naturdenkmal, besonders stattliches Exemplar"),
        ("Buche", "Laubbaum", 120, 1975, "Gut", "Rotbuche, prägende Erscheinung"),
        ("Linde", "Laubbaum", 95, 1985, "Gut", "Sommerlinde, Bienenweide"),
        ("Ahorn", "Laubbaum", 88, 1990, "Ausreichend", "Spitzahorn, leichter Pilzbefall"),
        ("Platane", "Laubbaum", 180, 1950, "Gut", "Imposanter Straßenbaum"),
        ("Kastanie (Rosskastanie)", "Laubbaum", 110, 1970, "Schlecht", "Miniermottenbefall"),
        ("Esche", "Laubbaum", 85, 1988, "Kritisch", "Verdacht auf Eschentriebsterben"),
        ("Ulme", "Laubbaum", 130, 1965, "Gut", "Seltene Feldulme"),
        ("Hainbuche", "Laubbaum", 82, 1992, "Sehr gut", ""),
        ("Robinie", "Laubbaum", 95, 1980, "Gut", "Scheinakazie"),

        # Nicht geschützte Laubbäume (Stammumfang < 80cm)
        ("Birke", "Laubbaum", 45, 2010, "Sehr gut", "Junge Hängebirke"),
        ("Weide", "Laubbaum", 60, 2005, "Gut", "Trauerweide am Gartenteich"),
        ("Erle", "Laubbaum", 35, 2015, "Sehr gut", "Schwarzerle, Neuanpflanzung"),
        ("Pappel", "Laubbaum", 70, 2000, "Ausreichend", "Säulenpappel"),

        # Geschützte Nadelbäume (Stammumfang >= 100cm)
        ("Fichte", "Nadelbaum", 120, 1972, "Gut", ""),
        ("Kiefer", "Nadelbaum", 105, 1978, "Ausreichend", "Waldkiefer"),
        ("Tanne", "Nadelbaum", 140, 1960, "Gut", "Nordmanntanne, Weihnachtsbaum-Klassiker"),
        ("Douglasie", "Nadelbaum", 110, 1975, "Sehr gut", ""),

        # Nicht geschützte Nadelbäume (Stammumfang < 100cm)
        ("Lärche", "Nadelbaum", 55, 2008, "Gut", "Europäische Lärche"),
        ("Eibe", "Nadelbaum", 40, 2012, "Sehr gut", "Giftig! Vorsicht bei Kindern"),
        ("Thuja", "Nadelbaum", 30, 2018, "Sehr gut", "Heckengehölz"),

        # Obstbäume (nicht geschützt)
        ("Apfelbaum", "Obstbaum", 65, 1998, "Gut", "Sorte: Boskop"),
        ("Kirschbaum", "Obstbaum", 50, 2005, "Gut", "Süßkirsche"),
        ("Birnbaum", "Obstbaum", 55, 2000, "Ausreichend", "Alte Sorte: Gute Luise"),

        # Geschützte Obstbäume (Ausnahmen)
        ("Walnuss", "Obstbaum", 95, 1982, "Gut", "Walnussbaum, reiche Ernte"),
        ("Esskastanie", "Obstbaum", 85, 1988, "Sehr gut", "Maronen im Herbst"),
    ]

    buerger_id = "usr-buerger-001"
    buerger2_id = "usr-buerger-002"
    sachbearbeiter_id = "usr-sachbearbeiter-001"

    baum_ids = []
    random.seed(42)

    for i, (baumart, kategorie, umfang, pflanzjahr, zustand, besonderheiten) in enumerate(baeume_daten):
        # Abwechselnd Eigentümer zuweisen
        if i < 10:
            eigentuemer = buerger_id
        elif i < 18:
            eigentuemer = buerger2_id
        else:
            eigentuemer = buerger_id

        # Zufälliger letzter Pflegetermin in den letzten 1-3 Jahren
        tage_zurueck = random.randint(180, 1095)
        letzter_pflege = (datetime.now() - timedelta(days=tage_zurueck)).strftime("%Y-%m-%d")
        naechster_pflege = berechne_naechsten_pflegetermin(pflanzjahr, letzter_pflege)

        baum_id = baum_erstellen(
            baumart=baumart,
            kategorie=kategorie,
            stammumfang_cm=umfang,
            standort_adresse=strassen[i % len(strassen)],
            eigentuemer_id=eigentuemer,
            pflanzjahr=pflanzjahr,
            zustand=zustand,
            standort_lat=51.5950 + random.uniform(-0.02, 0.02),
            standort_lng=7.1360 + random.uniform(-0.03, 0.03),
            letzter_pflegetermin=letzter_pflege,
            naechster_pflegetermin=naechster_pflege,
            besonderheiten=besonderheiten,
        )
        baum_ids.append(baum_id)

    # Beispiel-Genehmigungsanträge
    antraege = [
        # Eingereicht
        (baum_ids[3], buerger_id, "Fällung",
         "Der Ahorn zeigt deutliche Anzeichen von Pilzbefall. Mehrere große Äste sind bereits abgestorben. "
         "Bei starkem Wind besteht Gefahr durch herabfallende Äste. Ein Gutachter hat den Baum bereits "
         "begutachtet und empfiehlt die Fällung.",
         "Eingereicht"),

        # In Prüfung
        (baum_ids[5], buerger_id, "Fällung",
         "Die Rosskastanie ist stark vom Miniermottenbefall betroffen. Trotz mehrfacher Behandlung hat sich "
         "der Zustand weiter verschlechtert. Die Blätter fallen bereits im Sommer ab und der Baum stirbt "
         "erkennbar ab. Ersatzpflanzung ist geplant.",
         "In Prüfung"),

        # Gutachten erforderlich
        (baum_ids[6], buerger_id, "Fällung",
         "Verdacht auf Eschentriebsterben (Hymenoscyphus fraxineus). Der Baum zeigt welkes Laub, "
         "Rindennekrosen und abgestorbene Triebe. Bitte um zeitnahe Prüfung, da der Baum an einer "
         "stark frequentierten Straße steht.",
         "Gutachten erforderlich"),

        # Genehmigt
        (baum_ids[0], buerger_id, "Rückschnitt >25%",
         "Die große Eiche überragt das Dach meines Hauses erheblich. Bei Stürmen schlagen die Äste "
         "gegen das Dach und haben bereits Dachziegel beschädigt. Ein Rückschnitt der zum Haus "
         "gerichteten Krone ist dringend erforderlich.",
         "Genehmigt"),

        # Abgelehnt
        (baum_ids[1], buerger2_id, "Fällung",
         "Die Buche wirft sehr viel Laub in unseren Garten. Im Herbst ist der gesamte Rasen mit Laub "
         "bedeckt und die Dachrinnen verstopfen regelmäßig. Wir möchten den Baum fällen lassen.",
         "Abgelehnt"),

        # Weiterer Antrag - Eingereicht
        (baum_ids[7], buerger2_id, "Wurzelschnitt",
         "Die Wurzeln der Ulme haben die Gehwegplatten vor unserem Grundstück stark angehoben. "
         "Es besteht Stolpergefahr, besonders für ältere Mitbürger. Ein gezielter Wurzelschnitt "
         "im Bereich des Gehwegs wäre notwendig.",
         "Eingereicht"),

        # Rückschnitt - In Prüfung
        (baum_ids[4], buerger_id, "Rückschnitt >25%",
         "Die Platane vor unserem Haus ist so groß geworden, dass sie die Straßenbeleuchtung verdeckt. "
         "Die Nachbarn haben sich ebenfalls beschwert. Ein erheblicher Rückschnitt der Krone ist nötig, "
         "um die Verkehrssicherheit zu gewährleisten.",
         "In Prüfung"),

        # Fällung - Eingereicht
        (baum_ids[14], buerger2_id, "Fällung",
         "Die Fichte im Vorgarten ist durch den letzten Sturm stark beschädigt worden. Der Hauptstamm "
         "hat einen sichtbaren Riss und der Baum neigt sich zur Straße hin. Ein Baumsachverständiger "
         "hat eine akute Bruchgefahr festgestellt.",
         "Eingereicht"),
    ]

    for baum_id, antragsteller, typ, begruendung, status in antraege:
        gen_id = genehmigung_erstellen(
            baum_id=baum_id,
            antragsteller_id=antragsteller,
            antragstyp=typ,
            begruendung=begruendung,
        )

        if status != "Eingereicht":
            updates = {"status": status}

            if status == "Genehmigt":
                updates["sachbearbeiter_notiz"] = (
                    "Ortsbesichtigung durchgeführt. Schäden am Dach bestätigt. "
                    "Rückschnitt auf max. 30% der Krone genehmigt. "
                    "Maßnahme ist zwischen Oktober und Februar durchzuführen."
                )
                updates["entscheidungsdatum"] = (
                    datetime.now() - timedelta(days=14)
                ).strftime("%Y-%m-%d")

            elif status == "Abgelehnt":
                updates["sachbearbeiter_notiz"] = (
                    "Laubfall ist eine natürliche Eigenschaft von Laubbäumen und stellt keinen "
                    "hinreichenden Fällungsgrund dar. Der Baum ist gesund und als geschützter "
                    "Baum nach der Baumschutzsatzung nicht fällbar. Es wird empfohlen, einen "
                    "Laubschutz für die Dachrinnen anzubringen."
                )
                updates["entscheidungsdatum"] = (
                    datetime.now() - timedelta(days=7)
                ).strftime("%Y-%m-%d")

            elif status == "In Prüfung":
                updates["sachbearbeiter_notiz"] = (
                    "Antrag wird geprüft. Ortsbesichtigung wird terminiert."
                )

            elif status == "Gutachten erforderlich":
                updates["sachbearbeiter_notiz"] = (
                    "Aufgrund der potenziellen Gefahr für die Verkehrssicherheit wird ein "
                    "Gutachten durch einen zertifizierten Baumsachverständigen angefordert. "
                    "Kosten trägt die Stadt."
                )

            genehmigung_aktualisieren(gen_id, **updates)

    print(f"Beispieldaten erstellt: {len(baeume_daten)} Bäume, {len(antraege)} Anträge")


if __name__ == "__main__":
    init_db()
    seed()
