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
