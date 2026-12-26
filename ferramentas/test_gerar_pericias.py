"""gerar_pericias.py contra as tabelas do Icewind Dale 2 comprado e contra o proprio formato (P90)"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_pericias as p  # noqa: E402

ARQ = p.arquivos()


def efeitos(b):
    return [struct.unpack_from("<HBBiiB", b, o) + (b[o + 20:o + 28].split(b"\0")[0].decode(),) for o in range(0x9A, len(b), 48)]


def test_cada_valor_tira_os_outros_e_grava_o_seu():
    assert len(ARQ) == 3 * p.TETO * len(p.PERICIAS)
    for n in p.PERICIAS:
        for k in (1, 7, p.TETO):
            e = efeitos(ARQ[f"UVP{n:02d}{k:02d}.spl"])
            assert {x[-1] for x in e if x[0] == 321} == {f"UVP{n:02d}{z:02d}" for z in range(1, p.TETO + 1)} and [x[0] for x in e[:p.TETO]] == [321] * p.TETO
            assert [x[-1] for x in e if x[0] == 177] == [f"UVP{n:02d}{k:02d}A", f"UVP{n:02d}{k:02d}F"]
    assert all(len(n.split(".")[0]) <= 8 for n in ARQ)


@pytest.mark.parametrize("n, op", [(0, 21), (5, 91), (6, 275), (8, 21), (9, 59), (10, 90), (11, 92), (12, 91), (13, 21)])
def test_cinco_por_ponto_na_habilidade_certa(n, op):
    for k in (1, 12, 33):
        assert [x[3] for x in efeitos(ARQ[f"UVP{n:02d}{k:02d}.spl"]) if x[0] == op] == [5 * k]


def test_encantar_animal_um_uso_a_cada_cinco_pontos():
    assert [k for k in range(1, 34) if any(x[0] == 171 for x in efeitos(ARQ[f"UVP01{k:02d}.spl"]))] == [1, 6, 11, 16, 21, 26, 31]


def test_toda_pericia_do_original_tem_destino():
    assert sorted([*p.PERICIAS, *p.FORA]) == list(range(16)) and 33 < 1 << p.BITS


def test_espelho_um_bloco_por_bit_que_liga_e_um_que_desliga():
    t = p.espelho()
    assert t.count("IF\n") == 6 * len(p.PERICIAS) * p.BITS * 2
    assert '!BitCheck("UVPE615","GLOBAL",32)\n  NextTriggerObject(PartySlot6)\n  BitCheck("UVP15","LOCALS",32)' in t and 'IncrementGlobal("UVPE615","GLOBAL",-32)' in t and "BIT0" not in t


def test_custo_e_pontos_sao_os_do_jogo_comprado():
    iwd2 = p.g.RAIZ / "Icewind Dale 2"
    if not (iwd2 / "CHITIN.KEY").is_file():
        pytest.skip("sem o Icewind Dale 2")
    from magias_iwd2 import JogoIwd2
    j = JogoIwd2(iwd2)
    def tabela(n):
        ls = [x.split() for x in j.conteudo(n, 0x3F4).decode("latin1").splitlines()[2:] if x.split()]
        return ls[0], {x[0]: x[1:] for x in ls[1:]}
    cab, custo = tabela("skilcost")
    _, sk = tabela("skills")
    _, pontos = tabela("skillpts")
    assert dict(zip(cab, map(int, next(iter(pontos.values()))), strict=False)) == p.PONTOS
    por_numero = {int(v[0]): k for k, v in sk.items()}
    for n, (_, de, so, _, _) in p.PERICIAS.items():
        linha = dict(zip(cab, map(int, custo[por_numero[n]]), strict=False))
        assert {c for c, x in linha.items() if x == 1} == set(de), por_numero[n]
        assert not so or not {c for c, x in linha.items() if x == 0} & set(so)


def test_documento_em_dia():
    assert p.DOC.read_text(encoding="utf-8") == p.documento()
