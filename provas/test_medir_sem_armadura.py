"""testes do medir_sem_armadura.py (P99), sem jogo"""
import struct

import medir_sem_armadura as z

COR = "^0xffbed7d7"


def fala(nome, bonus, dado, dano):
    return (f"INFO: UVREF REG  // {COR}{nome}^-: {COR}Roll:9 +Luck:0  +Right:{bonus} (+Weapon Bonus {bonus}+STR 0) +Range:0 ^- // {COR}{nome}^-: {COR}Roll:{dado}  +DamageMod:0  +Hand bonus:0 (+Proficiency 2) ^- // "
            f"^0xffd595caOgro^-: {COR}{nome} causou {dano} de dano em Ogro^-")


def test_golpes_casa_acerto_dado_e_dano():
    log = "\n".join([fala("Monge", 3, 5, 9), fala("Kensai", 1, 2, 4), fala("Monge", 3, 1, 5)])
    assert z.golpes(log) == {"Monge": [(3, 5, 9), (3, 1, 5)], "Kensai": [(1, 2, 4)]}


def test_golpe_que_erra_nao_conta():
    log = f"INFO: UVREF REG {COR}Monge^-: {COR}Roll:2 +Luck:0  +Right:3 (+STR 0) ^-"
    assert z.golpes(log) == {}


def test_conta_usa_o_golpe_comum_e_nao_o_critico():
    dpr, dura = z.conta(10, 11, 100, 0, 2, 0, 4.5, [(1, 5, 7), (1, 5, 14)], 2)
    assert dpr == round(2 * 6.5 * z.chance(10, 2), 1)
    assert dura == round(100 / (2 * 9 * z.chance(10, 0)), 1)
    assert z.conta(10, 11, 100, 0, 2, 50, 4.5, [(1, 5, 7)], 2)[1] == round(2 * 100 / (2 * 9 * z.chance(10, 0)), 1)


def test_dominado_so_quando_perde_ou_empata_em_tudo():
    g = (10, 10, 12, 0, 0, 0)
    casos = {"guerreiro": g, "igual": g, "fraco": (9, 10, 12, 0, 0, 0), "tem magia": (1, 1, 15, 0, 3, 0), "salva melhor": (9, 9, 11, 0, 0, 0)}
    assert z.dominados(casos) == ["fraco"]
    assert z.dominados({"fraco": g}) == []


def test_leitura_volta_ao_valor_do_motor_e_zero_e_nao_leu():
    assert z.leitura(["numA 3 1 .", "numC 41 0 .", "numR 2 52 ."]) == {"A": [2, 0], "C": [0, None], "R": [0, 50]}


def test_enxoval_sem_armadura_ganha_bracadeira_so_na_coluna_com_item():
    b = bytearray(0x80)
    ler = lambda n, x: bytes(b)  # noqa: E731
    lugares = {"arma": 9, "corpo": 1, "escudo": 2, "anel": 4, "maos": 3}
    monge, guerreiro = (next(g for g in z.GENTE if g[0] == n) for n in ("monge", "guerreiro"))
    assert z.enxoval(monge, 10, "sem", ler, lambda x: True, lugares) == []
    assert z.enxoval(monge, 10, "com", ler, lambda x: True, lugares) == [(4, "RING06"), (3, "BRAC03")]
    assert z.enxoval(guerreiro, 20, "com", ler, lambda x: True, lugares) == [(9, z.ESPADA), (1, "PLAT05"), (2, "SHLD05"), (4, "RING07")]


def test_media_do_dado():
    b = bytearray(0x80 + 56)
    struct.pack_into("<I", b, 0x64, 0x80)
    b[0x80 + 0x18], b[0x80 + 0x16] = 2, 6
    struct.pack_into("<h", b, 0x80 + 0x1A, 1)
    assert z.media(b) == 8


def test_arma_firme_so_muda_a_marca():
    b = bytes(range(256))
    c = z.firme(b)
    assert c[0x18] == b[0x18] | 0x40 and c[:0x18] + c[0x19:] == b[:0x18] + b[0x19:]


def test_no_nivel_deixa_so_o_bloco_que_vale():
    b = bytearray(0x72 + 40 * 3)
    struct.pack_into("<IH", b, 0x64, 0x72, 3)
    for i, nivel in enumerate((1, 5, 12)):
        struct.pack_into("<H", b, 0x72 + 40 * i + 0x10, nivel)
        b[0x72 + 40 * i + 0x1E] = 10 + i
    c = z.no_nivel(bytes(b), 10)
    assert struct.unpack_from("<IH", c, 0x64) == (0x72, 1) and c[0x72 + 0x1E] == 11 and c[0x72 + 0x10] == 1 and len(c) == len(b)
    assert z.no_nivel(bytes(b), 1)[0x72 + 0x1E] == 10 and z.no_nivel(bytes(b), 30)[0x72 + 0x1E] == 12
    struct.pack_into("<H", b, 0x68, 1)
    assert z.no_nivel(bytes(b), 30) == bytes(b)  # um bloco so: nao mexe


def test_grupo_do_ilmater_cabe_nas_vagas_e_nao_repete_nome():
    nomes = [g[0] for g in z.ILMATER]
    assert len(set(nomes)) == len(nomes) == len(z.GENTE) == len(z.NOMES) and set(z.A_MAIS) <= set(nomes)


def test_cada_um_recebe_o_kit_do_seu_grupo():
    """29/12/2026: o grupo do Ilmater rodou com os kits da lista do P99, e o quadro parecia absolver o Ilmater"""
    cria = [(f"uvfa{i:02}", (1, 1)) for i in range(13)]
    x = " ".join(y for _, y in z.fases(lambda y: y, cria, "f", 10, z.A_MAIS, z.ILMATER))
    for i, g in enumerate(z.ILMATER):
        assert (f'ActionOverride("uvfa{i:02}",AddKit({g[2]}))' in x) == bool(g[2])
    assert "SHAPESHIFTER" not in x and 'ActionOverride("uvfa03",ApplySpellRES("UVIM07A",Myself))' in x


def test_o_heroi_vai_ao_meio_antes_da_luta():
    x = [y for _, y in z.fases(lambda y: y, [("uvfa00", (1, 1)), ("uvfc00", (1, 2))], "f", 1, {}, z.ILMATER[:1])]
    salto, luta = (next(i for i, y in enumerate(x) if q in y) for q in ("JumpToPoint", "Attack("))
    assert z.MEIO_DA_CENA in x[salto] and salto < luta


def test_todo_nivel_tem_inimigo_itens_e_letra_propria():
    assert set(z.TODOS) == set(z.INIMIGO) == set(z.ANEL) == set(z.BRACO) and len(z.TODOS) * len(z.COLUNAS) <= len("defghijklmno")
    por = [z.INIMIGO[n] for n in sorted(z.TODOS)]
    assert all(a[0] > b[0] and a[1] <= b[1] and a[2] < b[2] for a, b in zip(por, por[1:]))
