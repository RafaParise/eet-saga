"""Testes do nomes.py com fichas de mentira: nada aqui abre o jogo."""
import json
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nomes as N  # noqa: E402


def itm(geral, ident, cat=0x10, enc=0, dado=4, efeitos=(), cai=True, icone=b"IDAGG01"):
    d = bytearray(0x72 + 0x38 + 0x30 * len(efeitos))
    d[:8] = b"ITM V1  "
    struct.pack_into("<ii", d, 8, geral, ident)
    struct.pack_into("<IH", d, 0x18, 4 if cai else 0, cat)
    d[0x3A:0x3A + len(icone)] = icone
    struct.pack_into("<IIHIHH", d, 0x60, enc, 0x72, 1, 0x72 + 0x38, 0, len(efeitos))
    d[0x72], d[0x72 + 0x16], d[0x72 + 0x18] = 1, dado, 1
    for k, (op, a, b) in enumerate(efeitos):
        struct.pack_into("<HBBii", d, 0x72 + 0x38 + 0x30 * k, op, 1, 0, a, b)
    return bytes(d)


def cre(n1, n2, corpo=0x6000):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<ii", d, 8, n1, n2)
    struct.pack_into("<I", d, 0x28, corpo)
    return bytes(d)


class Falso:
    def __init__(self, arquivos, pt, en=None):
        self.arq, self.tlk, self.en = arquivos, pt, en or pt

    def ler(self, n, ext):
        return self.arq.get((n, ext), b"")

    def nomes(self, ext):
        return sorted(n for n, e in self.arq if e == ext)

    def txt(self, i):
        return self.tlk[i].strip() if 0 <= i < len(self.tlk) else ""


def classes(l, originais=None, voc=()):
    return {(x["classe"], x["arquivo"]): x for x in N.achar(l, [(e, n) for n, e in l.arq], set(voc), originais or {})}


class Nome(unittest.TestCase):
    def test_codigo(self):
        for t in ("Saralon_Dead", "None", "<NO TEXT>", "[MAINGUI BUTTON]Atacar", "(temporário) Anel", "sw1h07", "TorGal", "%nome%"):
            self.assertTrue(N.nome_codigo(t), t)
        for t in ("Adaga de <CHARNAME>", "McDonald", "Espada Longa +1", "Guarda de'Arnise", "Jaheira", "Homem-lagarto", "Nonetheless"):
            self.assertFalse(N.nome_codigo(t), t)

    def test_ingles_so_palavra_minuscula_que_o_portugues_nao_usa(self):
        voc = N.ingles([["the shield of Helm, a shield", "a drow, one drow"]], [["o drow e outro drow de Helm"]])
        self.assertIn("shield", voc)
        self.assertNotIn("drow", voc)
        self.assertNotIn("Helm", voc)
        self.assertEqual(N.classe("Rhino Shield", voc), "INGLES")
        self.assertEqual(N.classe("Escudo de Helm", voc), "")

    def test_frase(self):
        self.assertEqual(N.classe("Os trolls voltaram para casa.", set()), "FRASE")
        self.assertEqual(N.classe("Sr. Bigodes da Silva Neto", set()), "")


class Achar(unittest.TestCase):
    T = ["", "Adaga", "Adaga +1", "Garoto", "Couro", "Penitência +5", "Placas"]

    def test_vazio_so_com_corpo_e_item_so_se_cai(self):
        l = Falso({("a", "cre"): cre(-1, 3), ("b", "cre"): cre(-1, -1, 0xD300), ("c", "cre"): cre(3, 3), ("d", "itm"): itm(-1, -1), ("e", "itm"): itm(-1, -1, cai=False)}, self.T)
        self.assertEqual(set(classes(l)), {("VAZIO", "a.cre"), ("VAZIO", "d.itm")})

    def test_igual_so_quando_faz_outra_coisa(self):
        l = Falso({("a", "itm"): itm(1, 2), ("b", "itm"): itm(1, 2), ("c", "itm"): itm(1, 2, efeitos=[(142, 9, 9)])}, self.T)
        self.assertEqual(classes(l), {})  # 142 e so o icone de estado
        l.arq["d", "itm"] = itm(1, 2, dado=8)
        x = classes(l)["IGUAL", "adaga +1"]
        self.assertEqual([g["itens"] for g in x["grupos"]], [["a", "b", "c"], ["d"]])
        self.assertEqual(x["grupos"][1]["difere"], ["dano"])

    def test_irmas_que_so_citam_a_si_mesmas_fazem_o_mesmo(self):
        def arma(cita):  # a troca de empunhadura (122) cita a irma de duas maos de cada uma
            d = bytearray(itm(1, 2, efeitos=[(122, 0, 0)]))
            p = struct.unpack_from("<I", d, 0x6A)[0]
            d[p + 0x14:p + 0x1C] = cita.ljust(8, b"\0")
            return bytes(d)
        self.assertEqual(N.faz(arma(b"UV2M051"), "z0swdb91"), N.faz(arma(b"UV2M056"), "z0swdb98"))
        self.assertNotEqual(N.faz(arma(b"UV2M051"), "z0swdb91"), N.faz(arma(b"OUTRA"), "z0swdb98"))

    def test_pergaminho_leva_o_nome_da_magia(self):
        l = Falso({("a", "itm"): itm(1, 2, cat=11), ("b", "itm"): itm(1, 2, cat=11, dado=8)}, self.T)
        self.assertEqual(classes(l), {})

    def test_igual_no_original_so_se_la_o_nome_ja_era_o_mesmo(self):
        aqui = Falso({("a", "itm"): itm(1, 1), ("b", "itm"): itm(1, 1, dado=8)}, self.T)
        mesmo = Falso(dict(aqui.arq), self.T)
        self.assertEqual(classes(aqui, {"BG2": mesmo})["IGUAL", "adaga"]["original"], ["BG2"])
        cortado = Falso({("a", "itm"): itm(1, 1), ("b", "itm"): itm(1, 2, dado=8)}, self.T)  # la um e "+1" e aqui o "+1" sumiu
        self.assertEqual(classes(aqui, {"BG2": cortado})["IGUAL", "adaga"]["original"], [])

    def test_trocado(self):
        o = Falso({("a", "itm"): itm(4, 5), ("b", "itm"): itm(4, 4)}, self.T)
        self.assertIn(("TROCADO", "a.itm"), classes(Falso({("a", "itm"): itm(4, 4)}, self.T), {"IWD1": o}))
        self.assertIn(("TROCADO", "zaz.itm"), classes(Falso({("zaz", "itm"): itm(4, 4)}, self.T), {"IWD1": o}))
        certo = self.T[:5] + ["Penitência"] + self.T[6:]  # so perdeu o "+N"
        self.assertEqual(classes(Falso({("a", "itm"): itm(4, 5)}, certo), {"IWD1": o}), {})
        novo = self.T[:5] + ["Nome que um mod escreveu"] + self.T[6:]
        self.assertEqual(classes(Falso({("a", "itm"): itm(4, 5)}, novo), {"IWD1": o}), {})

    def test_outra_traducao_nao_e_troca(self):
        o = Falso({("a", "itm"): itm(1, 1), ("b", "itm"): itm(2, 2)}, ["", "Manopla", "Luva"], ["", "Gauntlet", "Glove"])
        l = Falso({("a", "itm"): itm(1, 1)}, ["", "Luva"], ["", "Gauntlet"])
        self.assertEqual(classes(l, {"BG2": o}), {})


class Listas(unittest.TestCase):
    def test_motivo_com_asterisco(self):
        x = {"classe": "TROCADO", "arquivo": "capv1.cre"}
        self.assertEqual(N.motivo(x, {"TROCADO:capv*.cre": "sim"}), "sim")
        self.assertEqual(N.motivo(x, {"IGUAL:capv*.cre": "sim"}), "")

    def test_proposta_que_cria_outra_colisao_reprova(self):
        l = Falso({("a", "itm"): itm(1, 1), ("b", "itm"): itm(1, 2)}, Achar.T)
        p = {"arquivo": "a.itm", "nome": "Adaga +1", "porque": "x"}
        self.assertEqual(len(N.conferir_propostas(l, [p])), 1)
        self.assertEqual(N.conferir_propostas(l, [{**p, "nome": "Adaga Nova"}]), [])
        self.assertEqual(len(N.conferir_propostas(l, [{**p, "arquivo": "zz.itm"}])), 1)

    def test_arquivos_da_pasta(self):
        for p in (N.MOTIVOS, N.PROPOSTAS):
            json.loads(p.read_text(encoding="utf-8"))
        props = json.loads(N.PROPOSTAS.read_text(encoding="utf-8"))
        self.assertEqual(len({p["arquivo"] for p in props}), len(props))
        self.assertTrue(all(p["porque"] and p["nome"] for p in props))


if __name__ == "__main__":
    unittest.main()
