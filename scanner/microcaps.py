"""Kandidaten für die „Small Cap des Tages“ (Börsenwert unter 1 Mrd. USD).

Jeden Tag wird genau EINE Aktie daraus vorgeschlagen. Der Börsenwert wird beim Scan live geprüft:
Nur Aktien zwischen MIN_CAP und MAX_CAP kommen in die Auswahl. Wächst eine Firma über 1 Mrd.,
fällt sie automatisch heraus (und kommt zurück, wenn sie wieder darunter fällt).

Eintrag: "TICKER": (Thema, Was macht die Firma?, Warum könnte sie in Zukunft wichtig sein?)
Einfach neue Ticker ergänzen (Yahoo-Finance-Symbole).
"""

MAX_CAP = 1e9    # höchstens 1 Mrd. USD Börsenwert
MIN_CAP = 50e6   # Kleinstwerte (Penny Stocks) unter 50 Mio. USD werden ausgelassen

MICROCAPS = {
    # ---------------------------------------------------- Quanten & Sicherheit
    "ARQQ": ("Post-Quanten-Verschlüsselung",
             "Arqit aus Großbritannien bietet Verschlüsselung, die auch künftigen Quantencomputern standhalten soll – "
             "als Software-Plattform zum Erzeugen symmetrischer Schlüssel für Behörden, Telekom- und Verteidigungskunden.",
             "Sobald leistungsfähige Quantencomputer existieren, sind heutige Verschlüsselungen angreifbar. Staaten und "
             "Unternehmen müssen ihre Systeme in den nächsten Jahren umstellen – ein großer, gesetzlich getriebener Markt."),
    "LAES": ("Quantensichere Chips",
             "SEALSQ (Schweiz) entwickelt Sicherheits-Chips und Zertifikate für vernetzte Geräte und arbeitet an "
             "Halbleitern mit Post-Quanten-Kryptografie.",
             "Milliarden vernetzte Geräte (Autos, Zähler, Medizintechnik) brauchen Hardware-Sicherheit, die auch gegen "
             "Quantencomputer hält. Wer früh zertifizierte quantensichere Chips liefert, kann sich einen festen Platz sichern."),
    "BTQ": ("Post-Quanten-Sicherheit",
            "BTQ Technologies entwickelt quantensichere Kryptografie für Blockchains, digitale Vermögenswerte und "
            "Finanznetzwerke – als Software und als spezialisierte Hardware.",
            "Bitcoin & Co. beruhen auf Signaturen, die Quantencomputer knacken könnten. Die Umstellung der "
            "Finanz-Infrastruktur auf quantensichere Verfahren ist eine Generationen-Aufgabe."),

    # ---------------------------------------------------------------- Raumfahrt
    "BKSY": ("Erdbeobachtung in Echtzeit",
             "BlackSky betreibt eine Flotte kleiner Satelliten, die Orte mehrmals am Tag fotografieren, und wertet die "
             "Bilder automatisch mit KI aus – vor allem für Verteidigung und Geheimdienste.",
             "Schnelle, häufige Bilder aus dem All werden für Militär, Katastrophenschutz und Wirtschaft immer wichtiger. "
             "Die neue Gen-3-Generation liefert deutlich schärfere Bilder und öffnet neue Kundengruppen."),
    "SPIR": ("Satelliten-Daten",
             "Spire Global betreibt eine der größten Flotten von Kleinsatelliten und verkauft Daten (z. B. für bessere "
             "Wettervorhersagen und Funksignal-Ortung) sowie Satelliten-Missionen als Dienstleistung.",
             "Wetter- und Klimadaten aus dem All werden für Versicherer, Energie und Landwirtschaft immer wertvoller. "
             "„Satellit als Dienstleistung“ senkt die Einstiegshürde für Staaten und Firmen."),
    "SATL": ("Günstige Satellitenbilder",
             "Satellogic baut und betreibt kostengünstige Kleinsatelliten für hochauflösende Erdbeobachtung und fertigt "
             "die Satelliten weitgehend selbst.",
             "Je billiger Bilder aus dem All werden, desto mehr Anwendungen entstehen – von Landwirtschaft über "
             "Infrastruktur-Überwachung bis zur Landesverteidigung."),
    "SIDU": ("Weltraum-Dienstleistungen",
             "Sidus Space baut Kleinsatelliten (LizzieSat) und bietet Daten und Fertigung für Raumfahrt und Verteidigung an.",
             "Kleine, schnell gebaute Satelliten mit eigener Datenverarbeitung an Bord sind ein Baustein der neuen "
             "Raumfahrt-Wirtschaft."),
    "SPCE": ("Weltraumtourismus",
             "Virgin Galactic fliegt Menschen mit einem raketengetriebenen Raumflugzeug an den Rand des Weltalls und "
             "baut eine neue Flotte („Delta“) für häufigere Flüge.",
             "Gelingt die Delta-Flotte, könnten Flüge regelmäßig und profitabel werden – Weltraumtourismus und Forschung "
             "in Schwerelosigkeit wären dann ein echtes Geschäft."),

    # ------------------------------------------------------- Energie der Zukunft
    "SLDP": ("Festkörper-Batterien",
             "Solid Power entwickelt und produziert Sulfid-Elektrolyt für Festkörper-Batterien und arbeitet dafür mit "
             "BMW und SK On zusammen.",
             "Festkörper-Akkus gelten als nächster großer Sprung für E-Autos: mehr Reichweite, schnelleres Laden, "
             "weniger Brandgefahr. Der Elektrolyt ist das Herzstück."),
    "AMPX": ("Silizium-Anoden-Batterien",
             "Amprius stellt Lithium-Ionen-Zellen mit Silizium-Anoden her, die zu den energiedichtesten der Welt gehören – "
             "vor allem für Drohnen und Luftfahrt.",
             "Drohnen, Flugtaxis und Satelliten brauchen leichte Akkus mit viel Energie. Hier zählt jedes Gramm – "
             "und dafür zahlen Kunden hohe Preise."),
    "ENVX": ("3D-Silizium-Akkus",
             "Enovix baut Lithium-Ionen-Akkus mit einer 3D-Zellarchitektur und 100 % Silizium-Anode für Smartphones, "
             "Wearables und Smartglasses.",
             "KI-Smartphones und AR-Brillen brauchen mehr Strom auf kleinem Raum. Wer die Akku-Grenze verschiebt, wird "
             "Zulieferer der großen Gerätehersteller."),
    "SES": ("Akkus & KI-Materialforschung",
            "SES AI entwickelt Lithium-Metall-Batterien und eine KI-Plattform („Molecular Universe“), die neue "
            "Batterie-Materialien am Computer entdeckt.",
            "KI-gestützte Materialforschung kann die Entwicklung neuer Akkus von Jahren auf Monate verkürzen – "
            "interessant für Autobauer, Drohnen und Energiespeicher."),
    "ELVA": ("Sichere Industrie-Akkus",
             "Electrovaya (Kanada) baut langlebige Lithium-Ionen-Akkus mit keramischem Separator für Gabelstapler, "
             "Roboter und Lager-Logistik und entwickelt Festkörper-Zellen.",
             "Die Automatisierung von Lagern und Fabriken braucht sichere, langlebige Akkus. Eine neue US-Fabrik "
             "soll das Wachstum tragen."),
    "LTBR": ("Kernbrennstoff der Zukunft",
             "Lightbridge entwickelt einen neuartigen metallischen Kernbrennstoff, der Reaktoren sicherer und "
             "leistungsfähiger machen soll – für bestehende und kleine modulare Reaktoren.",
             "Der Strombedarf von KI-Rechenzentren lässt die Kernkraft wieder aufleben. Besserer Brennstoff könnte "
             "mehr Leistung aus vorhandenen Reaktoren holen."),
    "NNE": ("Mikroreaktoren",
            "NANO Nuclear Energy entwickelt transportable Mikro-Atomreaktoren (z. B. KRONOS) und will die Brennstoff-"
            "Versorgung dafür gleich mit aufbauen.",
            "Kleine Reaktoren könnten Rechenzentren, Militärbasen und abgelegene Orte rund um die Uhr CO₂-frei versorgen."),
    "ASPI": ("Isotopen-Anreicherung",
             "ASP Isotopes reichert Isotope mit einer eigenen Lasertechnik an – für Medizin (Krebsdiagnostik und -therapie) "
             "und als Brennstoff (HALEU) für neue Atomreaktoren.",
             "Medizinische Isotope und HALEU-Brennstoff sind knapp und bisher stark von Russland abhängig. Neue Anbieter "
             "im Westen sind strategisch gefragt."),
    "EOSE": ("Netzspeicher aus Zink",
             "Eos Energy baut Batteriespeicher auf Zink-Basis für das Stromnetz – ohne Lithium, nicht brennbar, "
             "in den USA gefertigt.",
             "Mit mehr Wind- und Solarstrom braucht das Netz riesige Speicher für mehrere Stunden. Zink ist billig, "
             "sicher und überall verfügbar."),
    "NRGV": ("Energiespeicher-Projekte",
             "Energy Vault plant, baut und betreibt Energiespeicher-Anlagen fürs Stromnetz (Batterie- und "
             "Schwerkraftspeicher, grüner Wasserstoff) und besitzt zunehmend eigene Anlagen.",
             "Netzspeicher sind der Engpass der Energiewende. Eigene Anlagen bringen wiederkehrende Einnahmen statt "
             "einmaliger Projektumsätze."),
    "FCEL": ("Brennstoffzellen-Kraftwerke",
             "FuelCell Energy baut Brennstoffzellen-Kraftwerke, die aus Erdgas, Biogas oder Wasserstoff sauber Strom "
             "erzeugen – zunehmend für Rechenzentren.",
             "Rechenzentren brauchen schnell viel Strom direkt vor Ort, ohne auf Netzanschlüsse zu warten. "
             "Brennstoffzellen sind leise, sauber und modular."),
    "BLDP": ("Wasserstoff-Brennstoffzellen",
             "Ballard Power (Kanada) ist ein Pionier für Brennstoffzellen in Bussen, Lkw, Zügen und Schiffen.",
             "Wo Batterien zu schwer sind (Langstrecke, Schwerlast, Schiffe), kann Wasserstoff die Lösung sein – "
             "Ballard ist einer der erfahrensten Anbieter."),
    "HYLN": ("Flexible Stromgeneratoren",
             "Hyliion entwickelt den KARNO-Generator: einen linearen Generator, der mit vielen Brennstoffen läuft und "
             "Strom vor Ort erzeugt, z. B. für Rechenzentren und das Militär.",
             "Dezentrale, kraftstoffflexible Stromerzeugung wird wichtiger, wenn Netze überlastet sind. "
             "Wenige bewegliche Teile versprechen geringe Wartung."),
    "GEVO": ("Nachhaltiger Flugkraftstoff",
             "Gevo will aus Ethanol und erneuerbaren Rohstoffen nachhaltigen Flugkraftstoff herstellen und betreibt "
             "eine Ethanol-Anlage mit CO₂-Speicherung in North Dakota.",
             "Die Luftfahrt muss CO₂ sparen, und Flugzeuge können nicht einfach elektrisch fliegen. "
             "Nachhaltiger Kraftstoff (SAF) ist dafür der wichtigste Hebel."),
    "TE": ("Solar-Fertigung in den USA",
           "T1 Energy produziert Solarmodule in Texas und baut eine eigene Solarzellen-Fabrik auf.",
           "Die USA wollen Solartechnik im eigenen Land herstellen und fördern das stark. Heimische Fertigung "
           "profitiert von Zöllen und Förderprogrammen."),
    "EVGO": ("Schnellladenetz",
             "EVgo betreibt eines der größten öffentlichen Schnellladenetze für E-Autos in den USA.",
             "Mit jedem E-Auto mehr steigt die Auslastung der Ladesäulen – ein Infrastruktur-Geschäft mit "
             "wiederkehrenden Umsätzen."),
    "CHPT": ("Ladeinfrastruktur",
             "ChargePoint liefert Ladestationen und Software für Firmen, Flotten und Privathaushalte in Nordamerika und Europa.",
             "Ladesäulen-Software mit Abo-Umsätzen kann mit der E-Mobilität wachsen – wenn die Firma ihre Kosten in den Griff bekommt."),
    "KULR": ("Batterie-Sicherheit",
             "KULR Technology entwickelt Wärmemanagement und Sicherheitstechnik für Akkus – ursprünglich für die NASA, "
             "heute auch für Drohnen, Raumfahrt und Militär.",
             "Je mehr Energie in Akkus steckt, desto wichtiger ist es, Brände und Überhitzung zu verhindern."),
    "NVX": ("Batterie-Graphit",
            "NOVONIX (Australien/USA) produziert synthetisches Graphit für Akku-Anoden in den USA und entwickelt "
            "Testgeräte für Batteriezellen.",
            "Graphit kommt heute fast nur aus China. Eine heimische Quelle ist für westliche Batteriehersteller strategisch wichtig."),
    "NB": ("Kritische Rohstoffe",
           "NioCorp will in Nebraska Niob, Scandium und Titan abbauen – Metalle für leichte, feste Legierungen, "
           "Luftfahrt und Elektronik.",
           "Diese Rohstoffe gelten in den USA als kritisch, weil sie fast nur aus dem Ausland kommen. "
           "Eine heimische Mine wäre strategisch wertvoll."),

    # ------------------------------------------------------ Halbleiter & Photonik
    "POET": ("Photonik für KI-Rechenzentren",
             "POET Technologies entwickelt einen „optischen Interposer“, der Laser und Chips auf einer Plattform verbindet – "
             "für günstigere, schnellere optische Verbindungen.",
             "KI-Rechenzentren übertragen gigantische Datenmengen. Licht statt Strom spart Energie und ist schneller – "
             "optische Chips sind ein Wachstumsmarkt."),
    "LWLG": ("Elektro-optische Polymere",
             "Lightwave Logic entwickelt spezielle Kunststoffe (Polymere), mit denen Licht-Modulatoren deutlich schneller "
             "und stromsparender werden als mit heutigen Materialien.",
             "Wenn sich die Technik bei Chip-Fertigern durchsetzt, könnte sie in jedem optischen Transceiver von "
             "Rechenzentren stecken – per Lizenz."),
    "ATOM": ("Bessere Transistoren",
             "Atomera lizenziert eine Materialtechnologie (MST), die Transistoren schneller und sparsamer macht, "
             "ohne die Chip-Fertigung grundlegend zu ändern.",
             "Ein reines Lizenzmodell skaliert enorm, wenn große Chiphersteller die Technik in Serie einsetzen."),
    "INDI": ("Chips für Fahrerassistenz",
             "indie Semiconductor entwickelt Chips für Radar, Kameras, Lidar und Fahrerassistenz in Autos.",
             "Jedes neue Auto bekommt mehr Sensoren und Assistenzsysteme – bis hin zum autonomen Fahren. "
             "Der Chip-Anteil pro Fahrzeug steigt stetig."),
    "QUIK": ("Programmierbare Chips",
             "QuickLogic lizenziert eFPGA-Technik (programmierbare Logik in anderen Chips) und entwickelt "
             "strahlungsfeste Chips für Verteidigung und Raumfahrt.",
             "Die USA wollen sichere Chips im eigenen Land fertigen. Programmierbare Logik macht Chips "
             "nachträglich anpassbar – gefragt bei Militär und KI."),
    "LPTH": ("Infrarot-Optik",
             "LightPath Technologies stellt optische Komponenten und Infrarot-Kameras her, u. a. mit eigenem "
             "Spezialglas, das ohne knappes Germanium auskommt.",
             "Wärmebildtechnik wird für Drohnen, Verteidigung und autonome Systeme immer wichtiger. China hat den "
             "Germanium-Export beschränkt – Alternativen sind gefragt."),
    "KOPN": ("Mikrodisplays für AR",
             "Kopin entwickelt winzige Displays und Optiken für Militär-Headsets, Wärmebildgeräte und "
             "Augmented-Reality-Brillen.",
             "Soldaten, Industrie und Verbraucher werden zunehmend Datenbrillen tragen. Hochwertige Mikrodisplays "
             "sind das Schlüsselbauteil."),
    "OSS": ("KI-Rechner für den Einsatz",
            "One Stop Systems baut robuste Hochleistungsrechner mit GPUs für den Einsatz in Militärfahrzeugen, "
            "Flugzeugen und am Rand des Netzes (Edge).",
            "KI muss zunehmend direkt vor Ort rechnen – im Panzer, in der Drohne, im Lkw. Dafür braucht es "
            "widerstandsfähige Server."),
    "AEVA": ("4D-Lidar",
             "Aeva entwickelt Lidar-Sensoren (FMCW), die neben der Entfernung auch die Geschwindigkeit jedes Punktes messen.",
             "Autonome Autos, Lkw, Roboter und Industrie brauchen präzise 3D-Wahrnehmung. Geschwindigkeit pro Punkt "
             "ist ein echter technischer Vorsprung."),
    "DMRC": ("Digitale Wasserzeichen",
             "Digimarc versieht Produkte, Verpackungen und digitale Inhalte mit unsichtbaren Wasserzeichen – "
             "gegen Fälschungen und für besseres Recycling.",
             "In Zeiten von KI-Fälschungen und Recycling-Pflichten wird es immer wichtiger, Echtheit und Herkunft "
             "eindeutig nachzuweisen."),

    # ------------------------------------------------------- KI & Software
    "BBAI": ("KI für Verteidigung",
             "BigBear.ai liefert KI-Software für Entscheidungen in Verteidigung, Grenzschutz und Logistik, "
             "z. B. biometrische Gesichtserkennung an Flughäfen.",
             "Staaten investieren massiv in KI für Sicherheit und Verteidigung. Wer bereits Behördenaufträge hat, "
             "kann überproportional profitieren."),
    "CRNC": ("Sprach-KI im Auto",
             "Cerence entwickelt Sprachassistenten und KI-Software für Autos – sie steckt in Hunderten Millionen Fahrzeugen.",
             "Generative KI macht den Sprachassistenten im Auto zum echten Copiloten. Cerence hat die Kundenbeziehungen "
             "zu fast allen großen Autobauern."),
    "PDYN": ("KI-Software für Roboter",
             "Palladyne AI entwickelt Software, mit der Industrieroboter und Drohnen Aufgaben schnell lernen und "
             "sich selbstständig an ihre Umgebung anpassen.",
             "Roboter sind heute oft teuer zu programmieren. KI, die das vereinfacht, könnte Automatisierung auch "
             "für kleinere Firmen erschwinglich machen."),
    "AISP": ("KI-Videoanalyse",
             "Airship AI analysiert Videos, Sensor- und Bilddaten mit KI für Behörden wie Grenzschutz und Polizei.",
             "Die Datenflut aus Kameras und Sensoren ist für Menschen nicht mehr auswertbar – KI übernimmt die Sichtung."),
    "GRRR": ("KI für Smart Cities",
             "Gorilla Technology (Taiwan/UK) liefert KI-Videoanalyse, Cybersecurity und Rechenzentrums-Lösungen für "
             "Städte, Behörden und Telekom-Firmen, vor allem in Asien.",
             "Viele Schwellenländer digitalisieren ihre Städte und bauen eigene KI-Rechenzentren auf."),
    "RZLV": ("KI im Online-Handel",
             "Rezolve AI bietet Händlern KI-gestützte Suche, Beratung und Bezahlung für Online-Shops und Apps.",
             "Einkaufen per KI-Assistent könnte den Online-Handel umkrempeln. Händler suchen Lösungen, um mitzuhalten."),
    "DOMO": ("Daten- & KI-Plattform",
             "Domo ist eine Cloud-Plattform, mit der Firmen ihre Daten zusammenführen, auswerten und mit KI-Agenten "
             "automatisieren.",
             "Jedes Unternehmen will seine Daten für KI nutzbar machen. Plattformen mit vielen Bestandskunden "
             "können KI-Funktionen direkt verkaufen."),
    "TALK": ("Digitale Psychotherapie",
             "Talkspace bietet Psychotherapie per App und Video an, abgerechnet über Krankenkassen.",
             "Der Bedarf an psychologischer Hilfe übersteigt das Angebot an Praxen deutlich. Digitale Therapie "
             "macht Hilfe schneller verfügbar."),
    "COUR": ("Online-Bildung & KI",
             "Coursera ist eine globale Lernplattform mit Kursen und Abschlüssen von Universitäten und Firmen.",
             "KI verändert fast jeden Beruf – Millionen Menschen müssen sich weiterbilden. Große Lernplattformen "
             "profitieren davon."),
    "SLNH": ("Grüne Rechenzentren",
             "Soluna baut Rechenzentren direkt neben Wind- und Solarparks und nutzt deren überschüssigen Strom für KI "
             "und Bitcoin-Mining.",
             "Strom ist der größte Engpass für KI. Wer billigen, sonst verschwendeten Ökostrom nutzt, hat einen Kostenvorteil."),

    # --------------------------------------------------- Robotik, Drohnen, Mobilität
    "RCAT": ("Militär-Drohnen",
             "Red Cat baut Aufklärungsdrohnen (Black Widow) für die US-Armee und Partnerstaaten.",
             "Der Ukraine-Krieg hat gezeigt, wie wichtig kleine Drohnen sind. Westliche Armeen wollen sie in großer "
             "Zahl – und nicht aus China."),
    "UMAC": ("Drohnen-Bauteile",
             "Unusual Machines produziert Komponenten wie Motoren, Kameras und Steuerungen für Drohnen in den USA.",
             "US-Gesetze drängen chinesische Drohnenteile aus dem Markt. Heimische Zulieferer profitieren davon."),
    "DPRO": ("Drohnen-Lösungen",
             "Draganfly (Kanada) baut Drohnen für Militär, Polizei, Rettung und Industrie.",
             "Drohnen übernehmen immer mehr Aufgaben – von Aufklärung bis Lieferung. Nicht-chinesische Hersteller sind gefragt."),
    "AIRO": ("Drohnen & Luftfahrt",
             "AIRO Group vereint Militär-Drohnen, Avionik, Pilotenausbildung und die Entwicklung eines elektrischen "
             "Senkrechtstarters.",
             "Drohnen und elektrische Luftfahrt gehören zu den am stärksten wachsenden Verteidigungs- und Mobilitätsmärkten."),
    "EH": ("Autonome Flugtaxis",
           "EHang (China) baut autonome Passagierdrohnen. Der EH216-S hat in China als eines der ersten Flugtaxis "
           "weltweit die Zulassungen für den kommerziellen Betrieb erhalten.",
           "Autonome Flugtaxis könnten den Stadtverkehr ergänzen. EHang ist bei Zulassung und Praxiseinsatz weit vorne."),
    "SERV": ("Liefer-Roboter",
             "Serve Robotics betreibt autonome Gehweg-Roboter, die Essen ausliefern – u. a. für Uber Eats.",
             "Die „letzte Meile“ ist der teuerste Teil jeder Lieferung. Roboter könnten sie deutlich billiger machen."),
    "RR": ("Service-Roboter",
           "Richtech Robotics entwickelt Roboter für Gastronomie, Hotels und Pflege, z. B. Kellner- und Barista-Roboter.",
           "Personalmangel in Dienstleistungsberufen treibt die Nachfrage nach Robotern, die einfache Aufgaben übernehmen."),
    "NNDM": ("Digitale Fertigung",
             "Nano Dimension bietet 3D-Druck-Systeme für Elektronik und Industrie-Bauteile.",
             "Fertigung direkt aus der Datei verkürzt Lieferketten – wichtig für Verteidigung, Luftfahrt und Prototypen."),
    "CODA": ("3D-Sonar unter Wasser",
             "Coda Octopus baut Sonare, die unter Wasser Echtzeit-3D-Bilder liefern – für Marine, Offshore-Bau und Taucher.",
             "Unterwasser-Infrastruktur (Kabel, Windparks, Pipelines) und Seeverteidigung werden immer wichtiger."),

    # ------------------------------------------------------- Biotech & Medizintechnik
    "EDIT": ("Gen-Editing im Körper",
             "Editas Medicine entwickelt CRISPR-Therapien, die Gene direkt im Körper verändern (in vivo), "
             "z. B. zur Senkung von Cholesterin.",
             "Eine einmalige Behandlung statt lebenslanger Medikamente – gelingt das, wäre es ein Durchbruch für "
             "viele Volkskrankheiten."),
    "SANA": ("Zelltherapie ohne Abstoßung",
             "Sana Biotechnology entwickelt „unsichtbare“ (hypoimmune) Zellen, die das Immunsystem nicht abstößt – "
             "z. B. insulinproduzierende Zellen gegen Typ-1-Diabetes.",
             "Ein erster Patient produzierte Insulin ohne Immunsuppression. Das könnte Typ-1-Diabetes "
             "eines Tages heilbar machen."),
    "ALLO": ("CAR-T von der Stange",
             "Allogene entwickelt CAR-T-Zelltherapien aus Spenderzellen, die sofort verfügbar sind statt "
             "für jeden Patienten einzeln hergestellt zu werden.",
             "Günstige, sofort verfügbare Zelltherapien könnten Krebs- und Autoimmun-Behandlungen für viel mehr "
             "Patienten zugänglich machen."),
    "FATE": ("Zelltherapie aus Stammzellen",
             "Fate Therapeutics stellt Immunzellen aus induzierten Stammzellen (iPSC) her – für Autoimmunerkrankungen wie Lupus.",
             "Aus einer Zelllinie lassen sich unbegrenzt standardisierte Therapien fertigen – günstiger und skalierbar."),
    "HUMA": ("Künstliche Blutgefäße",
             "Humacyte züchtet im Labor menschliche Blutgefäße. Das erste Produkt (Symvess) ist in den USA für "
             "Gefäßverletzungen zugelassen.",
             "„Organe aus dem Labor“ könnten Transplantationen und Dialyse-Zugänge revolutionieren."),
    "QSI": ("Protein-Sequenzierung",
            "Quantum-Si hat ein Tischgerät entwickelt, das Proteine auf Einzelmolekül-Ebene entschlüsselt.",
            "Nach der Genom-Revolution ist das Proteom (alle Proteine) der nächste große Schritt für Medizin und Forschung."),
    "NAUT": ("Proteom-Analyse",
             "Nautilus Biotechnology entwickelt eine Plattform, die nahezu alle Proteine einer Probe gleichzeitig messen soll.",
             "Proteine steuern fast alle Krankheitsprozesse. Wer sie vollständig messen kann, beschleunigt die "
             "Medikamentenentwicklung."),
    "PACB": ("Langlese-DNA-Sequenzierung",
             "PacBio baut DNA-Sequenzierer, die lange DNA-Abschnitte sehr genau lesen (HiFi) – für Genetik, Krebs- und "
             "Seltene-Krankheiten-Forschung.",
             "Präzise Genome werden für Diagnostik und personalisierte Medizin immer wichtiger und billiger."),
    "MASS": ("Mobile Chemie-Analyse",
             "908 Devices baut handliche Massenspektrometer, mit denen Polizei, Militär und Zoll Drogen, Sprengstoff "
             "und Gefahrstoffe vor Ort erkennen.",
             "Labortechnik im Taschenformat bringt Analysen dorthin, wo sie gebraucht werden – z. B. gegen die "
             "Fentanyl-Krise."),
    "CTKB": ("Zell-Analyse",
             "Cytek Biosciences baut Durchflusszytometer, die mit vollem Lichtspektrum viele Zelleigenschaften "
             "gleichzeitig messen.",
             "Immuntherapien und Zellforschung brauchen immer detailliertere Zell-Analysen."),
    "DNA": ("Synthetische Biologie",
            "Ginkgo Bioworks programmiert Zellen im Auftrag (z. B. für Medikamente, Landwirtschaft) und verkauft "
            "Labor-Automatisierung und KI-Modelle für die Biologie.",
            "Biologie wird zur Ingenieurswissenschaft. Automatisierte Labore und KI könnten die Forschung um ein "
            "Vielfaches beschleunigen."),
    "CDXS": ("Enzym-Design",
             "Codexis entwickelt maßgeschneiderte Enzyme und eine neue enzymatische Herstellung von RNA-Medikamenten (ECO Synthesis).",
             "RNA-Medikamente (z. B. gegen Cholesterin) sollen bald Millionen Patienten erreichen – dafür muss die "
             "Herstellung viel günstiger werden."),
    "CLPT": ("Navigation fürs Gehirn",
             "ClearPoint Neuro liefert Navigationssysteme für millimetergenaue Eingriffe im Gehirn – auch zur "
             "Verabreichung neuer Gentherapien.",
             "Viele Gen- und Zelltherapien für Parkinson & Co. müssen direkt ins Gehirn. ClearPoint ist dafür oft "
             "der Partner der Wahl."),
    "TNYA": ("Gentherapie fürs Herz",
             "Tenaya Therapeutics entwickelt Gentherapien gegen erbliche Herzmuskelerkrankungen.",
             "Herzkrankheiten sind die häufigste Todesursache. Eine einmalige Gentherapie könnte Ursachen statt "
             "Symptome behandeln."),
    "CERS": ("Sicheres Spenderblut",
             "Cerus macht Blutprodukte mit seinem INTERCEPT-System frei von Viren, Bakterien und Parasiten.",
             "Neue Erreger tauchen immer wieder auf. Pathogen-Inaktivierung schützt die Blutversorgung vorbeugend."),
    "ALT": ("Leber & Adipositas",
            "Altimmune entwickelt Pemvidutide gegen die Fettleber-Erkrankung MASH und weitere Stoffwechselkrankheiten.",
            "Fettleber ist eine Volkskrankheit mit wenigen Therapien. Ein wirksames Medikament hätte einen riesigen Markt."),
    "SERA": ("Schwangerschafts-Diagnostik",
             "Sera Prognostics bietet einen Bluttest, der das Risiko einer Frühgeburt früh in der Schwangerschaft einschätzt.",
             "Frühgeburten sind teuer und gefährlich. Früherkennung ermöglicht gezielte Vorsorge."),
}
