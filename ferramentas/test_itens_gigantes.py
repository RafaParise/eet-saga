import json
from pathlib import Path

import itens_gigantes as g
import pytest

JOGO = next((p for p in (Path.home() / "Jogos/_prova-e", Path.home() / "Jogos/_prova-iwd2ui") if (p / "chitin.key").is_file()), None)


def test_acusa_sem_decisao_e_decisao_dobrada():
    cand = {"A": ("a", "S1", 9, 1, ["enorme"], []), "B": ("b", "S1", 18, 9, [], ["CA -1"])}
    d = {"sim": {"A": ["g", 1.4, "x"]}, "nao": {"m": ["A"]}}
    assert g.problemas(cand, d) == ["sem decisao: B (b): CA -1", "decidido duas vezes: A"]
    assert g.problemas(cand, {"sim": {"A": ["g", 1.4, "x"]}, "nao": {"m": ["B"]}}) == []


def test_escala_cresce_pouco_e_todo_sim_tem_motivo():
    d = json.loads(g.DECISOES.read_text(encoding="utf-8"))
    assert all(1 < e <= 1.6 and p and grupo for grupo, e, p in d["sim"].values())


@pytest.mark.skipif(not JOGO, reason="sem a copia do jogo")
def test_todo_candidato_do_jogo_tem_decisao():
    assert g.problemas(g.candidatos(JOGO), json.loads(g.DECISOES.read_text(encoding="utf-8"))) == []
