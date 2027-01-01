import missoes_sem_fim as s


def q(**e):
    return {"nome": "x", "e": {int(k[1:]): v for k, v in e.items()}}


def test_comparar_separa_mod_original_e_fecho_perdido():
    orig = {1: q(e10={"dlg:a": False}), 2: q(e20={"dlg:b": True}), 3: q(e30={"dlg:c": True}, e31={"dlg:d": True}), 5: q(e50={"bcs:z": True})}
    saga = {1: q(e10={"dlg:a": False}), 2: q(e20={"dlg:b": False}), 3: q(e30={"dlg:c": False}, e31={"dlg:d": True}), 4: q(e40={"dlg:m": False}), 6: q(e60={})}
    abertas, perdidos = s.comparar(saga, orig)
    assert abertas == {1: "igual ao original", 2: "o original fecha", 4: "de mod"}
    assert perdidos == [(2, 20, ["dlg:b"]), (3, 30, ["dlg:c"]), (5, 50, ["bcs:z"])]


def test_fecho_trocado_de_conversa_nao_e_perda():
    assert s.comparar({1: q(e10={"dlg:outra": True})}, {1: q(e10={"dlg:a": True})}) == ({}, [])


def test_add_journal_entry_com_quest_done_fecha():
    t = "AddJournalEntry(10,QUEST)\nAddJournalEntry(11,QUEST_DONE)\nSetQuestDone(12)\n"
    assert s.acoes_dlg(t) == [(10, False), (11, True), (12, True)]


def test_gemea_toma_a_anotacao_da_missao_que_fecha():
    a, b = q(e10={"dlg:x": False}, e11={"dlg:y": True}), q(e10={"dlg:x": False})
    assert s.gemeas({1: a, 2: b}) == {2: 1}
    assert s.comparar({1: a, 2: b}, {1: a})[0] == {2: "gemea de mod"}
    assert s.gemeas({2: b, 1: a}) == {}  # a verdadeira vem depois: a anotacao fica com ela
    assert s.gemeas({1: a, 2: q(e12={"dlg:x": False})}) == {}
    assert s.comparar({1: a, 2: b}, {1: a, 2: b})[0] == {2: "igual ao original"}
