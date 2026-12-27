#!/usr/bin/env python3
"""P184: a conversa que a area poe no ator (0x48) tambem diz onde a missao comeca. Uso: python3 ferramentas/test_missoes.py"""
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import missoes  # noqa: E402


def area(*atores):
    d = bytearray(0x11C + 0x110 * len(atores))
    d[:8] = b"AREAV1.0"
    struct.pack_into("<IH", d, 0x54, 0x11C, len(atores))
    for i, (conversa, criatura) in enumerate(atores):
        p = 0x11C + 0x110 * i
        d[p + 0x48:p + 0x50] = conversa.encode().ljust(8, b"\0")
        d[p + 0x80:p + 0x88] = criatura.encode().ljust(8, b"\0")
    return bytes(d)


def ficha(conversa):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<ii", d, 8, 77, 77)
    d[0x2CC:0x2D4] = conversa.encode().ljust(8, b"\0")
    return bytes(d)


def conversa(entrada):
    d = bytearray(0x34 + 32)
    d[:8] = b"DLG V1.0"
    struct.pack_into("<II", d, 0x10, 1, 0x34)
    struct.pack_into("<Iii", d, 0x34, 0x10, 0, entrada)
    return bytes(d)


class Jogo:
    def __init__(self, pasta, arquivos):
        self.arq = arquivos
        lua = Path(pasta) / "bgee.lua"
        lua.write_text("createQuest ( 500 )\ncreateEntry ( 500, -1, 501, {}, nil )\ncreateQuest ( 600 )\ncreateEntry ( 600, -1, 601, {}, nil )\n", encoding="utf-8")
        self.over = {"bgee.lua": lua}

    def nomes(self, tipo):
        return [n for n, t in self.arq if t == tipo]

    def ler(self, nome, tipo):
        return self.arq.get((nome, tipo), b"")

    def txt(self, n):
        return f"texto {n}"


class Teste(unittest.TestCase):
    def levantar(self, **atores):
        arq = {("ar0300", "are"): area(*atores["atores"]), ("guarda", "cre"): ficha("dficha"),
               ("dator", "dlg"): conversa(501), ("dficha", "dlg"): conversa(601)}
        with tempfile.TemporaryDirectory() as t:
            linhas, sem, _ = missoes.levantar(Jogo(t, arq))
        return {(x["missao"], x["area"], x["quem"]) for x in linhas}, sem

    def test_conversa_do_ator_da_o_lugar(self):
        linhas, sem = self.levantar(atores=[("DATOR", "GUARDA")])
        self.assertIn((500, "ar0300", 77), linhas)
        self.assertNotIn(500, sem)

    def test_sem_conversa_no_ator_so_vale_a_da_ficha(self):
        for vazio in ("", "None"):
            linhas, sem = self.levantar(atores=[(vazio, "GUARDA")])
            self.assertEqual(({(600, "ar0300", 77)}, [500]), (linhas, sem))


class Guia(unittest.TestCase):
    def test_bgee_repetido_nao_duplica(self):
        jogo = "function buildQuestsTable()\n\tquests = {}\n\tcreateQuest ( 5 )\nend\n\nfontcolors = 1\n"
        um = missoes.texto_bgee(jogo, [(7, 5)])
        self.assertEqual(um, missoes.texto_bgee(um, [(7, 5)]))
        self.assertEqual({5: [7]}, missoes.diario(um)[0])
        self.assertLess(um.index("createEntry"), um.index("\nend"))  # fora da funcao a tabela quests ainda nao existe e o jogo nao abre (26/12)
        self.assertEqual(jogo, missoes.sem_marca(um))
        velho = jogo + missoes.MARCA + "\ncreateEntry\t( 5, -1, 7, {}, nil )\n"  # o bloco de 25/12, no fim
        self.assertEqual(um, missoes.texto_bgee(velho, [(7, 5)]))

    def test_cadeia_segue_quem_cria_e_companheiro_so_sem_area(self):
        cita = conversa(1)
        acao = b'CreateCreature("monstro",[1.2],S)'
        d = bytearray(cita) + struct.pack("<II", len(cita) + 8, len(acao)) + acao
        struct.pack_into("<II", d, 0x28, len(cita), 1)
        arq = {("dguarda", "dlg"): bytes(d), ("dmonstro", "dlg"): conversa(501), ("monstro", "cre"): ficha("dmonstro"), ("guarda", "cre"): ficha("dguarda")}
        with tempfile.TemporaryDirectory() as t:
            jogo = Jogo(t, arq)
            self.assertEqual({"dmonstro": ({"ar0300"}, None)}, missoes.cadeia(jogo, ["dmonstro"], {"guarda": {"ar0300"}}, {}, {}))
            self.assertEqual({"dmonstro": (set(), 9)}, missoes.cadeia(jogo, ["dmonstro"], {"guarda": {"ar0300"}}, {}, {"dguarda": 9}))


if __name__ == "__main__":
    unittest.main()


class _Jogo:
    def nomes(self, _t):
        return ["noober"]

    def ler(self, _n, _t):
        import struct
        return b"CRE V1.0" + struct.pack("<ii", 7, 9)

    def txt(self, n):
        return {9: "Noober"}.get(n, "")


def test_sem_diario_poe_nome_e_pessoa_e_acusa_o_que_falta():
    import missoes as mi
    item = {"nome": "Noober", "area": "bg4800", "criatura": "noober"}
    lua, ruim = mi.sem_diario(_Jogo(), {"bg48": 5}, [item, {**item, "nome": "Poço", "criatura": ""}])
    assert "[5] = {{[[Noober]], 9}, {[[Poço]], 0}}" in lua and ruim == []
    _lua, ruim = mi.sem_diario(_Jogo(), {"bg48": 5}, [{**item, "criatura": "ninguem"}, {**item, "area": "zz0000"}])
    assert len(ruim) == 2


def test_lista_sem_diario_nao_repete_nome_no_mesmo_lugar():
    import json

    import missoes as mi
    itens = json.loads(mi.SEM_DIARIO.read_text(encoding="utf-8"))
    chaves = [(x["nome"], mi.grupo(x["area"])) for x in itens]
    assert len(set(chaves)) == len(chaves) and len({x["nome"] for x in itens}) == len(itens)


def acao(n, inteiros, fim='"" ""'):
    """uma acao de BCS como o jogo grava: tres objetos e os inteiros"""
    alvo = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
    return f"AC\n{n}OB\n{alvo}OB\n{alvo}OB\n{alvo}{inteiros}{fim} AC\n"


def test_anotacao_de_roteiro_e_lida_pelo_numero_e_nao_pelo_alvo():
    """26/12: o leitor pegava o primeiro 0 do alvo e lia 0 de 951 anotacoes de roteiro"""
    t = acao(30, "1 0 0 0 0", '"GLOBALUVCHEGOU1" ""') + acao(173, "302104 0 0 4 0") + acao(269, "0 0 0 0 0") + acao(235, "77 0 0 0 0") + acao(263, "88 0 0 0 0")
    assert missoes.entradas_bcs(t) == {302104: False, 77: True}
