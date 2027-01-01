"""enxuga.py: o nome so troca onde o motor le um feitico, e o indice dos efeitos continua certo quando um deles sai."""
import struct
from types import SimpleNamespace

import enxuga as x
import habilidades_originais as h
import pytest
from test_feiticos_repetidos import spl

MUDA = {"velho": "novo", "spin671": "spin660", "spcl924": "semnum"}
IDS = "31 Spell(O:Target*,I:Spell*Spell)\n31 SpellRES(S:RES*,O:Target*)\n82 CreateItem(S:ResRef*,I:Usage1*)\n0x40DA HaveSpellParty(I:Spell*Spell)\n0x4031 HaveSpell(I:Spell*Spell)\n0x4031 HaveSpellRES(S:Spell*)\n"
OBJ = "OB\n0 0 0 0 0 0 0 1 0 0 0 0 \"\"OB\n"


def recs(d):
    m = h.magia(d)
    return [(e["op"], e["rec"].lower()) for e in m["globais"]] + [(e["op"], e["rec"].lower()) for *_, es in m["niveis"] for e in es]


def test_efeito_troca_o_feitico_e_nao_o_item_nem_a_tabela():
    d = x.com_efeitos(spl((146, 0, 1, "VELHO"), (122, 0, 0, "VELHO"), (214, 0, 0, "VELHO"), (214, 0, 1, "VELHO"), (177, 0, 0, "VELHO")), 0x28, MUDA, set())
    assert recs(d) == [(146, "novo"), (122, "velho"), (214, "velho"), (214, "novo"), (177, "velho")]


def dois_niveis():
    """um global e dois niveis de dois efeitos"""
    d = bytearray(spl((1, 0, 0, "")))[:0x72]
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 2, 0x72 + 0x50, 0, 1)
    for k in (1, 3):
        c = bytearray(0x28)
        struct.pack_into("<HH", c, 0x1E, 2, k)
        d += c
    for op, r in ((206, "SOLTO"), (206, "VELHO"), (206, "NOVO"), (146, "VELHO"), (17, "")):
        e = bytearray(48)
        struct.pack_into("<H", e, 0, op)
        e[20:28] = r.encode().ljust(8, b"\0")
        d += e
    return bytes(d)


def test_tirar_um_efeito_acerta_os_indices_de_todos():
    d = x.com_efeitos(dois_niveis(), 0x28, MUDA, {"solto"})
    m = h.magia(d)
    assert m["globais"] == [] and [[(e["op"], e["rec"].lower()) for e in es] for *_, es in m["niveis"]] == [[(206, "novo")], [(146, "novo"), (17, "")]]
    assert len(d) == len(dois_niveis()) - 2 * 48 and x.com_efeitos(d, 0x28, MUDA, {"solto"}) == d


def test_sem_nada_a_trocar_o_arquivo_fica_igual():
    d = spl((206, 0, 0, "OUTRO"), (206, 0, 0, "OUTRO"))
    assert x.com_efeitos(d, 0x28, MUDA, {"solto"}) == d


def test_ficha_conhecido_memorizado_e_efeito_dos_dois_tipos():
    for tipo in (0, 1):
        d = bytearray(0x2D4)
        d[0x33] = tipo
        ef = bytearray(264 if tipo else 48)
        struct.pack_into("<I" if tipo else "<H", ef, 8 if tipo else 0, 146)
        q = 0x28 if tipo else 20
        ef[q:q + 5] = b"VELHO"
        struct.pack_into("<6I", d, 0x2A0, 0x2D4, 1, 0, 0, 0x2E0, 1)
        struct.pack_into("<II", d, 0x2C4, 0x2EC, 1)
        d += b"VELHO\0\0\0\1\0\2\0" + b"velho\0\0\0\3\0\0\0" + ef
        n = x.ficha(bytes(d), MUDA)
        assert len(n) == len(d) and n.count(b"NOVO\0") == 3 and b"VELHO" not in n and n[0x2DC:0x2E0] == b"\1\0\2\0"


def test_tabela():
    assert x.tabela("clab", b"A  AP_VELHO GA_velho VELHOS ****\r\n", MUDA) == b"A  AP_NOVO GA_NOVO VELHOS ****\r\n"
    assert x.tabela("hidespl", b"2DA V1.0\n0\n  H\nVELHO 1\nNOVO 0\n", MUDA) == b"2DA V1.0\n0\n  H\nNOVO 0\n"


def acao(n, i, s):
    return f"AC\n{n}{OBJ}{OBJ}{OBJ}{i} 0 0 0 0\"{s}\" \"\" AC\n"


def roteiro(t):
    a = x.fr.assinaturas(IDS)
    return x.roteiro(t.encode(), MUDA, a, a).decode()


def test_roteiro_so_na_acao_de_feitico():
    t = acao(31, 0, "VELHO") + acao(82, 0, "VELHO") + acao(31, 3671, "") + acao(82, 3671, "") + acao(31, 4924, "")
    assert roteiro(t) == acao(31, 0, "NOVO") + acao(82, 0, "VELHO") + acao(31, 3660, "") + acao(82, 3671, "") + acao(31, 0, "SEMNUM")


def test_gatilho():
    g = lambda n, i, s: f"TR\n{n} {i} 0 0 0 \"{s}\" \"\" {OBJ}TR\n"  # noqa: E731
    assert roteiro(g(0x4031, 3671, "") + g(0x4031, 0, "VELHO")) == g(0x4031, 3660, "") + g(0x4031, 0, "NOVO")
    with pytest.raises(x.NaoSei):
        roteiro(g(0x40DA, 4924, ""))


def test_fala_da_conversa():
    s = {"spin671": "SWOOSH_GONE", "spin660": "POOF_GONE"}
    t = 'ReallyForceSpell(LastTalkedToBy(Myself),SWOOSH_GONE)\r\nForceSpellRES("Velho",Myself)\r\nCreateItem("VELHO",1,0,0)\r\nGiveGoldForce(3671)\r\nSpell(Player1,3671)'
    assert x.falado(t, MUDA, s) == 'ReallyForceSpell(LastTalkedToBy(Myself),POOF_GONE)\r\nForceSpellRES("NOVO",Myself)\r\nCreateItem("VELHO",1,0,0)\r\nGiveGoldForce(3671)\r\nSpell(Player1,POOF_GONE)'
    with pytest.raises(x.NaoSei):
        x.falado("Spell(Myself,4924)", MUDA, s)


def test_conversa_guarda_o_texto_novo_no_fim():
    t = b'ForceSpellRES("VELHO",Myself)'
    d = bytearray(0x34) + struct.pack("<II", 0x3C, len(t)) + t
    d[:8] = b"DLG V1.0"
    struct.pack_into("<II", d, 0x28, 0x34, 1)
    n = x.conversa(bytes(d), MUDA, {})
    a, k = struct.unpack_from("<II", n, 0x34)
    assert n[a:a + k] == b'ForceSpellRES("NOVO",Myself)' and b"VELHO" not in n


def test_quem_fica_e_o_do_jogo_comprado_e_grupos_que_se_tocam_sao_um():
    b = SimpleNamespace(nome=lambda n: "", spl={})
    r = {"base": b, "usa": {}, "gemeos": [["a1", "a2"], ["c1", "c2"]], "visual": [["a2", "a3"]]}
    m = {"juntar": [["a2", "a1"], ["a2", "a3"], ["c1", "c2"]]}
    assert x.trocas(r, m) == {"a1": "a2", "a3": "a2", "c2": "c1"}
    assert x.trocas(r, m, {"a3", "c1"}) == {"a1": "a3", "a2": "a3", "c2": "c1"}


def test_quem_fica_tem_nome_e_icone_e_nome_proprio_nao_junta():
    """31/12: o Preco do Demonio ficou com a copia sem nome do jogo comprado, e o golpe do elemental virou Batida de Asas"""
    icone = lambda s: b"\0" * 0x3A + s.ljust(8, b"\0")  # noqa: E731
    b = SimpleNamespace(nome=lambda n: "" if n == "mudo" else "Poder", spl={"mudo": icone(b"X"), "liso": icone(b""), "bom": icone(b"SPX"), "outro": icone(b"SPX")})
    r = {"base": b, "usa": {}, "gemeos": [["bom", "liso", "mudo", "outro"]], "visual": []}
    m = {"juntar": [["mudo", "liso", "bom", "outro"]], "nome_proprio": {"outro": "outro nome"}}
    assert x.trocas(r, m, {"mudo", "liso"}) == {"mudo": "bom", "liso": "bom"}


def test_trocados_so_com_o_componente_instalado(tmp_path):
    (tmp_path / "univo_eet/enxuga").mkdir(parents=True)
    (tmp_path / "univo_eet/enxuga/enxuga.json").write_text('{"troca": {"a": "b"}}')
    (tmp_path / "WeiDU.log").write_text("~X~ #0 #2740 // y\n")
    assert x.trocados(tmp_path) == {}
    (tmp_path / "WeiDU.log").write_text("~X~ #0 #2750 // y\n")
    assert x.trocados(tmp_path) == {"a": "b"}


def test_sairam_so_com_o_componente_no_log(tmp_path):
    (tmp_path / "univo_eet/enxuga").mkdir(parents=True)
    (tmp_path / "univo_eet/enxuga/enxuga.json").write_text('{"apaga": ["a"], "troca": {}}')
    (tmp_path / "WeiDU.log").write_text("~X~ #0 #2740 // y")
    assert x.sairam(tmp_path) == set()
    (tmp_path / "WeiDU.log").write_text("~X~ #0 #2750 // y")
    assert x.sairam(tmp_path) == {"a"}


def test_copia_que_ninguem_da_sai_da_faxina_em_vez_de_mudar_de_nome():
    """31/12: UVLIMPA tirava o reforco velho (uvlaat); trocado para uvlbat, todo ladrao perdia o ataque a mais"""
    muda, mortos = x.so_dos_vivos({"uvlaat": "uvlbat", "velho": "novo"}, {"uvlbat", "velho", "novo", "uvlimpa"})
    assert muda == {"velho": "novo"} and mortos == {"uvlaat"}
    faxina = spl((321, 0, 0, "UVLAGO"), (321, 0, 0, "UVLAAT"), (321, 0, 0, "VELHO"))
    assert recs(x.com_efeitos(faxina, 0x28, muda, mortos)) == [(321, "uvlago"), (321, "novo")]


def test_quem_pergunta_pelo_2750_recebe_o_nome_que_ficou_no_2870(tmp_path):
    import json
    for nome, troca, apaga in (("enxuga", {"a": "b"}, ["a"]), ("enxuga_pacotes", {"b.spl": "c", "d.spl": "c", "x.itm": "y"}, ["b.spl", "x.itm"])):
        (tmp_path / "univo_eet" / nome).mkdir(parents=True)
        (tmp_path / "univo_eet" / nome / "enxuga.json").write_text(json.dumps({"troca": troca, "apaga": apaga}))
    log = tmp_path / "WeiDU.log"
    log.write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2750 // x\n")
    assert x.trocados(tmp_path) == {"a": "b"} and x.sairam(tmp_path) == {"a"}
    log.write_text(log.read_text() + "~UNIVO_EET/UNIVO_EET.TP2~ #0 #2870 // y\n")
    assert x.trocados(tmp_path) == {"a": "c", "b": "c", "d": "c"} and x.sairam(tmp_path) == {"a", "b"}
