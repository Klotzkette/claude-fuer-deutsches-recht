"""Druckt den Neuralis-Auszug zur Bestellung und zur Abschlussvollmacht vom Februar 2023."""

from grundakte_bauen import BASE, CASE, font_setup, render


def build():
    render(
        CASE / BASE / "A24_Bestellung_und_Abschlussvollmacht_2023.pdf",
        brand="company",
        heading="Bestellung von Dr. Vogt und Zeichnung seines Dienstvertrags",
        date="24.02.2023",
        reference="Gesellschaftsbüro · Beschlussbuch 2023 / Personalblatt 01",
        blocks=[
            "Auszug für die Personalakte · Erlangen, Henkestraße 91. Fortsetzung der "
            "Gesellschafterversammlung nach dem Notartermin zur Neufassung der Satzung. "
            "Beratung der Personalangelegenheiten von 14:10 bis 14:55 Uhr. Alle Anteile sind "
            "vertreten. Die Beteiligten sind mit der gesonderten Niederschrift dieser Punkte "
            "einverstanden. Caroline Benkert führt das Protokoll.",
            "#1   Bestellung und Annahme",
            "Torben Aldenhoven für die FrankenHealth Ventures GmbH schlägt vor, Dr. Henrik "
            "Vogt mit Wirkung zum 1. März 2023 zum Geschäftsführer zu bestellen. Er soll die "
            "Entwicklung, die regulatorische Zulassung und die klinischen Kooperationen leiten. "
            "Die Gesellschafter erteilen ihm Einzelvertretungsbefugnis. Für die Erklärung der "
            "Gesellschaft beim Abschluss seines eigenen Dienstvertrags wird unter Ziffer 3 "
            "ein anderer Vertreter bestimmt.",
            "Der Fonds (51.000), Dr. Vogt (32.000) und Dr. Seidl (17.000) stimmen zu. Der "
            "Vorsitz stellt die Bestellung mit 100.000 Ja-Stimmen fest. Dr. Vogt nimmt sie "
            "in der Sitzung an. Das Gesellschaftsbüro legt das Personalblatt zur Anmeldung "
            "der Bestellung bei der Geschäftsführung vor.",
            "#2   Konditionen des Anstellungsangebots",
            "Dem Kreis liegt der acht Abschnitte umfassende Vertragsbogen für den Beginn am "
            "1. März vor. Die monatliche Festvergütung beträgt 12.000 Euro brutto. Für den "
            "variablen Bezug bis zu 40.000 Euro im Jahr sind die in Ziffer 3.2 genannten "
            "Meilensteine gesondert festzulegen. Mit der heutigen Abstimmung wird kein "
            "Meilenstein als erreicht behandelt. Für den Urlaub sind 30 Arbeitstage angesetzt.",
            "Seidl fragt nach der Grenze für Lieferantenaufträge. Vogt verweist auf die "
            "50.000 Euro für eigene Entwicklungsentscheidungen. Aldenhoven verlangt, den "
            "Verweis auf die jeweils erforderlichen gesellschaftsinternen Zustimmungen im "
            "Vertrag zu belassen. Höhere Bestellbefugnisse sind nicht Gegenstand des Angebots.",
            "---",
            "#3   Genehmigung und persönliche Abschlussvollmacht",
            "Die Gesellschafter genehmigen den vorgelegten Vertragsbogen. Sie bevollmächtigen "
            "Prof. Dr. Cornelius Baumhauer persönlich, ausschließlich diesen Vertrag auf Seiten "
            "der Neuralis MedTech GmbH mit Dr. Henrik Vogt abzuschließen, die Gegenzeichnung "
            "entgegenzunehmen und der Gesellschaft das unterzeichnete Exemplar auszuhändigen. "
            "Er darf Schreibfehler berichtigen. Änderungen an Vergütung, Vorbehalten oder "
            "Kündigungsfristen sind dem Gesellschafterkreis erneut vorzulegen. Eine Untervollmacht "
            "ist ausgeschlossen.",
            "Aldenhoven erklärt die Wahl des Zeichners: Baumhauer hat seit der Finanzierungsrunde "
            "die Treffen des beratenden Kreises geleitet und kennt beide Verhandlungsfassungen. "
            "Im Anschriftenfeld des Vertrags steht bereits »Beiratsvorsitzender«. Baumhauer "
            "nimmt die Ermächtigung für diesen Abschluss in eigener Person an. Über die Wahl "
            "des Vorsitzes des heute in der Satzungsurkunde vorgesehenen Beirats entscheiden "
            "dessen Mitglieder nach Wirksamwerden der neuen Ordnung.",
            [
                ["Tagesordnung", "Ja", "Übrige Stimmen"],
                ["Bestellung (Ziffer 1)", "100.000", "keine"],
                ["Vertrag und Abschlussvollmacht (Ziffern 2 und 3)", "68.000",
                 "32.000 vom Stimmrecht ausgeschlossen"],
            ],
            "Bei der Entscheidung über das Rechtsgeschäft mit ihm hat Vogt keine Stimme "
            "abgegeben. Die Stimmen des Fonds und Seidls entfallen vollständig auf Ja. "
            "Der Vorsitz stellt die Genehmigung und die Erteilung der Vollmacht fest. Vogt "
            "erhält Gelegenheit, das Angebot nach der Sitzung als Vertragspartner anzunehmen.",
            "#4   Versand und Ausfertigung",
            "Das Gesellschaftsbüro gibt Baumhauer ein Exemplar dieses Auszugs für den "
            "Unterzeichnungstermin am 27. Februar und legt ein zweites zum Vertrag ab. Die "
            "notarielle Satzungsurkunde und die Unterlagen zum Registervollzug werden im "
            "Gesellschaftsordner geführt.",
            "Torben Aldenhoven · Versammlungsleitung\nCaroline Benkert · Niederschrift",
        ],
    )


if __name__ == "__main__":
    font_setup()
    build()
