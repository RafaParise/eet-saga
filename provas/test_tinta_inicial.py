"""Testes da tinta_inicial.py com jogo e tintas inventados."""
import json

import tinta_inicial as t
from provar_icones_certos import devolvidas
from test_cor_e_figura import Falso, bam, itm

RAMPA = [230, 210, 190, 170, 150, 130, 110, 90, 70, 50, 30, 10]
CINZA, AZUL, VERMELHO, CHAPADA = [(v, v, v) for v in RAMPA], [(v // 4, v // 3, v) for v in RAMPA], [(v, v // 5, v // 5) for v in RAMPA], [(255, 255, 255)] * 12
GRAUS = [CHAPADA, CINZA, AZUL, VERMELHO]


def test_tinta_sem_degrade_nao_serve():
    assert t.servem(GRAUS) == [1, 2, 3] and 255 not in t.servem([CINZA] * 256)


def test_a_cor_sai_do_icone_e_a_parte_que_ja_tem_cor_fica():
    figura = {(0, k): 10 for k in range(12)} | {(4, k): 4 for k in range(12)}
    icone = t.Counter({c: 10 for c in CINZA} | {c: 4 for c in VERMELHO})
    assert t.escolhe(icone, figura, {0: 1}, [4], GRAUS) == {4: 3}  # o metal já é cinza: ao couro sobra o vermelho do ícone, e não uma média
    assert t.escolhe(t.Counter({c: 1 for c in AZUL}), figura, {}, [4, 0], GRAUS) == {0: 2, 4: 2}
    assert t.escolhe(t.Counter({(0, 0, 0): 9}), figura, {}, [4], GRAUS) == {}  # ícone todo preto de contorno não diz cor


def corre(monkeypatch, tmp_path, itens):
    j = Falso(itens, {"ICO": bam([10 + k for k in range(12)], {10 + k: AZUL[k] for k in range(12)})})
    monkeypatch.setattr(t.cob, "Jogo", lambda *_: j)
    monkeypatch.setattr(t.cf, "degrades", lambda _j: GRAUS)
    return t.gerar(tmp_path, {n: {"partes": {"metal": "", "couro": ""}} for n in itens}, None)


def test_so_falta_vira_remendo_e_a_ordem_de_instalar_nao_muda_nada(monkeypatch, tmp_path):
    falta, cheio = itm(tintas=((0x10, 1),)), itm(tintas=((0x10, 1), (0x14, 3)))
    novas, avisos = corre(monkeypatch, tmp_path, {"X": falta, "Y": cheio, "Z": itm(tintas=((0xFF, 1),))})
    assert novas == {"X": {0x14: 2}} and avisos == [] and devolvidas(t.tph({"C#X": {5: 1}})) == {"C#X": {5: 1}}
    assert devolvidas(t.tph(novas)) == novas and "P127" in t.tph(novas)
    guarda = tmp_path / t.MEU
    guarda.mkdir(parents=True)
    (guarda / "X.itm").write_bytes(falta)  # já instalado: decide pelo item de antes
    assert corre(monkeypatch, tmp_path, {"X": cheio, "Y": cheio})[0] == {"X": {0x14: 2}}


def test_as_partes_vem_da_ficha():
    assert t.que_aparecem(json.loads('{"partes": {"couro": "da pessoa", "metal": "cor própria"}}')) == [0, 4]
