"""Liest Excel-Textbelege und kleine, belegte Tabellenausschnitte."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from io import BytesIO
import re

from openpyxl import load_workbook
from openpyxl.styles.numbers import is_datetime
from openpyxl.utils import get_column_letter, quote_sheetname

MAX_BLAETTER, MAX_ZEILEN, MAX_SPALTEN = 4, 45, 10
WAEHRUNGEN = r"EUR|USD|GBP|CHF|JPY|CAD|AUD|€|\$|£|¥"


@dataclass
class Tabellenauszug:
    blatt: str
    kopfzeile: int
    spalten: list[int]
    headers: list[str]
    rows: list[list[str]]

    def fundstelle(self, anzahl):
        blatt = self.blatt if re.fullmatch(r"[\w]+", self.blatt) else quote_sheetname(self.blatt)
        start, ende = (get_column_letter(n) for n in (self.spalten[0], self.spalten[-1]))
        return f"{blatt}!{start}{self.kopfzeile}:{ende}{self.kopfzeile + anzahl}"


def zahl(wert, formatcode):
    # Der erste, bzw. für negative Werte der zweite Abschnitt enthält das Anzeigeformat.
    abschnitte = re.split(r';(?=(?:[^"]*"[^"]*")*[^"]*$)', formatcode)
    abschnitt = abschnitte[1 if wert < 0 and len(abschnitte) > 1 else 0]
    waehrung = re.search(r'\[\$(' + WAEHRUNGEN + r')(?:-[^\]]+)?\]', abschnitt, re.I)
    muster = re.sub(r'"[^"]*"|\\.|\[[^\]]*\]|[_*].', "", abschnitt)
    symbol = re.search(r"(?<![A-Za-z])(?:" + WAEHRUNGEN + r")(?![A-Za-z])",
                       re.sub(r'\[[^\]]*\]|[_*].', "", abschnitt), re.I)
    prozent = muster.count("%")
    betrag = Decimal(str(wert)).scaleb(2 * prozent)
    if not betrag.is_finite():
        return str(wert)
    ganz, _, nach = format(betrag, ",f").partition(".")
    stellen = re.search(r"\.([0#]+)", muster)
    mindestens = stellen[1].count("0") if stellen else 0
    nach = nach.rstrip("0").ljust(mindestens, "0")
    anzeige = ganz.replace(",", ".") + ("," + nach if nach else "")
    if prozent:
        return anzeige + " " + "%" * prozent
    einheit = waehrung[1] if waehrung else symbol[0] if symbol else ""
    return anzeige + (" " + einheit.upper() if einheit else "")


def zelltext(wert, formatcode):
    if wert is None:
        return ""
    if isinstance(wert, datetime):
        tag = wert.strftime("%d.%m.%Y")
        return tag if is_datetime(formatcode) == "date" else f"{tag} {wert.time().isoformat()}"
    if isinstance(wert, date):
        return wert.strftime("%d.%m.%Y")
    if isinstance(wert, time):
        return wert.isoformat()
    if isinstance(wert, timedelta):
        return str(wert)
    if isinstance(wert, bool):
        return "WAHR" if wert else "FALSCH"
    if isinstance(wert, (int, float)):
        return zahl(wert, formatcode)
    return " ".join(str(wert).split())


def ausgabe(zelle, cache):
    if zelle.data_type != "f":
        return zelltext(zelle.value, zelle.number_format)
    formel = zelle.value if isinstance(zelle.value, str) else getattr(zelle.value, "text", None)
    formel = formel or "Excel-Spezialformel"
    gespeichert = (
        "Excel-Fehler " + str(cache.value)
        if cache.data_type == "e" else zelltext(cache.value, zelle.number_format)
    )
    hinweis = "gespeichert: " + gespeichert if gespeichert else "kein auslesbares gespeichertes Ergebnis"
    return f"{formel} ({hinweis})"


def tabellen_und_text(formeln, gespeichert):
    texte = []
    tabellen = []
    aktuell = None
    grenzen = dict(max_row=MAX_ZEILEN, max_col=MAX_SPALTEN)
    for nr, (zeile, cachezeile) in enumerate(zip(
            formeln.iter_rows(**grenzen), gespeichert.iter_rows(**grenzen)), 1):
        for zelle in cachezeile:
            if isinstance(zelle.value, str) and len(zelle.value) >= 42:
                # Die bisherige Textauswahl und ihre einzelnen Zelladressen erhalten.
                texte.append((" ".join(zelle.value.split()), f"{formeln.title}!{zelle.coordinate}"))
        belegt = [(i, zelle) for i, zelle in enumerate(zeile, 1)
                  if zelle.value is not None and str(zelle.value).strip()]
        # Ein Kopf besteht aus zusammenhängenden beschrifteten Spalten.
        if (len(belegt) >= 2 and belegt[-1][0] - belegt[0][0] + 1 == len(belegt)
                and all(z.data_type == "s" for _, z in belegt)):
            spalten = [i for i, _ in belegt]
            labels = [zelltext(z.value, z.number_format) for _, z in belegt]
            aktuell = Tabellenauszug(formeln.title, nr, spalten, labels, [])
            continue
        hat_wert = aktuell and any(
            i in aktuell.spalten and zelle.data_type in {"n", "d", "f"}
            and not isinstance(zelle.value, bool)
            for i, zelle in belegt
        )
        if not hat_wert:
            aktuell = None
            continue
        if not aktuell.rows:
            tabellen.append(aktuell)
        aktuell.rows.append([ausgabe(zeile[i - 1], cachezeile[i - 1]) for i in aktuell.spalten])
    return texte, tabellen


def excel_auszuege(data):
    """Liest gespeicherte Werte und Formeltexte aus denselben Zellbereichen."""
    texte, tabellen = [], []
    with BytesIO(data) as formeldatei, BytesIO(data) as wertedatei:
        formeln = load_workbook(formeldatei, read_only=True, data_only=False, keep_links=False)
        try:
            werte = load_workbook(wertedatei, read_only=True, data_only=True, keep_links=False)
            try:
                for sheet in formeln.worksheets[:MAX_BLAETTER]:
                    blatttexte, blatttabellen = tabellen_und_text(sheet, werte[sheet.title])
                    texte.extend(blatttexte)
                    tabellen.extend(blatttabellen)
            finally:
                werte.close()
        finally:
            formeln.close()
    return texte, tabellen
