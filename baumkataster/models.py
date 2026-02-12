"""Datenklassen für das Baumkataster-Fachverfahren."""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional
import uuid


@dataclass
class User:
    """Benutzer (simuliert über bundID)."""
    id: str
    name: str
    rolle: str  # "Bürger" oder "Sachbearbeiter"
    bundid_pseudonym: str
    email: str = ""

    @staticmethod
    def demo_buerger():
        return User(
            id="usr-buerger-001",
            name="Max Mustermann",
            rolle="Bürger",
            bundid_pseudonym="DE-BID-2024-MUSTER-001",
            email="max.mustermann@example.de",
        )

    @staticmethod
    def demo_sachbearbeiter():
        return User(
            id="usr-sachbearbeiter-001",
            name="Sabine Grünwald",
            rolle="Sachbearbeiter",
            bundid_pseudonym="DE-BID-2024-AMT-UMWELT-001",
            email="umweltamt@herten.de",
        )

    @staticmethod
    def demo_buerger_2():
        return User(
            id="usr-buerger-002",
            name="Erika Beispiel",
            rolle="Bürger",
            bundid_pseudonym="DE-BID-2024-BEISPIEL-002",
            email="erika.beispiel@example.de",
        )


DEMO_USERS = {
    "usr-buerger-001": User.demo_buerger(),
    "usr-sachbearbeiter-001": User.demo_sachbearbeiter(),
    "usr-buerger-002": User.demo_buerger_2(),
}


@dataclass
class Baum:
    """Repräsentiert einen Baum im Kataster."""
    id: str
    baumart: str
    kategorie: str  # Laubbaum, Nadelbaum, Obstbaum
    stammumfang_cm: int
    standort_adresse: str
    eigentuemer_id: str
    pflanzjahr: int
    zustand: str  # Sehr gut, Gut, Ausreichend, Schlecht, Kritisch
    standort_lat: Optional[float] = None
    standort_lng: Optional[float] = None
    letzter_pflegetermin: Optional[str] = None
    naechster_pflegetermin: Optional[str] = None
    besonderheiten: str = ""
    created_at: str = ""
    updated_at: str = ""
    mehrstämmig: bool = False

    def to_dict(self):
        return {
            "id": self.id,
            "baumart": self.baumart,
            "kategorie": self.kategorie,
            "stammumfang_cm": self.stammumfang_cm,
            "standort_adresse": self.standort_adresse,
            "eigentuemer_id": self.eigentuemer_id,
            "pflanzjahr": self.pflanzjahr,
            "zustand": self.zustand,
            "standort_lat": self.standort_lat,
            "standort_lng": self.standort_lng,
            "letzter_pflegetermin": self.letzter_pflegetermin,
            "naechster_pflegetermin": self.naechster_pflegetermin,
            "besonderheiten": self.besonderheiten,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "mehrstämmig": self.mehrstämmig,
        }


@dataclass
class Genehmigung:
    """Repräsentiert einen Genehmigungsantrag."""
    id: str
    baum_id: str
    antragsteller_id: str
    antragstyp: str  # Fällung, Rückschnitt >25%, Wurzelschnitt
    begruendung: str
    status: str  # Eingereicht, In Prüfung, Gutachten erforderlich, Genehmigt, Abgelehnt
    sachbearbeiter_notiz: str = ""
    entscheidungsdatum: Optional[str] = None
    antragseingang: str = ""
    dokumente: str = ""  # Komma-getrennte Dateinamen
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self):
        return {
            "id": self.id,
            "baum_id": self.baum_id,
            "antragsteller_id": self.antragsteller_id,
            "antragstyp": self.antragstyp,
            "begruendung": self.begruendung,
            "status": self.status,
            "sachbearbeiter_notiz": self.sachbearbeiter_notiz,
            "entscheidungsdatum": self.entscheidungsdatum,
            "antragseingang": self.antragseingang,
            "dokumente": self.dokumente,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
