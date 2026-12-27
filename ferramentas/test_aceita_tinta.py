"""aceita_tinta.py com item e desenho inventados: nada do jogo aqui"""
import re
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aceita_tinta as a  # noqa: E402


def item(efs, flags=4, antes=0):
    """efs: [(opcode, lugar, quando)]; antes = efeitos de uso, que vêm antes dos de vestir na tabela"""
    b = bytearray(0x72)
    b[:8] = b"ITM V1  "
    struct.pack_into("<I", b, 0x18, flags)
    struct.pack_into("<IHH", b, 0x6A, 0x72, antes, len(efs))
    for op, lugar, quando in [(7, 0x15, 0)] * antes + list(efs):
        e = bytearray(48)
        struct.pack_into("<H", e, 0, op)
        struct.pack_into("<iI", e, 4, 41, lugar)
        e[12] = quando
        b += e
    return bytes(b)


def test_as_21_misturas_vao_ate_o_fim_da_paleta_e_casam_com_o_iesdp():
    assert len(a.PARES) == 21 and 88 + 21 * 8 == 256
    # do IESDP: 136 ciano+magenta, 176 magenta+amarelo, 232 vermelho+azul, 248 azul+verde
    assert [a.PARES[(i - 88) // 8] for i in (88, 136, 176, 232, 248)] == [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6)]


def test_peso_ignora_vazio_e_sombra_e_divide_a_mistura():
    assert a.peso(bytes([0, 1, 2, 3])) == [0] * 7
    assert a.peso(bytes([4, 15, 16, 87])) == [2, 1, 0, 0, 0, 0, 1]
    assert a.peso(bytes([232, 239])) == [0, 0, 0, 0, 1, 1, 0]


def test_aparecem_pede_3_pontos_e_2_por_cento():
    assert a.aparecem([0] * 7) == {}
    assert a.aparecem([2, 0, 0, 0, 98, 0, 0]) == {4: 98}
    assert a.aparecem([3, 0, 0, 0, 197, 0, 0]) == {4: 98}
    assert a.aparecem([4, 0, 0, 0, 196, 0, 0]) == {0: 2, 4: 98}


@pytest.mark.parametrize("lugar, ruim", [(0, False), (6, False), (7, True), (0x16, False), (0x17, True), (0x36, False), (0x40, True), (0xFF, False)])
def test_lugar_ruim(lugar, ruim):
    assert a.lugar_ruim(lugar) is ruim


def test_efeitos_le_so_os_de_vestir_e_so_o_byte_do_lugar():
    b = item([(7, 0x15, 2), (9, 0x1E0015, 2), (1, 3, 2)], antes=2)
    assert a.efeitos(b) == [(7, 0x15, 2), (9, 0x15, 2)]


def test_ficha_separa_cor_propria_da_pessoa_e_brilho():
    efs = [(7, 0x15, 2), (7, 0x10, 0), (7, 0x34, 2), (8, 0x14, 0)]
    assert a.ficha("arma", {0, 4, 5}, efs) == ({0: "da pessoa", 4: "da pessoa", 5: "cor própria"}, [4])
    assert a.ficha("elmo", {4}, efs) == ({4: "cor própria"}, [])
    assert a.ficha("escudo", {0, 2}, [(7, 0xFF, 2)]) == ({0: "cor própria", 2: "cor própria"}, [])


def test_soltos_perdoa_o_lugar_que_tambem_tem_cor_que_segura():
    assert a.soltos([(7, 0x10, 0), (7, 0x15, 2)]) == [0x10]
    assert a.soltos([(7, 0x10, 0), (7, 0x10, 2)]) == []
    assert a.soltos([(8, 0x10, 0)]) == []


def test_o_remendo_so_mexe_no_quando_do_efeito_7_de_vestir():
    b = item([(7, 0x10, 0), (7, 0x15, 2), (8, 0x10, 0), (7, 0x14, 1)], antes=1)
    r = a.remendado(b)
    assert [i for i, (x, y) in enumerate(zip(b, r)) if x != y] == [0x72 + 48 + 12] and r[0x72 + 48 + 12] == 2
    assert a.remendado(r) == r and a.soltos(a.efeitos(r)) == [0x14]
    preso = item([(7, 0x10, 0)], flags=0)
    assert a.remendado(preso) == preso


def test_o_tph_faz_a_mesma_troca():
    t = (Path(a.__file__).parents[1] / "mods/univo_eet/lib/cor_que_segura.tph").read_text(encoding="utf-8")
    pede = dict(re.findall(r"(\w+) = (\d+)", t[t.index("ALTER_EFFECT"):]))
    assert pede == {"silent": "1", "check_headers": "0", "check_globals": "1", "match_opcode": "7", "match_timing": "0", "timing": "2"}


class Falso:
    """um jogo com um corpo (3 níveis cheios e o 4 sem a parte 0), uma espada, um elmo em branco e uma armadura"""
    BAM, ITM, INI, ARMADURA = 1000, 0x3ED, 0x802, (2,)
    PALETA = bytes(range(256)) * 4

    def __init__(self, ini="false_color=1", torto=()):
        # [vazio de 1 ponto, desenho]: quem olha só o primeiro quadro não vê nada
        faixa = {"WPLS1INV": [b"\4", bytes([64] * 50 + [4] * 5)], "WQLS1G1": [b"\4", bytes([64] * 50 + [52] * 9)], "WPLH0INV": [b"\0"], "WQLH0G1": [b"\0"]}
        for i in range(1, 5):
            faixa[f"CHMB{i}G1"] = [b"\4", bytes([40] * 30 + [76] * 30 + [64] * 30 + ([4] * 30 if i < 4 else []))]
        faixa["CHMB1SS"] = [b"\4", bytes([16] * 90 + [28] * 30)]  # cores com o numero trocado
        faixa["CHMB1A1"] = faixa["CHMB1G1"]
        self.b = {(n, 1000): b"BAM V1  " + n.encode() for n in faixa}
        self.q, self.torto = faixa, torto
        self.b["5000", self.INI] = ini.encode()
        for n, t, l, e in (("ESPADA", 20, "S1", [(7, 0x15, 2)]), ("ELMO", 7, "H0", []), ("COTA", 2, "3A", [(7, 0, 2)]), ("COTA4", 2, "4A", [(7, 0, 0)])):
            x = bytearray(item(e))
            struct.pack_into("<H", x, 0x1C, t)
            x[0x22:0x24] = l.encode()
            self.b[n, self.ITM] = bytes(x)

    def nomes(self, t):
        return {n for n, k in self.b if k == t}

    def pega(self, n, t):
        return self.b[n, t]

    # o que o programa usa de cobertura_bonecos e cor_e_figura
    def corpos(self, j):
        return [("5000", "novo", "WQL", "WQL", "WQL", [f"CHMB{i}" for i in range(1, 5)])], {}

    def pedidos(self, b):
        return struct.unpack_from("<H", b, 0x1C)[0], b[0x22:0x24].decode(), set()

    def classe(self, t):
        return {20: "arma", 7: "elmo"}.get(t)

    def abre(self, b):
        n = b[8:].decode()
        self.agora = n
        return b"BAM V1  " + struct.pack("<4xII4x", 0, 24) + (self.PALETA[::-1] if n in self.torto else self.PALETA)

    def quadros(self, b, quais):
        q = self.q[self.agora]
        return [(len(x), 1, x) for x in (q if quais is None or quais > 1 else q[:1])], None


def mede(**k):
    j = Falso(**k)
    return a.levanta(j, j, j)


def test_levanta_junta_figura_e_mapa_e_olha_todos_os_quadros():
    r = mede()
    assert r["itens"]["ESPADA"]["partes"] == {"metal": "da pessoa", "couro": "da pessoa", "armadura": "cor própria"}
    assert a.tabela_partes(r["partes"]) == {"S1": {"metal": [11, 0], "couro": [0, 15], "armadura": [89, 83]}}


def test_levanta_armadura_responde_pelo_corpo_do_nivel_dela_sem_pele_nem_cabelo():
    i = mede()["itens"]
    assert i["COTA"]["partes"] == {"metal": "cor própria", "armadura": "da pessoa"}
    assert i["COTA4"]["partes"] == {"armadura": "da pessoa"}


def test_levanta_acusa():
    assert [x[:3] for x in mede()["achados"]] == [("NÃO SEGURA", "COTA4", "4A"), ("SEM DESENHO", "ELMO", "H0")]
    assert ("CORPO", "5000", "", "cor falsa desligada no INI") in mede(ini="false_color=0")["achados"]
    assert "WPLS1INV" in [x[1] for x in mede(torto=("WPLS1INV",))["achados"] if x[0] == "FORA DO PADRÃO"]


def test_levanta_le_os_outros_movimentos_do_corpo():
    """a funda do vampiro (Y16B1SS) tinha as cores trocadas e o programa so lia o G1"""
    assert [x[1] for x in mede(torto=("CHMB1SS", "CHMB1A1"))["achados"] if x[0] == "FORA DO PADRÃO"] == ["CHMB1SS"]
    assert "FORA DO PADRÃO" not in [x[0] for x in mede()["achados"]]


def test_separa_so_perdoa_o_mesmo_achado_no_mesmo_item():
    x, y = ("NÃO SEGURA", "A", "S1", "lugar 0x10"), ("NÃO SEGURA", "B", "S1", "lugar 0x10")
    aberto, motivo = a.separa([x, y], {"comprado": {"achados": [x]}})
    assert aberto == [y] and motivo == [(*x, "de fábrica: comprado")]


def test_jogo_ilegivel_sai_com_2(tmp_path):
    assert a.main([str(tmp_path)]) == 2 and a.main([str(tmp_path), "--provar"]) == 2
    assert list(tmp_path.iterdir()) == []
