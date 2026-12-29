"""Rekonstruiert die belegten Aktenfassungen vor der Fallnavigation und den freigegebenen Aktenausgaben."""

from functools import lru_cache
from hashlib import sha256
import gzip
import json
import lzma
from pathlib import Path

import modefuchs_erhaltungsfassungen as modefuchs
from readme_editions_500 import before_platform500

AKTENEINGANG = Path("quality/plugin-consolidation/2026-12-29-akteneingang")
AKTENEINGANG_SHA256 = "399e27089d39858f8d10d8222c2a36fc53fdd79959bb6ac6f0cd72406a7c7fc1"
LEBENSAKTEN = Path("quality/plugin-consolidation/2026-12-29-lebensakten")
LEBENSAKTEN_SHA256 = "38a8ef6ca4ef57bd550e324704e5d12255bb2a794b05cec60f8160a1e7381a07"
FREIGABE = Path("quality/plugin-consolidation/2026-12-29-freigabe")
FREIGABE_SHA256 = "edc61552640860952eb9c6b610673ffd3d45e3f66e025cd61e715de76af577c1"
FORMULARE = Path("quality/plugin-consolidation/2026-12-22-formulare")
FORMATVORLAGEN = Path("quality/plugin-consolidation/2026-12-29-formatvorlagen")
FORMATVORLAGEN_SHA256 = "9ccbd4443fa7cfab8bfc585a10d132091e2fa045445c9c6eb6fa9796108b4dba"
FORMULARE_SHA256 = "1f24d47c9308702b339e5d5415b8c93eb3d1f2560ef4f4d0ef91b9fa78567894"
ZITIERWEISE = Path("quality/plugin-consolidation/2026-12-29-zitierweise")
ZITIERWEISE_SHA256 = "7a306858b55dfc57cc72a0e2fdd3f0c3ddeb47fc50038082edfe06f18def158e"
FALLNACHTRAG = Path("quality/plugin-consolidation/2026-12-15")
FALLNACHTRAG_SHA256 = "8770e5a1e5a35f73bb6d7e51e8c1f59fdeaee4f91b9d2defc12a4fdcc106b59f"
AKTENKORREKTUR = Path("quality/plugin-consolidation/2026-12-16/akten")
AKTENKORREKTUR_SHA256 = "afe348031a9e017a664d60e5e3aaf7eeecc6410fce3254c9497db8f0a0bf517f"
NACHWEIS = Path("quality/plugin-consolidation/2026-11-27")
EML_KALENDER = Path("quality/plugin-consolidation/2026-12-16/eml-kalender.json")
EML_KALENDER_SHA256 = "64f548fb51b5889898f7f9519923035b16274e8446afec88a60d657d49b49778"
REGISTER_SHA256 = "c7dcc400b00a14849883f65b26515f5b3dafd40568d65049fb0671145ef9b910"
NEURALIS = Path("scripts/data/neuralis-readme-vorfassungen.json")
NEURALIS_SHA256 = "3f6bb5f3e4832012af6d3a26c71c6f44b492614adddaf321b3b9cc67f61ff6dd"
# Die drei Verweise der Archivnachlieferung führen auf den bereits separat
# belegten vierstufigen Stand zurück. Die vorher versiegelten Hashes gelten fort.
NEURALIS_VERWEISE = {
    "sozialversicherungspflicht-pruefer/README.md": (
        "[Neuralis-Akte mit bearbeitbaren Verträgen]", "[Vierstufige Neuralis-Akte]",
    ),
    "testakten/README.md": (
        "Die weiteren Unterlagen führen von den DRV-Bescheiden und Vertragsentwürfen über Klage und "
        "Erwiderung bis zu den nachgereichten Urkunden aus dem Registerarchiv.",
        "Vier Aktenstände führen vom Unternehmensalltag über den DRV-Bescheid und die Aprilentwürfe "
        "für das Notariat zu Widerspruchsbescheid, Klageentwurf und Entwurf der Klageerwiderung.",
    ),
    "testakten/statusfeststellung-gmbh-geschaeftsfuehrer-minderheit-erlangen/README.md": (
        "[Gestaltungsakte Neuralis mit Vertragsentwürfen und Registerunterlagen]",
        "[vierstufige Gestaltungsakte Neuralis]",
    ),
}


@lru_cache(maxsize=8)
def _lesen(pfad, groesse, mtime, ctime, erwartet):
    data = pfad.read_bytes()
    if sha256(data).hexdigest() != erwartet:
        raise ValueError(f"Akten-Erhaltungsnachweis beschädigt: {pfad.name}")
    if pfad.suffix == ".xz":
        return lzma.decompress(data)
    return json.loads(gzip.decompress(data) if pfad.suffix == ".gz" else data)


def geprueft(pfad, digest):
    stat = pfad.stat()
    return _lesen(pfad, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, digest)


def register(root):
    ort = root / NACHWEIS
    if not ort.exists():
        return {}
    return geprueft(ort / "bestand.json.gz", REGISTER_SHA256)


def fallnachtrag(root):
    ort = root / FALLNACHTRAG
    if not ort.exists():
        return {}
    return geprueft(ort / "bestand.json", FALLNACHTRAG_SHA256)


def aktenkorrektur(root):
    ort = root / AKTENKORREKTUR
    return geprueft(ort / "bestand.json", AKTENKORREKTUR_SHA256) if ort.is_dir() else {}


def eml_kalender(root):
    path = root / EML_KALENDER
    return geprueft(path, EML_KALENDER_SHA256) if path.is_file() else {}


def urkunde(ort, nachweis, name, beleg):
    urkunden = geprueft(ort / "urkunden.xz", nachweis["archiv_sha256"])
    start, umfang = beleg["archivposition"]
    if start < 0 or umfang < 1 or start + umfang > len(urkunden):
        raise ValueError(f"{name}: beschädigte Urkundenposition")
    return urkunden[start:start + umfang]


def rueckweg(name, data, abschnitte):
    teile = []
    pos = 0
    for start, ende, vormals in abschnitte:
        if not pos <= start <= ende <= len(data):
            raise ValueError(f"{name}: beschädigte Position im Nachweis")
        teile.extend([data[pos:start], vormals.encode("utf-8")])
        pos = ende
    return b"".join([*teile, data[pos:]])


def vor_neuralis(root, name, data):
    """Rekonstruiert für die Bestandsprüfungen genau die drei belegten README-Vorfassungen."""
    if name not in NEURALIS_VERWEISE or not (root / NEURALIS).is_file():
        return data
    # Auch ein Direktaufruf für das Fall-README muss den späteren
    # Bescheid-Einstieg vor dem früheren Archivnachweis zurückführen.
    from werkstatt_edition import before_followup
    data = before_followup(root, name, data)
    if name == "sozialversicherungspflicht-pruefer/README.md":
        # Auch der Direktaufruf prüft erst die pfad- und hashgebundene
        # Skill-Navigation, danach die unveränderte Neuralis-Ausgabe.
        data = before_platform500(root, name, data)
    neu, alt = (text.encode("utf-8") for text in NEURALIS_VERWEISE[name])
    if data.count(neu) != 1:
        raise ValueError(f"{name}: Verweis auf die Neuralis-Archivnachlieferung fehlt oder ist mehrdeutig")
    data = data.replace(neu, alt, 1)
    beleg = geprueft(root / NEURALIS, NEURALIS_SHA256)[name]
    if name == "testakten/README.md":
        # Der gemeinsame Katalog kann gleichzeitig Änderungen anderer Fälle enthalten.
        # Nur die zwei belegten Fallzeilen zurückführen; alles Übrige prüft die Vorstufe.
        zeilen = data.splitlines(keepends=True)
        for kennung, zeile in beleg["fallzeilen"].items():
            anfang = (kennung + " | ").encode()
            treffer = [i for i, text in enumerate(zeilen) if text.startswith(anfang)]
            if len(treffer) != 1 or sha256(zeilen[treffer[0]]).hexdigest() != zeile["nachher"]:
                raise ValueError(f"{name}: Neuralis-Fallzeile fehlt oder weicht ab: {kennung}")
            zeilen[treffer[0]] = zeile["vorher"].encode()
        alt = b"".join(zeilen)
        if sha256(data).hexdigest() == beleg["nachher"] and sha256(alt).hexdigest() != beleg["vorher"]:
            raise ValueError(f"{name}: Neuralis-Indexstand nicht bytegleich erhalten")
        return alt
    if sha256(data).hexdigest() != beleg["nachher"]:
        raise ValueError(f"{name}: Fassung weicht vom Neuralis-Nachweis ab")
    alt = rueckweg(name, data, beleg["rueckweg"])
    if sha256(alt).hexdigest() != beleg["vorher"]:
        raise ValueError(f"{name}: Neuralis-Vorfassung nicht bytegleich erhalten")
    return alt


def modefuchs_belegt(root, name):
    return modefuchs.eintrag(root, name, geprueft) is not None


def formularbeleg(root, name):
    if not (name.startswith("docs/experimentell/vorlagensammlung-recht/")
            or name in (modefuchs.KATALOG, "testakten/formatvorlagen-paradebeispiele/README.md")):
        return None
    if not (root / FORMULARE).is_dir():
        return None
    return geprueft(root / FORMULARE / "bestand.json", FORMULARE_SHA256)["dateien"].get(name)


def formular_vorfassung(ort, nachweis, name, data):
    """Rekonstruiere eine Ausgabe aus geschützten Abschnitten und den unveränderten Bytes."""
    beleg = nachweis["dateien"][name]
    if sha256(data).hexdigest() != beleg["nachher"]:
        raise ValueError(f"{name}: abweichende Formularfassung")
    archiv = geprueft(ort / "urkunden.xz", nachweis["archiv_sha256"])
    quellen = {"datei": data, "archiv": archiv}
    teile = []
    for quelle, start, umfang in beleg["teile"]:
        if quelle not in quellen or start < 0 or umfang < 1 or start + umfang > len(quellen[quelle]):
            raise ValueError(f"{name}: ungültiger Abschnitt im Formularnachweis")
        teile.append(quellen[quelle][start:start + umfang])
    alt = b"".join(teile)
    if sha256(alt).hexdigest() != beleg["vorher"]:
        raise ValueError(f"{name}: Formularvorfassung nicht bytegleich erhalten")
    return alt


def formatvorlagenbeleg(root, name):
    if not (name.startswith("testakten/formatvorlagen-paradebeispiele/") or
            name.startswith("docs/experimentell/vorlagensammlung-recht/") and name.endswith(".zip")):
        return None
    ort = root / FORMATVORLAGEN
    if ort.is_dir():
        return geprueft(ort / "bestand.json", FORMATVORLAGEN_SHA256)["dateien"].get(name)
    return None


def vor_akteneingang(root, name, data, expected):
    """Prüft die aktive Aktenausgabe vor Rückgabe der früheren, fachlich geprüften Datei."""
    ort = root / AKTENEINGANG
    if not ort.is_dir():
        return data
    bestand = geprueft(ort / "bestand.json", AKTENEINGANG_SHA256)
    beleg = bestand["dateien"].get(name)
    if not beleg or beleg["vorher"] != expected:
        return data
    return formular_vorfassung(ort, bestand, name, data)


def lebensaktenbeleg(root, name):
    """Bewahrt die Briefköpfe und beide katalogisierten Einstiege vor der Ausgabe 1.1."""
    if name not in {"testakten/README.md", "pflegerecht-sgb-xi/README.md"} and not (
            name.startswith("testakten/") and name.endswith(".docx")):
        return None
    ort = root / LEBENSAKTEN
    if ort.is_dir():
        nachweis = geprueft(ort / "bestand.json", LEBENSAKTEN_SHA256)
        if name in nachweis["dateien"]:
            return nachweis
    return None


def vor_formatvorlagen(root, name, data):
    """Vor dem Zitierleitfaden zuerst die jüngere Vorlagenausgabe zurückführen."""
    bestand = lebensaktenbeleg(root, name)
    if bestand:
        data = formular_vorfassung(root / LEBENSAKTEN, bestand, name, data)
    nachweis = freigabebeleg(root, name)
    if nachweis:
        data = formular_vorfassung(root / FREIGABE, nachweis, name, data)
    if not formatvorlagenbeleg(root, name):
        return data
    ort = root / FORMATVORLAGEN
    nachweis = geprueft(ort / "bestand.json", FORMATVORLAGEN_SHA256)
    return formular_vorfassung(ort, nachweis, name, data)


def vor_formularsuche(root, name, data):
    """Rekonstruiert beide Kataloge und neun Archive vor der Ausgabe v4.93.0."""
    data = vor_formatvorlagen(root, name, data)
    beleg = formularbeleg(root, name)
    if not beleg:
        return data
    # Nur drei ZIPs enthalten den Zitierleitfaden. Zuerst deren früheren
    # Eintrag und die davon abhängigen Positionen im ZIP-Verzeichnis einsetzen.
    if name.endswith(".zip") and (root / ZITIERWEISE).is_dir():
        korrektur = geprueft(root / ZITIERWEISE / "bestand.json", ZITIERWEISE_SHA256)
        if name in korrektur["dateien"]:
            if korrektur["dateien"][name]["vorher"] != beleg["nachher"]:
                raise ValueError(f"{name}: Lücke zwischen Zitierleitfaden und Formularsuche")
            data = formular_vorfassung(root / ZITIERWEISE, korrektur, name, data)
    nachweis = geprueft(root / FORMULARE / "bestand.json", FORMULARE_SHA256)
    return formular_vorfassung(root / FORMULARE, nachweis, name, data)


def freigabebeleg(root, name):
    if not name.startswith(("testakten/kurpfalz-taxware-software-ip-insolvenz/",
                            "docs/experimentell/vorlagensammlung-recht/tests/testakten/",
                            "docs/experimentell/vorlagensammlung-recht/dist/")):
        return None
    ort = root / FREIGABE
    if ort.is_dir():
        nachweis = geprueft(ort / "bestand.json", FREIGABE_SHA256)
        if name in nachweis["dateien"]:
            return nachweis
    return None


def vorher(root, name, data):
    data = vor_formularsuche(root, name, data)
    if name == modefuchs.KATALOG:
        # Erst die rekonstruierte Katalogfassung entspricht der Plattformausgabe.
        data = before_platform500(root, name, data)
    nachweis = aktenkorrektur(root)
    eintrag = nachweis.get("dateien", {}).get(name)
    if eintrag:
        if sha256(data).hexdigest() != eintrag["nachher"]:
            raise ValueError(f"{name}: korrigierte Aktenfassung weicht ab")
        data = urkunde(root / AKTENKORREKTUR, nachweis, name, eintrag)
        if sha256(data).hexdigest() != eintrag["vorher"]:
            raise ValueError(f"{name}: Original der Aktenkorrektur weicht ab")
        data = before_platform500(root, name, data)
    if name.endswith(".eml"):
        kalender = eml_kalender(root).get(name)
        if kalender:
            checksum = sha256(data).hexdigest()
            if checksum != kalender["vorher"]:
                if checksum != kalender["nachher"]:
                    raise ValueError(f"{name}: E-Mail weicht vom Kalendernachweis ab")
                data = rueckweg(name, data, kalender["rueckweg"])
                if sha256(data).hexdigest() != kalender["vorher"]:
                    raise ValueError(f"{name}: Mailvorfassung nicht bytegleich erhalten")
    # Die Akten aus #754 und #764 auf ihre jeweiligen Elternstände zurückführen.
    # Für die BVerfG-README greifen anschließend die älteren Nachweise.
    nachtrag = fallnachtrag(root)
    eintrag = nachtrag.get("dateien", {}).get(name)
    if eintrag:
        if sha256(data).hexdigest() != eintrag["nachher"]:
            raise ValueError(f"{name}: Abweichung vom Aktennachtrag")
        data = urkunde(root / FALLNACHTRAG, nachtrag, name, eintrag)
        if sha256(data).hexdigest() != eintrag["vorher"]:
            raise ValueError(f"{name}: Vorfassung des Nachtrags nicht bytegleich erhalten")
    if name.startswith("testakten/"):
        data = vor_neuralis(root, name, data)
    data = modefuchs.vorher(root, name, data, geprueft)
    nachweis = register(root)
    zeile = nachweis.get("dateien", {}).get(name, {})
    for stufe in ("fallausgabe", "basis"):
        if stufe not in zeile:
            continue
        beleg = zeile[stufe]
        if sha256(data).hexdigest() != beleg["nachher"]:
            raise ValueError(f"{name}: Fassung von der freigegebenen Akte abweichend ({stufe})")
        if "rueckweg" in beleg:
            data = rueckweg(name, data, beleg["rueckweg"])
        elif "archivpfad" in beleg:
            pfad = (root / beleg["archivpfad"]).resolve()
            if not pfad.is_relative_to(root.resolve()):
                raise ValueError(f"{name}: Archivpfad außerhalb des Repositorys")
            data = pfad.read_bytes()
        else:
            data = urkunde(root / NACHWEIS, nachweis, name, beleg)
        if sha256(data).hexdigest() != beleg["vorher"]:
            raise ValueError(f"{name}: Vorfassung der Fallakte nicht bytegleich erhalten ({stufe})")
    return data
