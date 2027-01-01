#!/usr/bin/env python3
"""Testes do referencias.py com um jogo de mentira em memoria (nada le o jogo de verdade)."""
import struct
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import referencias as r  # noqa: E402

OBJ = "0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\n"
IDS = "7 CreateCreature(S:NewObject*,P:Location*,I:Face*DIR)\n110 LeaveAreaLUA(S:Area*,S:Parchment*,P:Point*,I:Face*DIR)\n113 ForceSpell(O:Target,I:Spell*Spell)\n" \
      "113 ForceSpellRES(S:RES*,O:Target)\n120 StartCutScene(S:CutScene*)\n173 AddJournalEntry(I:Entry*,I:Type*JourType)\n235 SetQuestDone(I:STRREF*)\n" \
      "350 LeaveAreaLUAEntry(S:Area*,S:Entry*,P:Point*,I:Face*DIR)\n372 MoveToCampaign(S:Campaign*)\n"


def bcs(*acoes):
    """(numero, texto1, texto2, 1o inteiro, x)"""
    return "".join(f'AC\n{a[0]}OB\n{OBJ}OB\n{OBJ}OB\n{OBJ}{a[3] if len(a) > 3 else 0} {a[4] if len(a) > 4 else 0} 0 0 0"{a[1]}" "{a[2]}" AC\n' for a in acoes).encode()


def are(roteiro="", saidas=(), pontos=(), atores=()):
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    d[0x94:0x9C] = roteiro.encode().ljust(8, b"\0")
    struct.pack_into("<IH", d, 0x54, len(d), len(atores))
    for c in atores:
        x = bytearray(0x110)
        x[0x80:0x88] = c.encode().ljust(8, b"\0")
        d += x
    struct.pack_into("<HI", d, 0x5A, len(saidas), len(d))
    for destino, ponto in saidas:
        x = bytearray(0xC4)
        struct.pack_into("<H", x, 0x20, 2)
        x[0x38:0x40], x[0x40:0x60] = destino.encode().ljust(8, b"\0"), ponto.encode().ljust(32, b"\0")
        d += x
    struct.pack_into("<II", d, 0x68, len(d), len(pontos))
    for p in pontos:
        d += p.encode().ljust(32, b"\0") + bytes(0x48)
    return bytes(d)


def fala(estados, respostas, acoes=()):
    """estados [(primeira, quantas, texto)], respostas [(bandeiras, texto, diario, acao, conversa, estado)]"""
    cab = 0x34
    oe, ot = cab, cab + 16 * len(estados)
    oa = ot + 32 * len(respostas)
    corpo = b"".join(struct.pack("<iIIi", t, p, q, -1) for p, q, t in estados)
    corpo += b"".join(struct.pack("<IiiII8sI", f, t, j, 0, a, c.encode().ljust(8, b"\0"), e) for f, t, j, a, c, e in respostas)
    p, idx, txt = oa + 8 * len(acoes), b"", b""
    for a in acoes:
        idx += struct.pack("<II", p + len(txt), len(a))
        txt += a.encode()
    return b"DLG V1.0" + struct.pack("<11I", len(estados), oe, len(respostas), ot, oa, 0, oa, 0, oa, len(acoes), 0) + corpo + idx + txt


class Falso:
    def __init__(self, arqs, original=None, tlk=None):
        self.arqs = {"action.ids": IDS.encode(), **arqs}
        ori = original or {}
        ext = {v: k for k, v in r.TIPOS.items()}
        self.jogo = types.SimpleNamespace(conteudo=lambda n, t: self.arqs.get(f"{n}.ids", b"") if t == 0x3F0 else ori.get(f"{n}.{ext.get(t)}"))
        self.over = {}
        self.tlk = tlk or [""] + [f"texto {i}" for i in range(1, 50)]

    def nomes(self, ext):
        return sorted(k[:-len(ext) - 1] for k in self.arqs if k.endswith("." + ext))

    def ler(self, n, ext):
        return self.arqs.get(f"{n}.{ext}", b"")

    def txt(self, i):
        return self.tlk[i] if 0 <= i < len(self.tlk) else ""


def achados(arqs, inicio="bg2600", **k):
    ex = r.Exame(Falso(arqs, **k))
    return ex, ex.alcancar([("are", inicio)])


class Roteiro(unittest.TestCase):
    def test_textos_sao_os_dois_ultimos_e_nao_o_quinto_numero(self):
        self.assertEqual(r.acoes_bcs(bcs((110, "BG0125", "x", 3)).decode()), [(110, 3, 0, False, "bg0125", "x")])

    def test_cena_criatura_e_area_que_faltam(self):
        ex, _ = achados({"bg2600.are": are("abre"), "abre.bcs": bcs((120, "cena", ""), (7, "wolfdi", ""), (110, "bg9999", ""))})
        self.assertEqual({(a[0], a[3]) for a in ex.achados}, {("TRAVA", "cena"), ("PERDA", "wolfdi"), ("TRAVA", "bg9999")})

    def test_o_que_existe_nao_e_achado_e_vira_caminho(self):
        ex, pai = achados({"bg2600.are": are("abre"), "abre.bcs": bcs((120, "cena", "")), "cena.bcs": bcs((110, "BD0103", "")), "bd0103.are": are()})
        self.assertEqual(ex.achados, set())
        self.assertEqual(r.caminho(pai, ("are", "bd0103")), ["bg2600.are", "abre.bcs", "cena.bcs", "bd0103.are"])

    def test_roteiro_que_ninguem_chama_nao_conta(self):
        ex, _ = achados({"bg2600.are": are(), "solto.bcs": bcs((120, "cena", ""))})
        self.assertEqual(ex.achados, set())

    def test_variavel_de_mod_junta_num_achado_so(self):
        ex, _ = achados({"bg2600.are": are("abre"), "abre.bcs": bcs((113, "%a%", ""), (113, "%b%", ""))})
        self.assertEqual({a[3] for a in ex.achados}, {"%...%"})

    def test_ponto_de_chegada(self):
        base = {"bd0103.are": are(pontos=("Porta",)), "bg2600.are": are("abre")}
        self.assertEqual(achados({**base, "abre.bcs": bcs((350, "bd0103", "porta"))})[0].achados, set())
        self.assertEqual({a[0] for a in achados({**base, "abre.bcs": bcs((350, "bd0103", "janela"))})[0].achados}, {"CHEGADA"})
        self.assertEqual(achados({**base, "abre.bcs": bcs((350, "bd0103", "janela", 0, 500))})[0].achados, set())

    def test_porta_que_chega_em_ponto_ausente(self):
        ex, _ = achados({"bg2600.are": are(saidas=[("bg2700", "sul")]), "bg2700.are": are(pontos=("norte",))})
        self.assertEqual({a[3] for a in ex.achados}, {"bg2700 sul"})


class Conversa(unittest.TestCase):
    def ver(self, d, **k):
        x = are(atores=("gorion",))
        c = bytearray(0x2D4)
        c[:8], c[0x2CC:0x2D4] = b"CRE V1.0", b"gorion\0\0"
        return achados({"bg2600.are": x, "gorion.cre": bytes(c), "gorion.dlg": d}, **k)[0]

    def test_pessoa_ou_porta_nao_e_arquivo(self):
        ex = self.ver(fala([(0, 1, 1)], [(0xC, 0, 0, 0, "", 0)], ['ForceSpell("jaheira",CLERIC_BLESS)']))
        self.assertEqual(ex.achados, set())
        ex = self.ver(fala([(0, 1, 1)], [(0xC, 0, 0, 0, "", 0)], ['ForceSpellRES("nada",Myself)']))
        self.assertEqual({a[3] for a in ex.achados}, {"nada"})

    def test_fala_sem_saida_e_resposta_fora(self):
        self.assertEqual({a[1] for a in self.ver(fala([(0, 0, 1)], [])).achados}, {"fala sem saida"})
        self.assertEqual({a[1] for a in self.ver(fala([(0, 5, 1)], [(8, 0, 0, 0, "", 0)])).achados}, {"resposta fora da tabela"})

    def test_texto_inexistente(self):
        self.assertEqual({a[1] for a in self.ver(fala([(0, 1, 999)], [(8, 0, 0, 0, "", 0)])).achados}, {"fala com texto inexistente"})

    def test_vazio_so_conta_se_o_ingles_tem_texto(self):
        ex = r.Exame(Falso({}, tlk=["", "", ""]))
        ex.en = ["", "", "text"]
        ex.texto("x.dlg", "fala", 1)
        self.assertEqual(ex.achados, set())
        ex.texto("x.dlg", "fala", 2)
        self.assertEqual({a[1] for a in ex.achados}, {"fala sem texto"})

    def test_diario_pela_bandeira_e_pela_acao(self):
        ex = self.ver(fala([(0, 1, 1)], [(0x11C, 0, 7, 0, "", 0)], ["AddJournalEntry(9,QUEST)"]))
        self.assertEqual(ex.diario[7], {("gorion.dlg", True)})
        self.assertEqual(ex.diario[9], {("gorion.dlg", False)})


class MagiaPorNumero(unittest.TestCase):
    """Montaron, 01/01/2027: quem fecha a missao nasce de uma magia chamada por simbolo (conversa) ou numero (roteiro)"""
    def test_nome_do_arquivo(self):
        self.assertEqual([r.nome_spl(n) for n in (1101, 2304, 3918, 4007, 0, 9001)], ["sppr101", "spwi304", "spin918", "spcl007", "", ""])

    def test_so_a_acao_cujo_inteiro_e_a_magia(self):
        ids = "31 Spell(O:Target*,I:Spell*Spell)\n30 SetGlobal(S:Name*,S:Area*,I:Value*)\n95 SpellPoint(P:Target*,I:Spell*Spell)\n331 SpellWait(S:RES*,I:Time*)\n"
        self.assertEqual(r.acoes_de_magia(ids), {31, 95})


class MagiaPorNumeroNaPartida(unittest.TestCase):
    def test_conversa_e_roteiro_chegam_em_quem_a_magia_cria(self):
        spl = bytearray(0x72 + 48)
        spl[:8] = b"SPL V1  "
        struct.pack_into("<I", spl, 0x6A, 0x72)
        struct.pack_into("<H", spl, 0x70, 1)
        struct.pack_into("<H", spl, 0x72, 135)
        spl[0x72 + 0x14:0x72 + 0x1C] = b"harpass1"
        cre = bytearray(0x2D4)
        cre[:8], cre[0x2CC:0x2D4] = b"CRE V1.0", b"lyros\0\0\0"
        base = {"spell.ids": b"3918 HARPASS_CHANGE\n", "spin918.spl": bytes(spl), "harpass1.cre": b"CRE V1.0" + bytes(0x2CC)}
        fala_ = fala([(0, 1, 1)], [(0xC, 0, 0, 0, "", 0)], ["ForceSpell(Myself,HARPASS_CHANGE)"])
        for arqs in ({"bg2600.are": are(atores=("lyros",)), "lyros.cre": bytes(cre), "lyros.dlg": fala_}, {"bg2600.are": are("rot"), "rot.bcs": bcs((113, "", "", 3918))}):
            ex, pai = achados({**base, **arqs})
            self.assertIn(("cre", "harpass1"), pai)
            self.assertEqual(ex.achados, set())


class Passagens(unittest.TestCase):
    CAMP = b"2DA V1.0\n*\nX\nSOD A * * * * * * * * * * * SODINI * * * * * * * *\n"

    def jogo(self, **mais):
        return {"bg2600.are": are("abre"), "abre.bcs": bcs((110, "bg0125", "")), "bg0125.are": are("fim"), "fim.bcs": bcs((120, "bdsodtrn", "")),
                "bdsodtrn.bcs": bcs((372, "sod", "")), "bd0103.are": are(), "campaign.2da": self.CAMP, "sodini.2da": b"2DA V1.0\n*\nV\nSTART_AREA bd0103\n", **mais}

    def test_muda_de_campanha_pela_cena_da_historia(self):
        ex = r.Exame(Falso(self.jogo()))
        c = {(d, p): x for d, p, x in r.passagens(ex, {"BG1": "bg2600"})}
        self.assertEqual(c["BG1", "SoD"][-2:], ["bdsodtrn.bcs", "bd0103.are"])

    def test_atalho_nao_vale_como_passagem(self):
        ex = r.Exame(Falso(self.jogo(**{"fim.bcs": bcs((110, "bd0103", ""))})))
        c = {(d, p): x for d, p, x in r.passagens(ex, {"BG1": "bg2600"})}
        self.assertIsNone(c["BG1", "SoD"])

    def test_campanha_inexistente(self):
        ex = r.Exame(Falso(self.jogo(**{"bdsodtrn.bcs": bcs((372, "sumiu", ""))})))
        ex.alcancar([("are", "bg2600")])
        self.assertIn("campanha sem area inicial", {a[1] for a in ex.achados})


class Triagem(unittest.TestCase):
    def test_de_nascenca_so_se_o_original_cita_o_mesmo(self):
        a = ("TRAVA", "acao 120 bcs", "abre.bcs", "cena")
        self.assertTrue(r.de_nascenca(Falso({}, original={"abre.bcs": bcs((120, "CENA", ""))}), a))
        self.assertFalse(r.de_nascenca(Falso({}, original={"abre.bcs": bcs((120, "outra", ""))}), a))
        self.assertFalse(r.de_nascenca(Falso({}), a))

    def test_motivo_por_arquivo_ou_geral(self):
        x = {("PERDA", "acao 7 cre", "a.bcs", "lobo")}
        self.assertEqual(r.sem_motivo(x, {}), list(x))
        self.assertEqual(r.sem_motivo(x, {"acao 7 cre:a.bcs:lobo": "m"}), [])
        self.assertEqual(r.sem_motivo(x, {"acao 7 cre:b.bcs:lobo": "m"}), list(x))

    def test_todo_motivo_tem_texto(self):
        import json
        m = json.loads(r.MOTIVOS.read_text(encoding="utf-8"))
        self.assertTrue(m and all(len(v) > 15 and k.count(":") >= 2 for k, v in m.items()))

    def test_recrutavel_da_partida_inicial(self):
        d = bytearray(0x40 + 0x160)
        d[:8] = b"GAMEV2.0"
        struct.pack_into("<II", d, 0x30, 0x40, 1)
        d[0x40 + 0xC:0x40 + 0x14], d[0x40 + 0x18:0x40 + 0x20] = b"KAGAIN\0\0", b"BG3353\0\0"
        self.assertEqual(r.moradores_gam(bytes(d)), [("bg3353", b"", "kagain")])


if __name__ == "__main__":
    unittest.main()
