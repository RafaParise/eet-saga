"""P168: a prova certa cobre o componente; arquivo que toda prova abre nao cobre ninguem; prova sem saida 0 nao vale; sem registro aparece. Sem jogo."""
import cobertura_componentes as cc

PROVAS = {"a": {"baldur.ids", "x.itm"}, "b": {"baldur.ids", "y.spl"}, "c": {"baldur.ids"}}


def um(arquivos, certas):
    return cc.cruzar([("MOD", 1, "nome", arquivos)], PROVAS, certas)[0]


def test_prova_certa_cobre():
    x = um({"x.itm", "z.cre"}, {"a": True})
    assert (x["estado"], x["provas"], x["vistos"]) == ("certa", [("a", 1, True)], 1)


def test_prova_que_falhou_nao_vale():
    assert um({"x.itm"}, {"a": False})["estado"] == "sem placar"
    assert um({"x.itm"}, {})["estado"] == "sem placar"


def test_arquivo_de_toda_prova_nao_cobre():
    assert um({"baldur.ids"}, {"a": True, "b": True, "c": True})["estado"] == "GERAL"


def test_ninguem_abriu_e_sem_registro():
    assert um({"z.cre"}, {"a": True})["estado"] == "NENHUMA"
    assert um(set(), {"a": True})["estado"] == "SEM REGISTRO"


def test_motivo_por_mod_inteiro():
    x = um({"z.cre"}, {})
    assert cc.motivo({"MOD:*": "porque"}, x) == "porque" and cc.motivo({"OUTRO:1": "nao"}, x) is None


def test_pasta_vazia_nao_conta(tmp_path):
    (tmp_path / "vazia").mkdir()
    (tmp_path / "cheia").mkdir()
    (tmp_path / "cheia/12.txt").write_text("x.itm\ny.spl\n")
    assert cc.abertos(tmp_path) == {"cheia": {"x.itm", "y.spl"}}


def test_motivo_que_aponta_prova_so_vale_com_ela_certa(tmp_path):
    x, m = um({"z.cre"}, {}), {"MOD:1": {"prova": "volta", "porque": "confere o ouro"}}
    (tmp_path / "volta.saida").write_text("0\n")
    assert "confere o ouro" in cc.motivo(m, x, cc.placar(tmp_path)) and cc.motivo(m, x, {"volta": False}) is None and cc.motivo(m, x) is None


def test_nome_misturado_volta_ao_certo():
    assert cc.nome_legivel("RecrutÃ¡veis") == "Recrutáveis" and cc.nome_legivel("Ladrões") == "Ladrões"
