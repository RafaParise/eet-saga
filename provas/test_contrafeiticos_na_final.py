"""contrafeiticos_na_final: o censo vem primeiro, no mesmo destino; sem ele para; a pior saida vale"""
import types

import contrafeiticos_na_final as c


def _roda(tmp_path, codigos, grava=True, args=()):
    feitos = []

    def roda(cmd):
        feitos.append(cmd[3:])
        if grava and "censo" in cmd:
            (tmp_path / "d/censo.json").write_text("{}")
        return types.SimpleNamespace(returncode=codigos[len(feitos) - 1])
    return c.main(["_prova-x", str(tmp_path / "d"), *args], roda), feitos


def test_ordem_e_mesmo_destino(tmp_path):
    s, f = _roda(tmp_path, (0, 0, 0))
    assert s == 0 and [x[-1] for x in f] == ["censo", c.POUCOS, "niveis"] and len({tuple(x[:2]) for x in f}) == 1


def test_inteira_nao_escolhe_casos(tmp_path):
    assert _roda(tmp_path, (0, 0, 0), args=("--inteira",))[1][1][2:] == []


def test_sem_censo_para(tmp_path):
    s, f = _roda(tmp_path, (0, 0, 0), grava=False)
    assert s == 2 and len(f) == 1


def test_a_pior_saida_vale(tmp_path):
    assert _roda(tmp_path, (2, 1, 0))[0] == 1 and _roda(tmp_path, (2, 0, 0))[0] == 2 and _roda(tmp_path, (0, -9, 0))[0] == 1
