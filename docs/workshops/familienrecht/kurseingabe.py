"""Zwei Arbeitsweisen in einem kopierbaren Familienrechts-Fallprompt."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from familienkurs_akten import bestandsakte_url
from testakte_disclaimer import NOTICE_MARKDOWN as NOTICE_MARKDOWN


def fallprompt(grundakte, sachverhalt, textauftrag, aktenauftrag):
    url = bestandsakte_url(grundakte.parent.name)
    return (
        f"> {sachverhalt}\n>\n"
        f"> Arbeite zunächst allein mit diesen Angaben. {textauftrag}\n>\n"
        f"> Wenn ich Aktenstücke hochlade, prüfe die Angaben an den vorliegenden Belegen. {aktenauftrag}\n>\n"
        "> Die veröffentlichte Bestandsakte kann ich als ZIP von GitHub herunterladen. "
        "Ergänzende Dokumente aus der Kursmappe lade ich bei Bedarf separat hoch.\n"
        f"> <{url}>"
    )
