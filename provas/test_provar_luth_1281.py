import copy

import provar_luth_1281 as p


def test_julgar():
    bau = {(n, q, 0, 0, 0): 1 for n, q in p.DADOS}
    z = lambda a, ouro=0, **g: {"area": a, "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", a), "bau": bau}  # noqa: E731
    boa = {"chegada": z("ID1006", 129), "ficou": z("ID1006"), "volta": z(p.ROTA["de"], 500, uvouro1=906)}
    assert p.julgar(boa, "") == [] and p.julgar({}, "")[0].startswith("SEM PROVA")
    for muda, diz in ((lambda x: x["ficou"].update(area="BG1001"), "ficou: a equipe esta"), (lambda x: x["volta"].update(bau={}), "nao esta no bau"), (lambda x: x["volta"]["globais"].update(uvouro1=0), "o ouro com Luth"),
                      (lambda x: x["ficou"].update(ouro=3), "sobrou ouro"), (lambda x: x["volta"]["cinco"].update(a="ID1006"), "para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, "")), diz


def test_a_volta_sai_da_conversa_e_nao_da_cena():
    x = p.lua()
    assert "IDTOEET" not in x and x.count('ActionOverride("uvluth1",StartDialogNoSet(Player1))') == 3 and "uvPoe()" in x
    assert "saves:ficou,0" in p.passos() and "saves:volta,0" in p.passos()
