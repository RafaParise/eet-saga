"""o julgamento da prova da cena do Luth com a Bodil, sem abrir o jogo"""
import pytest
from provar_sobrinha import ADEUS, CENA, QUER, TRA, bate, fases, julgar


def caixas(pares):
    return [f"caixa {i} ^0xffc3803cLuth Hornraven^- ^0xffbed7d7{TRA[f].replace('<CHARNAME>', 'Rafael Parise')}^- => {f'^0xff1b2cca1^-: ^0xff212eff{TRA[r]}^-' if r else '-'}" for i, (f, r) in enumerate(pares, 1)]


def partida(p, primeira=None, segunda=None, marca=None):
    a, b = QUER[p]
    return ["comeca", "clique 1", *caixas(a if primeira is None else primeira), f"UVSOBR {(2 if len(a) > 1 else 0) if marca is None else marca}", "clique 2", *caixas(b if segunda is None else segunda), "fim"]


def test_a_prova_cobre_todo_o_texto_da_cena():
    assert sorted(n for par in CENA for n in par if n) == list(range(385, 399))


def test_tudo_certo():
    textos, s = julgar({p: partida(p) for p in QUER})
    assert s == 0 and len(textos) == len(QUER) == 6


@pytest.mark.parametrize("p,mau", [("sexta", dict(segunda=CENA)), ("sem", dict(primeira=CENA)), ("morta", dict(primeira=CENA)), ("heroi", dict(primeira=CENA[:-1])), ("heroi", dict(primeira=ADEUS)),
                                   ("sexta", dict(primeira=[CENA[1], CENA[0], *CENA[2:]])), ("sexta", dict(marca=1)), ("sexta", dict(segunda=[]))])
def test_reprova(p, mau):
    assert julgar({p: partida(p, **mau)}, (p,))[1] == 1


def test_sem_fim_nao_e_reprova():
    assert julgar({"sexta": partida("sexta")[:-1]}, ("sexta",))[1] == 2 and julgar({}, ("sem",))[1] == 2


def test_resposta_de_outro_ou_a_mais_nao_passa():
    fala = f"Luth Hornraven {TRA[388]} => "
    assert bate(fala + TRA[389], (388, 389)) and bate(fala + "1: " + TRA[389], (388, 389)) and not bate(fala.replace("Luth", "Hurgan") + TRA[389], (388, 389))
    assert not bate(fala + TRA[391], (388, 389)) and not bate(fala + TRA[389] + " E MAIS 1", (388, 389)) and not bate(fala + "-", (388, 389))


def test_ordem_das_coisas_antes_do_clique():
    for c in QUER:
        x = [z for _, z in fases(lambda a: f"<{a}>", c)]
        onde = lambda a: next(i for i, z in enumerate(x) if a in z)  # noqa: E731,B023
        nasce, conta, clique = onde('CreateCreature("FCIWDELM"'), onde("SetNumTimesTalkedTo(3)"), onde("clique 1")
        assert nasce < conta < clique
        assert x[conta].index('"uvprec"') < x[conta].index('"UVSEMPREC","LOCALS",0') < x[conta].index("JumpToPoint([332.466])")
        assert ("uvTela" in x[clique]) == (c != "retomada")


def test_o_hurgan_sai_da_sala_antes_de_qualquer_clique():
    """r6 (01/01/2027): ele puxou a conversa da missao dele por cima da despedida, so na retomada"""
    for caso in QUER:
        linhas = [x for _, x in fases(lambda a: a, caso)]
        tira = next(i for i, x in enumerate(linhas) if 'ActionOverride("hurgan",DestroySelf())' in x)
        assert tira < next(i for i, x in enumerate(linhas) if "clique" in x)
