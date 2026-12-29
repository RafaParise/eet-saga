#!/usr/bin/env python3
"""provar_chamados.py - os poderes do 2190 que so aparecem com uma cena de verdade, numa COPIA _prova-*. (univo-core, 29/12/2026, pedido da EET)

  chamado  o druida totemico liga a aura e chama animais por magia (SPPR402). Quatro saves, mais de tres rodadas entre o primeiro e o ultimo:
           Invocador poderoso (6, 30, e 30 com dois totemicos lado a lado): cada animal com 2 de vida por nivel, UMA vez so em todos os saves; aliado que nao foi chamado e inimigo, nada
           Aura do espirito (10, 30): todos com 5 + nivel; os animais, feridos, recuperam metade do nivel por rodada; o aliado que nao foi chamado nao recupera; a aura (272) continua no druida
  quebra   Quebra-feitico: o inimigo lanca Armadura (SPWI102) em si mesmo e leva o golpe. Nivel 30 contra 5: todo acerto dissipa. Nivel 6: sorteio, tem de haver dos que dissipam. Sem o poder: nenhum
  modos    ligar e desligar (Guarda elaborada do Kensai, Rajada de golpes do monge): ligado, os numeros da regra; desligado, nenhum; quem nao desligou continua com eles (controle).
           Forma do totem: o druida escolhe o animal (Fala dos bichos) e muda de forma: a arma da forma e a do animal escolhido, e uma so; sem escolher, nenhuma
O que se espera e a regra da ficha, escrita aqui, e nao os bytes do feitico: a prova nao pode concordar com o defeito.
Uso: python3 provar_chamados.py COPIA DESTINO [chamado|quebra|modos] [--so-comparar]      EET_FERRAMENTAS = o gerador do mesmo hash da copia
Saida 0 = certo; 1 = diferenca, ou o jogo caiu com os quatro saves incompletos; 2 = falta prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t
from eff_que_falta import efeitos as t_efeitos
from menus_e_icones import txt

CHAMA, ESCUDO, FERE = "SPPR402", "SPWI102", "uvzfere"
RODADA = 6000
CENAS = (("Invocador poderoso", 6, False), ("Invocador poderoso", 30, False), ("Invocador poderoso", 30, True), ("Aura do espírito", 10, False), ("Aura do espírito", 30, False))
PARES = [6] * 12 + [30] * 6 + [None] * 6  # nivel do cacador; None = bate sem o poder
ANIMAL, ALCANCE = 2, 700
# (poder, nivel, {(efeito, valor)} ligado, desliga?). Guarda: -4 para acertar, +7 de armadura no 13. Rajada: um ataque a mais, com -2 ate o nivel 4 e sem perda do 9 em diante
MODOS = (("Guarda elaborada", 13, {(278, -4), (0, 7)}, True), ("Guarda elaborada", 13, {(278, -4), (0, 7)}, False), ("Rajada de golpes", 3, {(1, 1), (278, -2)}, True),
         ("Rajada de golpes", 30, {(1, 1)}, True), ("Rajada de golpes", 30, {(1, 1)}, False))
TOTENS = (("Urso", "BEARBR"), ("Lobo", "WOLFCHAR"), ("Leão", "CATLIOSU"), ("Cobra", "BDSNAKEH"), (None, None))


def criaturas(d, save):
    """[(recurso, nome, x, y, ficha)] das areas do save"""
    sav, out = next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes(), []
    for nome, ar in d.r.pi.area(sav).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                c, tam = struct.unpack_from("<II", ar, z + 0x88)
                f = ar[c:c + tam]
                out.append((ar[z + 0x80:z + 0x88].split(b"\0")[0].decode("latin1").upper()[1:], d.v.c.txt(f[0x280:0x2A0]).lower(), *struct.unpack_from("<HH", ar, z + 0x20), f))
    return out


def cena(gente, i):
    """({letra: ficha}, [(recurso, ficha)] dos animais mais perto deste druida que dos outros)"""
    meus = {n[3]: f for _, n, _, _, f in gente if re.fullmatch(rf"uvz[abc]{i:02}", n)}
    donos = {int(n[4:]): (x, y) for _, n, x, y, _ in gente if re.fullmatch(r"uvza\d\d", n)}
    longe = lambda k, x, y: max(abs(donos[k][0] - x), abs(donos[k][1] - y))  # noqa: E731
    bichos = [(r, f) for r, n, x, y, f in gente if not n.startswith("uvz") and f[0x271] == ANIMAL and donos and min(donos, key=lambda k: longe(k, x, y)) == i and longe(i, x, y) <= ALCANCE]
    return meus, bichos


def do_poder(f, op, familia):
    return [e for e in t.efeitos(f) if e[0] == op and e[5].startswith(familia)]


def maximo(f):
    """a vida maxima, com a temporaria (18 com prazo), que a ficha guarda fora do campo"""
    return struct.unpack_from("<h", f, 0x26)[0] + sum(e[1] for e in t.efeitos(f) if e[0] == 18 and e[3] != 9)


def julgar_chamado(nome, spl, nivel, cenas):
    """([erros], [sem prova], o que se viu). cenas = [({letra: ficha}, [(recurso, ficha)])] dos quatro saves"""
    familia, erros, viu = spl[:6].upper(), [], []
    if len(cenas) < 4:
        return [f"{len(cenas)} saves de 4: o jogo caiu ou parou"], [], ""
    if not all(b for _, b in cenas):
        return [], [f"animais por save: {[len(b) for _, b in cenas]}"], ""
    if any("a" not in g or "b" not in g for g, _ in cenas):
        return [], ["o druida ou o aliado sumiu"], ""
    for k, (g, bichos) in enumerate(cenas):
        if not do_poder(g["a"], 272, familia):
            erros.append(f"save {k + 1}: o druida sem a aura (272)")
        if nome.startswith("Invocador"):  # a vida a mais e para sempre: entra no maximo da ficha e nao aparece como efeito. A base e o save 1, antes da primeira onda
            if any(do_poder(f, 328, familia) for _, f in cenas[0][1]):
                return erros, ["a onda chegou antes do save 1: sem a vida de base"], ""
            if k:
                antes, agora = (sorted((r, f[0x234], maximo(f)) for r, f in c[1]) for c in (cenas[0], cenas[k]))
                if [x[:2] for x in antes] != [x[:2] for x in agora]:
                    return erros, ["morreu ou chegou animal no meio"], ""
                for (r, n, v0), (_, _, v1) in zip(antes, agora):
                    if v1 - v0 != 2 * n:
                        erros.append(f"save {k + 1}: {r} de nivel {n} foi de {v0} a {v1} de vida maxima, esperava +{2 * n}")
                for q, f in g.items():
                    if maximo(f) != maximo(cenas[0][0].get(q, f)):
                        erros.append(f"save {k + 1}: {q} nao foi chamado e ganhou vida")
        else:
            for r, f in [("druida", g["a"]), ("aliado", g["b"]), *bichos]:
                v = [e[1] for e in do_poder(f, 18, familia)]
                if v != [5 + nivel]:
                    erros.append(f"save {k + 1}: {r} com {v} de vida temporaria, esperava [{5 + nivel}]")
    if nome.startswith("Invocador"):
        return erros, [], "; ".join(f"{r} nivel {f[0x234]}, maximo {maximo(f)}" for r, f in cenas[-1][1])
    # a cura: do save 2 (logo depois de ferir) ao 4
    por = nivel // 2
    v = lambda k: sorted(t.vida(f) for _, f in cenas[k][1])  # noqa: E731
    cheio = lambda k: all(t.vida(f) >= maximo(f) for _, f in cenas[k][1])  # noqa: E731
    viu = f"animais {v(0)}, feridos {v(1)}, depois {v(2)} e {v(3)}; aliado {[t.vida(g['b']) for g, _ in cenas]}"
    if len({len(b) for _, b in cenas[1:]}) != 1:
        return erros, ["morreu ou chegou animal no meio"], viu
    if sum(v(1)) >= sum(v(0)):
        return erros, ["os animais nao foram feridos"], viu
    for k in (2, 3):
        for antes, agora in zip(v(k - 1), v(k)):
            ganho = agora - antes
            if not cheio(k) and (ganho < por or ganho % por):
                erros.append(f"save {k + 1}: animal foi de {antes} a {agora}, esperava ganhar de {por} em {por}")
    if sum(v(3)) <= sum(v(1)):
        erros.append("nenhum animal recuperou vida")
    if t.vida(cenas[3][0]["b"]) > t.vida(cenas[1][0]["b"]):
        erros.append("o aliado que nao foi chamado recuperou vida")
    return erros, [], viu


def julgar_quebra(pares, saves):
    """([erros], [sem prova], o que se viu). pares = [nivel ou None]; saves = [{nome: ficha}]"""
    if len(saves) < 4:
        return [f"{len(saves)} saves de 4: o jogo caiu ou parou"], [], ""
    tem = lambda g, i: any(e[5] == ESCUDO for e in t.efeitos(g[f"uvzc{i:02}"]))  # noqa: E731
    marca = lambda g, i: any(e[0] == 248 for e in t.efeitos(g[f"uvza{i:02}"]))  # noqa: E731
    conta, erros, falta = {}, [], []
    for i, n in enumerate(pares):
        a, c = f"uvza{i:02}", f"uvzc{i:02}"
        if any(x not in g for x in (a, c) for g in (saves[0], saves[-1])) or not tem(saves[0], i):
            falta.append(f"par {i}: sem a Armadura no inimigo, ou alguem sumiu")
            continue
        x = conta.setdefault(n, [0, 0])
        if n is None:  # o controle conta quem levou golpe
            bateu = t.vida(saves[-1][c]) < t.vida(saves[0][c])
        elif not marca(saves[0], i):
            erros.append(f"par {i}: o cacador nivel {n} nao ficou com o golpe marcado")
            continue
        else:
            bateu = not marca(saves[-1], i)
        x[0] += bateu
        x[1] += bateu and not tem(saves[-1], i)
    for n, (bateu, caiu) in conta.items():
        if not bateu:
            falta.append(f"nivel {n}: nenhum golpe acertou")
        elif n is None and caiu:
            erros.append(f"sem o poder a magia caiu em {caiu} de {bateu}")
        elif n == 30 and caiu != bateu:
            erros.append(f"nivel 30 contra 5 dissipou {caiu} de {bateu}, esperava todos")
        elif n == 6 and not caiu:
            (erros if bateu >= 6 else falta).append(f"nivel 6 dissipou 0 de {bateu}")
    return erros, falta, "; ".join(f"{'sem o poder' if n is None else f'nivel {n}'}: dissipou {c} de {b}" for n, (b, c) in conta.items())


def julgar_modo(familia, liga, desliga, antes, depois):
    """([erros], [sem prova], o que se viu): os efeitos da familia nos dois saves"""
    do = lambda f: sorted((e[0], e[1]) for e in t.efeitos(f) if e[5].startswith(familia) and e[0] != 321)  # noqa: E731
    a, b = do(antes), do(depois)
    erros = [] if a == sorted(liga) else [f"ligado: {a}, esperava {sorted(liga)}"]
    if b != ([] if desliga else sorted(liga)):
        erros.append(f"{'desligado' if desliga else 'sem desligar'}: {b}")
    return erros, [], f"ligado {a}, {'desligado' if desliga else 'sem desligar'} {b}"


def armas_da_ficha(f):
    """[item da ficha, sem a primeira letra: o save a troca por * quando leva a copia]"""
    o, n = struct.unpack_from("<II", f, 0x2BC)
    return [txt(f[z:z + 8])[1:] for z in range(o, o + 20 * n, 20)]


def julgar_forma(corpo, da_forma, antes, depois):
    """da_forma = {arma da familia: criatura que ela imita}"""
    achou = lambda f: sorted(c for a, c in da_forma.items() if a[1:] in armas_da_ficha(f))  # noqa: E731
    a, b = achou(antes), achou(depois)
    erros = [f"antes de mudar ja tinha {a}"] if a else []
    if b != ([corpo] if corpo else []):
        erros.append(f"forma {b}, esperava {corpo or 'nenhuma'}")
    return erros, [], f"forma {b}"


def formas(l, spls):
    """{arma: criatura do 135} das armas que estes feiticos poem na mao (111)"""
    out = {}
    for s in spls:
        b = l.ler(s, "spl")
        for _, e in t_efeitos(b):
            if struct.unpack_from("<H", e)[0] == 111:
                arma = txt(e[20:28])
                i = l.ler(arma.lower(), "itm")
                o, k, n = struct.unpack_from("<I", i, 0x6A)[0], *struct.unpack_from("<HH", i, 0x6E)
                for z in range(o + 48 * k, o + 48 * (k + n), 48):
                    if struct.unpack_from("<H", i, z)[0] == 135:
                        out[arma] = txt(i[z + 20:z + 28])
    return out


def na_area(l, j, spl):
    """o feitico que a aura lanca a cada rodada: 272 -> EFF -> feitico"""
    aura = next(e for e in j.forma(spl, 30)[2] if struct.unpack_from("<H", e)[0] == 272)
    return l.ler(aura[20:28].split(b"\0")[0].decode("latin1"), "eff")[0x30:0x38].split(b"\0")[0].decode("latin1")


def ferida(l, j, spl, quanto):
    """um feitico nosso com o projetil da aura (aliados a vista) que tira `quanto` de cada um"""
    alvo, proj = j.forma(spl, 30)[:2]
    b = bytearray(l.ler(spl, "spl")[:0x72 + 40])
    struct.pack_into("<I", b, 8, struct.unpack_from("<I", l.ler("SPPR101", "spl"), 8)[0])
    struct.pack_into("<H", b, 0x68, 1)
    struct.pack_into("<I", b, 0x6A, 0x72 + 40)
    struct.pack_into("<HH", b, 0x6E, 0, 0)
    b[0x72 + 12] = alvo
    struct.pack_into("<H", b, 0x72 + 16, 1)
    struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 0)
    struct.pack_into("<H", b, 0x72 + 0x26, proj)
    return bytes(b) + struct.pack("<HBBiiBBiBB8sIIIiI", 12, 2, 0, quanto, 0x400000, 1, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0)


def salva(k):
    return [(700, None), (900, f"uvLog('salvo{k}.')"), (1500, f"uvLog('copia{k}')")]


def fases(E, cria, passos):
    """criar todo mundo, e depois [(ms, [comandos])]; 'S1' guarda o save 1"""
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)'))]
    out += junto([E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))') for n, (x, y) in cria], 200) + [(2000, "uvLog('criados')")]
    for k, (ms, xs) in enumerate(passos):
        out += [(m, x or E("SaveGame(1)")) for m, x in salva(xs[1:])] if isinstance(xs, str) else junto([E(x) for x in xs], 100) + [(ms, f"uvLog('passo{k}')")]
    return out + [(400, "uvLog('fim')")]


def forca(quem, spl, alvo=None):
    return f'ActionOverride("{quem}",ReallyForceSpellRES("{spl}","{alvo or quem}"))'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=("chamado", "quebra", "modos"))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import classes_do_livro as cl
    import poderes_do_livro as pl
    from lojas_itens import Leitor
    l = Leitor(a.copia)
    j = t.Jogo(l)
    cs, _ = t.casos(cl, pl, l, j, {"TOTEMIC_DRUID", "WIZARD_SLAYER", "KENSAI", "MONK"})
    spl = {c["nome"]: c["spl"] for c in cs}
    opcao = {(c["nome"], c["titulo"]): c["spl"] for c in cs}
    pior = 0
    for qual in [a.qual] if a.qual else ["chamado", "quebra", "modos"]:
        if not a.so_comparar:
            molde, arq = d.mm.alvo(d.mm.gm.Leitor(a.copia), "a"), {}
            base = a.destino / f"base-{qual}"
            d.r.shutil.rmtree(a.destino / qual, ignore_errors=True)
            t.por_base(d, base)
            simples = lambda n: {"nivel": n, "morto": False, "costas": False, "longe": False, "vida": dict.fromkeys("abc", t.VIDA)}  # noqa: E731
            if qual == "chamado":
                cria, liga, chama, fere = [], [], [], []
                for i, (nome, nivel, dois) in enumerate(CENAS):
                    x, y = t.LUGARES_AREA[i]
                    for q, dx, dy in (("a", 0, 0), ("b", 55, 0)):  # sem inimigo: os animais sairiam atras dele
                        n = f"uvz{q}{i:02}"
                        arq[f"{n}.cre"] = t.ficha(d.pt, molde, n, q, {**simples(nivel)})
                        cria.append((n, (x + dx, y + dy)))
                    liga += [forca(f"uvz{q}{i:02}", spl[nome]) for q in ("ab" if dois else "a")]
                    chama.append(forca(f"uvza{i:02}", CHAMA))
                    if nome.startswith("Aura"):
                        arq[f"{FERE}{i}.spl"] = ferida(l, j, na_area(l, j, spl["Invocador poderoso"]), 5 + nivel)
                        fere.append(forca(f"uvza{i:02}", f"{FERE}{i}"))
                passos = [(4000, chama), (2000, liga), (0, "S1"), (1500, fere), (0, "S2"), (RODADA, []), (0, "S3"), (RODADA * 3 // 2, []), (0, "S4")]
            elif qual == "modos":
                cria, liga, muda = [], [], []
                for i, (nome, nivel, *_, desliga) in enumerate((*MODOS, *(("Forma do totem", 9, bicho, False) for bicho, _ in TOTENS))):
                    n = f"uvza{i:02}"
                    arq[f"{n}.cre"] = t.ficha(d.pt, molde, n, "a", simples(nivel))
                    cria.append((n, t.vaga(i)))
                    if i < len(MODOS):
                        liga.append(forca(n, opcao[nome, "Ligar"]))
                        muda += [forca(n, opcao[nome, "Desligar"])] if desliga else []
                    else:
                        bicho = TOTENS[i - len(MODOS)][0]
                        liga += [forca(n, opcao["Fala dos bichos", bicho])] if bicho else []
                        muda.append(forca(n, spl[nome]))
                passos = [(2000, liga), (0, "S1"), (3000, muda), (0, "S2"), (0, "S3"), (0, "S4")]
            else:
                cria, escudo, poder, bate = [], [], [], []
                for i, n in enumerate(PARES):
                    x, y = t.vaga(i)
                    for q, dy in (("a", 0), ("c", 45)):
                        arq[f"uvz{q}{i:02}.cre"] = t.ficha(d.pt, molde, f"uvz{q}{i:02}", q, simples(n or 6))
                        cria.append((f"uvz{q}{i:02}", (x, y + dy)))
                    escudo.append(forca(f"uvzc{i:02}", ESCUDO))
                    poder += [forca(f"uvza{i:02}", spl["Quebra-feitiço"])] if n else []
                    bate.append(f'ActionOverride("uvza{i:02}",AttackReevaluate("uvzc{i:02}",30))')
                passos = [(2000, escudo), (1500, poder), (0, "S1"), (4000, bate), (0, "S2"), (3000, []), (0, "S3"), (5000, []), (0, "S4")]
            try:
                for n, b in arq.items():
                    (a.copia / "override" / n).write_bytes(b)
                for y in d.p.rodar(a.copia, a.destino, {qual: fases(d.E, cria, passos)}, {qual: t.PASSOS}, base=base, juntos=1)[qual]:
                    if y.startswith(("ERRO", "nao")):
                        print(y)
            finally:
                for n in arq:
                    (a.copia / "override" / n).unlink(missing_ok=True)
        horas = {struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in (a.destino / qual).glob("s*/000000001-*")}  # a pasta de um save as vezes traz o anterior junto
        saves = [horas[h] for h in sorted(horas)]
        gente = [criaturas(d, s) for s in saves]
        if qual == "chamado":
            linhas = [(f"{nome} nivel {nivel}{', dois totemicos' if dois else ''} ({spl[nome]})", julgar_chamado(nome, spl[nome], nivel, [cena(g, i) for g in gente])) for i, (nome, nivel, dois) in enumerate(CENAS)]
        elif qual == "modos":
            fichas = [{n: f for _, n, _, _, f in g} for g in gente]
            armas, linhas = formas(l, [n for n in (spl["Forma do totem"] + x for x in "abcdefgh") if l.ler(n, "spl")]), []
            if sorted(armas.values()) != sorted(c for _, c in TOTENS if c):
                linhas.append(("Forma do totem, as armas", ([f"imitam {sorted(armas.values())}"], [], "")))
            for i, (titulo, julga) in enumerate([(f"{nome} nivel {nivel}{'' if desliga else ', controle'}", lambda a, b, nome=nome, liga=liga, desliga=desliga: julgar_modo(opcao[nome, "Ligar"][:6].upper(), liga, desliga, a, b)) for nome, nivel, liga, desliga in MODOS]
                                                + [(f"Forma do totem, {bicho or 'sem animal escolhido'}", lambda a, b, corpo=corpo: julgar_forma(corpo, armas, a, b)) for bicho, corpo in TOTENS]):
                n = f"uvza{i:02}"
                pronto = len(fichas) == 4 and n in fichas[0] and n in fichas[-1]
                linhas.append((titulo, julga(fichas[0][n], fichas[-1][n]) if pronto else ([f"{len(fichas)} saves de 4: o jogo caiu ou parou"] if len(fichas) < 4 else [], ["sumiu do mapa"], "")))
        else:
            linhas = [(f"Quebra-feitiço ({spl['Quebra-feitiço']})", julgar_quebra(PARES, [{n: f for _, n, _, _, f in g} for g in gente]))]
        for titulo, (erros, falta, viu) in linhas:
            print("ERRO     " if erros else "SEM PROVA" if falta else "ok       ", titulo + ":", viu, *(f"\n            {x}" for x in [*erros, *falta][:12]))
            pior = max(pior, 2 if erros else 1 if falta else 0)
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    sys.exit(main())
