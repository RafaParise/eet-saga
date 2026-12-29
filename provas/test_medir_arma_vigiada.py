"""testes do medir_arma_vigiada.py (P342 da EET), sem jogo"""
import struct

import pytest

import medir_arma_vigiada as w

TABELA = "2DA V1.0\n0xffff\n STAT VALUE RELATION\n0_A 1 1 1\n1_B 1 1 1\n"


def item(marca=1, n=1):
    b = bytearray(114 + 56)
    struct.pack_into("<IHIHH", b, 0x64, 114, 1, 114 + 56, 0, n)
    struct.pack_into("<I", b, 114 + 0x26, marca)
    return bytes(b) + bytes(48 * n)


def test_ao_vestir_poe_no_fim_e_so_troca_a_forca():
    b = w.ao_vestir(item(0x10001), w.efeito(272, 6, 3, "X", modo=2, alvo=1), marca=8)
    assert struct.unpack_from("<H", b, 0x70)[0] == 2 and struct.unpack_from("<H", b, len(b) - 48)[0] == 272
    assert struct.unpack_from("<I", b, 114 + 0x26)[0] == 0x10008
    with pytest.raises(ValueError):
        w.ao_vestir(item() + b"x", w.efeito(1))


def test_condicoes_no_fim_da_tabela():
    texto, linha = w.condicoes(TABELA)
    assert linha == {"FORCA": 2, "EXCEPCIONAL": 3, "FUNDA": 4}
    assert texto.splitlines()[3 + linha["FUNDA"]].split() == ["UV_FUNDA", "107", "-1", "4"]


def test_leituras_zero_e_nao_leu():
    por = w.leituras(["leA 0 21 0 .", "leB 0 20 23 .", "leB 1 20 .", "le nada"], 2)
    assert por == {0: {"A": [1, None], "B": [0, 3]}}


def test_golpes_so_ate_a_mudanca_e_so_a_conta_do_dano():
    conta = "^0xffbed7d7Monge^-: ^0xffbed7d7Roll:2  +DamageMod:0  +Hand bonus:0 (+Proficiency 2+Missile 3+Effects 0) +Strength:7  +Special Bonus:0 ^-"
    jogada = "^0xffbed7d7Monge^-: ^0xffbed7d7Roll:9 +Luck:0 +Right:7 (+STR 3) ^-"
    log = f"INFO: UVREF REG  // {jogada} // {conta} // {conta.replace('Monge', 'Outro')}\nINFO: UVREF mudou\nINFO: UVREF REG {conta}"
    g = w.golpes(log, {"Monge"})
    assert list(g) == ["Monge"] and len(g["Monge"]) == 1
    assert (g["Monge"][0]["Roll"], g["Monge"][0]["Missile"], g["Monge"][0]["Strength"]) == (2, 3, 7)


def test_quando_fica_no_certo():
    por = lambda v: {10 + k: {"B": [x]} for k, x in enumerate(v)}  # noqa: E731
    assert w.quando(por([3, 3, 0, 3, 0, 0, 0, 0, 0, 0]), "B", 0, 10, 0) == 5
    assert w.quando(por([0] * 10), "B", 0, 10, 0) == 1
    assert w.quando(por([0] * 9 + [3]), "B", 0, 10, 0) is None
    assert w.quando({}, "B", 0, 10, 0) is None


def test_casos_cabem_nas_vagas_e_cada_nome_e_um_so():
    assert max(len(w.FORCA), len(w.FUNDAS)) <= min(len(w.NOMES), len(w.m.LUGARES)) and len(set(w.NOMES)) == len(w.NOMES)
