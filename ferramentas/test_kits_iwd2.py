"""Sem jogo: magias e tabelas falsas, montadas byte a byte (as peças são as do test_habilidades_originais)."""
import json
import struct
import unittest
from pathlib import Path

import kits_iwd2 as k
from test_habilidades_originais import clab, ef, fonte, spl

HELM = {"forma": "GA", "regra": [[325, 2, 0]], "ou": [[33, 2, 0], [34, 2, 0]], "dur": "6n"}


def por_nivel(op, a, b, vezes=6, n=3):
    return spl(*[[ef(op, a, b, vezes * (i + 1))] for i in range(n)])


class Poder(unittest.TestCase):
    def resp(self, c, magia, cel="GA_X"):
        return k.achar(c, fonte(x_spl=magia), {("GA" if cel[0] == "G" else "AP", "x"): [1]})[0]

    def test_certo_em_todas_as_formas(self):
        self.assertEqual(self.resp(HELM, por_nivel(325, 2, 0)), "tem")

    def test_duracao_fixa_nao_serve(self):
        self.assertEqual(self.resp(HELM, spl([ef(325, 2, 0, 6)], [ef(325, 2, 0, 6)])), "falta")

    def test_numero_errado_nao_serve(self):
        self.assertEqual(self.resp(HELM, por_nivel(325, 1, 0)), "falta")

    def test_alternativa_escrita(self):
        m = spl(*[[ef(33, 2, 0, 6 * i), ef(34, 2, 0, 6 * i)] for i in (1, 2)])
        self.assertEqual(self.resp(HELM, m), "tem")
        self.assertEqual(self.resp(HELM, spl([ef(33, 2, 0, 6)])), "falta")

    def test_cura_pelo_nivel(self):
        c = {"forma": "GA", "regra": [[17, "2n", 0]], "dur": "0"}
        self.assertEqual(self.resp(c, spl([ef(17, 2)], [ef(17, 4)])), "tem")
        self.assertEqual(self.resp(c, spl([ef(17, 2)], [ef(17, 2)])), "falta")

    def test_passivo_nao_conta_como_uso(self):
        self.assertEqual(self.resp(HELM, por_nivel(325, 2, 0), "AP_X"), "falta")

    def test_mesmo_nome_outro_numero(self):
        c = dict(HELM, homonimo="x")
        self.assertEqual(self.resp(c, por_nivel(33, 9, 0)), "outro número")

    def test_arma_de_toque_le_o_item(self):
        c = {"forma": "GA", "arma": True, "regra": [[44, -2, 0]], "dur": "60"}
        it = bytearray(0x72 + 56)
        struct.pack_into("<IHI", it, 0x64, 0x72, 1, 0x72 + 56)
        struct.pack_into("<HH", it, 0x72 + 0x1E, 1, 0)
        for dur, r in ((60, "tem"), (70, "falta")):
            f = fonte(x_spl=spl([ef(111, 1, 0, 0, "toque")]), toque_itm=bytes(it) + ef(44, -2, 0, dur))
            self.assertEqual(k.achar(c, f, {("GA", "x"): [1]})[0], r)


class Resto(unittest.TestCase):
    def test_perdas_contra_a_classe_pura(self):
        base = k.h.poderes(clab("GA_A", "GA_A", "AP_B"))
        self.assertEqual(k.perdas(base, k.h.poderes(clab("GA_A", "****", "AP_B"))), [("a", [2])])
        self.assertEqual(k.perdas(base, k.h.poderes(clab("GA_A", "GA_A", "AP_B"))), [])
        self.assertEqual(k.perdas({}, {("AP", "spcl235"): [1]}), [("spcl235", [1])])

    def test_alinhamentos_que_faltam(self):
        cab = "2DA V1.0\n0\n L_G L_N N_E\n"
        a, b = k.alinhamentos(cab + "CLERIC_BANE 0 1 1\n"), k.alinhamentos(cab + "OHBANE 1 0 1\n")
        self.assertEqual(a["CLERIC_BANE"] - b["OHBANE"], {"L_N"})

    def test_classe_dupla_so_o_que_a_pura_pode(self):
        t = "2DA V1.0\n0\n FIGHTER CLERIC THIEF\nCLERIC 1 0 1\nOHMASK 0 0 1\n"
        self.assertEqual(k.duplas(t, "OHMASK", "CLERIC"), ["FIGHTER"])
        self.assertEqual(k.duplas(t, "OHBANE", "CLERIC"), [])

    def test_dominio_da_lista(self):
        t = "2DA V1.0\n0\n CIL CLA DOMAIN_RESREF\n0 1 0 SPPR107\n1 0 2 SPWI214\n2 0 3 **PR301\n"
        self.assertEqual(k.dominios(t), {"CIL": [(1, "sppr107")], "CLA": [(2, "spwi214")]})

    def test_poder_novo_da_tabela_nao_passa_calado(self):
        al = b"2DA V1.0\n0\n L_G\n" + b"".join(f"{o} 1\n{n} 1\n".encode() for n, (o, *_) in k.KITS.items())
        ruim, igual = spl([ef(44, 6)]), spl([ef(21, 0, 2)])
        i2 = fonte(alignmnt_2da=al, listdomn_2da=b"2DA V1.0\n0\n COG DOMAIN_RESREF\n", spin285_spl=igual, spwi110_spl=igual, spin999_spl=ruim,
                   **{f"clabcl0{i}_2da": clab("GA_SPIN970") for i in range(1, 10) if i != 5}, clabcl05_2da=clab("GA_SPIN285", "GA_SPWI110", "GA_SPIN999"))
        saga = fonte(alignmnt_2da=al, kitlist_2da=b"", weapprof_2da=("2DA V1.0\n0\n CLERIC PALADIN MONK " + " ".join(k.KITS) + "\n").encode())
        conv = {"spin285": {"nome": "Identify", "kit": "OHOGHMA", "forma": "GA", "regra": [[21, 0, 2]], "dur": "*"}}
        m = k.medir(i2, saga, conv, {}, {})
        self.assertEqual(m["OHOGHMA"]["sem conversao"], ["spin999"])
        self.assertEqual(m["OHOGHMA"]["poderes"], [("spin285", "falta", "")])

    def test_toda_conversao_tem_motivo_ou_e_igual(self):
        for n, c in json.loads(Path(k.CONVERSOES).read_text()).items():
            self.assertTrue(c.get("nao_da") or c["original"] == c["convertido"] or c["motivo"], n)


if __name__ == "__main__":
    unittest.main()
