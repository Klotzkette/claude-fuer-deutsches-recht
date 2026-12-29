"""Rechen- und Fristenregeln zur zivilprozessualen Kostenhilfe."""

from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
from enum import Enum

STICHTAG = date(2025, 12, 31)
HOECHSTRATEN = 48


def nettozufluss(*, erloes: Decimal | None, gebuehren: Decimal | None,
                 mehrsteuer: Decimal | None) -> Decimal | None:
    """Frei verfügbare Menge, vor Schonvermögen und Härte. Steuer extern ermitteln."""
    for wert in (erloes, gebuehren, mehrsteuer):
        if wert is not None and (not wert.is_finite() or wert < 0):
            raise ValueError("Nur endliche, nicht negative Beträge")
    if erloes is None or gebuehren is None or mehrsteuer is None:
        return None
    return max(Decimal(0), erloes - gebuehren - mehrsteuer)


def kostengrenze(kosten: Decimal, rate: int, vermoegensbeitrag: Decimal | None):
    """§ 115 Abs. 4 ZPO. Mindestbeitrag und Ausschluss durch diese Grenze allein."""
    if kosten < 0 or rate < 0 or (vermoegensbeitrag is not None and vermoegensbeitrag < 0):
        raise ValueError("Kosten, Rate und Beitrag dürfen nicht negativ sein")
    minimum = max(Decimal(0), kosten - 4 * rate)
    if vermoegensbeitrag is None:
        return minimum, True if minimum == 0 else None
    return minimum, kosten <= 4 * rate + vermoegensbeitrag


class Ablehnungsgrund(Enum):
    PERSOENLICH = "persönlich"
    WIRTSCHAFTLICH = "wirtschaftlich"
    ERFOLGSAUSSICHT = "Erfolgsaussicht"
    MUTWILLIGKEIT = "Mutwilligkeit"


def monatsrate(einzusetzendes_einkommen: Decimal) -> int:
    """§ 115 Abs. 2 ZPO. Eingabe ist das Einkommen nach gesetzlichen Abzügen."""
    einkommen = einzusetzendes_einkommen
    betrag = einkommen / 2 if einkommen <= 600 else einkommen - 300
    return max(0, int(betrag)) if betrag >= 10 else 0


def beschwerdefrist(zustellung: date | None, feiertage_am_gericht: set[date]) -> date | None:
    """§§ 127, 222 ZPO, §§ 187–193 BGB. Feiertage aus dem zuständigen Gerichtsort übergeben."""
    if zustellung is None:
        return None
    jahr = zustellung.year + (zustellung.month == 12)
    monat = zustellung.month % 12 + 1
    ende = date(jahr, monat, min(zustellung.day, monthrange(jahr, monat)[1]))
    while ende.weekday() >= 5 or ende in feiertage_am_gericht:
        ende += timedelta(days=1)
    return ende


def wertgrenze(
    entscheidung: date | None,
    verhandlungsschluss: date | None = None,
    schriftsatzschluss: date | None = None,
) -> Decimal | None:
    """§ 47 EGZPO. Entscheidung ist Verkündung oder ersatzweise Übergabe an die Geschäftsstelle."""
    daten = [datum for datum in (entscheidung, verhandlungsschluss, schriftsatzschluss) if datum]
    if any(datum <= STICHTAG for datum in daten):
        return Decimal("600")
    return Decimal("1000") if entscheidung is not None else None


def wertgrenze_steht_entgegen(
    streitwert: Decimal | None,
    grenze: Decimal | None,
    gruende: set[Ablehnungsgrund] | None,
) -> bool | None:
    """Nur die Sperre nach § 127 Abs. 2 Satz 2 ZPO, getrennt von sonstiger Statthaftigkeit."""
    if gruende and gruende <= {Ablehnungsgrund.PERSOENLICH, Ablehnungsgrund.WIRTSCHAFTLICH}:
        return False
    if streitwert is None or grenze is None:
        return None
    if streitwert > grenze:
        return False
    return True if gruende else None


def mitteilung_noetig(
    verbesserung_brutto: Decimal,
    entfallene_belastung: Decimal,
    nicht_nur_einmalig: bool,
    anschrift_geaendert: bool,
    vor_ablauf_von_vier_jahren: bool,
    *,
    belastung_nicht_nur_einmalig_entfallen: bool | None = None,
) -> bool:
    """§ 120a Abs. 2 ZPO bei laufendem monatlichem Einkommen.

    Auch eine befristete, wiederholte Erhöhung zählt. Den Monatsbetrag
    gegenüber dem bisher zugrunde gelegten Brutto angeben. Bei unterschiedlicher
    Dauer den Wegfall der Belastung gesondert kennzeichnen. Andere wesentliche
    Verbesserungen (z. B. erlangtes Vermögen) sind getrennt zu prüfen.
    """
    wegfall = belastung_nicht_nur_einmalig_entfallen
    if wegfall is None:
        wegfall = nicht_nur_einmalig
    return vor_ablauf_von_vier_jahren and (
        anschrift_geaendert
        or (nicht_nur_einmalig and verbesserung_brutto > 100)
        or (wegfall and entfallene_belastung > 100)
    )


def beiordnungstatbestand(anwaltszwang: bool, erforderlich: bool, gegner_anwalt: bool) -> bool:
    """§ 121 Abs. 1–2 ZPO. Bewilligung, Antrag und Auswahl separat prüfen."""
    return anwaltszwang or erforderlich or gegner_anwalt


def fiktiver_vermoegensansatz(
    *,
    kosten_absehbar: bool | None,
    ausgabe_vermeidbar: bool | None,
    leistungsunfaehigkeit_vorwerfbar_verursacht: bool | None,
    einsetzbarer_kausaler_betrag: Decimal | None,
) -> Decimal | None:
    """Teilprüfung nach XII ZB 636/17. Betrag vorher um einschlägigen Schutz bereinigen."""
    voraussetzungen = (kosten_absehbar, ausgabe_vermeidbar, leistungsunfaehigkeit_vorwerfbar_verursacht)
    if einsetzbarer_kausaler_betrag is not None and einsetzbarer_kausaler_betrag < 0:
        raise ValueError("Der einsetzbare Betrag darf nicht negativ sein")
    if False in voraussetzungen or einsetzbarer_kausaler_betrag == 0:
        return Decimal(0)
    if None in voraussetzungen:
        return None
    return einsetzbarer_kausaler_betrag
