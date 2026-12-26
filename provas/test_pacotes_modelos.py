"""pacotes_modelos.py: a figura antiga convertida, e os 16 corpos contra o jogo (sem abrir o jogo)"""
import struct
from pathlib import Path

import numpy as np
import pytest
import pacotes_modelos as pm

JOGO = Path.home() / "Jogos/_prova-p35"
precisa = pytest.mark.skipif(not pm.PASTA.is_dir() or not (JOGO / "chitin.key").exists(), reason="precisa dos pacotes e do jogo")


def test_plt_para_bam():
    a = np.full((160, 128, 2), 255, np.uint8)
    a[..., 1] = 7
    a[0, 60], a[159, 70] = (0, 0), (250, 6)  # a 1a linha do arquivo e a de BAIXO: pele no tom mais escuro, couro no mais claro
    molde = pm.gc.grava_bam([(np.ones((2, 2), np.uint8), 0, 0)], [[0]], bytes(1024))
    qs, ciclos, _, _ = pm.gc.le_quadros(pm.plt_para_bam(b"PLT V1  " + struct.pack("<IIII", 10, 0, 128, 160) + a.tobytes(), molde))
    m, cx, cy = qs[0]
    assert m.shape == (160, 11) and m[159, 0] == 4 + 12 * 3 + 11 and m[0, 10] == 4 + 12 * 4 and (cx, cy) == (4, 80) and ciclos == [[0]]
    with pytest.raises(ValueError):
        pm.plt_para_bam(b"BAMCV1  " + bytes(40), molde)


def test_sem_a_pasta_nada_entra(monkeypatch, capsys):
    monkeypatch.setattr(pm, "PASTA", Path("/nao/existe"))
    lista, inis, bams = [1], {2: 3}, {4: 5}
    assert pm.acrescentar(None, lista, inis, bams) == 0 and (lista, inis, bams) == ([1], {2: 3}, {4: 5}) and "falta" in capsys.readouterr().err


def test_tabela():
    assert len(pm.CORPOS) == 16 == len({c[0] for c in pm.CORPOS}) == len({c[1] for c in pm.CORPOS}) and all(len(c[0]) == 4 and "manto" not in c[1] and "'" not in c[1] for c in pm.CORPOS)


@precisa
def test_contra_o_jogo():
    f = pm.g.Fonte(JOGO)
    antes = f.nomes()
    lista, inis, bams = [], {}, {}
    assert pm.acrescentar(f, lista, inis, bams) == 16 == len(lista) == len(inis)
    assert not set(bams) & antes  # nenhum corpo do jogo e trocado
    for m in lista:
        rr = pm.g.valor(inis[m["id"]], "resref")
        assert all(f"{rr}{n}G1" in bams for n in "1234") and m["figura"][1] in f.nomes() and m["corpo"][1] in f.nomes()
    for nome in ("Y07W4G1", "Y07W4G15", "Y08W4G14", "Y02B2G14"):
        assert "consertados" in str(f.corpos[nome])  # os quatro do Sentrizeal que citam quadro inexistente
