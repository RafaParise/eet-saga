import copy

import provar_luth_1281 as p


def test_julgar():
    bau = {(n, q, 0, 0, 0): 1 for n, q in p.DADOS}
    z = lambda a, ouro=55, **g: {"itens": {p.NA_MAO, p.BOLSA} if ouro == 55 else {"UVLIVR6", p.BOLSA}, "area": a, "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", a), "bau": bau}  # noqa: E731
    boa = {"antes": z("BG1001", 93), "chegada": z("ID1006", 129), "ficou": z("ID1006", uvouro1=906), "volta": z(p.ROTA["de"], 10999, uvouro1=0, uvb1bag02=0)}
    assert p.julgar(boa, "") == [] and p.julgar({}, "")[0].startswith("SEM PROVA")
    for muda, diz in ((lambda x: x["ficou"].update(area="BG1001"), "ficou: a equipe esta"), (lambda x: x["volta"].update(ouro=10055), "voltou com 10055"), (lambda x: x["volta"].update(bau={}), "nao esta no bau"), (lambda x: x["ficou"]["globais"].update(uvouro1=0), "o ouro com Luth"),
                      (lambda x: x["ficou"].update(ouro=58), "sobrou com a equipe"), (lambda x: x["volta"].update(itens={p.NA_MAO}), "nao tomou"), (lambda x: x["volta"]["globais"].update(uvb1bag02=1), "nao devolveu a bolsa"), (lambda x: x["volta"]["cinco"].update(a="ID1006"), "para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, "")), diz


def test_a_volta_sai_da_conversa_e_nao_da_cena():
    x = p.lua()
    assert "IDTOEET" not in x and x.count('ActionOverride("uvluth1",StartDialogNoSet(Player1))') == 3 and "uvPoe()" in x
    assert "saves:ficou,0" in p.passos() and "saves:volta,0" in p.passos()


def test_o_vigia_poupa_o_bau_e_o_save_espera_a_devolucao():
    x = p.lua()
    assert "~= storeScreen then uvForaDoMundo = 0 uvLog('fecha o menu')" in x and "or Infinity_GetScriptVarInt('UVLUTHR') ~= 0 then" in x and x.count("OnSellItemButtonClick") == 1
