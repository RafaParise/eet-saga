#!/usr/bin/env python3
"""conferir_magias_que_valem.py - P336, componente 2290: as magias que so protegem de fogo e frio valem o que o texto diz e nunca curam (so le).

Le cada magia com os subfeiticos que ela lanca (146 no nivel da forma; o 326 usaria o nivel de quem usa o pergaminho), em todos os niveis, e SIMULA os lancamentos pelo que esta nos arquivos (321 tira, 206 barra), com a regra do SRD 5.2.1, p. 17, "No Stacking":
  sozinha, cada uma da o numero do livro (VALE), com o prazo da mae; em qualquer par, nas duas ordens, vale a maior das duas (quer: as somas e trocas combinadas); em qualquer trio, nada passa de 100 nem vale menos que a ultima lancada.
Armadura (PHB 170): toque, uma criatura; a magia, a copia dela e o pergaminho miram o alvo, e todo efeito cai nele.
Detectar Invisibilidade (PHB 182): lancada pela equipe dura 5 rodadas por nivel (40 niveis), com um pulso por rodada so em inimigo, enxergar o invisivel e o icone; a do inimigo segue num instante.
Detectar o Mal (PHB 182 e 253): 5 rodadas por nivel (mais um turno a do sacerdote); em cada maligno visivel e de fora da equipe, o grau pelo nivel, uma vez por turno; o poder do paladino fica como era.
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


def parte(e):
    """o efeito lanca um subfeitico nosso no nivel dado?"""
    return op(e) == 146 and struct.unpack_from("<i", e, 8)[0] == 2 and res(e).startswith("uv")


def abrir(ler, nome, nivel):
    """{"tira": {...}, "partes": {recurso: {opcode: (valor, prazo)}}, "barra": {recurso: {o que barra: prazo}}}: o que a magia faz nesse nivel, com os subfeiticos"""
    es = da_forma(ler(nome), nivel)
    out = {"tira": {res(e) for e in es if op(e) == 321}, "barra": {}, "partes": {}, "sobra": []}
    for r, efs in [(nome, es), *((res(e), da_forma(ler(res(e)), vale(e)) if ler(res(e)) else []) for e in es if parte(e))]:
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
        if cita and any(op(e) in (28, 30) or op(e) in (146, 326) and res(e).startswith("uvr") for e in es):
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


DETECTAR = ("spwi203", "uvw203", "uvil03")
TEXTO_DETECTAR = ("Duração: 5 rodadas por nível", "uma vez por rodada enquanto durar", "afeta apenas inimigos", "Lançá-lo de novo recomeça a duração")
SO_INIMIGO = 0x40  # projetil de area, 0x200: bits 6 e 7; so o 6 = inimigos de quem lanca


def detectar(l):
    """[falta] da Detectar Invisibilidade que dura"""
    ruins = []
    linhas = [x.split() for x in l.ler("statdesc", "2da").decode("latin-1").splitlines()[3:]]
    icone = [int(x[0]) for x in linhas if len(x) > 2 and x[2].lower() == "uvdinvd"]
    if len(icone) != 1:
        ruins.append(f"statdesc: {len(icone)} linha(s) do icone da Detectar Invisibilidade")
    pulso, eff = l.ler("uvdinvp", "spl"), l.ler("uvdinve", "eff")
    if not pulso or not eff:
        return [*ruins, "falta o pulso (uvdinvp.spl ou uvdinve.eff)"]
    if struct.unpack_from("<III", eff, 0x10)[:2] != (146, 1) or struct.unpack_from("<I", eff, 0x20)[0] != 1 or eff[0x30:0x38].split(b"\0")[0].lower() != b"uvdinvp":
        ruins.append("uvdinve: nao lanca o uvdinvp em quem lancou")
    revela = lambda es, eu: any(op(e) == 146 and res(e) == "#cureinv" and e[2] == 2 for e in es) and [(struct.unpack_from("<ii", e, 4), res(e)) for e in es if op(e) == 318] == [((0x200000, 138), eu), ((16, 143), eu)]  # noqa: E731  so invisivel, e sem Nao Deteccao
    if len(cab(pulso)) != 1 or not revela(niveis(pulso)[0], "uvdinvp") or any(e[2] == 1 for e in niveis(pulso)[0]):
        ruins.append("uvdinvp: nao revela, ou mexe em quem lanca")
    dura = cab(l.ler("uvdinvs", "spl") or bytes(0x72))
    if [k for k, _ in dura] != list(range(1, 41)):
        ruins.append("uvdinvs: nao tem os niveis 1 a 40")
    for k, es in dura:
        tem = [(op(e), *struct.unpack_from("<ii", e, 4), prazo(e), res(e)) for e in es]
        if tem != [(321, 0, 0, None, "uvdinvs"), (272, 6, 3, 30 * k, "uvdinve"), (193, 0, 1, 30 * k, ""), (142, 0, *icone[:1], 30 * k, "")]:
            ruins.append(f"uvdinvs, nivel {k}: {tem}")
    linha = l.ler("splprot", "2da").decode("latin-1").splitlines()[3 + 102].split()
    if linha != ["102_EA=n", "0x10a", "-1", "1"]:
        ruins.append(f"splprot 102 nao e mais o lado de quem recebe: {linha}")
    for n in DETECTAR:
        d = l.ler(n, "spl")
        if not d:
            ruins += [f"{n}: nao existe"] if n == "spwi203" else []
            continue
        for es in niveis(d):
            if [(e[2], *struct.unpack_from("<ii", e, 4), res(e)) for e in es if op(e) == 326] != [(1, 2, 102, "uvdinvs")] or any(op(e) in (272, 193) for e in es) or not revela(es, n):
                ruins.append(f"{n}: nao revela na hora, ou nao dura so para a equipe")
        for x in {struct.unpack_from("<H", y, h + 0x26)[0] for y in (d, pulso) for h in range(struct.unpack_from("<I", y, 0x64)[0], struct.unpack_from("<I", y, 0x64)[0] + 40 * struct.unpack_from("<H", y, 0x68)[0], 40)}:
            nome = next((z.split()[1] for z in l.ler("projectl", "ids").decode("latin-1").splitlines()[1:] if z.split() and z.split()[0] == str(x - 1)), "")
            pro = l.ler(nome.lower(), "pro") if nome else b""
            if not pro or struct.unpack_from("<I", pro, 0x200)[0] & 0xC0 != SO_INIMIGO:
                ruins.append(f"{n}: o projetil {x} ({nome}) nao e so de inimigo")
    texto = l.txt(struct.unpack_from("<i", l.ler("spwi203", "spl"), 0x50)[0]) if l.ler("spwi203", "spl") else ""
    return ruins + [f"spwi203: o texto diz {texto.count(x)} vez(es) '{x}'" for x in TEXTO_DETECTAR if texto.count(x) != 1] + [f"spwi203: o texto ainda diz '{x}'" for x in ("Instantânea", "permanecerá invisível") if x in texto]


MAL = {"spwi202": "uvdmalw", "sppr104": "uvdmalp", "uvba051": "uvdmalp"}
GRAUS = ((1, "Mal fraco", 4), (2, "Mal moderado", 9), (3, "Mal forte", 15), (4, "Mal esmagador", 999))  # ate que nivel
TEXTO_MAL = ("uma vez por turno", "fraco (níveis 1 a 4), moderado (5 a 9), forte (10 a 15) ou esmagador (16 em diante)", "Lançá-lo de novo recomeça a duração")


def mal(l):
    """[falta] da Detectar o Mal que dura e diz o grau"""
    ruins = []
    perg = [x.split()[1:4] for x in l.ler("splprot", "2da").decode("latin-1").splitlines()[3:] if x.split()]
    if ["34", "-1", "3"] not in perg or ["34", "-1", "0"] not in perg or perg[38][:2] != ["0x110", "3"] or perg[102] != ["0x10a", "-1", "1"] or perg[142] != ["0x103", "140", "141"]:
        return ["splprot: falta uma das perguntas (nivel, maligno, lado, invisivel)"]
    maior, ate = (max(i for i, x in enumerate(perg) if x == ["34", "-1", r]) for r in "30")
    icone = [int(x[0]) for x in (y.split() for y in l.ler("statdesc", "2da").decode("latin-1").splitlines()[3:]) if len(x) > 2 and x[2].lower() == "uvdmald"]
    if len(icone) != 1:
        ruins.append(f"statdesc: {len(icone)} linha(s) do icone da Detectar o Mal")
    pares = lambda es: [(op(e), *struct.unpack_from("<ii", e, 4), res(e)) for e in es]  # noqa: E731
    for k, nome, teto in GRAUS:
        g = cab(l.ler(f"uvdmal{k}", "spl") or bytes(0x72))
        es = g[0][1] if len(g) == 1 else []
        if len(es) != 5 or pares(es)[:2] != [(318, teto, maior, f"uvdmal{k}"), (206, -1, 0, f"uvdmal{k}")] or prazo(es[1]) != 60 or op(es[2]) != 139 or l.txt(struct.unpack_from("<i", es[2], 4)[0]) != nome or pares(es)[3:] != [(115, 0, 0, ""), (141, 0, 30, "")] or any(e[2] != 2 for e in es):
            ruins.append(f"uvdmal{k}: nao diz '{nome}' uma vez por turno ate o nivel {teto}")
    pulso, eff = l.ler("uvdmalu", "spl"), l.ler("uvdmale", "eff")
    if not pulso or not eff:
        return [*ruins, "falta o pulso (uvdmalu.spl ou uvdmale.eff)"]
    if struct.unpack_from("<III", eff, 0x10)[:2] != (146, 1) or struct.unpack_from("<I", eff, 0x20)[0] != 1 or eff[0x30:0x38].split(b"\0")[0].lower() != b"uvdmalu":
        ruins.append("uvdmale: nao lanca o uvdmalu em quem lancou")
    if len(cab(pulso)) != 1 or pares(niveis(pulso)[0]) != [(318, 0, 38, "uvdmalu"), (318, 2, 102, "uvdmalu"), (318, 0, 142, "uvdmalu"), (326, 4, ate, "uvdmal1"), (326, 4, maior, "uvdmal2"), (326, 9, maior, "uvdmal3"), (326, 15, maior, "uvdmal4")] or any(e[2] != 2 for e in niveis(pulso)[0]):
        ruins.append(f"uvdmalu: {pares(niveis(pulso)[0])}")
    for quem, mais in (("uvdmalw", 0), ("uvdmalp", 60)):
        dura = cab(l.ler(quem, "spl") or bytes(0x72))
        if [k for k, _ in dura] != list(range(1, 41)):
            ruins.append(f"{quem}: nao tem os niveis 1 a 40")
        for k, es in dura:
            tem, s = [(*x, prazo(e)) for x, e in zip(pares(es), es)], mais + 30 * k
            if tem != [(321, 0, 0, quem, None), (146, 0, 1, "uvdmalu", None), (272, 6, 3, "uvdmale", s), (142, 0, *icone[:1], "", s)]:
                ruins.append(f"{quem}, nivel {k}: {tem}")
    for n, quem in MAL.items():
        d = l.ler(n, "spl")
        if not d:
            ruins += [f"{n}: nao existe"] if n != "uvba051" else []
            continue
        for es in niveis(d):
            if [(e[2], *struct.unpack_from("<ii", e, 4), res(e)) for e in es if op(e) == 326] != [(1, 2, 102, quem)] or not any(op(e) == 115 and e[2] == 2 for e in es):
                ruins.append(f"{n}: perdeu o brilho, ou nao dura so para a equipe")
        texto = l.txt(struct.unpack_from("<i", d, 0x50)[0])
        ruins += [f"{n}: o texto diz {texto.count(x)} vez(es) '{x}'" for x in (*TEXTO_MAL, "Duração: " + "1 turno mais " * (quem == "uvdmalp") + "5 rodadas por nível\n") if texto.count(x) != 1] + ["%s: o texto ainda diz Instantânea" % n] * ("Instantânea" in texto)
    for n in ("spcl212", "spin120"):  # o poder do paladino e o de nascenca nao mudaram: o texto deles tambem nao
        if (d := l.ler(n, "spl")) and "Duração: Instantânea" not in l.txt(struct.unpack_from("<i", d, 0x50)[0]):
            ruins.append(f"{n}: ficou com o texto da magia do sacerdote")
    return ruins


def faltas(jogo):
    l, cache = Leitor(jogo), {}
    ler = lambda n: cache.setdefault(n, l.ler(n, "spl"))  # noqa: E731
    if fora := [n for n in VALE if not ler(n)]:
        return [f"{n}: nao existe" for n in fora]
    base = familia(l)
    ruins = numeros(ler, base) + armadura(l) + detectar(l) + mal(l)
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
        for _, es in cab(l.ler(n, "spl")):
            for e in es:
                if parte(e):
                    efs += da_forma(l.ler(res(e), "spl"), vale(e))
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
