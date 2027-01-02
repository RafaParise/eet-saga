#!/usr/bin/env python3
"""provar_recrutaveis_nivel.py - P142, em jogo, numa COPIA: cada recrutavel entra na equipe, sobe de nivel pela tela, e nao perde nem ganha nada indevido.

Usa a ficha de verdade de cada um (a de menos XP que tenha classe de jogador). Grava ao entrar e em quatro paradas: o proximo nivel, 10, 20 e 40.
Tudo se mede por DIFERENCA contra o save da entrada, e o esperado sai das tabelas do jogo: niveis pelo XP, THAC0, salvaguardas, vida, magias por dia, poderes
(GA_ na lista, AP_ nos efeitos). O que ja tinha (magia, item, efeito permanente, atributo, corpo, cor, retrato, kit) tem de continuar. Poder novo que nao vem de tabela e defeito.
Pericias: nenhuma estrela cai, o ganho nao passa da cota da PROFS nem do limite da WEAPPROF. NAO confere a escolha de poder de alto nivel (provar_hla.py).
Uso: python3 ferramentas/provar_recrutaveis_nivel.py COPIA DESTINO [--base SAVE] [--quem minsc,aerie] [--juntos 1] [--so-comparar] [--listar]
Cinco por partida. Saida 0 = certo; 1 = diferenca; 2 = alguem sem prova (nao entrou na equipe ou a partida nao acabou).
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402
import comparar_personagem as c  # noqa: E402
from classes_do_livro import LE_OUTRA  # noqa: E402
import medir_recrutaveis as m  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_pericias as pp  # noqa: E402
import provar_progressao as g  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
import saves_rapidos as sr  # noqa: E402

SEM_NOME = 4294967296
MORTO, PEDRA = 0xF40, 0x80  # estados de morte; petrificada (Branwen) se cura no jogo e sobe
SUBRACA = {**dict.fromkeys(("SR_VCBA", "SR_HAER"), "regra do mod Subrace, que da bonus em troca; sai com o P84"),  # efeito 104
           "UVHUMANO": "o bonus do humano, do racas_livro.tph",
           "": "sub-raca ja na ficha: a Aerie paga os 85% do avariel (racas_elfos.tph, P304)"}
LADRAO_PURO = ("UVLAGO", "UVLAAT", "UVLBAC", "UVLBAT")  # reforco dos componentes 670 e 1280: a multiclasse e a dupla nao recebem, de proposito (docs/CLASSES.md)
HAER, LONGA = "BDHAERPR", 90  # o roteiro do Haer'Dalis, igual no BG2 comprado, da a ele a 2a estrela em espada longa ao passar de 1.200.000 de XP
BG2 = 89000  # XP com que se chega ao BG2
PARADAS = (0, 10, 20, 40)  # 0 = o proximo nivel de cada um
ORIGINAL = {0x8: "FIGHTER", 0x10: "MAGE", 0x20: "CLERIC", 0x40: "THIEF", 0x80: "DRUID", 0x100: "RANGER"}  # classe largada, na dupla
FIXO = {"classe": (0x273, 1), "raca": (0x272, 1), "sexo": (0x275, 1), "tendencia": (0x27B, 1), "corpo": (0x28, 4), "cores": (0x2C, 7), "retratos": (0x34, 16), "kit": (0x244, 4)}
Caso = collections.namedtuple("Caso", "nome arq partes largada kit")  # partes na ordem dos niveis da ficha


def kit_da(x, f):
    """linha do KITLIST da ficha, ou None. As duas metades do numero vem trocadas."""
    n = numero_do_kit(f)
    if n in (0, 0x4000):
        return None
    return next((k for i, k in x.kits() if (a.num(k["KITIDS"]) or 0) & 0xFFFFFFFF == n or n == 0x4000 + i), None)


def kit_vazio(f):
    """kit 0: nem o numero de um kit nem o bit "sem kit" (0x4000)"""
    return f[0x244:0x248] == bytes(4)


def caso_da(x, nome, arq, f):
    """None = ficha sem classe de jogador (urso do Cernd, Sarevok inimigo) ou de cadaver (aerbod01 e a Aerie morta)"""
    cl = f[0x273]
    if struct.unpack_from("<I", f, 0x20)[0] & MORTO:
        return None
    partes = [a.CLASSES[cl]] if cl in a.CLASSES else g.MULTI[cl].split("_") if cl in g.MULTI else None
    if not partes:
        return None
    marca = struct.unpack_from("<I", f, 0x10)[0]
    largada = next((n for b, n in ORIGINAL.items() if marca & b), None) if len(partes) > 1 else None
    return Caso(nome, arq, partes, largada, kit_da(x, f))


FORA = {"imoen": "a do prologo: a conversa de chegada dela segura o jogo; a imoen1 e igual e ja fala como quem esta na equipe",
        "bdshimoe": "de cena do Dragonspear", "bdimdead": "de cena do Dragonspear", "imoendrm": "a do sonho"}


def casos(l, x, segunda=False):
    """a ficha de menos XP de cada um. segunda=True: as que faltam para cobrir cada classe, kit e dupla que ele tem em outra ficha, e a primeira dele no BG2"""
    por = {}
    for nome, arq, _, _ in m.fichas(l):
        if arq in FORA or any(re.fullmatch(r, arq) for r, _ in m.EXCECOES):
            continue
        f = l.ler(arq, "cre")
        if q := caso_da(x, nome, arq, f):
            por.setdefault(nome, []).append((struct.unpack_from("<I", f, 0x18)[0], arq, q))
    if not segunda:
        return [min(v, key=lambda t: t[:2])[2] for _, v in sorted(por.items())]
    out = []
    for _, v in sorted(por.items()):
        v.sort(key=lambda t: t[:2])
        jeito = lambda q: (tuple(q.partes), q.largada, q.kit and q.kit["ROWNAME"], kit_vazio(l.ler(q.arq, "cre")))  # noqa: E731
        visto = {jeito(v[0][2])}
        bg2 = next((q for xp, _, q in v if xp >= BG2), None) if v[0][0] < BG2 else None
        for _, _, q in v[1:]:
            if q is bg2 or jeito(q) not in visto:
                out.append(q)
            visto.add(jeito(q))
    # duas fichas da mesma pessoa nao cabem na mesma partida: a primeira de cada um vai na frente
    vez = collections.Counter()
    ordem = []
    for q in out:
        ordem.append((vez[q.nome], q))
        vez[q.nome] += 1
    return [q for _, q in sorted(ordem, key=lambda t: t[0])]


def sem_ficha(l, x):
    """{recrutavel: fichas} de quem nao tem nenhuma ficha que possa subir: dito na saida, nunca calado"""
    tem, fora = {q.nome for q in casos(l, x)}, collections.defaultdict(list)
    for nome, arq, _, _ in m.fichas(l):
        if nome not in tem and not any(re.fullmatch(r, arq) for r, _ in m.EXCECOES):
            f = l.ler(arq, "cre")
            fora[nome].append(f"{arq} (classe {f[0x273]}, estado {struct.unpack_from('<I', f, 0x20)[0]:#x})")
    return dict(fora)


def ativas(q):
    return [p for p in q.partes if p != q.largada]


def niveis(x, q, xp, antes):
    """os niveis que o XP da; a classe largada fica onde estava"""
    n = len(ativas(q))
    return tuple(antes[i] if p == q.largada else max(antes[i], g.nivel_de(x, p, xp // n)) for i, p in enumerate(q.partes))


def desconto(ficha):
    """{magia: por cento} dos efeitos 104 que mudam a XP que conta: o mod Subrace da 90 aos drow (Baeloth, Viconia) e 95 ao Haer'Dalis. A XP da ficha fica cheia, o nivel nao."""
    return {rec: p1 for (op, p1, rec), _ in ficha["efeitos"].items() if op == 104 and 0 < p1 < 1000}


def alvos(x, q, f):
    """XP de cada parada, sempre subindo"""
    at, n = ativas(q), len(ativas(q))
    nv = niveis(x, q, struct.unpack_from("<I", f, 0x18)[0], tuple(f[0x234:0x237]))
    out, chao = [], struct.unpack_from("<I", f, 0x18)[0]
    for alvo in PARADAS:
        falta = [g.limiar(x, p, alvo or nv[q.partes.index(p)] + 1) for p in at]
        chao = max([chao] + [n * y + n for y in falta if y and y > 0])
        out.append(chao)
    return out


def do_kit(q, parte):
    return q.kit if q.kit and a.CLASSES.get(a.num(q.kit["CLASS"])) == parte else None


def valendo(q, nv):
    """partes que contam: a largada so volta quando a nova passa dela"""
    if not q.largada:
        return list(zip(q.partes, nv))
    velho = nv[q.partes.index(q.largada)]
    novo = max(n for p, n in zip(q.partes, nv) if p != q.largada)
    return [(p, n) for p, n in zip(q.partes, nv) if p != q.largada or novo > velho]


def numeros(x, q, nv):
    """(THAC0, salvaguardas) da tabela"""
    vale = valendo(q, nv)
    s = [[a.num(x.tab(g.SALVA[p]).lin[i][1][n - 1]) for i in range(5)] for p, n in vale]
    return min(a.num(x.tab("THAC0").v(p, n - 1)) for p, n in vale), tuple(min(z) for z in zip(*s))


def magias(x, q, nv):
    """{tipo: vagas por circulo} da tabela"""
    out = {}
    for p, n in valendo(q, nv):
        if p not in g.MAGIAS or q.kit and q.kit["ROWNAME"] == "INQUISITOR":
            continue
        tab, tipo = g.MAGIAS[p]
        k = do_kit(q, p)
        mais = 1 if p == "MAGE" and k else -1 if k and k["ROWNAME"] == "DRAGON_DISCIPLE" else 0
        linha = [(a.num(z) or 0) + (mais if a.num(z) else 0) for z in x.tab(tab).d.get(str(n), [])][:9]
        linha += [0] * (9 - len(linha))
        out[tipo] = [max(z) for z in zip(linha, out.get(tipo, [0] * 9))]
    return out


def poderes(x, q, de, ate):
    """(GA, AP) que as tabelas dao entre os niveis de (sem ele) e ate"""
    ga, ap = collections.Counter(), collections.Counter()
    for p, i, n in zip(q.partes, de, ate):
        k = do_kit(q, p)
        nome = LE_OUTRA.get(k["ROWNAME"], k["ABILITIES"]) if k and k["ABILITIES"] != "*" else f"CLAB{g.PADRAO[p]}01" if p in g.PADRAO else None
        tb = x.tab(nome) if nome else None
        for _, linha in tb.lin if tb else ():
            for cel in linha[i:n]:
                if t := re.fullmatch(r"(GA|AP)_(\S+)", cel, re.I):
                    (ga if t[1].upper() == "GA" else ap)[t[2].upper()] += 1
    return ga, ap


def numero_do_kit(f):
    """as duas metades vem trocadas na ficha"""
    return struct.unpack_from("<H", f, 0x246)[0] | struct.unpack_from("<H", f, 0x244)[0] << 16


def para_todos(x):
    """a linha "nivel > n" da SPLPROT: com n = 0 vale para todos, e e por ela que o 2970 chama o poder. None = o jogo nao a tem"""
    t = x.tab("SPLPROT")
    return next((i for i, (n, _) in enumerate(t.lin if t else ()) if re.fullmatch(r"\d+_UVNIVEL>n", n, re.I)), None)


def corrente(x, s, f, certo=True, fundo=0):
    """[(magia, certo)] da celula AP_ e das que ela roda por dentro (326). Linha 105 da SPLPROT = classe, 109 = kit: quem nao e fica fora.
    Outra condicao (inimigo escolhido, nivel) a ficha nao resolve aqui: certo=False, pode ter e nao e obrigada a ter."""
    out = [(s, certo)]
    b = x.k.pega(s, a.SPL) if x.tem(s, a.SPL) else b""
    for i in range(struct.unpack_from("<I", b, 0x6A)[0] if b else 0, len(b) - 47, 48):
        rec = b[i + 20:i + 28].split(b"\0")[0].decode("latin1").upper()
        p1, p2 = struct.unpack_from("<II", b, i + 4)
        if struct.unpack_from("<H", b, i)[0] != 326 or not rec or rec == s or fundo > 6:
            continue
        if p2 in (105, 109) and p1 != (f[0x273] if p2 == 105 else numero_do_kit(f)):
            continue
        out += corrente(x, rec, f, certo and (p2 in (0, 105, 109) or p1 == 0 and p2 == para_todos(x)), fundo + 1)
    return out


def vida(x, q, de, ate):
    """(menor, maior) ganho possivel com o dado cheio; None = sem tabela"""
    tot, n = 0, len(ativas(q))
    for p, i, j in zip(q.partes, de, ate):
        k = do_kit(q, p)
        nome = k["ROWNAME"] if k and k["ROWNAME"] in x.tab("HPCLASS").d else p
        tb = x.tab(x.tab("HPCLASS").v(nome, "TABLE") or "*")
        if not tb:
            return None
        tot += sum(int(y[0]) * int(y[1]) + int(y[2]) for _, y in tb.lin[i:j])
    # a multiclasse divide cada dado e arredonda: ate um ponto por nivel de folga
    folga = sum(j - i for i, j in zip(de, ate)) if n > 1 else 0
    return tot // n - folga, tot // n + folga


def pericias(x, q, f0, f, de, ate):
    """estrela que caiu, ganho acima da cota ou acima do limite da classe"""
    a0, a1, out = pp.ler_pericias(f0)[0], pp.ler_pericias(f)[0], []
    if HAER in {rec for _, _, rec in c.ler_cre(f)["efeitos"]} and a1.get(LONGA, (0, 0))[0] == 2:
        a1[LONGA] = (1, a1[LONGA][1])  # a estrela do roteiro nao e ponto gasto: confere-se o resto como se ela nao estivesse
    nomes, w = {a.num(v[0]): (n, v) for n, v in x.tab("WEAPPROF").lin}, x.tab("WEAPPROF")
    # linha sem nome na WEAPPROF nao e pericia, e marca de magia: a 131 (EXTRA17) e a da Acao Livre, que o Yoshimo ganha da classe (UVBH03A)
    a0, a1 = ({p: z for p, z in y.items() if p not in nomes or a.num(nomes[p][1][1]) != SEM_NOME} for y in (a0, a1))
    vale = [p for p, _ in valendo(q, ate)]
    linha = next((n for n in g.MULTI.values() if len(q.partes) > 1 and not q.largada and n.split("_") == q.partes), ativas(q)[0])
    # na multiclasse o ponto vem pelo nivel da classe que tem aquele ritmo (guerreiro 3, ladrao e clerigo 4), nao pelo maior: Yeslick, guerreiro 2 -> 3 e clerigo 3
    ritmo = lambda z: a.num(x.tab("PROFS").v(z, "RATE"))  # noqa: E731
    dono = next((p for p in ativas(q) if ritmo(p) == ritmo(linha)), ativas(q)[0])
    cota = lambda nv: nv[q.partes.index(dono)] // ritmo(linha)  # noqa: E731
    for p, (e, _) in a0.items():
        if a1.get(p, (0, 0))[0] < e:
            out.append(f"pericia {nomes.get(p, (p,))[0]} caiu de {e} para {a1.get(p, (0, 0))[0]}")
    ganho = sum(max(0, e - a0.get(p, (0, 0))[0]) for p, (e, _) in a1.items())
    if ganho > cota(ate) - cota(de):
        out.append(f"pericias: +{ganho} estrelas, a tabela da {cota(ate) - cota(de)}")
    # a WEAPPROF nao tem coluna de feiticeiro: vale a do mago (suposicao; a do kit dele, DRAGON_DISCIPLE, serve de comparacao)
    linha, vale = ("MAGE" if linha == "SORCERER" else linha), ["MAGE" if z == "SORCERER" else z for z in vale]
    colunas = [linha, *vale] if not q.kit else [*vale, w.col[a.num(q.kit["PROFICIENCY"])]]
    for p, (e, _) in a1.items():
        if p in nomes and e > max([a0.get(p, (0, 0))[0]] + [a.num(w.v(nomes[p][0], z)) or 0 for z in colunas]):
            out.append(f"pericia {nomes[p][0]} com {e}, acima do limite da classe")
    return out


def itens(f):
    o, n = struct.unpack_from("<II", f, 0x2BC)
    # o amuleto da Hexxat troca de numero pela historia dela: vampira, ao sol sem a capa, queima (3) e vira nevoa (4); roteiro HEXXAT, igual no jogo comprado
    return collections.Counter(re.sub(r"^OHHEXAM[1-5]$", "OHHEXAM", c.txt(f[o + 20 * i:o + 20 * i + 8]).upper()) for i in range(n))


def vagas(f):
    o, n = struct.unpack_from("<II", f, 0x2A8)
    out = collections.defaultdict(lambda: [0] * 9)
    for i in range(n):
        circ, base, _, tipo = struct.unpack_from("<HHHH", f, o + 16 * i)
        if tipo < 2 and circ < 9:
            out[tipo][circ] = base
    return out


def tipo_da(x, s):
    """1 mago, 2 sacerdote, 4 poder; None = nao existe"""
    return struct.unpack_from("<H", x.k.pega(s, a.SPL), 0x1C)[0] if x.tem(s, a.SPL) else None


def de_alto_nivel(x):
    """todo poder citado nas tabelas LU"""
    out = set()
    for _, v in x.tab("LUABBR").lin:
        t = x.tab(f"LU{v[0]}") if v else None
        for _, linha in t.lin if t else ():
            out |= {y.upper()[3:] for y in linha if re.match(r"(GA|AP)_", y, re.I)}
    return out


def conferir(x, q, f0, f, altos=frozenset()):
    """diferencas indevidas da ficha f contra a da entrada f0"""
    out, p, d = [], c.ler_cre(f0), c.ler_cre(f)
    n = len(q.partes)
    xp = d["xp"]
    for por in desconto(d).values():
        xp = xp * por // 100
    de, tem, quer = p["niveis"][:n], d["niveis"][:n], niveis(x, q, xp, p["niveis"])
    if tem != quer:
        return [f"niveis {tem}, o XP {d['xp']} da {quer}" + (f" (contando {xp})" if xp != d["xp"] else "")]
    for nome, (o, t) in FIXO.items():
        if f0[o:o + t] != f[o:o + t]:
            out.append(f"{nome} mudou: {f0[o:o + t].hex()} -> {f[o:o + t].hex()}")
    t0, s0 = numeros(x, q, de)
    t1, s1 = numeros(x, q, tem)
    # quem ja entra fora da tabela pode continuar com a mesma diferenca, ou cair no numero dela
    if f[0x52] not in (t1, t1 + f0[0x52] - t0):
        out.append(f"THAC0 {f[0x52]}, a tabela da {t1} (entrou com {f0[0x52]}, a tabela dava {t0})")
    a0, a1 = tuple(f0[0x54:0x59]), tuple(f[0x54:0x59])
    if any(z not in (y, max(0, y + w - v)) for z, y, w, v in zip(a1, s1, a0, s0)):  # o bonus do anao, do gnomo e do halfling nao passa de zero
        out.append(f"salvaguardas {a1}, as tabelas dao {s1} (entrou com {a0}, davam {s0})")
    ga, ap = poderes(x, q, de, tem)
    # a celula AP_ de hoje e embrulho: o efeito, a vida e o uso de poder (171) vem das magias de dentro (02/01/2027: 9 de 10 grupos vermelhos a toa na zero)
    dentro, talvez = collections.Counter(), set()
    for s, k in ap.items():
        for r, certo in corrente(x, s, f):
            dentro[r] += k
            talvez |= set() if certo else {r}
    usos, podem = collections.Counter(), set()
    for s, k in dentro.items():
        for op, rec in g.efeitos_do_poder(x, s):
            if op == 171:
                usos[rec] += k
                podem |= {rec} if s in talvez else set()
    if hp := vida(x, q, de, tem):
        extra = sum(g.vida_do_poder(x, s) * k for s, k in dentro.items() if x.tem(s, a.SPL))
        ganho = d["vida max"] - p["vida max"] - extra
        if not hp[0] <= ganho <= hp[1]:
            out.append(f"vida +{ganho}, o dado cheio da {hp[0]}" + (f" a {hp[1]}" if hp[0] != hp[1] else ""))
    out += pericias(x, q, f0, f, de, tem)
    v = vagas(f)
    for tipo, linha in magias(x, q, tem).items():
        if v[tipo] != linha:
            out.append(f"magias de {'mago' if tipo else 'sacerdote'} {v[tipo]}, a tabela da {linha}")
    if some := p["sabe"] - d["sabe"]:
        out.append(f"esqueceu {dict(some)}")
    if some := itens(f0) - itens(f):
        out.append(f"perdeu item {dict(some)}")
    troca = {s for s in dentro if (321, s) in g.efeitos_do_poder(x, s)}
    fica = {k[2] for k in d["efeitos"]}
    troca |= {rec for s in troca & fica for op, rec in g.efeitos_do_poder(x, s) if op == 321}  # o degrau novo tirou o irmao, e esta na ficha
    if some := collections.Counter({k: z for k, z in (p["efeitos"] - d["efeitos"]).items() if k[2] not in troca and k[0] != 233 and max(tem) < g.SAI.get(k[2], 999)}):
        out.append(f"perdeu efeito {dict(some)}")
    for s, k in ga.items():
        if tipo_da(x, s) in (1, 2):
            if not d["sabe"][s]:
                out.append(f"magia {s} fora do livro")
        elif d["memo"][s] - p["memo"][s] != k:
            out.append(f"poder {s}: +{d['memo'][s] - p['memo'][s]} uso(s), a tabela da +{k}")
    for s, k in usos.items():
        if s not in podem and tipo_da(x, s) not in (1, 2) and d["memo"][s] - p["memo"][s] != k + ga[s]:
            out.append(f"poder {s}: +{d['memo'][s] - p['memo'][s]} uso(s), as celulas AP_ dao +{k + ga[s]}")
    for s, k in dentro.items():
        por = g.efeitos_que_ficam(x, s, max(tem))
        if s in LADRAO_PURO and n > 1:
            k = 0
        origem = lambda y: sum(z for (_, _, rec), z in y["efeitos"].items() if rec == s)  # noqa: E731
        if por and s not in troca and s not in talvez and s not in g.SAI and origem(d) - origem(p) != por * k:
            out.append(f"efeito {s}: +{origem(d) - origem(p)}, a tabela da +{por * k}")
    novo = [s for s in d["sabe"] - p["sabe"] if tipo_da(x, s) not in (1, 2) and s not in ga and s not in usos and s not in altos]
    if novo:
        out.append(f"poder que nenhuma tabela da: {sorted(novo)}")
    return out


def repartir(todos):
    """grupos de ate cinco, sem a mesma pessoa duas vezes"""
    out = []
    for q in todos:
        g_ = next((z for z in out if len(z) < 5 and q.nome not in {y.nome for y in z}), None)
        if g_ is None:
            out.append(g_ := [])
        g_.append(q)
    return out


def fases(x, l, grupo):
    E = can.E
    grava = E("SaveGame(1)")
    xps = {q.nome: alvos(x, q, l.ler(q.arq, "cre")) for q in grupo}
    antes = {q.nome: struct.unpack_from("<I", l.ler(q.arq, "cre"), 0x18)[0] for q in grupo}
    out = [(1000, "uvLog('comeca')")]
    # "ja falamos": quem entra por ordem, sem a conversa, a repetiria para sempre (a falsa Hexxat fala enquanto NumTimesTalkedTo(0), e o StartDialogNoSet nao conta a fala)
    out += [(2500, f"C:CreateCreature('{q.arq}') " + E(f'ActionOverride("{q.nome}",SetNumTimesTalkedTo(1))') + " " + E(f'ActionOverride("{q.nome}",JoinParty())')) for q in grupo]
    # petrificada nao age: quem lanca a cura e o protagonista, e so depois ela entra
    out += [z for q in grupo for z in ((2500, E(f'ActionOverride(Player1,ReallyForceSpell("{q.nome}",WIZARD_STONE_TO_FLESH))')), (1500, E(f'ActionOverride("{q.nome}",JoinParty())')))
            if struct.unpack_from("<I", l.ler(q.arq, "cre"), 0x20)[0] & PEDRA]
    out += [(4000, "uvLog('entrou')"), (4000, grava)]
    for i in range(len(PARADAS)):
        for q in grupo:
            soma = xps[q.nome][i] - antes[q.nome]
            antes[q.nome] = xps[q.nome][i]
            if soma:
                out.append((300, E(f'AddXPObject("{q.nome}",{soma})')))
        out.append((500, "uvLog('xp')"))
        for vaga, q in enumerate(grupo):
            out += [(600, f"uvVai({vaga + 1})"),
                    (800, f"uvLog('sobe {q.nome} ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"), (450, "uvAnda()")]
        out += [(1000, "e:SelectEngine(worldScreen)"), (4000, grava)]
    return out + [(500, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--quem", type=lambda s: s.lower().split(","))
    ap.add_argument("--segunda", action="store_true", help="as outras fichas: BG2 e troca de classe ou kit")
    ap.add_argument("--juntos", type=int, default=1)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    o = ap.parse_args(argv)
    l, x = Leitor(o.copia), a.Auditoria(o.copia)
    todos = [q for q in casos(l, x, o.segunda) if not o.quem or {q.nome, q.arq} & set(o.quem)]
    if o.listar or not todos:
        for q in todos:
            print(q.nome, q.arq, "/".join(q.partes), f"largou {q.largada}" if q.largada else "", q.kit["ROWNAME"] if q.kit else "", *alvos(x, q, l.ler(q.arq, "cre")))
        print(f"{len(todos)} recrutaveis")
        print(*(f"FORA {n}: {', '.join(v)}" for n, v in sem_ficha(l, x).items()), sep="\n")
        return 0 if todos else 2
    # com --quem o grupo se chama pelo primeiro nome dele, para nao cair em cima da rodada inteira
    grupos = {f"r-{z[0].arq if o.segunda else z[0].nome}": z for z in repartir(todos)}
    if not o.so_comparar:
        r = g.p.rodar(o.copia, o.destino, {n: fases(x, l, z) for n, z in grupos.items()},
                      {n: f"log:UVREF.entrou foto:entrou log:UVREF.xp saves:antes,1 {'log:UVREF.fim ' * 6}foto:fim saves:save,{len(PARADAS)}" for n in grupos},
                      base=o.base, ganchos=g.GANCHOS, juntos=o.juntos, extra=g.d.GASTA + g.t.AJUDA + g.pc.AJUDA)
        for n, linhas in r.items():
            print(*(f"{n}: {y}" for y in linhas if y.startswith("ERRO") or y == "PRESA"), sep="\n", end="")
    altos, ruim, falta, bons = de_alto_nivel(x), 0, [], 0
    for n, grupo in grupos.items():
        # o jogo so guarda quatro gravacoes rapidas: a da entrada e copiada antes de a quinta passar por cima
        ordem = lambda onde: sr.em_ordem((o.destino / n / onde).glob("000000001-*"))  # noqa: E731
        saves = ordem("antes")[:1] + ordem("save")
        if len(saves) != len(PARADAS) + 1:
            print(f"SEM PROVA: {n} com {len(saves)} de {len(PARADAS) + 1} saves ({', '.join(q.nome for q in grupo)})")
            falta += [q.nome for q in grupo]
            continue
        fotos = [can.equipe(s)[0] for s in saves]
        for q in grupo:
            f0 = fotos[0].get(q.nome.upper())
            if not f0:
                print(f"SEM PROVA: {q.nome} ({q.arq}) nao entrou na equipe")
                falta.append(q.nome)
                continue
            for rec, por in desconto(c.ler_cre(f0)).items():
                print(f"AVISO {q.nome}: conta so {por}% da experiencia, por {rec}: " + SUBRACA.get(rec, "SEM MOTIVO ESCRITO"))
            achou = 0
            for alvo, dep in zip(PARADAS, fotos[1:]):
                f = dep.get(q.nome.upper())
                for e in conferir(x, q, f0, f, altos) if f else ["saiu da equipe"]:
                    achou += 1
                    print(f"{q.nome} ({q.arq}, {'/'.join(q.partes)}{', ' + q.kit['ROWNAME'] if q.kit else ''}), {'nivel ' + str(alvo) if alvo else 'proximo nivel'}: {e}")
            ruim += achou
            bons += not achou
    print(f"{bons} de {len(todos)} recrutaveis certos; {ruim} diferenca(s); sem prova: {', '.join(falta) or 'nenhum'}")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
