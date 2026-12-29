#!/usr/bin/env python3
"""conferir_magias_que_valem.py - P336, componente 2290: as magias que so protegem de fogo e frio valem o que o texto diz e nunca curam (so le).

Le cada magia com os subfeiticos que ela lanca (326), em todos os niveis, e SIMULA os lancamentos pelo que esta nos arquivos (321 tira, 206 barra), com a regra do SRD 5.2.1, p. 17, "No Stacking":
  sozinha, cada uma da o numero do livro (VALE), com o prazo da mae; em qualquer par, nas duas ordens, vale a maior das duas (quer: as somas e trocas combinadas); em qualquer trio, nada passa de 100 nem vale menos que a ultima lancada.
Armadura (PHB 170): toque, uma criatura; a magia, a copia dela e o pergaminho miram o alvo, e todo efeito cai nele.
A familia vem do jogo: as oito magias e as copias delas (o 321 da copia cita a original).
Uso: python3 ferramentas/conferir_magias_que_valem.py JOGO     ~20 s; saida 1 = falta alguma coisa
"""
import itertools
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

KINDS = (30, 84, 28, 85)  # fogo, fogo magico, frio, frio magico
VALE = {"sppr210": (50, 50, 50, 50), "sppr223": (20,) * 4, "spwi232": (20,) * 4, "sppr749": (75,) * 4, "spwi731": (75,) * 4,
        "sppr306": (100, 80, 0, 0), "spwi319": (100, 50, 0, 0), "spwi320": (0, 0, 100, 50)}
BARREIRAS = {"sppr223": 20, "spwi232": 20, "sppr749": 75, "spwi731": 75}
GEMEA = {"sppr223": "spwi232", "spwi232": "sppr223", "sppr749": "spwi731", "spwi731": "sppr749"}
FORTE, MENOR, FOGO, RESISTIR = ("sppr749", "spwi731"), ("sppr223", "spwi232"), ("sppr306", "spwi319"), "sppr210"
FRASE, MAIOR, NAO_SOMA = "frio, comuns ou mágicos. Não acumula consigo mesma", "contra cada dano vale só a maior", "nem com Resistir ao Fogo/Frio"


def cab(d):
    """[(nivel minimo, [efeito de 48 bytes])] de cada habilidade"""
    o, n, f = struct.unpack_from("<IHI", d, 0x64)
    out = []
    for h in range(o, o + 40 * n, 40):
        q, i = struct.unpack_from("<HH", d, h + 0x1E)
        out.append((struct.unpack_from("<H", d, h + 0x10)[0], [d[f + 48 * e:f + 48 * e + 48] for e in range(i, i + q)]))
    return out


def niveis(d):
    return [es for _, es in cab(d)]


def op(e):
    return struct.unpack_from("<H", e)[0]


def res(e):
    return e[20:28].split(b"\0")[0].decode("latin-1").lower()


def vale(e):
    return struct.unpack_from("<i", e, 4)[0]


def prazo(e):
    return struct.unpack_from("<I", e, 14)[0] if e[12] in (0, 10) else None


def da_forma(d, nivel):
    """os efeitos da habilidade que o motor usa nesse nivel"""
    hs = cab(d)
    return next((es for n, es in reversed(hs) if n <= nivel), hs[0][1] if hs else [])


def abrir(ler, nome, nivel):
    """{"tira": {...}, "partes": {recurso: {opcode: (valor, prazo)}}, "barra": {recurso: {o que barra: prazo}}}: o que a magia faz nesse nivel, com os subfeiticos"""
    es = da_forma(ler(nome), nivel)
    out = {"tira": {res(e) for e in es if op(e) == 321}, "barra": {}, "partes": {}, "sobra": []}
    for r, efs in [(nome, es), *((res(e), da_forma(ler(res(e)), nivel) if ler(res(e)) else []) for e in es if op(e) == 326)]:
        out["partes"][r], out["barra"][r] = {}, {res(e): prazo(e) for e in efs if op(e) == 206}
        for e in efs:
            if op(e) in KINDS:
                if op(e) in out["partes"][r]:
                    out["sobra"].append((r, op(e)))
                out["partes"][r][op(e)] = vale(e), prazo(e)
    return out


def prazos(d):
    """[(nivel, prazo do icone)] de cada habilidade"""
    return [(n, next((prazo(e) for e in es if op(e) == 142), None)) for n, es in cab(d)]


def familia(l):
    """{magia: original} das oito e das copias: a que da fogo ou frio e tira uma das oito"""
    out = {n: n for n in VALE}
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if n in VALE or len(d) < 0x9A or not any(x in d.lower() for x in (b"sppr210", b"sppr223", b"spwi232", b"sppr749", b"spwi731", b"sppr306", b"spwi319", b"spwi320")):
            continue
        es = niveis(d)[0] if niveis(d) else []
        cita = [res(e) for e in es if op(e) == 321 and res(e) in VALE]
        if cita and any(op(e) in (28, 30) or op(e) == 326 and res(e).startswith("uvr") for e in es):
            certas = [c for c in cita if prazos(l.ler(c, "spl")) == prazos(d)]  # depois do 2290 a copia cita a familia toda: vale a de mesmos niveis e prazos
            out[n] = (certas or cita)[0]
    return out


def lancar(estado, nome, m):
    """{(mae, recurso): ({opcode: valor}, recursos barrados)} depois de lancar a magia aberta m; a mae esta sempre la, com o que ela mesma faz"""
    if any(nome in b for _, b in estado.values()):
        return estado
    fica = {k: v for k, v in estado.items() if k[1] not in m["tira"]}
    return fica | {(nome, r): ({o: v for o, (v, _) in efs.items()}, set(m["barra"][r])) for r, efs in m["partes"].items() if not any(r in b for _, b in fica.values())}


def simular(magias, ordem):
    """{opcode: total} depois de lancar as magias (ja abertas) nessa ordem, todas ainda valendo"""
    e = {}
    for nome in ordem:
        e = lancar(e, nome, magias[nome])
    return {o: sum(v.get(o, 0) for v, _ in e.values()) for o in KINDS}


def quer(base, a, b):
    """{opcode: total certo} de lancar a e depois b"""
    x, y = VALE[base[a]], VALE[base[b]]
    troca = base[a] == base[b] or GEMEA.get(base[a]) == base[b] or {base[a], base[b]} == set(FOGO)
    menor = (base[a] in MENOR) != (base[b] in MENOR)
    out = {}
    for i, o in enumerate(KINDS):
        soma = menor and 100 not in (max(x[2 * (i // 2)], y[2 * (i // 2)]),)  # a Menor soma, menos no elemento de uma Protecao, que a tira inteira
        out[o] = y[i] if troca else x[i] + y[i] if soma else max(x[i], y[i])
    return out


def numeros(ler, base):
    """[falta] nos numeros, so pelos arquivos: ler(magia) -> bytes; base = {magia: original}"""
    ruins = []
    niv = sorted({n for m in base for n, _ in cab(ler(m))})
    aberta = {n: {m: abrir(ler, m, n) for m in base} for n in niv}
    for n in niv:
        for m, a in aberta[n].items():
            es = da_forma(ler(m), n)
            meu = next((prazo(e) for e in es if op(e) == 142), None)  # o icone conta o prazo da mae
            soma = {o: sum(p[o][0] for p in a["partes"].values() if o in p) for o in KINDS}
            if tuple(soma.values()) != VALE[base[m]] or a["sobra"]:
                ruins.append(f"{m}, nivel {n}: da {tuple(soma.values())}, e nao {VALE[base[m]]} {a['sobra'] or ''}")
            if errado := sorted({p for ps in a["partes"].values() for _, p in ps.values()} | {p for bs in a["barra"].values() for p in bs.values()} - {meu}):
                if errado != [meu]:
                    ruins.append(f"{m}, nivel {n}: prazos {errado}, e nao {meu}")
        for a, b in itertools.product(base, repeat=2):
            if (tem := simular(aberta[n], (a, b))) != (q := quer(base, a, b)):
                ruins.append(f"{a} + {b}, nivel {n}: {tuple(tem.values())}, e nao {tuple(q.values())}")
    topo = aberta[niv[-1]]
    for t in itertools.permutations(base, 3):
        tem = tuple(simular(topo, t).values())
        if any(v > 100 or v < u for v, u in zip(tem, VALE[base[t[2]]])):
            ruins.append(f"{' + '.join(t)}: {tem} passa de 100 e cura, ou vale menos que a ultima lancada")
    return ruins


ARMADURA = ("Alcance: Toque", "Área de Efeito: Uma criatura", "em si mesmo ou em outra criatura que ele toque", "vale a que protege mais")


def armadura(l):
    """[falta] da Armadura em outro: a magia, a copia dos magos inimigos e o pergaminho"""
    ruins = []
    for n in ("spwi102", "dwsw102"):
        d = l.ler(n, "spl")
        if not d:
            ruins += [f"{n}: nao existe"] if n == "spwi102" else []
            continue
        o, q = struct.unpack_from("<IH", d, 0x64)
        if any((d[h + 0xC], struct.unpack_from("<H", d, h + 0xE)[0]) != (1, 1) for h in range(o, o + 40 * q, 40)):
            ruins.append(f"{n}: nao e de toque em uma criatura")
        for es in niveis(d):
            if fora := sorted({op(e) for e in es if e[2] != 2}):
                ruins.append(f"{n}: os efeitos {fora} nao caem no alvo")
            if not any(op(e) == 0 and struct.unpack_from("<ii", e, 4) == (6, 16) for e in es):
                ruins.append(f"{n}: nao da CA 6")
    d = l.ler("scrl67", "itm")
    o, q, f = struct.unpack_from("<IHI", d, 0x64) if d else (0, 0, 0)
    lanca = [h for h in range(o, o + 56 * q, 56) if (e := d[f + 48 * struct.unpack_from("<H", d, h + 0x20)[0]:])[:2] == b"\x92\0" and res(e) == "spwi102"]
    if [d[h + 0xC] for h in lanca] != [1]:
        ruins.append("scrl67: o pergaminho nao mira uma criatura")
    texto = l.txt(struct.unpack_from("<i", l.ler("spwi102", "spl"), 0x50)[0]) if l.ler("spwi102", "spl") else ""
    return ruins + [f"spwi102: o texto diz {texto.count(x)} vez(es) '{x}'" for x in ARMADURA if texto.count(x) != 1]


def faltas(jogo):
    l, cache = Leitor(jogo), {}
    ler = lambda n: cache.setdefault(n, l.ler(n, "spl"))  # noqa: E731
    if fora := [n for n in VALE if not ler(n)]:
        return [f"{n}: nao existe" for n in fora]
    base = familia(l)
    ruins = numeros(ler, base) + armadura(l)
    for m, o in base.items():
        r = struct.unpack_from("<i", ler(m), 0x50)[0]
        texto = l.txt(r) if r > 0 else None
        if texto is None:
            continue
        if o in BARREIRAS and FRASE not in texto:
            ruins.append(f"{m}: o texto nao diz que vale contra fogo e frio magicos")
        if (NAO_SOMA in texto) != (o in FORTE):
            ruins.append(f"{m}: o texto erra sobre somar com Resistir ao Fogo/Frio")
        if texto.count(MAIOR) != 1:
            ruins.append(f"{m}: o texto diz {texto.count(MAIOR)} vez(es) que vale so a maior")
    if len(l.nomes("spl")) > 1000 and (outras := set(so_fogo_e_frio(l)) - set(base)):  # so o jogo inteiro tem as listas
        ruins.append(f"so dao fogo e frio e o componente nao trata: {sorted(outras)}")
    return ruins


def so_fogo_e_frio(l, magias=None):
    """{magia: maior resistencia} das magias aprendidas que so dao resistencia a fogo e frio (na mae ou no subfeitico)"""
    import magias_iguais as g
    if magias is None:
        import conferir_magias as m
        tem, _ = m.levantar(m.magias(l), m.ensinadas(l))
        magias = tem[1] | tem[2]
    out = {}
    for n in sorted(magias):
        efs = []
        for nivel, es in cab(l.ler(n, "spl")):
            for e in es:
                if op(e) == 326 and res(e).startswith("uvr"):
                    efs += da_forma(l.ler(res(e), "spl"), nivel)
                elif op(e) not in g.ENFEITE["saga"]:
                    efs.append(e)
        if efs and {op(e) for e in efs} <= set(KINDS) and min(v := [vale(e) for e in efs]) > 0:
            out[n] = max(v)
    return out


if __name__ == "__main__":
    fs = faltas(Path(sys.argv[1]))
    print("\n".join(fs[:20]))
    print(f"{len(VALE)} magias, {len(fs)} falta(s)")
    sys.exit(bool(fs))
