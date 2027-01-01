"""poderes_de_classe.py e provar_poderes_classe.py sem jogo nenhum: cada regra com um caso que passa e um que tem de reprovar (P205, parte 2)"""
import json
import struct
from collections import Counter

import poderes_de_classe as p
import provar_poderes_classe as v


def ef(op=12, p1=0, p2=0, quando=1, dur=0, dados=0, lados=0, r=""):
    return (op, p1, p2, quando, dur, dados, lados, (0, 100), 0, 0, 0, 2, 0, 0, r)


def lado(*es):
    return {1: Counter(((), e) for e in es)}


def test_numero_trocado_aparece_e_igual_nao():
    assert p.diferenca(lado(ef(dados=4, lados=6)), lado(ef(dados=4, lados=6))) == {}
    d = p.diferenca(lado(ef(p1=3, dados=4, lados=6)), lado(ef(dados=4, lados=6)))
    assert len(d["sobra"]) == len(d["falta"]) == 1 and d["niveis"] == [1]


def test_forma_ignora_o_encanamento_e_guarda_o_que_a_forma_da():
    fera = ("forma", 6, 6, 0, 0, 0, 0, 2)
    um = Counter({((), ef(111, r="garra")): 1, ((135,), fera): 1, ((111,), ("arma", 1, 1, 0, 0, 8, 1, 0, 1)): 1})
    outro = Counter({((), ef(146)): 1, ((146, 135), fera): 1, ((146, 111), ("arma", 1, 1, 0, 0, 8, 1, 0, 1)): 1})
    assert p.forma(um) == p.forma(outro)
    assert p.forma(Counter({((), ef()): 1})) is None
    assert p.forma(um + Counter({((), ("poder dado", "spin160")): 3})) != p.forma(um + Counter({((), ("poder dado", "spin160")): 1}))


def test_projetil_barrado_e_o_do_ids_sem_somar_um():
    class Falso:
        ids = {7: "AXE", 619: "uva06", 620: "uva07"}
    assert [p.Jogo.barrado(Falso(), n) for n in (620, 7, 999)] == ["uva07", 7, 999]


def test_imunidade_repetida_vale_uma():
    k = ((), ef(101, p2=45))
    assert p.sem_repetir(Counter({k: 2})) == p.sem_repetir(Counter({k: 1}))


def poder(veredito, dif=None):
    return {"nome": "x", "tabelas": [], "parte": "classe", "arquivo": True, "veredito": veredito, "jogo": "BG2 x", "dif": dif or {}}


def test_condicao_funda_nao_depende_do_lugar_da_linha():
    """o 1250 aninha 4 niveis de OU; com teto de 2 sobrava o numero da linha, e um mod que pusesse linhas antes mudava a marca"""
    class Falso:
        def nome_de(self, ids, n):
            return f"{ids}{n}"
        filtro = p.Jogo.filtro

    def tabela(antes):
        n = antes
        j = Falso()
        j.linhas = [["x", "1", "2", "3"]] * n + [["a", "34", "12", "2"], ["b", "0x103", str(n), str(n)], ["c", "0x104", str(n + 1), str(n + 1)],
                                                 ["d", "0x103", str(n + 2), str(n + 2)], ["e", "0x104", str(n + 3), str(n + 3)]]
        return j.filtro(n + 4, 0)
    assert tabela(0) == tabela(7) and "'34', '12', '2'" in repr(tabela(0))
    laco = Falso()
    laco.linhas = [["a", "0x103", "0", "0"]]
    assert laco.filtro(0, 0)  # tabela torta que se cita nao trava


def test_motivo_so_vale_para_a_mesma_diferenca():
    dif, outra = {"sobra": [1], "falta": [], "niveis": [1]}, {"sobra": [2], "falta": [], "niveis": [1]}
    m = {"ga_a": {"marcas": [p.marca(dif)], "por": "motivo"}}
    assert p.com_destino({"ga_a": poder("diferente", dif)}, m, set(), {})["ga_a"] == (True, "motivo")
    assert not p.com_destino({"ga_a": poder("diferente", outra)}, m, set(), {})["ga_a"][0]
    assert not p.com_destino({"ga_b": poder("diferente", dif)}, m, set(), {})["ga_b"][0]


def test_poder_que_devia_ter_saido_reprova():
    m = {"ga_a": {"sai": 1370, "por": "sem fonte"}}
    assert p.com_destino({"ga_a": poder("novo")}, m, {1280}, {})["ga_a"][0]
    assert not p.com_destino({"ga_a": poder("novo")}, m, {1370}, {})["ga_a"][0]
    assert p.com_destino({"ga_a": poder("novo")}, m, {1370}, {"GA_A": {"o_que": "x", "livro": "p. 1"}})["ga_a"][0]
    assert not p.com_destino({"ga_a": poder("novo")}, {}, set(), {})["ga_a"][0]


def test_todo_motivo_gravado_tem_texto():
    for k, m in json.loads(p.MOTIVOS.read_text(encoding="utf-8")).items():
        assert m["por"] and (m.get("marcas") or m.get("sai")), k


def ficha(vida, sopros=()):
    f = bytearray(0x2D4)
    struct.pack_into("<h", f, 0x24, vida)
    struct.pack_into("<II", f, 0x2B0, len(f), len(sopros))
    return bytes(f) + b"".join(b"SPIN160\0" + struct.pack("<I", z) for z in sopros)


def saves(bom=0, cura=16, pronto=3):
    castigo = [(f"q{g}{i}", f"a{g}{i}", g) for g in v.CASTIGOS for i in range(v.POR_GRUPO)]
    formas = [(f"f{g}{i}", "m", g) for g in v.FORMAS for i in range(v.POR_FORMA)]
    sala = [(f"s{g}{i}", f"t{g}{i}", g) for g in v.SALAMANDRAS for i in range(v.POR_SALAMANDRA)]
    ini, na, soprou, fim = {}, {}, {}, {}
    for _, b, g in castigo:
        d = v.CASTIGOS[g][2]
        ini[b], fim[b] = ficha(400), ficha(400 - (d * 7 // 2 if d else bom))
    for a, _, g in formas:
        na[a], fim[a] = ficha(40), ficha(40 + (cura if v.FORMAS[g][1] else 0))
    for a, b, g in sala:
        usa = v.SALAMANDRAS[g]
        na[a], soprou[a], fim[a] = ficha(400, [1] * pronto), ficha(400, [0] * usa + [1] * (pronto - usa)), ficha(400)
        ini[b], soprou[b] = ficha(400), ficha(400 - 7 * usa)
    return [ini, na, soprou, fim], castigo, formas, sala


def test_a_prova_passa_no_certo_e_reprova_cada_defeito():
    assert all(ok for ok, _ in v.julgar(*saves()))
    assert sum(ok is False for ok, _ in v.julgar(*saves(bom=24))) == 2  # fere o bom e o neutro
    assert sum(ok is False for ok, _ in v.julgar(*saves(cura=0))) == 2  # nenhum elemental se cura
    ss, *resto = saves()
    ss[3].popitem()
    assert any(ok is None for ok, _ in v.julgar(ss, *resto))


def test_tirar_feitico_que_a_saga_nao_tem_nao_e_falta():
    from collections import Counter
    from types import SimpleNamespace

    import poderes_de_classe as p
    com = lambda *n: SimpleNamespace(l=SimpleNamespace(ler=lambda r, x: b"x" if x == "spl" and r in n else b""), nomes={}, nome_de=lambda *_: "")  # noqa: E731
    tira = ((326,), (172, 0, 0, 1, 0, 0, 0, (0, 100), 0, 0, 0, 2, 0, 0, "spwi492"))
    la = {1: Counter({tira: 1})}
    assert p.diferenca({1: Counter()}, la, com("spwi492"), com("spwi492"))["falta"] == [tira]
    assert p.diferenca({1: Counter()}, la, com("spwi492"), com()) == {}


def test_o_motivo_do_nome_velho_vale_para_o_que_ficou():
    import poderes_de_classe as p
    r = {"ga_spin106": {"arquivo": True, "veredito": "diferente", "dif": {"sobra": [], "falta": [], "niveis": []}, "jogo": "BG2 spdm108"}}
    motivos = {"ga_spdm108": {"marcas": [p.marca(r["ga_spin106"]["dif"])], "por": "igual"}}
    assert p.com_destino(r, motivos, set(), {}) == {"ga_spin106": (False, "diferente sem motivo")}
    assert p.com_destino(r, motivos, set(), {}, {"spin106": ["spdm108"]}) == {"ga_spin106": (True, "igual")}
