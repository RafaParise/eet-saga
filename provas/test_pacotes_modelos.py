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
    (cima, x1, y1), (baixo, x2, y2) = qs  # as duas metades, cada uma com o canto dela
    assert cima.tolist() == [[4 + 12 * 4]] and (x1, y1) == (-70, 0) and baixo.tolist() == [[4 + 12 * 3 + 11]] and (x2, y2) == (-60, -79) and ciclos == [[0, 0, 1, 1]]
    with pytest.raises(ValueError):
        pm.plt_para_bam(b"BAMCV1  " + bytes(40), molde)


def test_figura_escura_ganha_relevo():
    a = np.full((160, 128, 2), 255, np.uint8)
    a[..., 1] = 7
    a[10:150, 40:80] = np.stack([np.tile(np.linspace(24, 99, 40).astype(np.uint8), (140, 1)), np.full((140, 40), 4, np.uint8)], -1)
    molde = pm.gc.grava_bam([(np.ones((2, 2), np.uint8), 0, 0)], [[0]], bytes(1024))
    qs = pm.gc.le_quadros(pm.plt_para_bam(b"PLT V1  " + struct.pack("<IIII", 10, 0, 128, 160) + a.tobytes(), molde))[0]
    assert all(len(np.unique(m)) >= 6 and set(np.unique((m - 4) // 12)) == {2} for m, _, _ in qs)  # so a cor principal, em varios tons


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
        assert pm.g.valor(inis[m["id"]], "resref_paperdoll") == rr and all(f"{rr}{n}{x}" in bams for n in "1234" for x in ("G1", "INV")) and m["figura"][1] in f.nomes() and m["corpo"][1] in f.nomes()
    for nome in ("Y07W4G1", "Y07W4G15", "Y08W4G14", "Y02B2G14"):
        assert "consertados" in str(f.corpos[nome])  # os quatro do Sentrizeal que citam quadro inexistente


def test_janela():
    import provar_janela_pacotes as j
    lua = "".join(f"  {{ id = {pm.NUMERO + i}, raca = 0, sexo = 1, tipo = 0, figs = {{ 1, 2, 3, 4 }}, nome = 'n{i}' }},\n" for i in range(16))
    certo = pm.NUMERO + j.QUAL
    assert j.julgar(lua, certo)[0] == 0 and j.julgar(lua, 0x6100)[0] == 1 and j.julgar(lua, None)[0] == 2
    assert j.julgar(lua.replace("1, 2, 3, 4", "1, 0, 3, 4", 1), certo)[0] == 1 and j.julgar(lua.split("\n", 1)[1], certo)[0] == 1


def test_ressuscita():
    import provar_ressuscita_pacotes as r
    n = {v: pm.NUMERO + i for v, i in r.PESSOAS.items()}
    vivo = [(1, 0x6100, False)] + [(1, n.get(v, 0x6100), False) for v in range(2, 7)]
    morto = [(a, b, v in n) for v, (a, b, _) in enumerate(vivo, 1)]
    perde = [(a, 0x6100 if v in r.SEM_MARCA else b, False) for v, (a, b, _) in enumerate(vivo, 1)]
    todos = [(1, 0x6100, False)] * 6
    st = {"inicio": vivo, "morreu": morto, "voltou": vivo, "passagem": perde}
    assert r.julgar(st)[0] == 0 and "passagem" in r.julgar(st)[1][-1]
    assert r.julgar({**st, "passagem": todos})[0] == 1  # uma marcada perdeu o corpo
    assert r.julgar({**st, "passagem": vivo})[0] == 2 == r.julgar({**st, "morreu": vivo})[0] == r.julgar({"inicio": vivo})[0]
    m = r.marcas()
    assert max(m.values()) < 256 and len(set(m.values())) == len(m)
