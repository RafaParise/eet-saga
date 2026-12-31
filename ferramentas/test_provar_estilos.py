"""test_provar_estilos.py - o que se le de cada golpe do registro (corte do dado, dano fixo) e o julgamento contra a conta"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilos_conta as conta  # noqa: E402
import provar_estilos as p  # noqa: E402

NOMES = {i: (f"P{i}", f"I{i}") for i in range(8)}


def luta(nivel, muda=None, etapa="luta"):
    """os golpes de uma partida que da exatamente a conta; muda(i, mao, golpe) estraga um"""
    atk, ac_p, dn_p, enc, escudo, ca, (tac0_i, ca_i, *_) = conta.NIVEIS[nivel]
    forca, f_ac, f_dn = conta.FORCA[nivel]
    out = []
    for i, (que, maos) in enumerate(p.casos(nivel)):
        if (que, maos) in p.TROCA:
            continue
        estilo = conta.MAOS[maos][0]
        dd, de, ad, ae, base, *_ = p.CERTO[f"{estilo}-2"]
        duas = p.a_mais(forca) if estilo == "TWOHANDED" else 0
        for mao, ac, dn in (("Right", ad, dd), ("Left", ae, de))[:2 if estilo == "TWOWEAPON" else 1]:
            pede = p.precisa(21 - nivel - f_ac - ac_p - enc + ac, ca_i)
            for k in range(int(atk * 20)):
                dado = k % 20 + 1
                bate = dado == 20 or dado > 1 and dado >= pede
                g = [etapa, f"P{i}", {"Roll": dado, mao: 0}, bate, {"DamageMod": f_dn, "Proficiency": dn_p, "Effects": duas, "Estilo X": dn, "Hand bonus": 0, "Roll": 3} if bate else {}]
                out.append(tuple(muda(i, mao, g) if muda else g))
        pede = p.precisa(tac0_i, ca + base - (escudo if estilo == "SWORDANDSHIELD" else 0))
        out += [(etapa, f"I{i}", {"Roll": k % 20 + 1, "Right": 0}, k % 20 == 19 or k % 20 and k % 20 + 1 >= pede, {}) for k in range(40)]
    return out


@pytest.mark.parametrize("nivel", [1, 10, 20])
def test_partida_igual_a_conta(nivel):
    r = p.julgar(nivel, luta(nivel), NOMES, 20)
    assert [y for x, y in r if x is not True and not any(q in y for q, _ in p.TROCA)] == []


def test_acerto_e_dano_trocados_reprovam():
    def dois_a_mais(i, mao, g):
        return [*g[:4], {**g[4], "Effects": g[4].get("Effects", 0) + 2}] if i == 2 and g[4] else g
    ruim = [y for x, y in p.julgar(1, luta(1, dois_a_mais), NOMES, 20) if x is False]
    assert len(ruim) == 1 and "montante" in ruim[0] and "dano fixo" in ruim[0]

    def erra_sempre(i, mao, g):
        return [*g[:3], g[2]["Roll"] == 20, g[4]] if i == 0 else g
    ruim = [y for x, y in p.julgar(1, luta(1, erra_sempre), NOMES, 20) if x is False]
    assert len(ruim) == 1 and "arma unica" in ruim[0] and "erra com 19" in ruim[0]


def test_sem_golpe_e_sem_prova():
    assert {x for x, _ in p.julgar(10, [], NOMES, 0)} == {None}


def test_perder_o_bonus():
    """nivel 20, 6 s depois: quem largou o montante bate sem o bonus das duas maos"""
    *_, dn_p, _, _, _, _ = conta.NIVEIS[20][:7]
    i = next(k for k, c in enumerate(p.casos(20)) if c == p.TROCA[0])
    diz = lambda mais: next(x for x, y in p.julgar(20, [("depois", f"P{i}", {"Roll": 9, "Right": 0}, True, {"DamageMod": conta.FORCA[20][2], "Proficiency": dn_p, "Effects": mais})] * 5, NOMES, 0) if p.TROCA[0][0] in y)  # noqa: E731
    assert diz(0) is True and diz(5) is False


def test_corte_ignora_1_20_e_oportunidade():
    assert p.corte([({"Roll": 1}, False), ({"Roll": 20}, True), ({"Roll": 8}, False), ({"Roll": 9}, True), ({"Roll": 5, "Attack of Opportunity": 4}, True)]) == (8, 9)


def test_limpo_e_fixo():
    assert p.limpo("Estilo de Arma de Duas Mãos: +1") == "Estilo de Arma de Duas Maos:+1"
    assert p.fixo({"Roll": 5, "DamageMod": 10, "Proficiency": 4, "Effects": 5, "Estilo de Arma": 1, "Hand bonus": 0, "Bonus vs Large": 5}) == 20


def test_sabido_e_so_o_que_a_conta_da():
    assert {(n, *d) for n in conta.NIVEIS for d in conta.dominados({m: conta.conta(n, m, 2) for m in conta.MAOS})} == p.SABIDO


def test_o_rotulo_depois_sai_12_s_depois_da_ordem():
    """30/12/2026: a folga da fase vem depois dela, e o rotulo saia no instante da ordem; a prova passava por sorte"""
    fs = p.fases(str, lambda E, cria, x: ["fim"], lambda k: [], [], 20)[:-1]
    i, j = (next(k for k, (_, x) in enumerate(fs) if f"ETAPA {e}'" in x) for e in ("passa", "depois"))
    assert sum(ms for ms, _ in fs[i:j]) >= 12000


def test_espera_pelo_relogio_do_jogo():
    g = lambda n: f"sAchieveID=NONE,m_sGlobalName=UVQGIRO,m_nValue={n}\n"  # noqa: E731
    assert p.espera_no_jogo(g(100) + "UVREF ETAPA passa\nUVREF ETAPA depois\n" + g(400)) == 0
    assert p.espera_no_jogo(g(100) + "UVREF ETAPA passa\n" + g(280) + "UVREF ETAPA depois\n") == 12
    assert p.espera_no_jogo("UVREF ETAPA passa\n") is None
