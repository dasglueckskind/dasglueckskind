"""SQLite-Datenbank-Setup und Zugriffsfunktionen für das Baumkataster."""

import sqlite3
import os
import uuid
from datetime import datetime, timedelta
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "baumkataster.db")


def get_db():
    """Erstellt eine Datenbankverbindung."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db_connection():
    """Context-Manager für Datenbankverbindungen."""
    conn = get_db()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Erstellt die Datenbanktabellen."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS baeume (
                id TEXT PRIMARY KEY,
                baumart TEXT NOT NULL,
                kategorie TEXT NOT NULL CHECK(kategorie IN ('Laubbaum', 'Nadelbaum', 'Obstbaum')),
                stammumfang_cm INTEGER NOT NULL,
                standort_adresse TEXT NOT NULL,
                eigentuemer_id TEXT NOT NULL,
                pflanzjahr INTEGER NOT NULL,
                zustand TEXT NOT NULL CHECK(zustand IN ('Sehr gut', 'Gut', 'Ausreichend', 'Schlecht', 'Kritisch')),
                standort_lat REAL,
                standort_lng REAL,
                letzter_pflegetermin TEXT,
                naechster_pflegetermin TEXT,
                besonderheiten TEXT DEFAULT '',
                mehrstämmig INTEGER DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS genehmigungen (
                id TEXT PRIMARY KEY,
                baum_id TEXT NOT NULL,
                antragsteller_id TEXT NOT NULL,
                antragstyp TEXT NOT NULL CHECK(antragstyp IN ('Fällung', 'Rückschnitt >25%', 'Wurzelschnitt')),
                begruendung TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Eingereicht' CHECK(status IN ('Eingereicht', 'In Prüfung', 'Gutachten erforderlich', 'Genehmigt', 'Abgelehnt')),
                sachbearbeiter_notiz TEXT DEFAULT '',
                entscheidungsdatum TEXT,
                antragseingang TEXT NOT NULL DEFAULT (datetime('now')),
                dokumente TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (baum_id) REFERENCES baeume(id)
            )
        """)


# --- Baum-Funktionen ---

def baum_erstellen(baumart, kategorie, stammumfang_cm, standort_adresse,
                   eigentuemer_id, pflanzjahr, zustand, standort_lat=None,
                   standort_lng=None, letzter_pflegetermin=None,
                   naechster_pflegetermin=None, besonderheiten="", mehrstämmig=False):
    """Legt einen neuen Baum im Kataster an."""
    baum_id = f"baum-{uuid.uuid4().hex[:8]}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_db_connection() as conn:
        conn.execute("""
            INSERT INTO baeume (id, baumart, kategorie, stammumfang_cm, standort_adresse,
                               eigentuemer_id, pflanzjahr, zustand, standort_lat, standort_lng,
                               letzter_pflegetermin, naechster_pflegetermin, besonderheiten,
                               mehrstämmig, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (baum_id, baumart, kategorie, stammumfang_cm, standort_adresse,
              eigentuemer_id, pflanzjahr, zustand, standort_lat, standort_lng,
              letzter_pflegetermin, naechster_pflegetermin, besonderheiten,
              1 if mehrstämmig else 0, now, now))

    return baum_id


def baum_aktualisieren(baum_id, **kwargs):
    """Aktualisiert einen bestehenden Baum."""
    allowed_fields = [
        "baumart", "kategorie", "stammumfang_cm", "standort_adresse",
        "pflanzjahr", "zustand", "standort_lat", "standort_lng",
        "letzter_pflegetermin", "naechster_pflegetermin", "besonderheiten", "mehrstämmig"
    ]

    updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
    if not updates:
        return

    if "mehrstämmig" in updates:
        updates["mehrstämmig"] = 1 if updates["mehrstämmig"] else 0

    updates["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [baum_id]

    with get_db_connection() as conn:
        conn.execute(f"UPDATE baeume SET {set_clause} WHERE id = ?", values)


def baum_holen(baum_id):
    """Holt einen Baum anhand seiner ID."""
    with get_db_connection() as conn:
        row = conn.execute("SELECT * FROM baeume WHERE id = ?", (baum_id,)).fetchone()
        return dict(row) if row else None


def baeume_alle():
    """Gibt alle Bäume zurück."""
    with get_db_connection() as conn:
        rows = conn.execute("SELECT * FROM baeume ORDER BY created_at DESC").fetchall()
        return [dict(row) for row in rows]


def baeume_nach_eigentuemer(eigentuemer_id):
    """Gibt alle Bäume eines Eigentümers zurück."""
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM baeume WHERE eigentuemer_id = ? ORDER BY created_at DESC",
            (eigentuemer_id,)
        ).fetchall()
        return [dict(row) for row in rows]


# --- Genehmigungs-Funktionen ---

def genehmigung_erstellen(baum_id, antragsteller_id, antragstyp, begruendung, dokumente=""):
    """Erstellt einen neuen Genehmigungsantrag."""
    gen_id = f"gen-{uuid.uuid4().hex[:8]}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_db_connection() as conn:
        conn.execute("""
            INSERT INTO genehmigungen (id, baum_id, antragsteller_id, antragstyp,
                                       begruendung, status, antragseingang, dokumente,
                                       created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 'Eingereicht', ?, ?, ?, ?)
        """, (gen_id, baum_id, antragsteller_id, antragstyp, begruendung,
              now, dokumente, now, now))

    return gen_id


def genehmigung_aktualisieren(gen_id, **kwargs):
    """Aktualisiert einen Genehmigungsantrag."""
    allowed_fields = [
        "status", "sachbearbeiter_notiz", "entscheidungsdatum", "dokumente"
    ]

    updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
    if not updates:
        return

    updates["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [gen_id]

    with get_db_connection() as conn:
        conn.execute(f"UPDATE genehmigungen SET {set_clause} WHERE id = ?", values)


def genehmigung_holen(gen_id):
    """Holt einen Antrag anhand seiner ID."""
    with get_db_connection() as conn:
        row = conn.execute("SELECT * FROM genehmigungen WHERE id = ?", (gen_id,)).fetchone()
        return dict(row) if row else None


def genehmigungen_alle():
    """Gibt alle Genehmigungsanträge zurück."""
    with get_db_connection() as conn:
        rows = conn.execute("""
            SELECT g.*, b.baumart, b.standort_adresse, b.stammumfang_cm, b.kategorie
            FROM genehmigungen g
            JOIN baeume b ON g.baum_id = b.id
            ORDER BY g.antragseingang DESC
        """).fetchall()
        return [dict(row) for row in rows]


def genehmigungen_nach_antragsteller(antragsteller_id):
    """Gibt alle Anträge eines Antragstellers zurück."""
    with get_db_connection() as conn:
        rows = conn.execute("""
            SELECT g.*, b.baumart, b.standort_adresse, b.stammumfang_cm, b.kategorie
            FROM genehmigungen g
            JOIN baeume b ON g.baum_id = b.id
            WHERE g.antragsteller_id = ?
            ORDER BY g.antragseingang DESC
        """, (antragsteller_id,)).fetchall()
        return [dict(row) for row in rows]


def genehmigungen_nach_baum(baum_id):
    """Gibt alle Anträge für einen bestimmten Baum zurück."""
    with get_db_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM genehmigungen WHERE baum_id = ? ORDER BY antragseingang DESC
        """, (baum_id,)).fetchall()
        return [dict(row) for row in rows]


# --- Statistik-Funktionen ---

def statistik_geschuetzte_baeume():
    """Zählt geschützte Bäume im Kataster."""
    with get_db_connection() as conn:
        row = conn.execute("""
            SELECT COUNT(*) as anzahl FROM baeume
            WHERE (kategorie = 'Laubbaum' AND stammumfang_cm >= 80)
               OR (kategorie = 'Nadelbaum' AND stammumfang_cm >= 100)
               OR (kategorie = 'Obstbaum' AND baumart IN ('Walnuss', 'Esskastanie', 'Maulbeere') AND stammumfang_cm >= 80)
        """).fetchone()
        return row["anzahl"]


def statistik_offene_antraege():
    """Zählt offene Anträge."""
    with get_db_connection() as conn:
        row = conn.execute("""
            SELECT COUNT(*) as anzahl FROM genehmigungen
            WHERE status IN ('Eingereicht', 'In Prüfung', 'Gutachten erforderlich')
        """).fetchone()
        return row["anzahl"]


def statistik_faellige_pflege(tage=30):
    """Zählt Bäume mit fälligen Pflegeterminen in den nächsten X Tagen."""
    grenze = (datetime.now() + timedelta(days=tage)).strftime("%Y-%m-%d")
    heute = datetime.now().strftime("%Y-%m-%d")

    with get_db_connection() as conn:
        row = conn.execute("""
            SELECT COUNT(*) as anzahl FROM baeume
            WHERE naechster_pflegetermin IS NOT NULL
              AND naechster_pflegetermin <= ?
              AND naechster_pflegetermin >= ?
        """, (grenze, heute)).fetchone()
        return row["anzahl"]


def statistik_gesamt_baeume():
    """Gesamtzahl der Bäume im Kataster."""
    with get_db_connection() as conn:
        row = conn.execute("SELECT COUNT(*) as anzahl FROM baeume").fetchone()
        return row["anzahl"]
