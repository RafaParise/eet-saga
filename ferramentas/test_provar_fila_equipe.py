"""provar_fila_equipe.py: todo caso tem fases, passos e equipe esperada coerentes; a tecla so e apertada depois do aviso"""
import provar_fila_equipe as q

POSTOS = [(i, i) for i in range(1 + len(q.CINCO + q.NOVOS))]


def test_todo_caso_fecha_e_salva_tres_vezes():
    for c in q.CASOS:
        lua = " ".join(x for _, x in q.fases(c, POSTOS))
        assert lua.count("SaveGame(1)") == 3 and lua.endswith("uvLog('fim')"), c
        assert [len(s) <= 6 for s in q.espera(c)] == [True] * 3, c
        for marca in (x.split("log:UVREF.")[1] for x in q.passos(c).split() if x.startswith("log:UVREF.")):
            assert f"uvLog('{marca}" in lua, (c, marca)


def test_tecla_de_verdade_so_nos_dois_casos():
    assert {c for c in q.CASOS if "tecla:l" in q.passos(c)} == {"tecla", "controle"}
    p = q.passos("tecla")
    assert p.index("UVREF.aperte") < p.index("tecla:l") < p.index("UVREF.tecla")


def test_controle_nao_abre_janela_e_espera_branwen_de_volta():
    lua = " ".join(x for _, x in q.fases("controle", POSTOS))
    assert "khalid\",JoinParty" not in lua and "branwen" in q.espera("controle")[1]
