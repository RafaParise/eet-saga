"""P336: o juiz da prova da Detectar Invisibilidade reprova cada quebra (fichas de mentira, sem jogo)"""
import os
import struct
from pathlib import Path

import pytest

import provar_detectar as d
import provar_mal
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA") or Path.home() / "Jogos/_prova-virtude")  # so le


def ficha(*efs):
    """[(opcode, p1, p2, prazo, nome)]"""
    b = bytearray(0x2D4)
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, p1, p2, prazo, nome in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<ii", e, 0x14, p1, p2)
        struct.pack_into("<I", e, 0x20, prazo)
        onde, nome = (0x8C, nome[1:]) if nome[:1] == b"M" else (0x28, nome)  # M = a magia que pos o efeito
        e[onde:onde + len(nome)] = nome
        b += e
    return bytes(b)


def certos():
    out = []
    for i, nome in enumerate(d.SAVES):
        t, vivos = 1000 + 10 * i, {}
        for n, some in d.INVISIVEL[nome].items():
            vivos[n] = [(20, 0, 0, 0, b"")] if some else []
        if nome in d.ENXERGA:
            vivos["uvqe3"] += ([(101, 0, 5, 0, b"M" + d.MARCA[1].encode())] if d.ENXERGA[nome][1] else [])
        if nome == "fim":
            for n, s in d.PRAZO.items():
                vivos.setdefault(n, []).extend([(272, 6, 3, 15 * (t + s - 10), b"UVDINVE")] if s else [])
        out.append((t, vivos))
    return out


def notas(ss):
    return [ok for ok, _ in d.julgar([(t, {n: ficha(*e) for n, e in v.items()}) for t, v in ss])]


def test_o_certo_passa():
    assert set(notas(certos())) == {True}


def test_cada_quebra_reprova():
    for i, nome in enumerate(d.SAVES):
        for n, some in d.INVISIVEL[nome].items():
            ss = certos()
            ss[i][1][n] = [e for e in ss[i][1][n] if e[0] != 20] + ([] if some else [(20, 0, 0, 0, b"")])
            assert notas(ss).count(False) == 1, (nome, n)
        if nome in d.ENXERGA:
            ss = certos()
            m, tem = d.ENXERGA[nome]
            ss[i][1]["uvqe3"] = [e for e in ss[i][1]["uvqe3"] if e[0] != 101] + ([] if tem else [(101, 0, 5, 0, b"M" + d.MARCA[m].encode())])
            assert notas(ss).count(False) == 1, nome


def test_pulso_dobrado_sem_pulso_ou_do_nivel_errado_reprova():
    for n in [n for n, s in d.PRAZO.items() if s]:
        for novos in (lambda e: [e, e], lambda e: [], lambda e: [(*e[:3], e[3] + 15 * 40, e[4])], lambda e: [(*e[:3], e[3] - 15 * 40, e[4])]):
            ss = certos()
            v = ss[-1][1]
            v[n] = [x for x in v[n] if x[0] != 272] + novos(next(x for x in v[n] if x[0] == 272))
            assert notas(ss).count(False) == 1, n


def test_a_do_inimigo_que_dura_reprova():
    ss = certos()
    ss[-1][1]["uvqh"].append((272, 6, 3, 15 * (ss[-1][0] + 200), b"UVDINVE"))
    assert notas(ss).count(False) == 1


def test_bicho_que_sumiu_e_sem_prova():
    ss = certos()
    del ss[0][1]["uvqe1"]
    assert notas(ss).count(None) == 1 and False not in notas(ss)


def test_a_cena_tem_um_save_para_cada_nome_e_lanca_quem_existe():
    texto = " ".join(x for _, x in d.fases())
    assert texto.count("SaveGame(1)") == len(d.SAVES)
    assert all(f'CreateCreature("{n}"' in texto for n in d.GENTE)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_nada_tapa_a_vista_na_cena():
    """29/12/2026: quem lancava nascia atras de parede, e a prova culpava a magia"""
    l = Leitor(COPIA)
    for gente in (d.GENTE, provar_mal.GENTE):
        assert d.paredes(l, d.lugares(gente)) == []
    antiga = {n: (1032 + 24 * (i % 4), 492 + 28 * (i // 4)) for i, n in enumerate(d.GENTE)}
    assert ("uvqa", "uvqe2") in d.paredes(l, antiga)
