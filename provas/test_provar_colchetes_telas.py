"""P19 fora da conversa: leitura do registro em pedacos e o julgamento (sem abrir o jogo)."""
import pytest

pytest.importorskip("provar_talentos")
import colchetes_fora_da_fala as c  # noqa: E402
import provar_colchetes_telas as p  # noqa: E402


def textos():
    t = {s: f"[Etiqueta {s}]texto comprido numero {s}" for s, _ in p.ITENS.values()}
    return t | {p.DIARIO: "o meu[minha] companheiro de longa data", 219659: "[Movie]Beregost", p.CONTROLE: r"\[Notas em sangue\]"}


def certo():
    d = {n: f"texto comprido numero {s}" for n, (s, _) in p.ITENS.items()}
    return d | {"diario": "o meu companheiro de longa data", 219659: "Beregost", p.CONTROLE: "[Notas em sangue]"}


def test_texto_comprido_volta_inteiro():
    log = "UVREF ITEM book34 |abc|\nUVREF ITEM book34 |def [x y]|\n"
    assert p.ler(log)["book34"] == "abcdef [x y]"


def test_escondido_passa_e_visivel_reprova():
    assert all(ok for ok, _ in p.julgar(certo(), textos()))
    ruim = certo() | {"scrl2j": textos()[206484]}
    assert [ok for ok, _ in p.julgar(ruim, textos())].count(False) == 1


def test_sem_leitura_nao_e_aprovacao():
    d = certo()
    del d["scrl3f"]
    assert None in [ok for ok, _ in p.julgar(d, textos())]


def test_colchete_de_proposito_nao_conta():
    assert not c.SINAL.search(r"\[Notas em sangue\]") and c.SINAL.search("[Movie]Beregost")


def test_acoes_do_diario_saem_do_jogo():
    assert c.acoes_diario("171 GiveGoldForce(I:A*)\n173 AddJournalEntry(I:E*)\n235 SetQuestDone(I:S*)") == {173, 235}
