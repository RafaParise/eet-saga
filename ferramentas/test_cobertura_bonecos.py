"""Testes da cobertura_bonecos.py com jogo inventado (nenhum arquivo de jogo)."""
import sys
import importlib.util
import struct
import zlib
from pathlib import Path

s = importlib.util.spec_from_file_location("cob", Path(__file__).with_name("cobertura_bonecos.py"))
c = importlib.util.module_from_spec(s)
s.loader.exec_module(c)


def bam(ciclos, cheio=True, junto=False):
    """BAM V1 com os ciclos pedidos; ciclo negativo = todos os quadros vazios"""
    nf = 2
    b = b"BAM V1  " + struct.pack("<HBB3I", nf, len(ciclos), 0, 24, 0, 24 + 12 * nf + 4 * len(ciclos))
    b += struct.pack("<HHhhI", 20, 30, 0, 0, 0) + struct.pack("<HHhhI", 1, 1, 0, 0, 0)
    p, tab = 0, []
    for n in ciclos:
        b += struct.pack("<HH", abs(n), p)
        tab += [0 if n > 0 else 1] * abs(n)
        p += abs(n)
    b += struct.pack(f"<{len(tab)}H", *tab)
    return b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b) if junto else b


def itm(tipo, letras, golpes=(), duas=False, larga=True):
    b = bytearray(0x72 + 56 * len(golpes))
    b[:8] = b"ITM V1  "
    b[0x18] = (4 if larga else 0) | (2 if duas else 0)
    struct.pack_into("<H", b, 0x1C, tipo)
    b[0x22:0x24] = letras.encode().ljust(2, b" ")
    b[0x3A:0x3E] = b"ICON"
    struct.pack_into("<IH", b, 0x64, 0x72, len(golpes))
    for i, (t, pct) in enumerate(golpes):
        b[0x72 + 56 * i] = t
        struct.pack_into("<3H", b, 0x72 + 56 * i + 0x2C, *pct)
    return bytes(b)


def ini(altura, resref, esp="", velho=False, **k):
    return "\n".join(["[character_old]" if velho else "[character]", f"height_code={altura}", f"resref={resref}", "armor_max_code=1",
                      f"resref_armor_specific={esp}", *(f"{a}={b}" for a, b in k.items())]).encode()


class Falso:
    def __init__(self, r):
        self.r = r

    def nomes(self, t):
        return {n for n, x in self.r if x == t}

    def pega(self, n, t):
        return self.r[n, t]


ESPADA = itm(20, "S1", [(1, (50, 50, 0))])
MOV = ("A1", "A3", "A7", "A8", "A9", "OA7", "OA8", "OA9", "OG1", "G1")


def jogo(alturas=("WQL", "WQM", "WQS"), itens=None):
    r = {(k, c.ITM): v for k, v in (itens or {"ESPADA": ESPADA}).items()}
    for i, h in enumerate(alturas):
        r[f"600{i}", c.INI] = ini(h, f"C{i}MB")
        r[f"WP{h[2]}S1INV", c.BAM] = bam([1])
        r.update({(f"C{i}MB1{m}", c.BAM): bam([4] * 9) for m in c.CORPO_NOVO})
        r.update({(f"{h}S1{m}", c.BAM): bam([4] * 9, junto=True) for m in MOV})
    return r


def acha(r, motivos=None):
    return c.separa(c.cobertura(Falso(r))["achados"], motivos or {})[0]


def test_jogo_inteiro_nao_acusa_nada():
    assert acha(jogo()) == []


def test_arquivo_que_falta_e_dito_uma_vez():
    r = jogo()
    del r["WQMS1A3", c.BAM]
    assert [x[:4] for x in acha(r)] == [("FALTA", "WQM", "S1", "A3")]


def test_golpe_que_o_item_nao_da_nao_e_exigido():
    r = jogo()
    assert ("WQLS1A5", c.BAM) not in r and acha(r) == []
    r["PUNHAL", c.ITM] = itm(20, "S1", [(1, (0, 0, 100))])
    assert {x[3] for x in acha(r)} == {"A5"}


def test_arma_com_menos_quadros_que_o_corpo():
    r = jogo()
    r["WQSS1A1", c.BAM] = bam([4] * 8 + [2])
    (x,) = acha(r)
    assert x[:4] == ("CURTO", "WQS", "S1", "A1") and "1 de 9" in x[4] and x[4].endswith("8")


def test_corpo_raro_mais_longo_nao_acusa_a_arma():
    r = jogo()
    for i in (7, 8):
        r[f"600{i}", c.INI] = ini("WQL", f"D{i}MB")
        r.update({(f"D{i}MB1{m}", c.BAM): bam([4 if i == 7 else 90] * 9) for m in c.CORPO_NOVO})
    assert acha(r) == []


def test_direcao_vazia_so_quando_as_outras_desenham():
    r = jogo()
    r["WQSS1G1", c.BAM] = bam([4] * 7 + [-4, -4])
    (x,) = acha(r)
    assert x == ("VAZIO", "WQS", "S1", "G1", "2 direções")
    for h in ("WQL", "WQM"):
        r[f"{h}S1G1", c.BAM] = bam([4] * 7 + [-4, -4])
    assert acha(r) == []


def test_nivel_quatro_usa_o_corpo_da_classe():
    r = jogo()
    r["6000", c.INI] = ini("WQL", "C0MB", "F").replace(b"armor_max_code=1", b"armor_max_code=4")
    for n in "234":
        r.update({(f"C0M{'F' if n == '4' else 'B'}{n}{m}", c.BAM): bam([4] * 9) for m in c.CORPO_NOVO})
    assert acha(r) == []
    for m in c.CORPO_NOVO:
        del r[f"C0MF4{m}", c.BAM]
    achado = acha(r)
    assert {x[:2] for x in achado} == {("CORPO", "6000")} and len(achado) == len(c.CORPO_NOVO)


def test_escudo_usa_a_altura_do_escudo_e_velho_pede_leste():
    r = jogo(itens={"ESPADA": ESPADA, "ESCUDO": itm(12, "C1")})
    r["6000", c.INI] = ini("WQL", "C0MB", height_code_shield="WQH")
    assert {x[1] for x in acha(r) if x[2] == "C1" and x[3] == "A1"} == {"WQH", "WQM", "WQS"}
    assert "G1E" in c.movimentos(20, {"A"}, True) and "OA7" not in c.movimentos(20, {"A"}, True)


def test_motivo_tira_da_lista_e_capa_de_nivel_fica_fora():
    r = jogo(itens={"ESPADA": ESPADA, "CAPA": itm(32, "2W"), "DARDO": itm(24, "")})
    del r["WQMS1A3", c.BAM]
    assert acha(r, {"FALTA WQM S1 *": "original"}) == []
    assert c.cobertura(Falso(r))["sem letras"] == {"dardo": ["DARDO"]}


def test_bam_v2_e_item_que_nao_se_larga():
    b = b"BAM V2  " + struct.pack("<6I", 1, 1, 0, 32, 44, 48) + struct.pack("<HHhhHH", 9, 9, 0, 0, 0, 1) + struct.pack("<HH", 1, 0)
    assert c.ciclos(b) == [(1, 1)]
    assert c.pedidos(itm(20, "S1", larga=False)) is None


def test_relatorio_sai_com_as_contas():
    r = c.cobertura(Falso(jogo()))
    assert "nada" in c.relatorio(r, [], []) and r["corpos"] == 3


def test_de_fabrica_so_com_o_mesmo_achado_no_original():
    orig, r = jogo(("WQL",)), jogo(("WQL", "WQM", "WGS"))
    for x, hs in ((orig, ["WQL"]), (r, ["WQL", "WQM", "WGS"])):
        for h in hs:
            del x[f"{h}S1A3", c.BAM]
    del r["WGSS1A1", c.BAM]
    ach = c.cobertura(Falso(r))["achados"]
    mot = c.de_fabrica(ach, {"BG": c.cobertura(Falso(orig))["achados"]}, {"WGS": "WQL"})
    aberto, explicado = c.separa(ach, mot)
    assert {x[1:4] for x in aberto} == {("WQM", "S1", "A3"), ("WGS", "S1", "A1")}
    assert {x[1]: x[4] for x in explicado} == {"WQL": "de fábrica: BG", "WGS": "de fábrica: BG (WQL)"}


def test_original_sem_item_que_peca_o_boneco_nao_vira_motivo():
    orig, r = jogo(("WQL",)), jogo(("WQL",), {"MOD": itm(20, "YW", [(1, (100, 0, 0))])})
    ach = c.cobertura(Falso(r))["achados"]
    assert ach and c.de_fabrica(ach, {"BG": c.cobertura(Falso(orig))["achados"]}, {}) == {}


def test_relatorio_nomeia_o_item_culpado():
    r = jogo()
    r["CAJADO", c.ITM] = itm(20, "S1", [(1, (100, 0, 0))], duas=True)
    res = c.cobertura(Falso(r))
    txt = c.relatorio(res, *c.separa(res["achados"], {}))
    assert "| CAJADO |" in txt and "ESPADA" not in txt


def test_bases_le_a_tabela_das_racas(tmp_path):
    assert c.bases(tmp_path) == {}
    (tmp_path / "gerar_corpos.py").write_text('RACAS = {\n    "gnomo": ("G", "M", "CHM", "WQL", "WGS", .76),\n    "meio-orc": ("H", "M", "CHM", "WQL", "WHL", 1),\n}\n')
    assert c.bases(tmp_path) == {"WGS": "WQL", "WHL": "WQL"}


def test_jogo_comprado_sem_override(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.path", list(sys.path))
    monkeypatch.delitem(sys.modules, "chave_jogo", raising=False)  # outro teste ja pode ter lido o verdadeiro
    (tmp_path / "chave_jogo.py").write_text("class K:\n    def __init__(s, j):\n        s.j, s.r = j, {('ESPADA', 0x3ED): 0}\n")
    j = c.Jogo(tmp_path / "bg2", tmp_path)
    assert j.nomes(c.ITM) == {"ESPADA"} and j.k.ov == {}


def test_mesma_arte_so_byte_a_byte():
    r, igual, outro = jogo(), Falso({("WQSS1A1", c.BAM): bam([2] * 9)}), Falso({("WQSS1A1", c.BAM): bam([3] * 9)})
    r["WQSS1A1", c.BAM] = bam([2] * 9)
    del r["WQMS1A3", c.BAM]
    for x in (igual, outro):
        x.nomes_bam = x.nomes(c.BAM)
    ach = c.cobertura(Falso(r))["achados"]
    assert {x[0] for x in ach} == {"CURTO", "FALTA"}
    assert c.mesma_arte(ach, Falso(r), {"BG1": igual, "BG2": outro}) == {"CURTO WQS S1 A1": "arte original, byte a byte: BG1"}
    assert c.mesma_arte(ach, Falso(r), {"BG2": outro}) == {}


def test_reduzido_so_quando_a_origem_ja_tem_dois_pixels():
    def fino(lado):
        return bam([4] * 9).replace(struct.pack("<HH", 20, 30), struct.pack("<HH", lado, 30), 1)
    ach = [("VAZIO", "WGS", "S1", "G1", "direção 3"), ("VAZIO", "WGS", "S1", "G1", "direção 4"), ("VAZIO", "WQS", "S1", "G1", "direção 3")]
    for lado, sai in ((2, {"VAZIO WGS S1 G1"}), (3, set())):
        assert set(c.reduzidos(ach, Falso({("WQLS1G1", c.BAM): fino(lado)}), {"WGS": "WQL"})) == sai
    meio = bam([4, -4, 4, -4]).replace(struct.pack("<HH", 20, 30), struct.pack("<HH", 2, 30), 1)
    assert c.lados(meio) == [2, 1, 2, 1]


def test_corpo_com_direcao_vazia():
    r = jogo()
    r["C1MB1A6", c.BAM] = bam([4, 4, -4, -4] + [4] * 5)
    assert acha(r) == [("CORPO VAZIO", "C1MB1", "", "A6", "2 direções")]


def test_direcao_que_nenhum_corpo_desenha_nao_acusa():
    r = jogo()
    for i in range(3):
        r[f"C{i}MB1A6", c.BAM] = bam([4] * 8 + [-4])
    assert acha(r) == []


def longo():
    """o jogo de mentira com a arma nos 99 ciclos, como a de verdade"""
    r = jogo()
    r.update({(f"{h}S1{m}", c.BAM): bam([4] * 99) for h in ("WQL", "WQM", "WQS") for m in ("G1", "OG1")})
    return r


def test_corpo_inteiro_no_g1_nao_pede_os_nove():
    r = longo()
    r["6000", c.INI] = ini("WQL", "C0MB", split_bams=0)
    for i in range(1, 10):
        del r[f"C0MB1G1{i}", c.BAM]
    r["C0MB1G1", c.BAM] = bam([4] * 99)
    assert acha(r) == []
    r["6000", c.INI] = ini("WQL", "C0MB", split_bams=1)
    assert {x[3] for x in acha(r)} == {f"G1{i}" for i in range(1, 10)}


def test_ciclo_vazio_so_conta_no_arquivo_que_o_toca():
    def com(**vazio):   # os tres corpos com os 99 ciclos em cada G1*; no primeiro, os ciclos pedidos sem desenho
        r = longo()
        for m in c.TOCA:
            for i in range(3):
                r[f"C{i}MB1{m}", c.BAM] = bam([-4 if not i and k in vazio.get(m, ()) else 4 for k in range(99)])
        return acha(r)
    assert com(G14=range(45, 54)) == []   # sobra: quem toca a queda e o G15
    assert [x[:4] for x in com(G15=[50])] == [("CORPO VAZIO", "C0MB1", "", "G15")]


def test_corpo_inteiro_no_g1_com_movimento_vazio_acusa():
    r = longo()
    for m in c.TOCA:
        for i in (1, 2):
            r[f"C{i}MB1{m}", c.BAM] = bam([4] * 99)
        if m != "G1":
            del r[f"C0MB1{m}", c.BAM]
    r["6000", c.INI] = ini("WQL", "C0MB", split_bams=0)
    r["C0MB1G1", c.BAM] = bam([-4 if k == 50 else 4 for k in range(99)])
    assert [x[:4] for x in acha(r)] == [("CORPO VAZIO", "C0MB1", "", "G15")]
