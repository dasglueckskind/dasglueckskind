/**
 * XBau 0210 Nachricht - Bauantrag Formular
 * JavaScript für Validierung, Vorschau und XML-Export
 */

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('xbau-form');
    const previewModal = document.getElementById('preview-modal');
    const previewContent = document.getElementById('preview-content');
    const btnPreview = document.getElementById('btn-preview');
    const btnExport = document.getElementById('btn-export');
    const closeModal = document.getElementById('close-modal');
    const bevollmaechtigterCheckbox = document.getElementById('bevollmaechtigter-aktiv');
    const bevollmaechtigterFields = document.getElementById('bevollmaechtigter-fields');
    const bauherrTypSelect = document.getElementById('bauherr-typ');
    const bauherrFirmaGroup = document.getElementById('bauherr-firma-group');

    // Toggle Bevollmächtigter fields
    bevollmaechtigterCheckbox.addEventListener('change', function() {
        bevollmaechtigterFields.classList.toggle('hidden', !this.checked);
    });

    // Toggle Firma field based on Bauherr type
    bauherrTypSelect.addEventListener('change', function() {
        const isJuristisch = this.value === 'juristisch';
        bauherrFirmaGroup.style.display = isJuristisch ? 'flex' : 'none';
        document.getElementById('bauherr-firma').required = isJuristisch;
    });

    // Form submission
    form.addEventListener('submit', function(e) {
        e.preventDefault();

        if (validateForm()) {
            alert('Formular erfolgreich validiert!\n\nIn einer produktiven Umgebung würde der Antrag jetzt an die zuständige Behörde übermittelt werden.');
        }
    });

    // Preview button
    btnPreview.addEventListener('click', function() {
        if (validateForm()) {
            const xmlContent = generateXML();
            previewContent.textContent = xmlContent;
            previewModal.classList.remove('hidden');
        }
    });

    // Export button
    btnExport.addEventListener('click', function() {
        if (validateForm()) {
            const xmlContent = generateXML();
            downloadXML(xmlContent);
        }
    });

    // Close modal
    closeModal.addEventListener('click', function() {
        previewModal.classList.add('hidden');
    });

    // Close modal on outside click
    previewModal.addEventListener('click', function(e) {
        if (e.target === previewModal) {
            previewModal.classList.add('hidden');
        }
    });

    // Close modal on Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && !previewModal.classList.contains('hidden')) {
            previewModal.classList.add('hidden');
        }
    });

    /**
     * Validate the form
     */
    function validateForm() {
        // Clear previous errors
        document.querySelectorAll('.error-message').forEach(el => el.remove());
        document.querySelectorAll('.form-group.error').forEach(el => el.classList.remove('error'));

        let isValid = true;

        // Check required fields
        const requiredFields = form.querySelectorAll('[required]');
        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                showError(field, 'Dieses Feld ist erforderlich.');
                isValid = false;
            }
        });

        // Validate PLZ fields (German postal code: 5 digits)
        const plzFields = form.querySelectorAll('input[pattern="[0-9]{5}"]');
        plzFields.forEach(field => {
            if (field.value && !/^[0-9]{5}$/.test(field.value)) {
                showError(field, 'Bitte geben Sie eine gültige 5-stellige Postleitzahl ein.');
                isValid = false;
            }
        });

        // Validate email fields
        const emailFields = form.querySelectorAll('input[type="email"]');
        emailFields.forEach(field => {
            if (field.value && !isValidEmail(field.value)) {
                showError(field, 'Bitte geben Sie eine gültige E-Mail-Adresse ein.');
                isValid = false;
            }
        });

        if (!isValid) {
            // Scroll to first error
            const firstError = document.querySelector('.form-group.error');
            if (firstError) {
                firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        }

        return isValid;
    }

    /**
     * Show error message for a field
     */
    function showError(field, message) {
        const formGroup = field.closest('.form-group');
        if (formGroup) {
            formGroup.classList.add('error');
            const errorDiv = document.createElement('div');
            errorDiv.className = 'error-message';
            errorDiv.textContent = message;
            formGroup.appendChild(errorDiv);
        }
    }

    /**
     * Validate email format
     */
    function isValidEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    }

    /**
     * Get form data as object
     */
    function getFormData() {
        const formData = new FormData(form);
        const data = {};

        for (const [key, value] of formData.entries()) {
            if (key === 'anlagen') {
                // Handle checkbox array
                if (!data.anlagen) data.anlagen = [];
                data.anlagen.push(value);
            } else {
                data[key] = value;
            }
        }

        return data;
    }

    /**
     * Generate XBau 0210 XML
     */
    function generateXML() {
        const data = getFormData();
        const timestamp = new Date().toISOString();
        const messageId = generateUUID();

        const xml = `<?xml version="1.0" encoding="UTF-8"?>
<xbau:nachricht.bauantrag.0210
    xmlns:xbau="http://www.xleitstelle.de/xbau/2/2"
    xmlns:xoev-lc="http://xoev.de/latinchars/1_1/datatypes"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">

    <!-- Nachrichtenkopf -->
    <xbau:nachrichtenkopf>
        <xbau:identifikation.nachricht>
            <xbau:nachrichtenUUID>${messageId}</xbau:nachrichtenUUID>
            <xbau:nachrichtentyp listURI="urn:xoev-de:xbau:codeliste:nachrichtentyp" listVersionID="2.2">
                <code>0210</code>
            </xbau:nachrichtentyp>
            <xbau:erstellungszeitpunkt>${timestamp}</xbau:erstellungszeitpunkt>
        </xbau:identifikation.nachricht>
        <xbau:autor>
            <xbau:verzeichnisdienst>
                <xbau:kennung>${escapeXML(data.autorKennung || '')}</xbau:kennung>
                <xbau:name>${escapeXML(data.autorBehoerde || '')}</xbau:name>
            </xbau:verzeichnisdienst>
        </xbau:autor>
        <xbau:leser>
            <xbau:verzeichnisdienst>
                <xbau:kennung>${escapeXML(data.leserKennung || '')}</xbau:kennung>
                <xbau:name>${escapeXML(data.leserBehoerde || '')}</xbau:name>
            </xbau:verzeichnisdienst>
        </xbau:leser>
        ${data.aktenzeichen ? `<xbau:referenzAktenzeichen>${escapeXML(data.aktenzeichen)}</xbau:referenzAktenzeichen>` : ''}
        ${data.referenznummer ? `<xbau:referenzNummer>${escapeXML(data.referenznummer)}</xbau:referenzNummer>` : ''}
    </xbau:nachrichtenkopf>

    <!-- Bauantrag -->
    <xbau:bauantrag>
        <!-- Antragsteller (Bauherr) -->
        <xbau:antragsteller>
            <xbau:natuerlichePerson>
                ${data.bauherrAnrede ? `<xbau:anrede>${escapeXML(data.bauherrAnrede)}</xbau:anrede>` : ''}
                <xbau:familienname>${escapeXML(data.bauherrNachname || '')}</xbau:familienname>
                <xbau:vorname>${escapeXML(data.bauherrVorname || '')}</xbau:vorname>
                ${data.bauherrTyp === 'juristisch' && data.bauherrFirma ? `<xbau:organisation>${escapeXML(data.bauherrFirma)}</xbau:organisation>` : ''}
            </xbau:natuerlichePerson>
            <xbau:anschrift>
                <xbau:strasse>${escapeXML(data.bauherrStrasse || '')}</xbau:strasse>
                <xbau:postleitzahl>${escapeXML(data.bauherrPlz || '')}</xbau:postleitzahl>
                <xbau:ort>${escapeXML(data.bauherrOrt || '')}</xbau:ort>
            </xbau:anschrift>
            ${data.bauherrTelefon ? `<xbau:telefon>${escapeXML(data.bauherrTelefon)}</xbau:telefon>` : ''}
            ${data.bauherrEmail ? `<xbau:email>${escapeXML(data.bauherrEmail)}</xbau:email>` : ''}
        </xbau:antragsteller>

        ${data.bevollmaechtigterAktiv ? `
        <!-- Bevollmächtigter -->
        <xbau:bevollmaechtigter>
            <xbau:natuerlichePerson>
                ${data.bevollmAnrede ? `<xbau:anrede>${escapeXML(data.bevollmAnrede)}</xbau:anrede>` : ''}
                <xbau:familienname>${escapeXML(data.bevollmNachname || '')}</xbau:familienname>
                <xbau:vorname>${escapeXML(data.bevollmVorname || '')}</xbau:vorname>
            </xbau:natuerlichePerson>
            <xbau:anschrift>
                <xbau:strasse>${escapeXML(data.bevollmStrasse || '')}</xbau:strasse>
                <xbau:postleitzahl>${escapeXML(data.bevollmPlz || '')}</xbau:postleitzahl>
                <xbau:ort>${escapeXML(data.bevollmOrt || '')}</xbau:ort>
            </xbau:anschrift>
            ${data.bevollmTelefon ? `<xbau:telefon>${escapeXML(data.bevollmTelefon)}</xbau:telefon>` : ''}
            ${data.bevollmEmail ? `<xbau:email>${escapeXML(data.bevollmEmail)}</xbau:email>` : ''}
        </xbau:bevollmaechtigter>` : ''}

        <!-- Bauvorhaben -->
        <xbau:bauvorhaben>
            <xbau:vorhabenart listURI="urn:xoev-de:xbau:codeliste:vorhabenart">
                <code>${escapeXML(data.vorhabenArt || '')}</code>
            </xbau:vorhabenart>
            <xbau:gebaeudeart listURI="urn:xoev-de:xbau:codeliste:gebaeudeart">
                <code>${escapeXML(data.vorhabenGebaeudeart || '')}</code>
            </xbau:gebaeudeart>
            <xbau:bezeichnung>${escapeXML(data.vorhabenBezeichnung || '')}</xbau:bezeichnung>
            ${data.vorhabenBeschreibung ? `<xbau:beschreibung>${escapeXML(data.vorhabenBeschreibung)}</xbau:beschreibung>` : ''}

            <!-- Baugrundstück -->
            <xbau:baugrundsueck>
                <xbau:lagebezeichnung>
                    <xbau:strasse>${escapeXML(data.grundstueckStrasse || '')}</xbau:strasse>
                    <xbau:postleitzahl>${escapeXML(data.grundstueckPlz || '')}</xbau:postleitzahl>
                    <xbau:ort>${escapeXML(data.grundstueckOrt || '')}</xbau:ort>
                </xbau:lagebezeichnung>
                <xbau:flurstueck>
                    <xbau:gemarkung>${escapeXML(data.grundstueckGemarkung || '')}</xbau:gemarkung>
                    <xbau:flur>${escapeXML(data.grundstueckFlur || '')}</xbau:flur>
                    <xbau:flurstuecksnummer>${escapeXML(data.grundstueckFlurstueck || '')}</xbau:flurstuecksnummer>
                </xbau:flurstueck>
                ${data.grundstueckFlaeche ? `<xbau:grundstuecksflaeche>${escapeXML(data.grundstueckFlaeche)}</xbau:grundstuecksflaeche>` : ''}
            </xbau:baugrundsueck>
        </xbau:bauvorhaben>

        <!-- Entwurfsverfasser -->
        <xbau:entwurfsverfasser>
            <xbau:natuerlichePerson>
                ${data.planerAnrede ? `<xbau:anrede>${escapeXML(data.planerAnrede)}</xbau:anrede>` : ''}
                ${data.planerTitel ? `<xbau:titel>${escapeXML(data.planerTitel)}</xbau:titel>` : ''}
                <xbau:familienname>${escapeXML(data.planerNachname || '')}</xbau:familienname>
                <xbau:vorname>${escapeXML(data.planerVorname || '')}</xbau:vorname>
            </xbau:natuerlichePerson>
            <xbau:qualifikation listURI="urn:xoev-de:xbau:codeliste:qualifikation">
                <code>${escapeXML(data.planerQualifikation || '')}</code>
            </xbau:qualifikation>
            ${data.planerKammernr ? `<xbau:kammernummer>${escapeXML(data.planerKammernr)}</xbau:kammernummer>` : ''}
            <xbau:anschrift>
                <xbau:strasse>${escapeXML(data.planerStrasse || '')}</xbau:strasse>
                <xbau:postleitzahl>${escapeXML(data.planerPlz || '')}</xbau:postleitzahl>
                <xbau:ort>${escapeXML(data.planerOrt || '')}</xbau:ort>
            </xbau:anschrift>
            <xbau:telefon>${escapeXML(data.planerTelefon || '')}</xbau:telefon>
            <xbau:email>${escapeXML(data.planerEmail || '')}</xbau:email>
        </xbau:entwurfsverfasser>

        <!-- Technische Angaben -->
        <xbau:technischeAngaben>
            ${data.techGeschosse ? `<xbau:anzahlVollgeschosse>${escapeXML(data.techGeschosse)}</xbau:anzahlVollgeschosse>` : ''}
            ${data.techWohneinheiten ? `<xbau:anzahlWohneinheiten>${escapeXML(data.techWohneinheiten)}</xbau:anzahlWohneinheiten>` : ''}
            ${data.techGrundflaeche ? `<xbau:bebauteGrundflaeche>${escapeXML(data.techGrundflaeche)}</xbau:bebauteGrundflaeche>` : ''}
            ${data.techGeschossflaeche ? `<xbau:geschossflaeche>${escapeXML(data.techGeschossflaeche)}</xbau:geschossflaeche>` : ''}
            ${data.techBruttorauminhalt ? `<xbau:bruttoRauminhalt>${escapeXML(data.techBruttorauminhalt)}</xbau:bruttoRauminhalt>` : ''}
            ${data.techBaukosten ? `<xbau:geschaetzteBaukosten>${escapeXML(data.techBaukosten)}</xbau:geschaetzteBaukosten>` : ''}
            ${data.techStellplaetze ? `<xbau:anzahlStellplaetze>${escapeXML(data.techStellplaetze)}</xbau:anzahlStellplaetze>` : ''}
            ${data.techBauweise ? `<xbau:bauweise listURI="urn:xoev-de:xbau:codeliste:bauweise"><code>${escapeXML(data.techBauweise)}</code></xbau:bauweise>` : ''}
        </xbau:technischeAngaben>

        <!-- Anlagen -->
        ${data.anlagen && data.anlagen.length > 0 ? `
        <xbau:anlagen>
            ${data.anlagen.map(anlage => `
            <xbau:anlage>
                <xbau:bezeichnung>${getAnlageBezeichnung(anlage)}</xbau:bezeichnung>
                <xbau:typ>${escapeXML(anlage)}</xbau:typ>
            </xbau:anlage>`).join('')}
            ${data.anlagenSonstige ? `
            <xbau:anlage>
                <xbau:bezeichnung>Sonstige Anlagen</xbau:bezeichnung>
                <xbau:beschreibung>${escapeXML(data.anlagenSonstige)}</xbau:beschreibung>
            </xbau:anlage>` : ''}
        </xbau:anlagen>` : ''}

        ${data.bemerkungen ? `
        <!-- Bemerkungen -->
        <xbau:bemerkungen>${escapeXML(data.bemerkungen)}</xbau:bemerkungen>` : ''}

    </xbau:bauantrag>

</xbau:nachricht.bauantrag.0210>`;

        return xml;
    }

    /**
     * Get human-readable name for Anlage type
     */
    function getAnlageBezeichnung(anlage) {
        const bezeichnungen = {
            'lageplan': 'Lageplan',
            'bauzeichnungen': 'Bauzeichnungen (Grundrisse, Schnitte, Ansichten)',
            'baubeschreibung': 'Baubeschreibung',
            'berechnung': 'Berechnungen (GRZ, GFZ, etc.)',
            'standsicherheit': 'Standsicherheitsnachweis',
            'waermeschutz': 'Wärmeschutznachweis',
            'schallschutz': 'Schallschutznachweis',
            'entwasserung': 'Entwässerungsplan',
            'freiflaechen': 'Freiflächengestaltungsplan',
            'brandschutz': 'Brandschutznachweis'
        };
        return bezeichnungen[anlage] || anlage;
    }

    /**
     * Escape XML special characters
     */
    function escapeXML(str) {
        if (!str) return '';
        return str
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&apos;');
    }

    /**
     * Generate UUID
     */
    function generateUUID() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }

    /**
     * Download XML file
     */
    function downloadXML(xmlContent) {
        const blob = new Blob([xmlContent], { type: 'application/xml' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `xbau-0210-bauantrag-${new Date().toISOString().slice(0,10)}.xml`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
});
