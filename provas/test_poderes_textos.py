import collections, json
import poderes_textos as p


def jogo(ef, alvo=1, proj=1, **mais):
    f = lambda **k: p.Ef(**{**dict(op=0, al=2, p1=0, p2=0, t=1, du=0, a=100, b=0, r="", n=0, lados=0, sv=0, sb=0, sp=0), **k})
    x = dict(tipo=4, nivel=1, nome="Teste", desc="", ic="x", esc=0, g=[], h=[dict(alvo=alvo, alc=40, nivel=1, vel=1, proj=proj, ef=[f(**e) for e in ef])])
    return dict(S={"a": x, **mais}, E={}, C={}, PR={9: dict(marca=0x40, raio=256, cone=0)}, rot=collections.defaultdict(set), chama={})


def texto(ef, **k):
    return p.descrever(jogo(ef, **k), "a", {})


def test_numeros_saem_do_efeito():
    t = texto([dict(op=12, p2=0x80000, n=12, lados=6, p1=3, sv=2, sb=-4, sp=0x100)], proj=9)
    assert "Cada inimigo na área sofre 12d6+3 de dano de fogo." in t and "contra Sopro, com penalidade de 4, reduz o dano à metade" in t
    assert "Área de Efeito: Raio de 4 metros" in t and "Alcance: 12 metros" in t and "Jogada de Salvamento: 1/2" in t


def test_chance_duracao_e_nivel_da_vitima():
    t = texto([dict(op=45, t=0, du=30, a=24, b=0, sv=1)])
    assert "Em 25% das vezes, o alvo fica atordoado por 5 rodadas." in t and "Duração: 5 rodadas" in t
    assert "de nível até 16 morre" in texto([dict(op=13, p2=4, n=16)])


def test_concordancia():
    assert "Cada criatura fora do grupo fica cega" in texto([dict(op=74, al=5, t=0, du=12)])
    assert p.unir(["lança A", "lança B"]) == "lança A e B"


def test_efeito_desconhecido_e_erro():
    J = jogo([dict(op=399)])
    J["C"] = {"c": ("Bicho", {"a"})}
    out, erros = p.montar(J, {"a": ["c"]}, {})
    assert out["a"]["classe"] == "poder" and erros


def test_peca_nao_e_poder():
    J = jogo([dict(op=12, n=1, lados=4)])
    J["chama"] = {"a": {("feitiço", "dono")}}
    assert p.classificar(J, "a") == ("peca", ["feitiço dono"])


def test_nomes_sem_repeticao_vazia():
    N = json.loads(p.NOMES.read_text(encoding="utf-8"))
    assert all(v.get("nome") or v.get("abre") for v in N.values()) and not any(s.startswith("uv") for s in N)
