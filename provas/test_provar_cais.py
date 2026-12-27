import copy

import provar_cais as p


def test_julgar():
    m = p.m
    bau = {(n, q, 0, 0, 0): 1 for n, q in m.DADOS}
    z = lambda n, itens=(), ouro=900, **g: {"area": p.PARADAS[n], "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", p.PARADAS[n]), "bau": bau, "itens": set(itens)}  # noqa: E731
    boa = {n: z(n) for n in p.PARADAS} | {"antes": z("antes", ouro=93), "ficou": z("ficou", (m.NA_MAO, m.BOLSA)), "volta": z("volta", ("UVLIVR7", m.BOLSA), 10993, uvb2bag02=0)}
    fala = "UVREF OUVIU " + " ".join(p.DE_QUEM_FOI) + "\n"
    log = fala + "UVREF homem 1 UVREF cidade 1"
    assert any("nao disse" in w for w in p.julgar(boa, log[len(fala):])) and any("do outro caso" in w for w in p.julgar(boa, "UVREF OUVIU " + p.NOVO[0] + "\n" + log))
    assert p.julgar(boa, log.replace(fala, "UVREF OUVIU " + " ".join(p.NOVO) + "\n"), nunca=True) == [] and len(p.julgar(boa, log, nunca=True)) == 5
    assert p.julgar(boa, log) == [] and p.julgar({}, "")[0].startswith("SEM PROVA")
    assert any("homem" in w for w in p.julgar(boa, fala + "UVREF cidade 1")) and any("sumiu" in w for w in p.julgar(boa, fala + "UVREF homem 1"))
    for muda, diz in ((lambda x: x["navio"].update(area="AR0406"), "navio: a equipe esta"), (lambda x: x["volta"].update(ouro=10093), "voltou com 10093"), (lambda x: x["guardou"].update(bau={}), "nao esta no caixote"),
                      (lambda x: x["ficou"]["globais"].update(uvluthf2=1), "pediu a volta"), (lambda x: x["volta"]["itens"].add(m.NA_MAO), "nao tomou"), (lambda x: x["volta"]["itens"].discard("UVLIVR7"), "livro"), (lambda x: x["volta"]["cinco"].update(a="IW1000"), "para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, log)), diz


def test_a_volta_sai_do_caixote_e_a_vitoria_e_a_de_verdade():
    x = p.lua()
    assert "OUVIU" in x and x.index("uvFalaSemOuvir = uvFala") > x.index("function uvFala") and "IWTOEET" not in x and 'SetGlobal("SH_LeaveSeveredHand","GLOBAL",1)' in x and p.passos().count(f"clique:{p.CAIXOTE}") == 3
    assert p.FOI in x and p.FOI not in (y := p.lua(True)) and y.count('SetGlobal("UVTEMPO","GLOBAL",0)') == x.count(p.FOI) == 1
