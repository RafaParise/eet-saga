import struct
import zlib

import ver_luta as v

LOG = """INFO: LUA: UVREF luta
INFO: LUA: UVREF DIARIO Madae: Sofre 11 de dano corte de Kaira (5 de dano resistido)
INFO: LUA: UVREF luta
INFO: LUA: UVREF luta
INFO: LUA: UVREF DIARIO Tazok: Kaira causou 9 de dano em Madae
INFO: LUA: UVREF DIARIO Tazok: Morreu
INFO: LUA: UVREF DIARIO Tazok: Morra...
"""


def test_soma_os_dois_jeitos_de_dizer_o_dano_e_marca_a_hora():
    assert v.diario(LOG) == ({"Madae": [20, 2, 2, 6]}, [(6, "Tazok")], 6)


def test_le_as_criaturas_do_save():
    cre = bytearray(0x2D4) + b"RING99".ljust(20, b"\0")
    struct.pack_into("<hH", cre, 0x24, 1, 400)
    cre[0x280:0x286] = b"Madae2"
    struct.pack_into("<II", cre, 0x2BC, 0x2D4, 1)
    are = bytearray(0x60 + 0x110) + cre
    struct.pack_into("<IH", are, 0x54, 0x60, 1)
    are[0x60 + 0x80:0x60 + 0x85] = b"UVCH5"
    struct.pack_into("<HH", are, 0x60 + 0x20, 1104, 528)
    struct.pack_into("<II", are, 0x60 + 0x88, 0x60 + 0x110, len(cre))
    z, nome = zlib.compress(bytes(are)), b"BG2600.ARE\0"
    sav = b"SAV V1.0" + struct.pack("<I", len(nome)) + nome + struct.pack("<II", len(are), len(z)) + z
    (n, b), = v.arquivos(sav)
    assert n == "bg2600.are" and v.criaturas(b) == [("UVCH5", "Madae2", (1104, 528), 1, 400, ["RING99"])]


def test_pasta_vazia_nao_passa_por_boa(tmp_path):
    assert v.main([str(tmp_path)]) == 2


def test_diz_quem_bateu_em_quem():
    log = "UVREF DIARIO Mago 1: Sofreu 40 de dano esmagamento de Paladino (20 de dano bonus)\nUVREF DIARIO X: Paladino causou 3 de dano em Belhifet"
    assert v.autores(log) == {"Paladino": {"Mago 1": 40, "Belhifet": 3}}


def test_conta_as_jogadas_de_ataque_de_quem_bate():
    log = "\n".join(["UVREF luta", "UVREF DIARIO Guerreiro: Roll:17 +Luck:1 +SpecialAC:0", "UVREF DIARIO Guerreiro: Roll:6 +DamageMod:2", "UVREF luta", "UVREF DIARIO Guerreiro: Roll:3 +Luck:1 +SpecialAC:0", "UVREF DIARIO Mago 1: Roll:3 +Luck:1 +SpecialAC:0"])
    assert v.jogadas(log) == {"Guerreiro": [2, 2, 4], "Patrulheiro": [0, None, None], "Paladino": [0, None, None]}


def test_o_programa_inteiro_le_uma_pasta(tmp_path, capsys):
    (tmp_path / "jogo.log").write_text(LOG + "UVREF DIARIO Guerreiro: Roll:17 +Luck:1 +SpecialAC:0\n")
    assert v.main([str(tmp_path)]) == 0
    fala = capsys.readouterr().out
    assert "Guerreiro 1 (de 6 a 6 s)" in fala and "Tazok aos 6 s" in fala


def test_ca_medida_pelas_jogadas():
    r = "UVREF DIARIO Guerreiro: Roll:{} +Luck:1 +SpecialAC:0 +HitMod:2 +Right:8 (+Weapon Bonus 2+Proficiency 2+STR 4) +Invisible Target:0"
    dano = "UVREF DIARIO Guerreiro: Roll:7 +DamageMod:5 (+Proficiency 3) * +Strength:9"
    log = "\n".join(("UVREF DIARIO Guerreiro: Atacando Belhifet", r.format(19), r.format(20), dano, r.format(1), "UVREF DIARIO Guerreiro: Atacando Tazok", r.format(5), dano, r.format(3)))
    v = v_ca(log)
    assert v["Belhifet"] == [3, 1, -20, None, 1]  # TAC0 11, 19 no dado e 11 de bonus: acertaria CA -19
    assert v["Tazok"] == [2, 1, -4, -5, 0]


def v_ca(log):
    import ver_luta
    return ver_luta.ca_medida(log, {"Guerreiro": 11})


def test_diz_quanto_a_resistencia_barrou_por_tipo():
    log = "UVREF DIARIO Isair: Sofre 16 de dano esmagamento de Monge (15 de dano resistido)\nUVREF DIARIO Isair: Sofre 14 de dano esmagamento de Monge (13 de dano resistido)\n" \
          "UVREF DIARIO Isair: Sofreu 40 de dano frio de Monge (20 de dano bônus)\nUVREF DIARIO Isair: Guerreiro 2 causou 29 de dano em Isair"
    assert v.barrado(log) == {("Monge", "Isair", "esmagamento"): [30, 28, 2]}
