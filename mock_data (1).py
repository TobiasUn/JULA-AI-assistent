"""
Produktdata baserad på jula.se (artikelnummer hämtade från jula.se, aug 2026).
Hyllplatser och saldon är exempeldata för demo.
Priser verifieras på jula.se/[artikelnummer].
"""

MOCK_PRODUKTER = [
    # --- VVS ---
    {
        "namn": "Rörklämma 12-15 mm, enkel (GG carat)",
        "artikelnummer": "452341",
        "kategori": "VVS",
        "beskrivning": (
            "Enkel rörklämma med väggfäste för koppar- och plaströr med "
            "ytterdiameter 12–15 mm. Tillverkad av plast. "
            "Används vid dragning av tappvatten och värmesystem."
        ),
        "pris": "Se jula.se/452341",
        "hyllplats_partille": "Hylla B12, Fack 3",
        "saldo_partille": "47 st",
    },
    {
        "namn": "Rörklämma, ABS-plast (Gelia)",
        "artikelnummer": "450126",
        "kategori": "VVS",
        "beskrivning": (
            "Rörklämma tillverkad av slagkraftig ABS-plast. "
            "För fastsättning av rör vid vägg eller tak."
        ),
        "pris": "Se jula.se/450126",
        "hyllplats_partille": "Hylla B12, Fack 4",
        "saldo_partille": "62 st",
    },
    {
        "namn": "T-koppling 12 mm, klämringskoppling (GG carat)",
        "artikelnummer": "452138",
        "kategori": "VVS",
        "beskrivning": (
            "T-koppling med klämring för 12 mm rör. "
            "Används för att dela en vattenledning i två grenar."
        ),
        "pris": "Se jula.se/452138",
        "hyllplats_partille": "Hylla B14, Fack 2",
        "saldo_partille": "23 st",
    },
    {
        "namn": "Radiatorventil (termostatventil)",
        "artikelnummer": "430202",
        "kategori": "VVS",
        "beskrivning": (
            "Termostatventil i mässing som reglerar rumstemperatur automatiskt "
            "genom att strypa flödet i radiatorn. "
            "Vanlig i svenska villor och lägenheter."
        ),
        "pris": "Se jula.se/430202",
        "hyllplats_partille": "Hylla B15, Fack 1",
        "saldo_partille": "8 st",
    },
    # --- El och belysning ---
    {
        "namn": "Grenuttag 3-vägs 3 m (Anslut)",
        "artikelnummer": "015728",
        "kategori": "El och belysning",
        "beskrivning": (
            "Trebent grenuttag med petsäkra och jordade uttag samt 3 meters kabel. "
            "För inomhusbruk. Används för att koppla flera apparater till ett vägguttag."
        ),
        "pris": "Se jula.se/015728",
        "hyllplats_partille": "Hylla D04, Fack 5",
        "saldo_partille": "31 st",
    },
    {
        "namn": "Jordfelsbrytare IP44 30 mA (Anslut)",
        "artikelnummer": "402327",
        "kategori": "El och belysning",
        "beskrivning": (
            "Portabel jordfelsbrytare som löser ut vid 30 mA läckström och bryter "
            "strömmen inom 30 ms. IP44-klassad för utomhusbruk. "
            "Har test- och återställningsknapp. Max 3680 W."
        ),
        "pris": "Se jula.se/402327",
        "hyllplats_partille": "Hylla D06, Fack 2",
        "saldo_partille": "9 st",
    },
    {
        "namn": "Skarvsladd 20 m IP20 (Anslut)",
        "artikelnummer": "403197",
        "kategori": "El och belysning",
        "beskrivning": (
            "Jordad förlängningssladd 20 meter för inomhusbruk. "
            "Petsäkrat uttag, max 3600 W."
        ),
        "pris": "Se jula.se/403197",
        "hyllplats_partille": "Hylla D08, Fack 1",
        "saldo_partille": "14 st",
    },
    # --- Verktyg ---
    {
        "namn": "Skruvdragare Kit 35 Nm 2,0 Ah 18 V (Meec Tools Multiseries 18 V)",
        "artikelnummer": "030725",
        "kategori": "Verktyg och maskiner",
        "beskrivning": (
            "Lättanvänd batteridriven skruvdragare 18 V med 35 Nm vridmoment, "
            "steglös hastighetsreglering och LED-belysning. "
            "Levereras med 2,0 Ah batteri och laddare. Borrar upp till 20 mm i trä."
        ),
        "pris": "Se jula.se/030725",
        "hyllplats_partille": "Hylla E03, Fack 2",
        "saldo_partille": "12 st",
    },
    {
        "namn": "Snickarhammare (HARD HEAD)",
        "artikelnummer": "100031",
        "kategori": "Verktyg och maskiner",
        "beskrivning": (
            "Snickarhammare smidd ur ett stycke stål med gummihandtag. "
            "Passar för spikarbete i trä och allmänt snickeri."
        ),
        "pris": "Se jula.se/100031",
        "hyllplats_partille": "Hylla E07, Fack 3",
        "saldo_partille": "19 st",
    },
    {
        "namn": "Skruvmejselsats 4 delar, spår och phillips (BAHCO)",
        "artikelnummer": "006868",
        "kategori": "Verktyg och maskiner",
        "beskrivning": (
            "Sats med fyra skruvmejslar: två spårskruvmejslar och två phillipsmejslar. "
            "Ergonomiskt handtag från BAHCO."
        ),
        "pris": "Se jula.se/006868",
        "hyllplats_partille": "Hylla E06, Fack 1",
        "saldo_partille": "25 st",
    },
    # --- Kläder och skydd ---
    {
        "namn": "Arbetshandskar strl 10, vattentäta (Blåkläder)",
        "artikelnummer": "026313",
        "kategori": "Kläder och skydd",
        "beskrivning": (
            "Vattentäta arbetshandskar i PU och polyester med fleecefoder. "
            "Ger termiskt skydd och bra grepp i blöta och kalla miljöer."
        ),
        "pris": "Se jula.se/026313",
        "hyllplats_partille": "Hylla A05, Fack 2",
        "saldo_partille": "17 st",
    },
]
