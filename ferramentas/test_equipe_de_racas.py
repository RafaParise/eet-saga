"""equipe_de_racas.py: a raca muda a ficha como as tabelas do jogo dizem, e obrigatoria e a que falta faz a equipe cair"""
import equipe_de_racas as r
import equipe_de_seis as e


class Jogo:
    T = {"strmod": {"15": (0, 0), "17": (1, 1), "18": (1, 2), "19": (3, 7)}, "strmodex": {"76": (1, 2)}}

    def tab(self, n):
        if n in self.T:
            return {k: {"TO_HIT": str(a), "DAMAGE": str(b)} for k, (a, b) in self.T[n].items()}
        return {"hpconbon": {"16": {"OTHER": "2", "WARRIOR": "2"}, "18": {"OTHER": "2", "WARRIOR": "4"}}, "dexmod": {"18": {"AC": "-4"}},
                "xplevel": {"FIGHTER": {"1": "0", "2": "2000", "3": "4000", "4": "8000", "5": "8000", "6": "-1"} | {str(n): "-1" for n in range(7, 52)}}}[n]


def olhos(soma=0, **mais):
    return {f"{a} com {n}": n + (soma if a == "Força" else 0) for a in ("Força", "Destreza", "Constituição") for n in range(3, 19)} | {"experiência": 100} | mais


def test_humano_e_o_zero():
    """sem raca nenhuma, a conta e a do equipe_de_seis"""
    for tipo in r.NOTA:
        x = r.da_raca(Jogo(), olhos(), tipo)
        assert (x["acerto"], x["dano"], x["vida"]) == e.ATRIBUTO[tipo] and {k: x[k] for k in e.HUMANO} == e.HUMANO


def test_raca_muda_a_ficha():
    x = r.da_raca(Jogo(), olhos(1) | {"sob o sol": -2, "salvamento contra magias": 5, "resistência à magia": 50, "CA natural": 5, "vida no nível 1": 4}, "guerreiro")
    assert (x["acerto"], x["dano"]) == (2, 7) and x["salvamento"] == 0 and x["resistencia"] == 50 and x["natural"] == 5 and x["vida1"] == 4  # 19 de Forca nao tem os centesimos
    assert r.da_raca(Jogo(), olhos(1), "outros")["dano"] == 2
    g = r.da_raca(Jogo(), olhos() | {"grande": 1, "acerto pelo tamanho": -1, "armadura pelo tamanho": -1}, "guerreiro")
    assert (g["acerto"], g["armadura"], g["leva"]) == (1, -1, r.GRANDE)
    sobe = lambda n: r.da_raca(Jogo(), olhos() | {"resistência à magia": 20, "resistência à magia por nível": 30}, "outros", n)["resistencia"]  # noqa: E731
    assert [sobe(n) for n in (1, 3, 4, 9, 30)] == [20, 20, 25, 50, 50]


def test_experiencia_custa_nivel():
    j = Jogo()
    assert r.nivel_com(j, "FIGHTER", 2, 100) == 2 and r.nivel_com(j, "FIGHTER", 2, 95) == 2 and r.nivel_com(j, "FIGHTER", 2, 50) == 1
    assert r.nivel_com(j, "FIGHTER", 4, 95) == 3 and r.nivel_com(j, "FIGHTER", 4, 200) == 4  # tabela que acaba nao passa do fim


def test_obrigatoria_e_a_que_faz_falta():
    um = lambda kit, raca, x: {"kit": kit, "raca": raca, "classe": "FIGHTER", "dano": x, "vida": x, "golpes": 1, "acerto": .5, "por_golpe": x, "cancoes": {}, "inimigo": 15, "ca": 0}  # noqa: E731
    ms = {f"k{i}": {"a": um(f"k{i}", "a", 10), "b": um(f"k{i}", "b", 10), "forte": um(f"k{i}", "forte", 12), "fraca": um(f"k{i}", "fraca", 4)} for i in range(8)}
    topo, g = r.julgar(ms, ["a", "b", "forte", "fraca"])
    assert g["forte"][0] < e.FOLGA and {m["raca"] for m in topo[1]} == {"forte"}
    assert g["a"][0] == g["fraca"][0] == 1 and g["fraca"][1] < e.FOLGA  # uma so ja puxa a equipe para baixo
    ob, mortas, _ = r.resumo([((1, 2), 1, topo, g)])
    assert set(ob) == {"forte"} and set(mortas) == {"fraca"}


def test_folga_diz_quem_passou_raspando():
    from equipe_de_racas import folgas
    contas = [("a", 1, None, {"drow": (0.90, 1), "anao": (1, 1)}), ("b", 1, None, {"drow": (0.958, 1), "anao": (0.99, 1)}), ("a", 5, None, {"drow": (1, 1), "anao": (0.98, 1)})]
    assert folgas(contas) == {1: (0.958, "drow"), 5: (0.98, "anao")}
