import copy

import provar_recompensa_cheia as p


def test_julgar():
    boa = {"cheio": {"itens": {p.ENCHE: 96}, "chao": {p.ENCHE: 24}, "fc": 0}, "pago": {"itens": {p.ENCHE: 96}, "chao": {p.ENCHE: 24, p.PREMIO: 1}, "fc": 6}}
    assert p.julgar(boa) == (0, "com as mochilas cheias, a recompensa caiu NO CHAO, em BG1001") and p.julgar({})[0] == 2
    for muda, saida, diz in ((lambda x: x["pago"]["chao"].pop(p.PREMIO), 1, "SUMIU"), (lambda x: x["pago"]["itens"].update({p.PREMIO: 1}), 0, "COM A EQUIPE"), (lambda x: x["pago"].update(fc=5), 2, "nao pagou"),
                             (lambda x: x["cheio"].update(chao={}), 2, "tinham vaga"), (lambda x: x["cheio"]["itens"].update({p.PREMIO: 1}), 2, "ja existia")):
        y = copy.deepcopy(boa)
        muda(y)
        assert p.julgar(y)[0] == saida and diz in p.julgar(y)[1], diz


def test_lua_e_passos():
    x, s = p.lua(), " ".join(p.passos())
    assert x.count(f'GiveItemCreate("{p.ENCHE}"') == 6 * p.QUANTAS and x.index('"FC_GLOBAL_IWD_VARIABLE","GLOBAL",5') < x.index("MoveToArea('BG1001')") < x.index(p.ENCHE) and s.index("saves:cheio,0") < s.index("saves:pago,0")
    assert p.main(["/nao/existe", "/nao/existe", "--so-comparar"]) == 2
