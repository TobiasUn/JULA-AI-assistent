import tempfile
import unittest
from pathlib import Path

import jula_agent
from mock_data import MOCK_PRODUKTER
from produktdata import ProduktdataFel, las_csv


class CsvTest(unittest.TestCase):
    def setUp(self):
        mapp = tempfile.TemporaryDirectory()
        self.addCleanup(mapp.cleanup)
        self.addCleanup(jula_agent.anvand_produkter, MOCK_PRODUKTER)
        self.fil = Path(mapp.name) / "produkter.csv"

    def las(self, text, kodning="utf-8"):
        self.fil.write_bytes(text.encode(kodning))
        return las_csv(self.fil)

    def fraga(self, text, fraga):
        jula_agent.anvand_produkter(self.las(text)[0])
        return jula_agent.stall_fraga(fraga)

    def test_exempelfilen_ger_samma_data_som_mock(self):
        fil = Path(__file__).with_name("exempel_produkter.csv")
        self.assertEqual(las_csv(fil), (MOCK_PRODUKTER, []))

    def test_excel_windows_1252(self):
        text = "Art.nr;Benämning;Pris;Lagersaldo\r\n30725;Såg;1 299,90;4\r\n"
        [p], _ = self.las(text, "cp1252")
        self.assertEqual(p["artikelnummer"], "030725")
        self.assertEqual(p["namn"], "Såg")
        self.assertEqual(p["pris"], "1299,90 kr")
        self.assertEqual(p["saldo_partille"], "4 st")

    def test_avgransare(self):
        for tecken in ";,\t":
            with self.subTest(tecken):
                [p], _ = self.las(f'namn{tecken}artnr{tecken}pris\n"Såg{tecken} liten"{tecken}1{tecken}99\n')
                self.assertEqual((p["namn"], p["pris"]), (f"Såg{tecken} liten", "99 kr"))

    def test_ofullstandiga_rader_rapporteras(self):
        produkter, overhoppade = self.las("namn;artikelnummer\nSåg;1\n;2\n\nHammare;\nTång;3\n")
        self.assertEqual([p["namn"] for p in produkter], ["Såg", "Tång"])
        self.assertEqual(overhoppade, [3, 5])

    def test_oanvandbara_filer(self):
        for text in ("", "namn;pris\nSåg;9\n", "namn;artikelnummer\n"):
            with self.subTest(text), self.assertRaises(ProduktdataFel):
                self.las(text)
        with self.assertRaises(ProduktdataFel):
            las_csv(self.fil.with_name("finns_inte.csv"))

    def test_agenten_svarar_fran_filen(self):
        svar = self.fraga("namn;artikelnummer;hyllplats;saldo;pris\nMotorsåg;7;Hylla Z9;3;999\n", "Har vi motorsåg?")
        self.assertEqual(svar, "Ja! Motorsåg (art.nr 000007) finns på Hylla Z9. Saldo: 3 st. Pris: 999 kr.")

    def test_slut_i_lager_ger_inte_ja(self):
        svar = self.fraga("namn;artikelnummer;saldo\nMotorsåg;7;0\n", "Har vi motorsåg?")
        self.assertTrue(svar.startswith("Den är slut just nu."), svar)

    def test_saknade_varden(self):
        svar = self.fraga("namn;artikelnummer\nMotorsåg;7\n", "Var finns motorsåg?")
        self.assertIn("okänd hyllplats. Saldo: okänt. Pris: okänt.", svar)


if __name__ == "__main__":
    unittest.main()
