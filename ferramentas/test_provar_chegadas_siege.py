"""o juiz do provar_chegadas_siege.py: so o ponto exato, sem area e com o roteiro antigo, e "apagado" (02/01/2027)"""
import provar_chegadas_siege as m
import pytest


def c(area, ponto, roteiro, onde="fora da equipe"):
    return {"onde": onde, "area": area, "ponto": ponto, "roteiro": roteiro}


ANTES = [c("BG0108", (720, 520), "EDWIN_")]


@pytest.mark.parametrize(("depois", "quer"), [
    (c("BD1000", (1600, 2300), "BDEDWIN"), "chegou"),
    (c("", (1611, 2308), "EDWIN_"), "apagado"),
    (c("", (720, 520), "EDWIN_"), "sem prova"),  # a area nem o chamou
    (c("BG0108", (720, 520), "EDWIN_"), "sem prova"),
    (c("BD1000", (1611, 2308), "EDWIN_"), "sem prova"),
])
def test_julga(depois, quer):
    assert m.julga("EDWIN", ANTES, [depois])[0] == quer


def test_quem_nao_estava_na_lista_nao_prova():
    assert m.julga("EDWIN", [], [c("", (1611, 2308), "EDWIN_")])[0] == "sem prova"
    assert m.julga("EDWIN", ANTES, [c("BD1000", (1611, 2308), "BDEDWIN", "area guardada")])[0] == "sem prova"


def test_todos_entram_e_saem_antes_do_capitulo_8_e_as_areas_vem_depois():
    x = [y for _, y in m.fases()]
    vira = next(n for n, y in enumerate(x) if '"CHAPTER","GLOBAL",8' in y)
    for n, (a, _) in m.CHEGA.items():
        entra, sai = (next(k for k, y in enumerate(x) if f'"{n}",{q}()' in y) for q in ("JoinParty", "LeaveParty"))
        assert entra < sai < vira <= next(k for k, y in enumerate(x) if f"'{a}'" in y)
    grava = [k for k, y in enumerate(x) if "SaveGame(1)" in y]
    assert len(grava) == 3 and grava[0] < vira < grava[1] < grava[2]
    assert next(k for k, y in enumerate(x) if "'BD7000'" in y) < grava[1] < next(k for k, y in enumerate(x) if "'BD7100'" in y)
    assert [k for k, y in enumerate(x) if "uvLog('fim" in y] == [len(x) - 1]


def test_saida(monkeypatch, tmp_path):
    monkeypatch.setattr(m, "rapidos", lambda d: ["a", "b"])
    for estados, quer in ((["chegou"] * 7, 0), (["chegou"] * 6 + ["apagado"], 1), (["sem prova"] * 7, 2), (["apagado"] + ["sem prova"] * 6, 1)):
        z = iter(estados)
        monkeypatch.setattr(m.de, "procura", lambda *a: [])
        monkeypatch.setattr(m, "julga", lambda *a, z=z: (next(z), ""))
        assert m.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == quer


def test_cada_espera_cabe_no_seu_prazo():
    """a 1a partida (02/01/2027) morreu aos 180 s sem defeito nenhum: as cinco esperas casavam com a primeira visita"""
    esperas = [y[4:].replace(".", " ") for y in m.passos().split() if y.startswith("log:")]
    fases, antes = m.fases(), 0
    for quer in dict.fromkeys(esperas):
        alvo = quer.removeprefix("UVREF ")
        k = next(n for n, (_, y) in enumerate(fases) if f"uvLog('{alvo}" in y)
        gasto = sum(ms for ms, _ in fases[antes:k]) / 1000
        assert k >= antes and gasto + 15 <= 40 * esperas.count(quer), (quer, gasto)  # 15 s: telas de carga e de capitulo
        antes = k
    assert len({y for y in esperas if "visita" in y}) == 5
