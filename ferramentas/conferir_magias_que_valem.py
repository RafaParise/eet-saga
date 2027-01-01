#!/usr/bin/env python3
"""conferir_magias_que_valem.py - P336, componente 2290: as magias que so protegem de fogo e frio valem o que o texto diz e nunca curam (so le).

Le cada magia com os subfeiticos que ela lanca (146 no nivel da forma; o 326 usaria o nivel de quem usa o pergaminho), em todos os niveis, e SIMULA os lancamentos pelo que esta nos arquivos (321 tira, 206 barra), com a regra do SRD 5.2.1, p. 17, "No Stacking":
  sozinha, cada uma da o numero do livro (VALE), com o prazo da mae; em qualquer par, nas duas ordens, vale a maior das duas (quer: as somas e trocas combinadas); em qualquer trio, nada passa de 100 nem vale menos que a ultima lancada.
Armadura (PHB 170): toque, uma criatura; a magia, a copia dela e o pergaminho miram o alvo, e todo efeito cai nele.
Detectar Invisibilidade (PHB 182): lancada pela equipe dura 5 rodadas por nivel (40 niveis), com um pulso por rodada so em inimigo, enxergar o invisivel e o icone; a do inimigo segue num instante.
Detectar o Mal (PHB 182 e 253): 5 rodadas por nivel (mais um turno a do sacerdote); em cada maligno visivel e de fora da equipe, o grau pelo nivel, uma vez por turno; o poder do paladino fica como era.
Elementais do Ar e da Agua e Djinn (Monstrous Manual): os que a equipe invoca tem o redemoinho, o engolfar e as resistencias; os do inimigo seguem os de sempre, byte a byte.
Invocar Aliado da Natureza VII, VIII e IX (SRD 3.5, 1 / 1d3 / 1d4+1 da mesma especie): 2 a 5 animais; um elemental maior ou 2 a 3 comuns; um anciao. Sorteia os 100 numeros em cada nivel e confere especie, quantidade e prazo.
Incinerador, Toque Macabro, Lamina de Fogo, Jato de Espinhos, Causar Ferimentos Medios e as duas Muralhas de Fogo (PHB 172, 208, 260 e 286 e os compendios): simula o que sobra em cada alvo (da equipe, inimigo, morto-vivo, vulneravel ao fogo), do nivel 1 ao 40; quem nao e inimigo leva o de antes.
Furia Virtuosa dos Fieis (Spells and Magic 175): +2 de dano no proprio sacerdote, se for da equipe, pelo prazo da magia; o texto diz isso.
Clarividencia (PHB 190): lancada pela equipe, 1 rodada por nivel (40 niveis) vendo ao vivo um lugar ja explorado (239 tipo 0), e o mapa so 1 s depois; e Maldicao, Nuvem de Pestilencia, Devorador de Almas e Esfera Vitriolica dizem um raio so;
Protecao contra os Elementos (SRD 3.5, 10 min./level): 1 turno por nivel, de 14 a 20; 75% nos cinco danos, na magia e na copia dos inimigos; o texto e o da pocao (nivel 15) dizem o prazo;
  com a Barreira Elemental nao soma, nas duas ordens: a que ja corria fica inteira, e a nova so entra onde a outra nao esta.
A familia vem do jogo: as nove magias e as copias delas (o 321 da copia cita a original).
Uso: python3 ferramentas/conferir_magias_que_valem.py JOGO     ~20 s; saida 1 = falta alguma coisa
"""
import itertools
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

KINDS = (30, 84, 28, 85, 29)  # fogo, fogo magico, frio, frio magico, eletricidade
VALE = {"sppr210": (50, 50, 50, 50, 0), "sppr223": (20,) * 4 + (0,), "spwi232": (20,) * 4 + (0,), "sppr749": (75,) * 5, "spwi731": (75,) * 5, "spwi702": (75,) * 5,
        "sppr306": (100, 80, 0, 0, 0), "spwi319": (100, 50, 0, 0, 0), "spwi320": (0, 0, 100, 50, 0)}
BARREIRAS = {"sppr223": 20, "spwi232": 20, "sppr749": 75, "spwi731": 75}
GEMEA = {"sppr223": "spwi232", "spwi232": "sppr223", "sppr749": "spwi731", "spwi731": "sppr749"}
FORTE, MENOR, FOGO, RESISTIR, ELEMENTOS = ("sppr749", "spwi731"), ("sppr223", "spwi232"), ("sppr306", "spwi319"), "sppr210", "spwi702"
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
    """{magia: original} das nove e das copias: a que da fogo ou frio e tira uma das nove"""
    out = {n: n for n in VALE}
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if n in VALE or len(d) < 0x9A or not any(x.encode() in d.lower() for x in VALE):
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
            if {base[a], base[b]} in ({ELEMENTOS, f} for f in FORTE):  # valem o mesmo: a nova nao derruba a que ainda corre
                so = lancar({}, a, aberta[n][a])
                if tirou := sorted(r for k, r in so.keys() - lancar(so, b, aberta[n][b]).keys()):
                    ruins.append(f"{a} + {b}, nivel {n}: a nova derruba {tirou}, que ainda corria")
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


# nova: (a de sempre, o .eff dela)
INVOCADOS = {"uvair2": ("elairsu2", "spair1"), "uvair3": ("elairsu3", "spair2"), "uvair4": ("elairsu4", "spair3"), "uvagu2": ("dw#wate2", "dw#wat1"), "uvagu3": ("dw#wate3", "dw#wat2"),
             "uvagu4": ("dw#wate4", "dw#wat3"), "uvdjin1": ("djinnisu", "spdj")}
INVOCA = {"spwi621": "uvair", "uvw621": "uvair", "dwaw621": "uvair", "spwi633": "uvagu", "uvw633": "uvagu", "spwi718": "uvdjin"}
TEXTO_INVOCA = {"spwi621": "2d10 de dano. Metade dos golpes que acertam cria um redemoinho de 4,5 metros", "spwi633": "causa 3d8 de dano. Metade dos golpes que acertam engolfa", "spwi718": "Uma única vez, ao ver um inimigo, o djinn se cerca de um redemoinho por 1 turno"}


def inteiro(e):
    """(codigo, alvo, p1, p2, tempo, duracao, recurso, chance, dados, lados, salvaguarda) de um efeito de 48 bytes"""
    return (op(e), e[2], *struct.unpack_from("<ii", e, 4), e[12], struct.unpack_from("<I", e, 14)[0], res(e), (e[19], e[18]), *struct.unpack_from("<III", e, 28))


def efeitos_da_ficha(b):
    o, n = struct.unpack_from("<II", b, 0x2C4)
    return [b[o + 264 * k:o + 264 * k + 264] for k in range(n)]


def invocados(l):
    """[falta] dos elementais e do Djinn da equipe"""
    from classes_do_livro import DepoisDoEnxuga
    jogo = getattr(getattr(l, "jogo", None), "pasta", None)
    garra = DepoisDoEnxuga(jogo).itens.get("b1-20m4", "b1-20m4")  # o 2770 juntou a arma dos elementais noutra igual (elair)
    ruins = []
    perg = [x.split()[1:4] for x in l.ler("splprot", "2da").decode("latin-1").splitlines()[3:] if x.split()]
    if ["34", "-1", "0"] not in perg:
        return ["splprot: falta a pergunta de nivel"]
    ate = max(i for i, x in enumerate(perg) if x == ["34", "-1", "0"])
    ids = {x.split()[1].lower(): int(x.split()[0], 0) for x in l.ler("projectl", "ids").decode("latin-1").splitlines() if len(x.split()) > 1 and x.split()[0].isdigit()}
    for pro, raio in (("uvpredm", 255), ("uvpredd", 340)):
        b = l.ler(pro, "pro")
        if not b or struct.unpack_from("<H", b, 0x200)[0] != 0x40 or struct.unpack_from("<HH", b, 0x204) != (raio, raio) or pro not in ids:
            ruins.append(f"{pro}.pro: nao pega so inimigo em {raio}")
    cem, meio = (0, 100), (50, 99)
    # feitico: (projetil, efeitos)
    quer = {"uvengol": (None, [(12, 2, 4, 0, 1, 0, "", cem, 1, 8, 0), (126, 2, 0, 1, 0, 6, "", cem, 0, 0, 0), (278, 2, -4, 0, 0, 6, "", cem, 0, 0, 0), (0, 2, -4, 0, 0, 6, "", cem, 0, 0, 0)]),
            "uvredma": ("uvpredm", [(326, 2, 2, ate, 1, 0, "uvredmm", cem, 0, 0, 0), (12, 2, 0, 0, 1, 0, "", cem, 2, 8, 0)]), "uvredmm": (None, [(13, 2, 0, 4, 1, 0, "", cem, 0, 0, 0)]),
            "uvreddj": ("uvpredd", [(326, 2, 1, ate, 1, 0, "uvreddm", cem, 0, 0, 0), (12, 2, 0, 0, 1, 0, "", cem, 2, 6, 0)]), "uvreddm": (None, [(13, 2, 0, 4, 1, 0, "", cem, 0, 0, 2)]),
            "uvredds": (None, [(146, 1, 0, 1, 1, 0, "uvreddt", cem, 0, 0, 0), (206, 1, -1, 0, 1, 0, "uvredds", cem, 0, 0, 0)]), "uvreddt": (None, [(272, 1, 6, 3, 0, 54, "uvredde", cem, 0, 0, 0), (146, 1, 0, 1, 1, 0, "uvreddj", cem, 0, 0, 0)])}
    for n, (pro, efs) in quer.items():
        b = l.ler(n, "spl") or bytes(0x72)
        cs = cab(b)
        if len(cs) != 1 or [inteiro(e) for e in cs[0][1]] != efs or struct.unpack_from("<H", b, 0x72 + 0x26)[0] != (ids.get(pro, -2) + 1 if pro else 1):
            ruins.append(f"{n}: {[inteiro(e) for _, es in cs for e in es]}")
    eff = l.ler("uvredde", "eff")
    if not eff or struct.unpack_from("<II", eff, 0x10) != (146, 1) or struct.unpack_from("<I", eff, 0x20)[0] != 1 or eff[0x30:0x38].split(b"\0")[0].lower() != b"uvreddj":
        ruins.append("uvredde: nao lanca o uvreddj em quem o tem")
    velha = l.ler("b1-20m4", "itm")
    armas = {"uvargol": (2, 10, [(206, 2, -1, 0, 0, 3, "uvredma", cem, 0, 0, 0), (215, 1, 0, 1, 0, 2, "spwhirl", meio, 0, 0, 0), (146, 1, 0, 1, 4, 1, "uvredma", meio, 0, 0, 0)]),
             "uvaggol": (3, 8, [(326, 2, 0, 0, 1, 0, "uvengol", meio, 0, 0, 4)])}
    for n, (dados, lados, efs) in armas.items():
        b = l.ler(n, "itm")
        if not b or not velha:
            ruins.append(f"{n}.itm: nao existe")
            continue
        h, f = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<I", b, 0x6A)[0]
        q, i = struct.unpack_from("<HH", b, h + 0x1E)
        tem = [inteiro(b[f + 48 * k:f + 48 * k + 48]) for k in range(i, i + q)]
        limpa = lambda x: bytes(0 if k in (h + 0x16, h + 0x18, h + 0x1E) else v for k, v in enumerate(x[:h + 56]))  # noqa: E731
        if (b[h + 0x18], b[h + 0x16]) != (dados, lados) or tem != efs or limpa(b) != limpa(velha):
            ruins.append(f"{n}.itm: {b[h + 0x18]}d{b[h + 0x16]} e {tem}")
    for n, (de, ef) in INVOCADOS.items():
        b, a, e, v = l.ler(n, "cre"), l.ler(de, "cre"), l.ler(n, "eff"), l.ler(ef, "eff")
        if not b or not e:
            ruins.append(f"{n}: falta a criatura ou o .eff")
            continue
        if e[:0x30] != v[:0x30] or e[0x38:] != v[0x38:] or e[0x30:0x38].split(b"\0")[0].lower() != n.encode() or v[0x30:0x38].split(b"\0")[0].lower() != de.encode():
            ruins.append(f"{n}.eff: nao invoca {n} como o {ef} invoca {de}")
        eram = efeitos_da_ficha(a)
        so = efeitos_da_ficha(b)[len(eram):]
        if efeitos_da_ficha(b)[:len(eram)] != eram:
            ruins.append(f"{n}.cre: perdeu os efeitos da {de}")
            continue
        mais = [(struct.unpack_from("<I", x, 8)[0], *struct.unpack_from("<ii", x, 0x14), struct.unpack_from("<I", x, 0x1C)[0], x[0x28:0x30].split(b"\0")[0].lower().decode()) for x in so]
        certo = {"uvair": [(126, 12, 1, 9, "")], "uvagu": [], "uvdjin": [(232, 0, 1, 9, "uvredds")]}[n[:-1]]
        itens = lambda x: [x[struct.unpack_from("<I", x, 0x2BC)[0] + 20 * k:][:8].split(b"\0")[0].lower().decode() for k in range(struct.unpack_from("<I", x, 0x2C0)[0])]  # noqa: E731
        arma = {"uvair": "uvargol", "uvagu": "uvaggol"}.get(n[:-1], garra)
        muda = {0x59, 0x5C, 0x5E} if n[:-1] == "uvagu" else set()
        if mais != certo or itens(b) != [arma if x == garra else x for x in itens(a)] or {k for k in range(0x2A0) if a[k] != b[k]} != muda or any(b[k] != 50 for k in muda):
            ruins.append(f"{n}.cre: {mais} {itens(b)}")
        if n == "uvdjin1" and any(struct.unpack_from("<I", x, 0x40)[0] != 4 for x in so):
            ruins.append("uvdjin1.cre: o disparo acaba ou aparece na tela")
    for m, pre in INVOCA.items():
        b = l.ler(m, "spl")
        if not b:
            ruins += [f"{m}: nao existe"] if m.startswith("spwi") else []
            continue
        for nivel, es in cab(b):
            por = {x: [(vale(e), struct.unpack_from("<i", e, 8)[0], e[12:20] + e[2:4]) for e in es if op(e) == 177 and res(e) == x] for x in {res(e) for e in es if op(e) == 177}}
            for n, (_, ef) in INVOCADOS.items():
                if n[:-1] == pre and not (len(por.get(n, ())) == len(por.get(ef, ())) == 1 and por[n][0][:2] == (30, 2) and por[ef][0][:2] == (31, 2) and por[n][0][2] == por[ef][0][2]):
                    ruins.append(f"{m}, nivel {nivel}: {ef} e {n} nao se dividem entre a equipe e os outros")
        t = l.txt(struct.unpack_from("<i", b, 0x50)[0])
        base = "spwi" + m[-3:]
        if t.count(TEXTO_INVOCA[base]) != 1 or "%" in t.replace("% de chance", "").replace("50% do dano", ""):
            ruins.append(f"{m}: o texto nao conta o poder novo")
    return ruins


ALIADOS = {"sppr740": ({(x, k): v for x in ("uvmpber", "uvmwtwlf", "uvmcber", "uvmwrg") for k, v in zip((2, 3, 4, 5), (7, 6, 6, 6))}, "de dois a cinco animais da mesma espécie: ursos polares, lobos das estepes, ursos das cavernas ou worgs"),
           "sppr741": ({(f"uvm{x}{d}", k): v for x in ("ear", "wat") for d, k, v in ((20, 1, 17), (16, 2, 17), (16, 3, 16))}, "um elemental maior, ou dois ou três elementais comuns, da terra ou da água"),
           "sppr742": ({("uvmear24", 1): 50, ("uvmwat24", 1): 50}, "um único elemental ancião, da terra ou da água")}


def aliados(l):
    """[falta] dos Aliados da Natureza do 7o circulo: o que sai em cada numero do sorteio (0 a 99), por nivel"""
    ruins = []
    for m, (quer, frase) in ALIADOS.items():
        d = l.ler(m, "spl")
        if not d:
            ruins.append(f"{m}: nao existe")
            continue
        for nivel, es in cab(d):
            chama, sai = [inteiro(e) for e in es if op(e) == 67], {}
            for n in range(100):
                x = [e[6] for e in chama if e[7][0] <= n <= e[7][1]]
                k = (x[0] if len(set(x)) == 1 else tuple(x), len(x))
                sai[k] = sai.get(k, 0) + 1
            if sai != quer:
                ruins.append(f"{m}, nivel {nivel}: chama {sai}")
            if any((e[1], e[2], e[3], e[4], e[5]) != (1, 0, 0, 0, 6 * max(nivel, 1)) for e in chama):
                ruins.append(f"{m}, nivel {nivel}: o prazo ou o lugar mudou")
        if l.txt(struct.unpack_from("<i", d, 0x50)[0]).count(f"convoca, ao acaso, {frase}.") != 1:
            ruins.append(f"{m}: o texto nao diz quem ela convoca")
    return ruins


ARMAS = {"chillt": "spwi117a", "fblade": ""}  # a arma que a magia cria e o feitico que ela ja lancava
DO_LIVRO = {  # magia: (copias que mudam junto, frases que o texto tem de ter)
    "spwi217": (("uvw217",), ("Duração: 2 rodadas", "sofre mais 3 a 18 pontos na rodada seguinte")),
    "spwi117": ((), ("3 rodadas + 1 rodada/nível", "fugirá por 1d4 rodadas, mais 1 rodada por nível")),
    "sppr206": ((), ("especialmente vulnerável ao fogo, sofre mais 2 pontos",)),
    "sppr426": (("uvba05ew",), ("1d3 espinhos por nível do lançador (máximo de 20d3)", "não for inimigo sofre 2d10")),
    "sppr328": (("uvba05cs",), ("Jogada de Salvamento: Nenhuma", "sem jogada de Salvamento")),
    "spwi435": ((), ("uma vez por rodada", "2d6 pontos", "1,5 metro em volta")),
    "sppr528": ((), ("uma vez por rodada", "4d4 pontos", "4d4+20", "1,5 metro em volta"))}
CONTA = {0: int.__le__, 1: int.__eq__, 2: int.__lt__, 3: int.__gt__, 4: int.__ge__, 5: int.__ne__}


def responde(l, linha, n, alvo):
    """a pergunta da splprot.2da feita a um alvo {EA, GENERAL, fogo}; o que nao se sabe dele responde nao"""
    t = l.ler("splprot", "2da").decode("latin-1").splitlines()[3:]
    if not 0 <= linha < len(t):
        return False
    _, stat, v, r = t[linha].split()
    if stat.lower() == "0x103":  # uma pergunta ou a outra
        return responde(l, int(v), n, alvo) or responde(l, int(r), n, alvo)
    tem = {0x10A: "ea", 0x10B: "geral", 14: "fogo"}.get(int(stat, 0) if stat != "*" else -1)
    return tem is not None and CONTA[int(r)](alvo[tem] % 2 ** 32 if tem == "fogo" else alvo[tem], n if v == "-1" else int(v, 0))


def sobra(l, nome, nivel, alvo, ext="spl", fundo=0):
    """[(codigo, p1, p2, tempo, prazo, dados, lados, salvaguarda, especial, chances, recurso)] que pegam no alvo, seguindo os 326 e parando nos 318 e 324 do proprio feitico"""
    d, out = l.ler(nome, ext), []
    if not d or fundo > 4:
        return ["nao existe"]
    if ext == "itm":
        f, (q, i) = struct.unpack_from("<I", d, 0x6A)[0], struct.unpack_from("<HH", d, struct.unpack_from("<I", d, 0x64)[0] + 0x1E)
        es = [d[f + 48 * e:f + 48 * e + 48] for e in range(i, i + q)]
    else:
        es = da_forma(d, nivel)
    for e in es:
        p1, p2 = struct.unpack_from("<ii", e, 4)
        if op(e) in (318, 324) and res(e) == nome:
            if responde(l, p2, p1, alvo):
                break
        elif op(e) == 326:
            if responde(l, p2, p1, alvo):
                out += sobra(l, res(e), nivel, alvo, "spl", fundo + 1)
        elif op(e) in (12, 24, 54, 111, 146, 206):
            out.append((op(e), p1, p2, e[12], struct.unpack_from("<I", e, 14)[0], *struct.unpack_from("<III", e, 28), struct.unpack_from("<I", e, 44)[0], (e[19], e[18]), res(e)))
    return out


def do_livro(l):
    """[falta] das seis magias que ganharam algo do livro e das duas Muralhas; do inimigo, tudo como era"""
    if not l.ler("spwi217", "spl"):
        return ["spwi217: nao existe"]
    ruins, tudo = [], (0, 100)
    bicho = lambda ea, geral=1, fogo=0: {"ea": ea, "geral": geral, "fogo": fogo}  # noqa: E731
    inimigo, equipe = bicho(255), bicho(2)

    def quer(m, nivel, alvo, certo, ext="spl"):
        if (sai := sobra(l, m, nivel, alvo, ext)) != certo:
            ruins.append(f"{m}, nivel {nivel}, {alvo}: {sai}")
    fogo = lambda p1, tempo, prazo, d, x, s=0: (12, p1, 0x80000, tempo, prazo, d, x, s, 0, tudo, "")  # noqa: E731
    for n in range(1, 41):
        for m in ("spwi217", "uvw217"):
            quer(m, n, equipe, [fogo(0, 1, 0, 3, 6, 1 << 24)])
            quer(m, n, inimigo, [fogo(0, 1, 0, 3, 6, 1 << 24), fogo(0, 4, 6, 3, 6, 1 << 24)])
        for ea, prazo_ in ((2, max(60, 6 * (3 + n))), (255, 60), (4, 60)):
            quer("spwi117", n, bicho(ea), [(111, 0, 0, 0, prazo_, 0, 0, 0, 0, tudo, "chillt")])
        golpe = [(146, 0, 1, 1, 0, 0, 0, 0, 0, tudo, "spwi117a")]
        foge = [(24, 0, 1, 0, 6 * (k + n), 0, 0, 1, 0, (25 * k - 25, 24 + 25 * k - 25 + (k == 4)), "") for k in (1, 2, 3, 4)]
        quer("chillt", n, inimigo, golpe, "itm")
        quer("chillt", n, bicho(255, 4), foge, "itm")
        quer("chillt", n, bicho(2, 4), [], "itm")
        for m in ("sppr426", "uvba05ew"):
            quer(m, n, inimigo, [(12, 0, 0x100000, 1, 0, min(n, 20), 3, 1 << 24 | 4, 256, tudo, "")])
            quer(m, n, equipe, [(12, 0, 0x100000, 1, 0, 2, 10, 1 << 24 | 4, 256, tudo, "")])
        for m in ("sppr328", "uvba05cs"):
            quer(m, n, inimigo, [(12, 14, 0x400000, 1, 0, 0, 0, 0, 0, tudo, "")])
            quer(m, n, equipe, [(12, 14, 0x400000, 1, 0, 0, 0, 1, 256, tudo, "")])
        for m, dado in (("spwi435", (2, 6)), ("sppr528", (4, 4))):
            quer(m, n, equipe, [fogo(min(max(n, 7), 20), 1, 0, *dado), (206, -1, 0, 0, 6, 0, 0, 0, 0, tudo, m)])
    base, mais = fogo(4, 1, 0, 1, 2), fogo(2, 1, 0, 0, 0)
    for alvo, certo in ((inimigo, [base]), (equipe, [base]), (bicho(255, 4), [base, mais]), (bicho(255, 1, -1), [base, mais]), (bicho(255, 4, -50), [base, mais]), (bicho(2, 4, -50), [base])):
        quer("fblade", 1, alvo, certo, "itm")
    ids = {x.split()[1].lower(): int(x.split()[0], 0) for x in l.ler("projectl", "ids").decode("latin-1").splitlines() if len(x.split()) > 1 and x.split()[0][:1].isdigit()}
    p = l.ler("uvmurof", "pro")
    if not p or (*struct.unpack_from("<HH", p, 0x204), struct.unpack_from("<H", p, 0x210)[0], p[0x216]) != (85, 85, 105, 5):
        ruins.append("uvmurof.pro: nao fica 28 s no lugar")
    for m in ("spwi435", "sppr528"):
        d = l.ler(m, "spl")
        o, q = struct.unpack_from("<IH", d, 0x64)
        if {struct.unpack_from("<H", d, o + 40 * h + 38)[0] for h in range(q)} != {ids.get("uvmurof", -2) + 1}:
            ruins.append(f"{m}: nao usa o projetil das cinco rodadas")
    for m, (copias, frases) in DO_LIVRO.items():
        for n in (m, *copias):
            texto = l.txt(struct.unpack_from("<i", l.ler(n, "spl"), 0x50)[0])
            ruins += [f"{n}: o texto nao diz '{x}'" for x in frases if texto.count(x) != 1]
    return ruins


LONGE = "spwi301"
RAIO_TEXTO = ("sppr112", "sppr422", "spwi628", "spwi431")
TEXTO_LONGE = ("Duração: 1 rodada/nível", "um lugar que já tenha explorado", "só pode ser escolhida num novo lançamento")


def raios(texto):
    """({raios do cabecalho}, {raios do corpo}), em metros"""
    cabeca, _, corpo = texto.partition("Área de Efeito:")[2].partition("\n")
    le = lambda x: {float(v.replace(",", ".")) for v in re.findall(r"raio de (\d+(?:,\d+)?) metro", x, re.I)}  # noqa: E731
    return le(cabeca), le(corpo)


def de_longe(l):
    """[falta] da Clarividencia, e dos textos que dizem dois raios"""
    d, ruins = l.ler(LONGE, "spl"), []
    if not d:
        return [f"{LONGE}: nao existe"]
    tem = lambda es: [(op(e), e[2], *struct.unpack_from("<ii", e, 4), e[12], struct.unpack_from("<I", e, 14)[0], res(e)) for e in es]  # noqa: E731
    for es in niveis(d):
        if [x for x in tem(es) if x[0] in (117, 239, 326)] != [(326, 1, 2, 102, 1, 0, "uvclari"), (117, 1, 0, 0, 4, 1, "")]:
            ruins.append(f"{LONGE}: nao ve so para a equipe, ou o mapa nao vem depois: {tem(es)}")
    formas = cab(l.ler("uvclari", "spl") or bytes(0x72))
    if [k for k, _ in formas] != list(range(1, 41)):
        ruins.append("uvclari: nao tem os niveis 1 a 40")
    ruins += [f"uvclari, nivel {k}: {tem(es)}" for k, es in formas if tem(es) != [(321, 2, 0, 0, 1, 0, "uvclari"), (239, 2, 0, 0, 0, 6 * k, "")]]
    for n in (LONGE, *RAIO_TEXTO):
        b = l.ler(n, "spl")
        t = b and l.txt(struct.unpack_from("<i", b, 0x50)[0]) or ""
        a, c = raios(t)
        if n == LONGE:
            ruins += [f"{n}: o texto diz {t.count(x)} vez(es) '{x}'" for x in TEXTO_LONGE if t.count(x) != 1]
        elif not a or a != c:
            ruins.append(f"{n}: o cabecalho diz raio de {a} e o corpo, {c}")
    return ruins


def furia(l):
    """[falta] da Furia Virtuosa dos Fieis: +2 de dano no sacerdote da equipe, no prazo do +2 de acerto, e o texto que diz isso"""
    mae, a, dano = (l.ler(n, "spl") for n in ("sppr518", "sppr518a", "uvfuria"))
    if not mae or not a or not dano:
        return ["sppr518, sppr518a ou uvfuria: nao existe"]
    ruins = []
    for es in niveis(mae):
        if (tem := [inteiro(e)[:6] for e in es if res(e) == "uvfuria"]) != [(326, 1, 2, 102, 1, 0)]:
            ruins.append(f"sppr518: lanca o +2 de dano assim: {tem}")
    texto = l.txt(struct.unpack_from("<i", mae, 0x50)[0])
    if texto.count("O próprio sacerdote ganha também um bônus de +2 no dano.") != 1 or "ataque, dano e" in texto:
        ruins.append("sppr518: o texto nao diz de quem e o +2 de dano")
    acerto = [(k, [(73, *inteiro(e)[1:]) for e in es if op(e) == 54]) for k, es in cab(a)]
    da = [(k, [inteiro(e) for e in es if op(e) != 321]) for k, es in cab(dano)]
    if da != acerto or any(len(x) != 1 or x[0][2] != 2 for _, x in da):
        ruins.append(f"uvfuria: o dano nao acompanha o acerto: {da}")
    if any([res(e) for e in es if op(e) == 321] != ["uvfuria"] for _, es in cab(dano)):
        ruins.append("uvfuria: relancada, soma consigo mesma")
    return ruins


ALINHAMENTO = {0x11: 1102, 0x13: 1103, 0x12: 1104, 0x21: 1105, 0x22: 1106, 0x23: 1107, 0x31: 1108, 0x32: 1109, 0x33: 1110}  # o texto da ficha
TEXTO_AURA = {"spwi208": "e o alinhamento inteiro dele aparece escrito", "sppr209": "e o alinhamento inteiro dele aparece escrito", "sppr505": "escreve o alinhamento de cada inimigo visível na área"}


def aura(l):
    """[falta] da parte 14: Conhecer Alinhamento e a Visao Verdadeira do sacerdote escrevem o alinhamento, e so em quem devem"""
    pares = lambda es: [(op(e), *struct.unpack_from("<ii", e, 4), res(e)) for e in es]  # noqa: E731
    g, linhas = cab(l.ler("uvalin", "spl") or bytes(0x72)), {}
    for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:]:
        if len(c := x.split()) == 4 and c[1].lower() == "0x110" and c[2] != "-1":
            linhas[int(c[0].split("_")[0])] = (int(c[2], 0), int(c[3], 0))
    barra = {7: lambda a, v: a & v == v, 8: lambda a, v: a & v != 0, 9: lambda a, v: a & v == 0, 11: lambda a, v: a & v != v}
    if len(g) != 1 or pares(g[0][1]) != [(318, 0, 142, "uvalin"), *((326, 0, 0, f"uval{s}") for s in sorted(ALINHAMENTO.values()))]:
        return ["uvalin: nao chama um texto por alinhamento, ou le quem esta invisivel"]
    sai = {a: [] for a in ALINHAMENTO}
    for s in ALINHAMENTO.values():
        *trava, fim = pares(cab(l.ler(f"uval{s}", "spl") or bytes(0x72))[0][1]) if l.ler(f"uval{s}", "spl") else [(0, 0, 0, "")]
        if fim[0] != 139 or any(t[0] != 318 or t[3] != f"uval{s}" or t[2] not in linhas for t in trava):
            return [f"uval{s}: nao e uma fila de travas e um texto"]
        for a in sai:
            if not any(barra[linhas[t[2]][1]](a, linhas[t[2]][0]) for t in trava):
                sai[a].append(fim[1])
    ruins = [f"alinhamento {a:#x}: escreve {sai[a]}, a regra da {s}" for a, s in ALINHAMENTO.items() if sai[a] != [s]]
    for n in ("spwi208", "sppr209", "uvba05a6", "sppr505"):
        if not (d := l.ler(n, "spl")):
            ruins += [f"{n}: nao existe"] if n != "uvba05a6" else []
            continue
        for es in niveis(d):
            tem = [e for e in es if res(e) == "uvalin"]
            certo = [(326, 255, 102, "uvalin")] if n == "sppr505" else [(146, 1, 1, "uvalin")]
            brilho = [e for e in es if op(e) == 115]
            if pares(tem) != certo or tem[0][2] != 2 or n != "sppr505" and {e[0x24:0x2C] for e in brilho} != {tem[0][0x24:0x2C]}:
                ruins.append(f"{n}: {pares(tem)}, alvo ou salvaguarda diferente do brilho")
        if n in TEXTO_AURA and l.txt(struct.unpack_from("<i", d, 0x50)[0]).count(TEXTO_AURA[n]) != 1:
            ruins.append(f"{n}: o texto nao diz que o alinhamento aparece")
    for n in ("spwi609", "spin633"):
        if (d := l.ler(n, "spl")) and (b"UVALIN" in d.upper() or TEXTO_AURA["sppr505"] in l.txt(struct.unpack_from("<i", d, 0x50)[0])):
            ruins.append(f"{n}: nao devia ler alinhamento")
    return ruins


TEXTO_POCAO = 'feitiço "Proteção contra os Elementos": 75% de resistência a fogo, frio e eletricidade, comuns ou mágicos, por 15 turnos.'
IGUAL = "que protege igual, vale a que já estava ativa: a parte barrada da nova não começa quando a antiga acaba."


def elementos(l):
    """[falta] da Protecao contra os Elementos: prazo de 1 turno por nivel (14 a 20) em tudo que dura; os 75% e a regra com as outras quem ve e numeros()"""
    ruins = []
    for n in ("spwi702", "dwsw702"):
        b = l.ler(n, "spl")
        if not b:
            ruins += [f"{n}: nao existe"] if n == "spwi702" else []
            continue
        if [k for k, _ in cab(b)] != [1, *range(15, 21)]:
            ruins.append(f"{n}: as formas por nivel mudaram")
        for k, es in cab(b):
            quer = 60 * max(k, 14)
            duram = [e for e in es if e[12] in (0, 4) and op(e) != 215]
            if {142, 233, 328} - {op(e) for e in duram}:
                ruins.append(f"{n} nivel {k}: falta o icone, a imagem ou o estado")
            if ruim := sorted({(op(e), struct.unpack_from("<I", e, 14)[0]) for e in duram if struct.unpack_from("<I", e, 14)[0] != quer}):
                ruins.append(f"{n} nivel {k}: devia durar {quer} s: {ruim}")
        texto = l.txt(struct.unpack_from("<i", b, 0x50)[0])
        if texto.count("Duração: 1 turno/nível (máximo de 20 turnos)") != 1 or "(1 turno por nível do lançador, até 20 turnos)" not in texto or "rodada" in texto:
            ruins.append(f"{n}: o texto nao diz a duracao nova")
    if b := l.ler("z0potn72", "itm"):
        f = struct.unpack_from("<I", b, 0x6A)[0]
        if [vale(b[z:z + 48]) for z in range(f, len(b) - 47, 48) if op(b[z:]) == 146 and res(b[z:z + 48]) == "spwi702"] != [15]:
            ruins.append("z0potn72: nao lanca a spwi702 no nivel 15")
        if l.txt(struct.unpack_from("<i", b, 0x54)[0]).count(TEXTO_POCAO) != 1:
            ruins.append("z0potn72: o texto nao diz a magia, os 75% e os 15 turnos")
    return ruins


def faltas(jogo):
    l, cache = Leitor(jogo), {}
    ler = lambda n: cache.setdefault(n, l.ler(n, "spl"))  # noqa: E731
    if fora := [n for n in VALE if not ler(n)]:
        return [f"{n}: nao existe" for n in fora]
    base = familia(l)
    ruins = numeros(ler, base) + armadura(l) + detectar(l) + mal(l) + invocados(l) + aliados(l) + do_livro(l) + de_longe(l) + furia(l) + aura(l) + elementos(l)
    for m, o in base.items():
        r = struct.unpack_from("<i", ler(m), 0x50)[0]
        texto = l.txt(r) if r > 0 else None
        if texto is None:
            continue
        if o in BARREIRAS and FRASE not in texto:
            ruins.append(f"{m}: o texto nao diz que vale contra fogo e frio magicos")
        if (NAO_SOMA in texto) != (o in FORTE):
            ruins.append(f"{m}: o texto erra sobre somar com Resistir ao Fogo/Frio")
        if (IGUAL in texto) != (o in (*FORTE, ELEMENTOS)):
            ruins.append(f"{m}: o texto erra sobre a Barreira Elemental e a Protecao contra os Elementos juntas")
        if o not in (*MENOR, ELEMENTOS) and "Proteção contra os Elementos" not in texto:
            ruins.append(f"{m}: o texto nao cita a Protecao contra os Elementos")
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
        if efs and {op(e) for e in efs} <= set(KINDS[:4]) and min(v := [vale(e) for e in efs]) > 0:
            out[n] = max(v)
    return out


if __name__ == "__main__":
    fs = faltas(Path(sys.argv[1]))
    print("\n".join(fs[:20]))
    print(f"{len(VALE)} magias, {len(fs)} falta(s)")
    sys.exit(bool(fs))
