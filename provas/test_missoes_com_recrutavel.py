"""missoes_com_recrutavel.py: o que conta como laco, e a saida quando falta ou sobra decisao"""
import json
from pathlib import Path

import pytest
import missoes_com_recrutavel as m

JOGO = Path.home() / "Jogos/_prova-p35"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
CERTO = {"decisao": "convidar", "motivo": "par da mesma missao, com uma vaga so"}


def fato(*laco):
    return {"laco": set(laco), "onde": set(), "vaga": set(), "areas": set()}


def test_julgar():
    fatos = {("minsc", 5): fato("entra", "leva"), ("aerie", 5): fato("comenta", "leva"), ("jan", 7): fato("pede", "comenta")}
    assert m.julgar(fatos, {"minsc|5": CERTO, "jan|7": CERTO}) == ([], [], [])
    assert m.julgar(fatos, {"minsc|5": CERTO})[0] == ["jan|7"]  # falta
    assert m.julgar(fatos, {"minsc|5": CERTO, "jan|7": CERTO, "aerie|5": CERTO})[1] == ["aerie|5"]  # quem so comenta nao leva linha
    assert m.julgar(fatos, {"minsc|5": CERTO, "jan|7": {"decisao": "talvez", "motivo": "sem motivo nenhum aqui"}})[2] == ["jan|7"]
    assert m.julgar(fatos, {"minsc|5": CERTO, "jan|7": {"decisao": "nao", "motivo": ""}})[2] == ["jan|7"]


@precisa
def test_no_jogo_ninguem_sem_decisao_e_os_pares_conhecidos_estao_la():
    fatos, gente, entrou = m.levantar(m.Leitor(JOGO))
    motivos = json.loads(m.MOTIVOS.read_text(encoding="utf-8"))
    assert m.julgar(fatos, motivos) == ([], [], []) and gente == entrou
    for q, missao in (("minsc", 231388), ("dynaheir", 231388), ("eldoth", 231318), ("skie", 231318), ("khalid", 231345), ("jaheira", 231345)):
        assert "entra" in fatos[q, missao]["laco"] and motivos[f"{q}|{missao}"]["decisao"] == "convidar"
    assert any("NumInPartyLT(6)" in f["vaga"] for (q, _m), f in fatos.items() if q == "bdcaelar")
