import contextlib
import io
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo  # noqa: E402
import gerar_continuidade  # noqa: E402
import provar_lote as P  # noqa: E402


def cre(nome, xp, itens):
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x280:0x280 + len(nome)] = b"CRE V1.0", 1, nome.encode()
    struct.pack_into("<I", b, 0x18, xp)
    struct.pack_into("<II", b, 0x2BC, 0x2D4, len(itens))
    return bytes(b) + b"".join(i.encode().ljust(20, b"\0") for i in itens)


def gam(area, *fichas):
    """todas fora da equipe"""
    b = bytearray(0x40 + 352 * len(fichas))
    struct.pack_into("<II", b, 0x30, 0x40, len(fichas))
    for i, f in enumerate(fichas):
        o = 0x40 + 352 * i
        struct.pack_into("<II", b, o + 4, len(b), len(f))
        b[o + 0x18:o + 0x18 + len(area)] = area.encode()
        b += f
    return bytes(b)


class Testes(unittest.TestCase):
    def test_cobre_todos_os_companheiros_do_mod(self):
        self.assertEqual(sorted(P.FICHAS), sorted(n for n, _, _ in gerar_continuidade.COMPANHEIROS))

    def test_passos_validos_e_uma_fase_por_chamada(self):
        for modo in (False, True):
            ps = P.passos(modo)
            [foto_jogo.ler_passo(p) for p in ps]
            self.assertEqual(len({p for p in ps if "UVREF" in p}), len(P.fases(P.GRUPOS[0], modo)))
            self.assertNotIn("tecla:ctrl+space", ps)  # a despedida engolia a tecla do console

    def test_lua_tem_a_lista_de_cada_partida(self):
        t = P.lua()
        for i in range(1, 5):
            self.assertTrue(f"['uv0{i}']" in t and f"['uv1{i}']" in t)
        self.assertEqual(t.count("LeaveParty()"), 22)

    def test_compara(self):
        a = P.ler(gam("BG2600", cre("KIVAN", 10, ["SW1H01", "BOW"]), cre("KIVAN", 2, [])))
        self.assertEqual(P.comparar(a, P.ler(gam("AR0406", cre("Kivan", 10, ["BOW", "SW1H01"]))), ["Kivan"]), {"Kivan": []})
        d = P.comparar(a, P.ler(gam("AR0406", cre("Kivan", 9, ["BOW"]))), ["Kivan"])["Kivan"]
        self.assertTrue(any("xp" in x for x in d) and any("SW1H01" in x for x in d))
        self.assertEqual(P.comparar(a, {}, ["Kivan"]), {"Kivan": ["SUMIU"]})
        self.assertIn("nao na Coroa", P.comparar(a, a, ["Kivan"])["Kivan"][0])

    def test_partida_que_nao_abriu_nao_usa_save_velho(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(P.subprocess, "run"):
            for q in ("antes", "depois"):
                v = Path(t) / "grupo1" / q / "000000001-x"
                v.mkdir(parents=True)
                (v / "BALDUR.gam").write_bytes(gam("AR0406", cre("Kivan", 10, [])))
            P.partida(Path(t), Path(t), 1, False)
            self.assertEqual(P.save(Path(t) / "grupo1" / "depois"), {})
            with contextlib.redirect_stdout(io.StringIO()) as saida:
                self.assertEqual(P.main([t, t, "--grupo", "1", "--so-comparar"]), 1)
            self.assertIn("SEM PROVA", saida.getvalue())


class Despedida(unittest.TestCase):
    def test_dispensados_esperam_a_conversa(self):
        import provar_lote
        self.assertIn("foto:despediram", provar_lote.passos(True))
        self.assertNotIn("foto:despediram", provar_lote.passos())


if __name__ == "__main__":
    unittest.main()


def test_vaga_de_item_nao_e_defeito():
    import collections
    import struct
    import provar_lote as p
    anel = bytearray(0x72 + 48)
    struct.pack_into("<IHH", anel, 0x6A, 0x72, 0, 1)
    struct.pack_into("<HBBiI", anel, 0x72, 42, 1, 0, 2, 0b10)  # +2 no 2o circulo
    assert p.vagas_de_item(bytes(anel)) == {2: 2}
    a = {"memo": collections.Counter(SPWI203=1), "itens": [("RING40", (0, 0, 0))]}
    def com(**m):
        return {"memo": collections.Counter(m), "itens": a["itens"]}
    ler = lambda _: bytes(anel)  # noqa: E731
    assert p.so_vaga_de_item(a, com(SPWI203=3), ler)
    assert not p.so_vaga_de_item(a, com(SPWI203=4), ler)       # mais do que o anel da
    assert not p.so_vaga_de_item(a, com(SPWI203=3, SPWI301=1), ler)  # circulo que o anel nao da
    assert not p.so_vaga_de_item(a, com(SPWI228=2), ler)       # perdeu uma
