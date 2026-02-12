"""
Baumkataster-Fachverfahren der Stadt Herten
Flask-Webanwendung mit simulierter bundID-Integration
"""

import os
import sys
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, abort
)

from database import (
    init_db, baum_erstellen, baum_aktualisieren, baum_holen,
    baeume_alle, baeume_nach_eigentuemer,
    genehmigung_erstellen, genehmigung_aktualisieren, genehmigung_holen,
    genehmigungen_alle, genehmigungen_nach_antragsteller, genehmigungen_nach_baum,
    statistik_geschuetzte_baeume, statistik_offene_antraege,
    statistik_faellige_pflege, statistik_gesamt_baeume
)
from models import DEMO_USERS
from baumschutz_regeln import (
    ist_geschuetzt, ist_genehmigungspflichtig, berechne_naechsten_pflegetermin,
    pflege_dringlichkeit, get_baumalter_kategorie,
    BAUMARTEN, ZUSTAENDE, ANTRAGSTYPEN, ANTRAGSSTATUS, AUSNAHMEN
)
from seed_data import seed

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "herten-baumkataster-dev-key-2024")


# --- Template-Hilfsfunktionen ---

@app.context_processor
def utility_processor():
    """Stellt Hilfsfunktionen in Templates bereit."""
    def get_user(user_id):
        return DEMO_USERS.get(user_id)

    def check_schutz(baumart, kategorie, stammumfang_cm):
        return ist_geschuetzt(baumart, kategorie, stammumfang_cm)

    def get_pflege_dringlichkeit(naechster_termin):
        return pflege_dringlichkeit(naechster_termin)

    def get_alter_kategorie(pflanzjahr):
        return get_baumalter_kategorie(pflanzjahr)

    return {
        "get_user": get_user,
        "check_schutz": check_schutz,
        "get_pflege_dringlichkeit": get_pflege_dringlichkeit,
        "get_alter_kategorie": get_alter_kategorie,
        "now": datetime.now(),
    }


# --- Hilfsfunktionen ---

def get_current_user():
    """Gibt den aktuell eingeloggten User zurück oder None."""
    user_id = session.get("user_id")
    if user_id and user_id in DEMO_USERS:
        return DEMO_USERS[user_id]
    return None


def login_required(f):
    """Decorator: Erfordert Login."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not get_current_user():
            flash("Bitte melden Sie sich an, um diese Seite aufzurufen.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def sachbearbeiter_required(f):
    """Decorator: Erfordert Sachbearbeiter-Rolle."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            flash("Bitte melden Sie sich an.", "warning")
            return redirect(url_for("login"))
        if user.rolle != "Sachbearbeiter":
            flash("Sie haben keine Berechtigung für diese Seite.", "danger")
            return redirect(url_for("dashboard"))
        return f(*args, **kwargs)
    return decorated


# --- Öffentliche Routen ---

@app.route("/")
def index():
    """Startseite mit Informationen zur Baumschutzsatzung."""
    user = get_current_user()
    return render_template("index.html", user=user, ausnahmen=AUSNAHMEN)


@app.route("/api/pruefe-schutz")
def api_pruefe_schutz():
    """API-Endpunkt: Prüft ob ein Baum geschützt ist."""
    baumart = request.args.get("baumart", "")
    kategorie = request.args.get("kategorie", "")
    stammumfang = request.args.get("stammumfang", 0, type=int)

    if not baumart or not kategorie or stammumfang <= 0:
        return jsonify({"error": "Bitte alle Felder ausfüllen."}), 400

    geschuetzt, begruendung = ist_geschuetzt(baumart, kategorie, stammumfang)
    return jsonify({
        "geschuetzt": geschuetzt,
        "begruendung": begruendung,
    })


# --- Authentifizierung (bundID-Simulation) ---

@app.route("/login")
def login():
    """bundID-Login-Simulation."""
    user = get_current_user()
    if user:
        return redirect(url_for("dashboard"))
    return render_template("login.html", user=None)


@app.route("/login/<user_id>")
def login_as(user_id):
    """Simulierter bundID-Login für einen Demo-User."""
    if user_id in DEMO_USERS:
        session["user_id"] = user_id
        user = DEMO_USERS[user_id]
        flash(f"Willkommen, {user.name}! Sie sind als {user.rolle} angemeldet.", "success")
        return redirect(url_for("dashboard"))
    flash("Unbekannter Benutzer.", "danger")
    return redirect(url_for("login"))


@app.route("/logout")
def logout():
    """Logout."""
    session.clear()
    flash("Sie wurden erfolgreich abgemeldet.", "info")
    return redirect(url_for("index"))


# --- Dashboard ---

@app.route("/dashboard")
@login_required
def dashboard():
    """Dashboard – Weiterleitung je nach Rolle."""
    user = get_current_user()
    if user.rolle == "Sachbearbeiter":
        return redirect(url_for("dashboard_sachbearbeiter"))
    return redirect(url_for("dashboard_buerger"))


@app.route("/dashboard/buerger")
@login_required
def dashboard_buerger():
    """Bürger-Dashboard."""
    user = get_current_user()
    meine_baeume = baeume_nach_eigentuemer(user.id)
    meine_antraege = genehmigungen_nach_antragsteller(user.id)

    # Schutzstatus für jeden Baum berechnen
    for baum in meine_baeume:
        geschuetzt, grund = ist_geschuetzt(baum["baumart"], baum["kategorie"], baum["stammumfang_cm"])
        baum["ist_geschuetzt"] = geschuetzt
        baum["schutz_grund"] = grund

    return render_template(
        "dashboard_buerger.html",
        user=user,
        baeume=meine_baeume,
        antraege=meine_antraege,
    )


@app.route("/dashboard/sachbearbeiter")
@sachbearbeiter_required
def dashboard_sachbearbeiter():
    """Sachbearbeiter-Dashboard mit Statistiken."""
    user = get_current_user()
    alle_baeume = baeume_alle()
    alle_antraege = genehmigungen_alle()

    # Schutzstatus berechnen
    for baum in alle_baeume:
        geschuetzt, grund = ist_geschuetzt(baum["baumart"], baum["kategorie"], baum["stammumfang_cm"])
        baum["ist_geschuetzt"] = geschuetzt

    statistik = {
        "gesamt_baeume": statistik_gesamt_baeume(),
        "geschuetzte_baeume": statistik_geschuetzte_baeume(),
        "offene_antraege": statistik_offene_antraege(),
        "faellige_pflege": statistik_faellige_pflege(30),
    }

    return render_template(
        "dashboard_sachbearbeiter.html",
        user=user,
        baeume=alle_baeume,
        antraege=alle_antraege,
        statistik=statistik,
    )


# --- Baum-Routen ---

@app.route("/baum/<baum_id>")
@login_required
def baum_detail(baum_id):
    """Detailseite für einen Baum."""
    user = get_current_user()
    baum = baum_holen(baum_id)
    if not baum:
        abort(404)

    geschuetzt, schutz_grund = ist_geschuetzt(baum["baumart"], baum["kategorie"], baum["stammumfang_cm"])
    baum["ist_geschuetzt"] = geschuetzt
    baum["schutz_grund"] = schutz_grund

    alter_kategorie = get_baumalter_kategorie(baum["pflanzjahr"])
    pflege_info = pflege_dringlichkeit(baum["naechster_pflegetermin"])
    antraege = genehmigungen_nach_baum(baum_id)

    return render_template(
        "baum_detail.html",
        user=user,
        baum=baum,
        alter_kategorie=alter_kategorie,
        pflege_info=pflege_info,
        antraege=antraege,
    )


@app.route("/baum/neu", methods=["GET", "POST"])
@login_required
def baum_neu():
    """Neuen Baum im Kataster anlegen."""
    user = get_current_user()

    if request.method == "POST":
        baumart = request.form.get("baumart", "").strip()
        kategorie = request.form.get("kategorie", "").strip()
        stammumfang = request.form.get("stammumfang_cm", 0, type=int)
        adresse = request.form.get("standort_adresse", "").strip()
        pflanzjahr = request.form.get("pflanzjahr", 2020, type=int)
        zustand = request.form.get("zustand", "Gut")
        besonderheiten = request.form.get("besonderheiten", "").strip()
        lat = request.form.get("standort_lat", type=float)
        lng = request.form.get("standort_lng", type=float)

        errors = []
        if not baumart:
            errors.append("Baumart ist erforderlich.")
        if kategorie not in ("Laubbaum", "Nadelbaum", "Obstbaum"):
            errors.append("Ungültige Kategorie.")
        if stammumfang <= 0:
            errors.append("Stammumfang muss größer als 0 sein.")
        if not adresse:
            errors.append("Standortadresse ist erforderlich.")
        if pflanzjahr < 1800 or pflanzjahr > datetime.now().year:
            errors.append("Ungültiges Pflanzjahr.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("baum_form.html", user=user, baum=request.form,
                                   baumarten=BAUMARTEN, zustaende=ZUSTAENDE, edit=False)

        # Eigentümer: Bürger tragen eigene Bäume ein, Sachbearbeiter können für alle eintragen
        eigentuemer = user.id

        letzter_pflege = request.form.get("letzter_pflegetermin", "")
        naechster_pflege = berechne_naechsten_pflegetermin(pflanzjahr, letzter_pflege or None)

        baum_id = baum_erstellen(
            baumart=baumart,
            kategorie=kategorie,
            stammumfang_cm=stammumfang,
            standort_adresse=adresse,
            eigentuemer_id=eigentuemer,
            pflanzjahr=pflanzjahr,
            zustand=zustand,
            standort_lat=lat,
            standort_lng=lng,
            letzter_pflegetermin=letzter_pflege or None,
            naechster_pflegetermin=naechster_pflege,
            besonderheiten=besonderheiten,
        )

        flash("Baum erfolgreich im Kataster angelegt.", "success")
        return redirect(url_for("baum_detail", baum_id=baum_id))

    return render_template("baum_form.html", user=user, baum=None,
                           baumarten=BAUMARTEN, zustaende=ZUSTAENDE, edit=False)


@app.route("/baum/<baum_id>/bearbeiten", methods=["GET", "POST"])
@sachbearbeiter_required
def baum_bearbeiten(baum_id):
    """Baum bearbeiten (nur Sachbearbeiter)."""
    user = get_current_user()
    baum = baum_holen(baum_id)
    if not baum:
        abort(404)

    if request.method == "POST":
        updates = {
            "baumart": request.form.get("baumart", "").strip(),
            "kategorie": request.form.get("kategorie", "").strip(),
            "stammumfang_cm": request.form.get("stammumfang_cm", 0, type=int),
            "standort_adresse": request.form.get("standort_adresse", "").strip(),
            "pflanzjahr": request.form.get("pflanzjahr", 2020, type=int),
            "zustand": request.form.get("zustand", "Gut"),
            "besonderheiten": request.form.get("besonderheiten", "").strip(),
        }

        lat = request.form.get("standort_lat", type=float)
        lng = request.form.get("standort_lng", type=float)
        if lat is not None:
            updates["standort_lat"] = lat
        if lng is not None:
            updates["standort_lng"] = lng

        letzter_pflege = request.form.get("letzter_pflegetermin", "")
        if letzter_pflege:
            updates["letzter_pflegetermin"] = letzter_pflege
            updates["naechster_pflegetermin"] = berechne_naechsten_pflegetermin(
                updates["pflanzjahr"], letzter_pflege
            )

        baum_aktualisieren(baum_id, **updates)
        flash("Baumdaten erfolgreich aktualisiert.", "success")
        return redirect(url_for("baum_detail", baum_id=baum_id))

    return render_template("baum_form.html", user=user, baum=baum,
                           baumarten=BAUMARTEN, zustaende=ZUSTAENDE, edit=True)


@app.route("/baum/<baum_id>/pflege", methods=["POST"])
@sachbearbeiter_required
def baum_pflege_eintragen(baum_id):
    """Pflegetermin für einen Baum eintragen (nur Sachbearbeiter)."""
    baum = baum_holen(baum_id)
    if not baum:
        abort(404)

    pflege_datum = request.form.get("pflege_datum", datetime.now().strftime("%Y-%m-%d"))
    naechster = berechne_naechsten_pflegetermin(baum["pflanzjahr"], pflege_datum)

    baum_aktualisieren(baum_id,
                       letzter_pflegetermin=pflege_datum,
                       naechster_pflegetermin=naechster)

    flash(f"Pflegetermin am {pflege_datum} eingetragen. Nächster Termin: {naechster}.", "success")
    return redirect(url_for("baum_detail", baum_id=baum_id))


# --- Genehmigungs-Routen ---

@app.route("/antrag/neu", methods=["GET", "POST"])
@login_required
def antrag_neu():
    """Neuen Genehmigungsantrag stellen."""
    user = get_current_user()
    meine_baeume = baeume_nach_eigentuemer(user.id)

    # Schutzstatus für jeden Baum berechnen
    for baum in meine_baeume:
        geschuetzt, grund = ist_geschuetzt(baum["baumart"], baum["kategorie"], baum["stammumfang_cm"])
        baum["ist_geschuetzt"] = geschuetzt

    if request.method == "POST":
        baum_id = request.form.get("baum_id", "").strip()
        antragstyp = request.form.get("antragstyp", "").strip()
        begruendung = request.form.get("begruendung", "").strip()
        dokumente = request.form.get("dokumente", "").strip()

        errors = []
        if not baum_id:
            errors.append("Bitte wählen Sie einen Baum aus.")
        if antragstyp not in ANTRAGSTYPEN:
            errors.append("Ungültiger Antragstyp.")
        if len(begruendung) < 50:
            errors.append("Die Begründung muss mindestens 50 Zeichen umfassen.")

        # Prüfen ob Baum dem User gehört
        baum = baum_holen(baum_id)
        if baum and baum["eigentuemer_id"] != user.id:
            errors.append("Sie können nur Anträge für eigene Bäume stellen.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("antrag_form.html", user=user, baeume=meine_baeume,
                                   antragstypen=ANTRAGSTYPEN, form=request.form)

        gen_id = genehmigung_erstellen(
            baum_id=baum_id,
            antragsteller_id=user.id,
            antragstyp=antragstyp,
            begruendung=begruendung,
            dokumente=dokumente,
        )

        flash("Ihr Antrag wurde erfolgreich eingereicht. Sie erhalten eine Benachrichtigung über den Bearbeitungsstand.", "success")
        return redirect(url_for("antrag_detail", antrag_id=gen_id))

    return render_template("antrag_form.html", user=user, baeume=meine_baeume,
                           antragstypen=ANTRAGSTYPEN, form=None)


@app.route("/antrag/<antrag_id>")
@login_required
def antrag_detail(antrag_id):
    """Detailseite für einen Antrag."""
    user = get_current_user()
    antrag = genehmigung_holen(antrag_id)
    if not antrag:
        abort(404)

    # Zugriffskontrolle: Bürger sehen nur eigene Anträge
    if user.rolle == "Bürger" and antrag["antragsteller_id"] != user.id:
        abort(403)

    baum = baum_holen(antrag["baum_id"])
    if baum:
        geschuetzt, schutz_grund = ist_geschuetzt(baum["baumart"], baum["kategorie"], baum["stammumfang_cm"])
        baum["ist_geschuetzt"] = geschuetzt
        baum["schutz_grund"] = schutz_grund

    antragsteller = DEMO_USERS.get(antrag["antragsteller_id"])

    return render_template(
        "antrag_detail.html",
        user=user,
        antrag=antrag,
        baum=baum,
        antragsteller=antragsteller,
        antragsstatus=ANTRAGSSTATUS,
    )


@app.route("/antrag/<antrag_id>/entscheiden", methods=["POST"])
@sachbearbeiter_required
def antrag_entscheiden(antrag_id):
    """Antrag bearbeiten/entscheiden (nur Sachbearbeiter)."""
    antrag = genehmigung_holen(antrag_id)
    if not antrag:
        abort(404)

    neuer_status = request.form.get("status", "").strip()
    notiz = request.form.get("sachbearbeiter_notiz", "").strip()

    if neuer_status not in ANTRAGSSTATUS:
        flash("Ungültiger Status.", "danger")
        return redirect(url_for("antrag_detail", antrag_id=antrag_id))

    updates = {
        "status": neuer_status,
        "sachbearbeiter_notiz": notiz,
    }

    if neuer_status in ("Genehmigt", "Abgelehnt"):
        updates["entscheidungsdatum"] = datetime.now().strftime("%Y-%m-%d")

    if neuer_status == "Abgelehnt" and not notiz:
        flash("Bei Ablehnung ist eine Begründung erforderlich.", "danger")
        return redirect(url_for("antrag_detail", antrag_id=antrag_id))

    genehmigung_aktualisieren(antrag_id, **updates)
    flash(f"Antragsstatus auf \"{neuer_status}\" geändert. Antragsteller wird benachrichtigt (Simulation).", "success")
    return redirect(url_for("antrag_detail", antrag_id=antrag_id))


# --- Fehlerseiten ---

@app.errorhandler(404)
def page_not_found(e):
    user = get_current_user()
    return render_template("error.html", user=user, code=404,
                           message="Die angeforderte Seite wurde nicht gefunden."), 404


@app.errorhandler(403)
def forbidden(e):
    user = get_current_user()
    return render_template("error.html", user=user, code=403,
                           message="Sie haben keine Berechtigung für diese Seite."), 403


# --- App starten ---

if __name__ == "__main__":
    init_db()
    seed()
    print("\n" + "=" * 60)
    print("  Baumkataster-Fachverfahren Stadt Herten")
    print("  http://localhost:5000")
    print("=" * 60 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
