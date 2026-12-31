"""Testes da cor_e_figura.py com jogo inventado (nenhum arquivo de jogo)."""
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cor_e_figura as c  # noqa: E402

CINZA, AZUL, VERMELHO = (150, 150, 150), (30, 60, 200), (200, 30, 30)
GRAUS = [[CINZA] * 12, [AZUL] * 12, [VERMELHO] * 12]


def bam(px, pal=None, junto=False, rle=False):
    """BAM V1 de um quadro com os pontos pedidos, em uma linha"""
    pal = pal or {}
    corpo = bytes(px)
    if rle:
        corpo = b"".join(bytes([0, n - 1]) if v == 0 else bytes([v]) * n for v, n in rle)
    b = b"BAM V1  " + struct.pack("<HBB3I", 1, 1, 0, 24, 40, 40 + 1024)
    b += struct.pack("<HHhhI", len(px), 1, 0, 0, 40 + 1024 + 2 | (0 if rle else 1 << 31)) + struct.pack("<HH", 1, 0)
    b += b"".join(bytes([*pal.get(i, (0, 0, 0))[::-1], 0]) for i in range(256)) + struct.pack("<H", 0) + corpo
    return b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b) if junto else b


def bam2(a, b):
    """BAM V1 de dois quadros, um por ciclo: as duas peças da figura do inventário"""
    d = 24 + 24 + 8 + 1024 + 4
    return (b"BAM V1  " + struct.pack("<HBB3I", 2, 2, 0, 24, 56, 56 + 1024) + struct.pack("<HHhhI", len(a), 1, 0, 0, d | 1 << 31) + struct.pack("<HHhhI", len(b), 1, 0, 0, d + len(a) | 1 << 31)
            + struct.pack("<4H", 1, 0, 1, 1) + bytes(1024) + struct.pack("<2H", 0, 1) + bytes(a) + bytes(b))


def itm(tipo=20, letras="S1", tintas=((0x10, 0),), icone="ICO"):
    b = bytearray(0x72 + 48 * (len(tintas) + 1))
    b[:8] = b"ITM V1  "
    b[0x18] = 4
    struct.pack_into("<H", b, 0x1C, tipo)
    b[0x22:0x24] = letras.encode()
    b[0x3A:0x3A + len(icone)] = icone.encode()
    struct.pack_into("<IH", b, 0x64, 0x72, 0)
    struct.pack_into("<IHH", b, 0x6A, 0x72, 1, len(tintas))  # o efeito 0 é de golpe, não de uso
    struct.pack_into("<HBBiI", b, 0x72, 7, 0, 0, 2, 0x35)
    for i, (lugar, cor) in enumerate(tintas, 1):
        struct.pack_into("<HBBiI", b, 0x72 + 48 * i, 7, 0, 0, cor, lugar)
    return bytes(b)


INI = b"[animation]\r\nanimation_type=6000\r\n[character]\r\nresref=%s\r\nheight_code=%s\r\n"
METAL, COURO = [5] * 40, [55] * 10


class Falso:
    def __init__(self, itens, bams=(), alturas=("WQL",)):
        self.r = {(n, c.cob.ITM): b for n, b in itens.items()}
        padrao = {"ICO": bam([9] * 50, {9: CINZA}), "WPLS1INV": bam(METAL + COURO), "WQLS1G1": bam(METAL + COURO)}
        self.r |= {(n, c.cob.BAM): b for n, b in {**padrao, **dict(bams)}.items() if b}
        self.r |= {(f"600{i}", c.cob.INI): INI % (b"CHM", a.encode()) for i, a in enumerate(alturas)}

    def nomes(self, t):
        return {n for n, x in self.r if x == t}

    def pega(self, n, t):
        return self.r[n, t]


def corre(itens, bams=(), grandes=None, **k):
    return c.levanta(Falso(itens, bams, **k), GRAUS, grandes=grandes)


def test_item_certo_nao_acusa():
    f, a = corre({"X": itm()})
    assert a == [] and f["X"]["distância"] == 0 and f["X"]["pintado"] == 0.8


def test_figura_com_a_migalha_do_cabo_na_frente_mede_a_arma_inteira():
    f, a = corre({"X": itm()}, {"WPLS1INV": bam2(COURO[:7], METAL)})  # S2 no jogo: 7 pontos de cabo no primeiro quadro, a lâmina no segundo
    assert a == [] and f["X"]["pintado"] > 0.8 and f["X"]["distância"] == 0
    assert c.pontos(bam2(METAL, COURO), None)[1] == c.pontos(bam(METAL), 1)[1]  # peça principal na frente: a segunda não entra na conta


def test_efeito_de_golpe_nao_e_tinta():
    assert c.tintas(itm(tintas=((0x10, 1), (0x14, 2)))) == {0x10: 1, 0x14: 2}


def test_le_comprimido_e_com_repeticao():
    b = bam([0, 0, 0, 5, 5], rle=[(0, 3), (5, 2)])
    assert c.quadros(b)[0] == [(5, 1, bytes([0, 0, 0, 5, 5]))]
    assert c.quadros(c.abre(bam([5, 6], junto=True)))[0] == [(2, 1, bytes([5, 6]))]


def test_partes_e_faixas_misturadas():
    assert [c.parte(i) for i in (0, 3, 4, 15, 16, 87)] == [None, None, (0, 0), (0, 11), (1, 0), (6, 11)]
    assert c.parte(0x58)[0] == 1 and c.parte(0x70)[0] == 0 and c.parte(0xB0)[0] == 3 and c.parte(0xFF)[0] == 4
    assert all(p[1] < 12 for i in range(4, 256) if (p := c.parte(i)))


def test_parte_so_na_figura_so_no_mapa_e_em_lugar_nenhum():
    x = {"X": itm(tintas=((0x10, 0), (0x14, 1)))}
    assert corre(x)[1] == []
    assert corre(x, {"WQLS1G1": bam(METAL)})[1] == [("SÓ NA FIGURA", "X", "S1", "couro")]
    assert corre(x, {"WPLS1INV": bam(METAL)})[1] == [("SÓ NO MAPA", "X", "S1", "couro")]
    assert corre(x, {"WPLS1INV": bam(METAL), "WQLS1G1": bam(METAL)})[1] == [("NEM APARECE", "X", "S1", "couro")]


def test_dois_pontos_soltos_nao_provam_parte():
    x = {"X": itm(tintas=((0x10, 0), (0x14, 1)))}
    assert corre(x, {"WPLS1INV": bam(METAL + [55] * 2), "WQLS1G1": bam(METAL)})[1] == []


def test_arma_que_pinta_o_elmo():
    assert corre({"X": itm(tintas=((0x10, 0), (0x35, 1)))})[1] == [("OUTRO LUGAR", "X", "S1", "elmo")]


def test_cor_que_pinta_tudo_nao_acusa_parte():
    f, a = corre({"X": itm(tintas=((0xFF, 1),))}, {"WQLS1G1": bam(METAL)})
    assert a == [] and f["X"]["pintado"] == 1


def test_sem_tinta_nao_inventa_cor():
    f, _ = corre({"X": itm(tintas=())})
    assert f["X"]["distância"] is None and f["X"]["pintado"] == 0


def test_figura_azul_de_icone_cinza_fica_longe():
    f, _ = corre({"X": itm(tintas=((0x10, 1),)), "Y": itm()})
    assert f["X"]["distância"] > 30 > f["Y"]["distância"]
    assert f["X"]["cor da figura"] == "#1e3cc8" and f["X"]["cor do ícone"] == "#969696"


def test_altura_sem_a_parte():
    x = {"X": itm(tintas=((0x10, 0), (0x14, 1)))}
    b = {"WQMS1G1": bam(METAL + COURO), "WQSS1G1": bam(METAL)}
    assert corre(x, b, alturas=("WQL", "WQM", "WQS"))[1] == [("ALTURA", "WQS", "S1", "couro")]


def test_altura_que_o_comum_tambem_nao_tem_nao_e_do_ampliado():
    x = {"X": itm(letras="V1", tintas=((0x10, 0), (0x14, 1)))}
    b = {"WQLV1G1": bam(METAL + COURO), "WQMV1G1": bam(METAL + COURO), "WQSV1G1": bam(METAL), "WQSS1G1": bam(METAL)}
    a = ("WQL", "WQM", "WQS")
    assert ("ALTURA", "WQS", "V1", "couro") in corre(x, b, alturas=a)[1]
    assert corre(x, b, alturas=a, grandes={"V1": "S1"})[1] == []
    assert ("ALTURA", "WQS", "V1", "couro") in corre(x, {**b, "WQSS1G1": bam(METAL + COURO)}, alturas=a, grandes={"V1": "S1"})[1]


def test_arquivo_que_falta_e_da_outra_ferramenta():
    f, a = corre({"X": itm()}, {"WQLS1G1": None})
    assert a == [] and f["X"]["sem desenho"]


def ficha(tipo="espada", letras="S1", d=1.0, **k):
    return {"tipo": tipo, "classe": "arma", "letras": letras, "ícone": "I", "tintas": [], "distância": d, "cor do ícone": "a", "cor da figura": "b", **k}


def test_regua_e_95_por_cento_e_pede_20_itens():
    assert c.regua({"A": {str(i): ficha(d=float(i)) for i in range(1, 101)}}) == {"arma": 95.0}
    assert c.regua({"A": {str(i): ficha(d=1.0) for i in range(19)}}) == {}


def test_letras_de_outro_tipo():
    la = {"A": {"E": ficha(), "M": ficha("machado", "AX")}}
    aqui = {"X": ficha("machado", "S1"), "Y": ficha("machado", "AX"), "Z": ficha("machado", "ZZ")}
    assert c.compara(aqui, la, {}) == [("LETRAS", "X", "S1", "machado com boneco de espada")]
    assert c.compara({"X": ficha("machado", "S1")}, {"A": {**la["A"], "F": ficha("machado", "S1")}}, {}) == []  # um jogo comprado já faz
    assert c.compara(aqui, {}, {}) == []


def test_cor_so_acima_da_regua():
    r = c.compara({"X": ficha(d=9.0), "Y": ficha(d=8.0), "Z": ficha(d=None)}, {}, {"arma": 8.0})
    assert [x[:2] for x in r] == [("COR", "X")]


def test_de_fabrica_so_se_for_igual():
    a = [("COR", "X", "S1", "d"), ("ALTURA", "WQS", "S1", "couro")]
    la, faltas = {"A": {"X": ficha()}}, {"A": [("ALTURA", "WQS", "S1", "couro")]}
    assert c.separa(a, {"X": ficha()}, la, faltas)[0] == []
    aberto, _ = c.separa(a, {"X": ficha(**{"tintas": [(16, 1)]})}, la, {"A": []})
    assert [x[0] for x in aberto] == ["COR", "ALTURA"]


def test_item_portado_com_outro_nome_e_de_fabrica():
    a, m = c.separa([("COR", "Z0X", "S1", "d")], {"Z0X": ficha()}, {"A": {"X": ficha()}}, {"A": []})
    assert a == [] and m[0][4] == "de fábrica: A"


def test_arte_original_so_explica_parte_que_falta():
    f = {"X": ficha(arte=["1", "2"], tintas=[(16, 9)])}
    la = {"A": {"E": ficha(arte=["1", "2"])}}
    aberto, m = c.separa([("SÓ NO MAPA", "X", "S1", "couro"), ("NEM APARECE", "X", "S1", "pele")], f, la, {"A": []})
    assert not aberto and m[0][4] == "arte original: A" and m[1][4].startswith("sem efeito")
    assert len(c.separa([("SÓ NO MAPA", "X", "S1", "couro")], {"X": ficha(arte=["1", "3"], tintas=[(16, 9)])}, la, {"A": []})[0]) == 1


def test_motivo_escrito_vale_so_para_o_achado_e_o_item_dele():
    f = {"X": ficha(), "Y": ficha()}
    aberto, m = c.separa([("LETRAS", "X", "S1", ""), ("LETRAS", "Y", "S1", "")], f, {}, {}, motivos={"LETRAS X": "porque sim", "COR *": "outro"})
    assert [x[1] for x in aberto] == ["Y"] and [x[4] for x in m] == ["porque sim"]


def test_altura_da_raca_nova_responde_pela_de_origem():
    a, la = [("ALTURA", "WUN", "DD", "metal")], {"A": [("ALTURA", "WQN", "DD", "metal")]}
    assert c.separa(a, {}, {"A": {}}, la, {"WUN": "WQN"})[0] == [] and c.separa(a, {}, {"A": {}}, la)[0]


def test_boneco_ampliado_responde_pelo_comum():
    a = [("SÓ NA FIGURA", "X", "V1", "metal"), ("ALTURA", "WUN", "V1", "metal"), ("COR", "X", "V1", "d")]
    la = {"A": [("SÓ NA FIGURA", "OUTRO", "BW", "metal"), ("ALTURA", "WQN", "BW", "metal"), ("COR", "X", "BW", "d")]}
    f = {"X": ficha(letras="V1", tintas=[(16, 9)])}
    aberto, m = c.separa(a, f, {"A": {}}, la, {"WUN": "WQN"}, grandes={"V1": "BW"})
    assert [x[0] for x in aberto] == ["COR"] and all("BW ampliado" in x[4] for x in m) and len(m) == 2
    assert len(c.separa(a, f, {"A": {}}, la, {"WUN": "WQN"}, grandes={"V1": "CL"})[0]) == 3


def test_le_as_letras_do_componente_1200(tmp_path):
    assert c.ampliadas(tmp_path) == {}
    (tmp_path / "univo_eet/lib").mkdir(parents=True)
    (tmp_path / "univo_eet/lib/gigantes.tph").write_text("  PATCH_IF ~%uv_l%~ STRING_EQUAL_CASE ~AX~ BEGIN\n    WRITE_ASCII 0x22 ~V0~ #2\n  END\n")
    assert c.ampliadas(tmp_path) == {"V0": "AX"}


def test_cor_diz_como_e_no_comprado():
    a, _ = c.separa([("COR", "X", "S1", "d")], {"X": ficha(tintas=[(16, 9)])}, {"A": {"X": ficha(d=3.0)}}, {"A": []})
    assert a[0][3] == "d; no comprado, A: 3.0, figura b"


def prepara(aqui, la, bams=()):
    j, o = Falso({"X": aqui}, bams), Falso({"X": la}, bams)
    arte = c.Arte(j, GRAUS)
    return c.conserta(j, arte, c.levanta(j, GRAUS, arte)[0], {"A": o}, {"A": c.levanta(o, GRAUS)[0]})


def test_conserto_devolve_a_tinta_que_combina():
    r = prepara(itm(tintas=((0x10, 1),)), itm(tintas=((0x10, 0),)))
    assert r["X"][1:] == (0.0, "A", [(7, 0, 0x10, 0, 0)]) and r["X"][0] > 30


def test_conserto_nao_piora_nem_mexe_em_boneco_trocado():
    assert prepara(itm(tintas=((0x10, 0),)), itm(tintas=((0x10, 1),))) == {}
    b = {"WPLS2INV": bam(METAL), "WQLS2G1": bam(METAL)}
    assert prepara(itm(tintas=((0x10, 1),)), itm(letras="S2"), b) == {}


def test_conserto_mede_contra_o_icone_daqui():
    """o ícone deste jogo é azul (retrô): a tinta cinza do comprado combinava com o de lá, não com este"""
    assert prepara(itm(tintas=((0x10, 1),)), itm(tintas=((0x10, 0),)), {"ICO": bam([9] * 50, {9: AZUL})}) == {}


def test_remendo_so_troca_7_8_e_9():
    s = c.tph({"X": (30.0, 1.0, "A", [(7, 5, 16, 1, 2), (9, -3, 16, 1, 2)])})
    assert s.count("DELETE_EFFECT") == 3 and "match_opcode = 9 " in s and "COPY_EXISTING ~X.itm~ ~override~" in s
    assert "opcode = 7 target = 1 timing = 2 parameter1 = 5 parameter2 = 16" in s and "opcode = 9 target = 1 timing = 2 parameter1 = (0 - 3) " in s


def test_remendo_vale_para_a_copia_e_leva_a_parte_que_o_1160_preenche():
    """31/12: com a aparência instalada por último, a cópia UVJ ficava com a tinta velha e três itens perdiam uma parte"""
    s = c.tph({"DNTSHD1": (19.1, 10.7, "A", [(7, 47, 37, 1, 2)]), "SLNG04": (20.0, 9.0, "A", [(7, 160, 20, 1, 2)])})
    blocos = {b.split("~")[1]: b for b in s.split("ACTION_IF ")[1:]}
    assert set(blocos) == {"DNTSHD1.itm", "UVJ056.itm", "SLNG04.itm"} and blocos["UVJ056.itm"].replace("UVJ056", "DNTSHD1") == blocos["DNTSHD1.itm"]
    assert "parameter1 = 43 parameter2 = 16" in blocos["SLNG04.itm"]


def test_o_remendo_do_mod_e_o_que_o_gerador_escreve():
    s = (Path(c.__file__).parent.parent / "mods/univo_aparencia/tinta_original.tph").read_text(encoding="utf-8")
    itens = re.findall(r"COPY_EXISTING ~(.+?)\.itm~", s)
    assert len(itens) == len(set(itens)) == 48 and all(set(c.gemeas.com_copias(n)) <= set(itens) for n in itens if not n.startswith("UVJ"))


def test_a_sombra_do_icone_nao_e_cor_em_nenhuma_das_duas_paletas():
    """aqui a sombra é o índice 1; no jogo comprado, preto puro em outro índice (com o índice 1 cinza)"""
    def le(px, pal):
        return dict(c.Arte(Falso({}, {"X": bam(px, pal)}), GRAUS).icone("X"))
    assert le([1] * 30 + [9] * 20, {9: AZUL}) == {AZUL: 20}
    assert le([46] * 30 + [9] * 20, {1: (128, 128, 128), 9: AZUL}) == {AZUL: 20}
    assert le([46] * 30 + [9] * 20, {9: AZUL}) == {AZUL: 20}  # índice 1 preto, mas fora do desenho
    assert le([1] * 30 + [46] * 20, {9: AZUL}) == {(0, 0, 0): 20}  # com a sombra no lugar dela, o preto puro é da peça


VERMELHO_AO_CREME = [(248, 247, 242), (229, 214, 206), (200, 174, 155), (178, 139, 119), (163, 115, 94), (143, 90, 70), (122, 62, 44), (95, 34, 25), (69, 18, 18), (48, 10, 16)]
SO_VERMELHO = [(230, 73, 54), (223, 69, 50), (215, 62, 46), (202, 54, 40), (188, 49, 34), (173, 44, 29), (155, 36, 24), (139, 28, 19), (121, 20, 15), (100, 15, 11)]
ICONE = [(240, 130, 110), (195, 78, 65), (150, 28, 24), (95, 17, 15), (45, 7, 7)]


def _tons(tinta):
    import collections
    return c.tons(c.resume(collections.Counter(ICONE)), c.resume(collections.Counter(tinta)))


def test_tinta_que_vai_ao_creme_aparece_nos_claros():
    longe, onde = _tons(VERMELHO_AO_CREME)
    assert onde == "claros" and longe > _tons(SO_VERMELHO)[0] + 5  # as tintas 94 e 46 do jogo (visto em jogo pela EET, 25/12)


def test_tons_iguais_dao_zero_e_sem_cor_nao_ha_conta():
    assert _tons(ICONE)[0] == 0 and c.tons([], [((1, 2, 3), 1.0)]) is None


def test_ponta_escura_de_outra_cor_tambem_conta():
    azul = [(240, 130, 110), (195, 78, 65), (150, 28, 24), (10, 20, 110), (5, 10, 90)]
    assert _tons(azul)[1] == "escuros"


def pulsa(b, lugar):
    """o mesmo item com o efeito 9 (brilho que pulsa) a mais"""
    b = bytearray(b) + bytearray(48)
    struct.pack_into("<HBBiI", b, len(b) - 48, 9, 1, 0, 0x64646400, lugar | 40 << 16)
    struct.pack_into("<H", b, 0x70, struct.unpack_from("<H", b, 0x70)[0] + 1)
    return bytes(b)


def apagadas(hoje, **originais):
    f, a = corre({"X": hoje})
    o = {k: corre({"X": v}) for k, v in originais.items()}
    abertos, _ = c.separa(a + c.compara(f, {k: v[0] for k, v in o.items()}, {}), f, {k: v[0] for k, v in o.items()}, {k: v[1] for k, v in o.items()})
    return [x[3] for x in abertos if x[0] == "APAGADA"]


def test_brilho_no_lugar_da_cor_e_acusado_mesmo_que_o_comprado_seja_igual():
    # X pinta só o metal; o couro é 20% da figura
    assert apagadas(pulsa(itm(), 0x14)) == ["couro, brilho sem cor"]
    assert apagadas(pulsa(itm(), 0x14), BG=pulsa(itm(), 0x14)) == ["couro, brilho sem cor"]
    assert apagadas(pulsa(itm(tintas=((0x10, 0), (0x14, 1))), 0x14)) == []  # cor e brilho no mesmo lugar convivem
    assert apagadas(pulsa(itm(), 0x15)) == []  # brilho onde o desenho não tem nada


def test_parte_que_so_o_comprado_pinta_e_acusada():
    com = itm(tintas=((0x10, 1), (0x14, 1)))
    assert apagadas(itm(), BG2=com) == ["couro, o comprado pinta"]
    assert apagadas(itm(), BG2=com, BG1=itm()) == []  # um dos comprados é igual ao de hoje: é escolha de lá
    assert apagadas(itm()) == [] == apagadas(com, BG2=com)


def test_a_irma_de_duas_maos_responde_pela_cor_da_de_uma(monkeypatch):
    """29/12: mesmo icone e mesmas tintas, outra figura; so vale se a de uma mao for de fabrica e as tintas forem as dela"""
    monkeypatch.setitem(c.gemeas.IRMA, "uv2m999", "x")
    a, la = [("COR", "UV2M999", "S2", "d")], {"A": {"X": ficha(letras="S1")}}
    f = {"X": ficha(letras="S1"), "UV2M999": ficha(letras="S2")}
    aberto, m = c.separa(a, f, la, {"A": []})
    assert aberto == [] and m[0][4] == "cor da X, de fábrica: A"
    assert c.separa(a, f, {"A": {}}, {"A": []})[0]
    assert c.separa(a, {**f, "UV2M999": ficha(letras="S2", tintas=[(16, 9)])}, la, {"A": []})[0]
