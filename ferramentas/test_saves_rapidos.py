import struct

import pytest

import saves_rapidos as s


def faz(pasta, relogios, nome="000000001-(Abdel)-Gravação-Rápida", enche=b""):
    for n, r in enumerate(relogios, 1):
        d = pasta / (nome if n == 1 else f"{nome}-{n}")
        d.mkdir(parents=True)
        (d / "BALDUR.gam").write_bytes(struct.pack("<8sI", b"GAMEV2.0", r) + enche + bytes([n]))
    return pasta.glob("*")


@pytest.mark.parametrize("relogios, ordem", [
    ((10, 20, 30, 40), [1, 2, 3, 4]),
    ((5, 5, 5), [1, 2, 3]),                      # jogo pausado
    ((2106, 2111, 2110), [1, 2, 3]),             # recuou 1 ponto (leva 19)
    ((2146, 2127, 2133, 2140), [2, 3, 4, 1]),    # o 5o gravou por cima do 1o
    ((399294, 179717, 179727, 399242), [2, 3, 4, 1]),
    ((2111, 2000, 2050, 2111), [2, 3, 4, 1]),    # o 5o com o jogo pausado, empatado com o 4o
    ((2150, 2160, 2133, 2140), [3, 4, 1, 2]),    # o 6o
    ((100, 400, 50, 300), [3, 1, 4, 2]),         # nao e um anel: vale o relogio
    ((7,), [1]),
])
def test_ordem(tmp_path, relogios, ordem):
    assert [s.numero(p) for p in s.em_ordem(faz(tmp_path, relogios))] == ordem


def test_numero_de_dois_algarismos_nao_e_texto(tmp_path):
    assert s.numero(s.mais_novo(faz(tmp_path, [5] * 10))) == 10


def test_a_origem_vem_antes_mesmo_com_relogio_maior(tmp_path):
    faz(tmp_path, [900], "000000007-Prova")
    assert [p.name[:9] for p in s.em_ordem(faz(tmp_path, [10, 20]))] == ["000000007", "000000001", "000000001"]


def test_sem_save():
    assert s.mais_novo([]) is None


def test_da_partida_junta_os_passos_sem_repetir_nem_perder_empate(tmp_path):
    faz(tmp_path / "s0", [10])
    faz(tmp_path / "s2", [10, 10])
    faz(tmp_path / "s10", [10, 10, 12])
    assert [(p.parent.name, s.numero(p)) for p in s.da_partida(tmp_path)] == [("s0", 1), ("s2", 2), ("s10", 3)]


def test_da_partida_s1_copiada_no_meio_e_s0_no_fim(tmp_path):
    faz(tmp_path / "s1", [2115, 2120])
    faz(tmp_path / "s0", [2133, 2159, 2171, 2186])
    assert [s.relogio(p) for p in s.da_partida(tmp_path)] == [2115, 2120, 2133, 2159, 2171, 2186]


def test_da_partida_recuo_de_1_entre_passos(tmp_path):
    faz(tmp_path / "s0", [2106, 2111])
    faz(tmp_path / "s1", [2106, 2111, 2110])
    assert [s.relogio(p) for p in s.da_partida(tmp_path)] == [2106, 2111, 2110]
