"""P369: os olhos acesos dos seis. A cor em olhos.c e a mesma do gerador, cada quadro de frente tem olho, quem caiu nao tem, e nada do corpo muda alem dos olhos"""
import os
import re
from pathlib import Path

import gerar_corpos as gc
import numpy as np
import olhos
import olhos_dos_seis as o
import pytest

JOGO = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-l18t"))
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def l():
    return o.Leitor(JOGO)


def test_a_biblioteca_e_o_gerador_dizem_a_mesma_cor_e_o_mesmo_numero():
    c = olhos.FONTE.read_text(encoding="utf-8")
    cores = re.search(r"CORES\[6\]\[3\] = \{.*?\n(.*?)\};", c, re.S)[1]
    assert [tuple(map(int, x)) for x in re.findall(r"\{(\d+), (\d+), (\d+)\}", cores)] == [x[6] for x in o.SEIS.values()]
    assert [int(x, 16) for x in re.findall(r"0x\w+", re.search(r"CORPO\[6\] = \{(.*?)\}", c)[1])] == list(o.NUMERO.values())
    assert int(olhos.MARCA[:4], 16) in o.NUMERO.values()
    tph = (Path(o.__file__).parents[1] / "mods/univo_eet/lib/olhos_dos_seis.tph").read_text(encoding="utf-8")
    assert {f: int(n, 16) for n, f in re.findall(r"numero = ~(0x\w+)~ ficha = ~(\w+)~", tph)} == o.NUMERO


def test_o_numero_diz_a_mesma_classe_sexo_e_raca_do_corpo_de_antes():
    assert all((o.NUMERO[f] ^ o.MOLDE[f]) & 0xFF1F == 0 for f in o.SEIS)


def test_a_biblioteca_compila_sem_aviso(tmp_path):
    assert olhos.compilar(tmp_path / "olhos.so")


@precisa
@pytest.mark.parametrize("ficha", o.SEIS)
def test_so_os_olhos_mudam(l, ficha):
    velho = gc.le_quadros(l.ler(f"{o.SEIS[ficha][1]}2A1", "bam"))[0]
    novo, _, pal, n, dirs = o.corpo(l, ficha, 2, "A1")
    assert tuple(pal[8:11]) == o.SEIS[ficha][6][::-1]
    for (a, ax, ay), (b, bx, by), k in zip(velho, novo, n, strict=True):
        assert a.shape == b.shape and (ax, ay) == (bx, by)
        if a.size > 4:
            assert int((b == o.ACESO).sum()) == k <= 2
            assert int((o.limpa(a) != b).sum()) == k
    assert all(n[q] == 0 for q, d in dirs.items() if d >= 6), "de costas nao se ve olho"


@precisa
@pytest.mark.parametrize("ficha", o.SEIS)
def test_a_figura_da_mochila_tem_quatro_pontos_no_rosto(l, ficha):
    for nivel in (1, 2, 3, 4):
        qs, _, _ = o.figura(l, ficha, nivel)
        n = [int((m == o.ACESO).sum()) for m, _, _ in qs]
        assert n[0] == sum(n) == 4 or max(n) == sum(n) == 4


def test_quadro_vazio_do_original_nao_acende():
    assert o.limpa(np.array([[2]], np.uint8))[0, 0] == 0


@precisa
def test_o_conferente_reprova_jogo_sem_o_componente():
    assert len(o.conferir(JOGO)) >= 6
