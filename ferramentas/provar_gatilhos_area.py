#!/usr/bin/env python3
"""provar_gatilhos_area.py - P169, numa COPIA: vai a cada area, liga as variaveis que o gatilho de historia espera e ve se ELE dispara

Entram os gatilhos que `gatilhos_chefes.py` acha em roteiro de area e que so dependem de variavel e de morte (a morte entra pela variavel que o motor liga quando alguem morre, SPRITE_IS_DEAD).
Na copia, cada um desses blocos ganha UMA acao a mais no comeco da resposta: ligar a variavel UVG<numero>, so dele. Condicao, ordem dos blocos e o resto da resposta ficam como no jogo.
Disparou = a variavel dele ligou (lida em jogo e no save do fim). Os roteiros voltam ao que eram no fim, mesmo com erro.
Quem nao dispara na partida de varios e repetido SOZINHO: outro gatilho da mesma area pode ter levado a equipe embora. Quem nem foi lido (a cena de outro parou a prova) volta em lote.
Uso: python3 provar_gatilhos_area.py COPIA DESTINO [--so AR2300,ID1100] [--por-partida 9]    (~4 min por partida; quem ja tem resultado em DESTINO/resultado.json nao repete)
     python3 provar_gatilhos_area.py COPIA DESTINO --md docs/GATILHOS.md    so escreve o documento, com o resultado que ja ha em DESTINO
     python3 provar_gatilhos_area.py COPIA --plano    so le: diz o que da para disparar e o que nao da, com o motivo
Saida 0 = todos os que dao dispararam; 1 = algum nao disparou nem sozinho, ou condicao impossivel; 2 = sem prova
"""
import argparse
import collections
import json
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatilhos_chefes as gc  # noqa: E402
import historia_intacta as h  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
import provar_gatilhos_iwd as iw  # noqa: E402
import provar_volta as v  # noqa: E402

LONGE = 2 ** 30
CONHECIDOS = Path(__file__).resolve().parent.parent / "docs/gatilhos-conhecidos.json"
E = p.r.eval_
NADA = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
BLOCO = re.compile(rb"CR\s+CO\s.*?CO\s+RS\s.*?RS\s+CR", re.S)  # o mesmo molde do historia_intacta.bcs: a conta dos blocos tem de bater
# o que em jogo ja aconteceu quando a condicao vale, pela variavel que o gatilho espera. bd7100 (27/12): sem isto o bloco "capitulo < 9" subia o capitulo a cada giro e tomava a vez do ataque
JA_FOI = {"BD_FISTS_ATTACK": {("CHAPTER", "GLOBAL"): 9, ("BD_PLOT", "GLOBAL"): 200}}
FIM_DE_JOGO = {"endcredits", "movetocampaign"}
# (nome do gatilho) -> valores que o fazem verdadeiro e falso, dado o numero do roteiro
SERVE = {"global": lambda v, n: v == n, "globalgt": lambda v, n: v > n, "globallt": lambda v, n: v < n,
         "globaltimerexpired": lambda v, n: 0 < v < 100, "globaltimernotexpired": lambda v, n: v >= LONGE}


def valor(conds):
    """o valor que satisfaz todas as condicoes [(negada, gatilho, numero)] da mesma variavel; None = impossivel"""
    tenta = sorted({x for _, _, n in conds for x in (n - 1, n, n + 1)} | {0, 1, LONGE}, key=lambda x: (x < 0, abs(x)))
    return next((v for v in tenta if all(SERVE[g](v, n) != nao for nao, g, n in conds)), None)


def condicoes(g, area):
    """({(variavel, escopo): [(negada, conta, numero)]}, motivo de nao dar)"""
    conds = collections.defaultdict(list)
    for x in g["vars"]:
        m = re.fullmatch(r"(!?)(\w+)\((.*),([^,]*),(-?\d+)\)", x)
        if not m or m[2] not in SERVE:
            return {}, f"compara de um jeito que variavel solta nao resolve: {x}"
        escopo = area.upper() if m[4].upper() == "MYAREA" else m[4].upper()
        if escopo not in ("GLOBAL", area.upper()):
            return {}, f"a variavel {m[3]} mora em {m[4]}, fora do alcance do console"
        conds[m[3].upper(), escopo].append((m[1] == "!", m[2], int(m[5])))
    for q, conta in zip(g["mortes"], g.get("quantas") or [None] * len(g["mortes"])):
        if q == gc.PROPRIO:
            return {}, "roteiro de criatura"
        conds[f"SPRITE_IS_DEAD{q.lstrip('!')}".upper(), "GLOBAL"].append((q.startswith("!"), *(conta if conta and conta[0] in SERVE else ("globalgt", 0))))
    return conds, ""


def preparo(g, area):
    """({(variavel, escopo): valor}, motivo de nao dar)"""
    conds, motivo = condicoes(g, area)
    if motivo:
        return {}, motivo
    out = {k: valor(c) for k, c in conds.items()}
    ruim = [k[0] for k, v in out.items() if v is None]
    return (out, f"IMPOSSIVEL: as condicoes sobre {', '.join(ruim)} se contradizem") if ruim else (out, "")


def calar(irmaos, g, prep, area):
    """{(variavel, escopo): valor} que tira a vez dos blocos ANTERIORES do mesmo roteiro que o preparo deste tambem satisfaz (variavel que ninguem pos vale 0)"""
    out = {}
    for y in irmaos:
        if y["bloco"] >= g["bloco"] or set(y["outras"]) - {"true"}:
            continue
        conds, motivo = condicoes(y, area)
        vale = lambda k, cs: all(SERVE[c]({**prep, **out}.get(k, 0), n) != nao for nao, c, n in cs)  # noqa: E731
        if motivo or not all(vale(k, cs) for k, cs in conds.items()):
            continue
        for k, cs in conds.items():
            livre = [v for v in (1, 0, 2, -1) if not all(SERVE[c](v, n) != nao for nao, c, n in cs)]
            if livre and k not in prep and k not in out and "CHAPTER" not in k[0]:  # o capitulo muda o jogo inteiro: nunca serve para calar
                out[k] = livre[0]
                break
    return out


def filmes(bcs, area, menos=-1):
    """{(variavel, escopo): 1} dos blocos que so tocam um filme na primeira entrada (id9100#3, HOWSEER): o filme para o relogio da prova, e em jogo quem chega ao gatilho ja o viu. menos: o bloco que se prova"""
    out = {}
    for k, b in enumerate(BLOCO.findall(bcs)):
        pede = re.findall(rb"(?m)^(\d+) (-?\d+) (\d+) \d+ -?\d+ (?:\[[^\]]*\] )?\"([^\"]*)\" \"[^\"]*\" OB", re.split(rb"(?m)^RS\r?$", b, maxsplit=1)[0])  # RS sozinho na linha: CRUSADERS e PERSON tambem tem as letras
        if k == menos or len(pede) != 1 or not re.search(rb"(?m)^(?:\d+)?AC\r?\n167OB", b):
            continue
        num, valor_, nao, nome = pede[0]
        if (num, valor_, nao) == (b"16399", b"0", b"0") and len(nome) > 6:
            onde, var = nome[:6].decode().upper(), nome[6:].decode().upper()
            out[var, area.upper() if onde == "MYAREA" else onde] = 1
    return out


def sinal(resp, prep, area):
    """(variavel, escopo, valor) que a resposta muda e que serve de prova; None = so a cena"""
    for _, acoes in resp:
        for x in acoes:
            m = re.match(r'30OB .*OB (-?\d+) .*?"([^"]*)"', x)
            if m and len(m[2]) > 6:
                k = m[2][6:].upper(), {"MYAREA": area.upper()}.get(m[2][:6].upper(), m[2][:6].upper())
                if k[1] in ("GLOBAL", area.upper()) and prep.get(k, 0) != int(m[1]):
                    return *k, int(m[1])
    return None


def planejar(l, gat, dono):
    """[{id, area, prep, sinal, motivo}] de cada gatilho de roteiro de area"""
    out, blocos, irmaos = [], {}, collections.defaultdict(list)
    for g in gat:
        irmaos[g["roteiro"]].append(g)
    for g in gat:
        if g["roteiro"] not in dono:
            continue
        area = sorted(dono[g["roteiro"]])[0]
        prep, motivo = preparo(g, area)
        outras = set(g["outras"]) - {"true"}
        if outras and not motivo.startswith("IMPOSSIVEL"):
            motivo = "depende de " + ", ".join(sorted(outras))
        if g["roteiro"] not in blocos:
            blocos[g["roteiro"]] = h.bcs(l.ler(g["roteiro"], "bcs"))
        visto = {k: x for k, x in filmes(l.ler(g["roteiro"], "bcs"), area, g["bloco"]).items() if k not in prep}
        out.append({"id": f"{g['roteiro']}#{g['bloco']}", "area": area, "jogo": g["jogo"], "faz": g["faz"], "prep": prep, "motivo": motivo, "antes": {} if motivo else {**visto, **calar(irmaos[g["roteiro"]], g, prep, area), **{k: v for (nome, _) in prep for k, v in JA_FOI.get(nome, {}).items() if k not in prep}},
                    "sinal": sinal(blocos[g["roteiro"]][g["bloco"]][1], prep, area), "cena": any(n in gc.CENA for n, _ in g["faz"])})
    return out


def marcar(bcs, quais):
    """o roteiro com `SetGlobal("UVG<n>","GLOBAL",1)` na frente de cada resposta dos blocos de {bloco: n}"""
    pos = -1

    def troca(m):
        nonlocal pos
        pos += 1
        if pos not in quais:
            return m[0]
        acao = f'AC\n30OB\n{NADA}OB\n{NADA}OB\n{NADA}1 0 0 0 0"GLOBALUVG{quais[pos]}" "" AC\n'.encode()
        novo, n = re.subn(rb"(?m)^(RE\r?\n\d+)(?=AC)", lambda r: r[1] + acao, m[0])
        assert n, f"bloco {pos} sem resposta"
        return novo
    novo = BLOCO.sub(troca, bcs)
    assert not set(quais) - set(range(pos + 1)), f"bloco que nao existe: {sorted(quais)}, ha {pos + 1}"
    return novo


def com_variaveis(are, vs):
    """a area ja com as variaveis dela ligadas, {nome: valor}, como fica depois da primeira visita: por SetGlobal so pega com a area aberta, e ai a cena da chegada ja comecou (oh8000#29, 26/12)"""
    if are[:8] != b"AREAV1.0":
        raise ValueError("nao e uma area")
    o, n = struct.unpack_from("<II", are, 0x88)
    velhas = [are[o + 84 * i:o + 84 * i + 84] for i in range(n)]
    fica = [q for q in velhas if q[:32].split(b"\0")[0].decode("latin-1").upper() not in {k.upper() for k in vs}]
    novas = [struct.pack("<32s8xi40x", k.upper().encode(), x) for k, x in vs.items()]
    out = bytearray(are)
    struct.pack_into("<II", out, 0x88, len(are), len(fica) + len(novas))
    return bytes(out) + b"".join(fica + novas)


def fases(lote):
    """lote = [gatilho com "n"]. Cada um: por as variaveis, ir a area, por de novo, dar tempo ao roteiro e ler a marca.
    As globais vao tambem ANTES de entrar: ha area que devolve a equipe, abre conversa ou cena logo na chegada (id9707, id9712, id9713, id9100, 26/12), e a variavel chegava tarde, como nunca chega em jogo.
    Ja dentro da area so repoe as variaveis de quem ainda nao disparou: zerar a trava de uma cena que ja corre faz a cena rodar duas vezes, e a 2a derrubou o jogo (ar3000, Odren ja tinha saido, 27/12).
    O protagonista nao morre: em id9603 e iw6400 ele morria ao chegar, e o gatilho constava como calado (26/12)"""
    out = [(500, "uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)')"), *iw.IMORTAL]
    for x in lote:
        a = x["area"].upper()
        poe, antes = (" ".join(E(f'SetGlobal("{k}","{onde}",{val})') for (k, onde), val in x.get(q, {}).items()) for q in ("prep", "antes"))
        cedo = " ".join(E(f'SetGlobal("{k}","GLOBAL",{val})') for (k, onde), val in x["prep"].items() if onde.upper() == "GLOBAL")
        if antes or cedo:
            out += [(500, f"{antes} {cedo}".strip())]
        out += [(9000, f"{E('EndCutSceneMode()')} uvC:MoveToArea('{a}')"), (6000, f"if uvLe('UVG{x['n']}') ~= 1 then {poe} end"), (300, f"uvLog('gat {x['n']} ' .. uvLe('UVG{x['n']}'))")]
    return [(ms, "uvSolta() " + y) for ms, y in out] + [(1500, E("EndCutSceneMode()")), (5000, E(f'SetGlobal("{pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)")), (300, "uvLog('fim')")]


def passos(lote):
    return "".join(f"log:UVREF.gat.{x['n']}[^0-9] " * 3 for x in lote) + "log:UVREF.fim saves:s,1"


def ler_marcas(pasta):
    """{n: disparou} do que a partida chegou a ler; o save do fim confirma, e pega a cena que ainda corria na hora da leitura"""
    out = {}
    for x in pe.linhas_de(pasta):
        if m := re.match(r"gat (\d+) (\S+)", x):
            out[int(m[1])] = out.get(int(m[1]), False) or m[2] in ("1", "1.0")
    log = pasta / "jogo.log"  # o motor escreve cada variavel que liga: vale tambem quando a cena que o gatilho abriu para o relogio da prova e a leitura nao vem
    out |= {int(n): True for n in re.findall(r"m_sGlobalName=UVG(\d+),m_nValue=1\b", log.read_text(errors="replace") if log.exists() else "")}
    s = pe.do_bloco(pasta / "s", 1)
    if s:
        g = v.gam_de(s).read_bytes()
        o, n = struct.unpack_from("<II", g, 0x38)
        for i in range(n):
            r = g[o + 84 * i:o + 84 * i + 84]
            if (m := re.match(rb"(?i)UVG(\d+)\0", r)) and struct.unpack_from("<i", r, 0x28)[0] and int(m[1]) in out:
                out[int(m[1])] = True
    return out


def do_lote(marcas, lote):
    """o roteiro leva a marca de todos os gatilhos dele, tambem dos que estao em outro lote: so os deste contam"""
    return {x["n"]: marcas[x["n"]] for x in lote if x["n"] in marcas}


def dividir(da, quantos):
    """lotes de ate `quantos`, sem separar a area a toa; o que acaba o jogo vai sozinho"""
    lotes, solto = [], [x for x in da if any(n in FIM_DE_JOGO for n, _ in x["faz"])]
    for x in da:
        if x in solto:
            continue
        if not lotes or len(lotes[-1]) >= quantos:
            lotes.append([])
        lotes[-1].append(x)
    return lotes + [[x] for x in solto]


def rodadas(falta, quantos, joga):
    """joga(lote, nome) -> {n: disparou}. Quem nao foi lido (a cena de outro parou o relogio da prova) volta em lote;
    sozinho joga so quem foi lido e nao disparou, ou quem abre um lote em que ninguem foi lido"""
    so, k = [], 0
    while falta:
        volta = []
        for lote in dividir(falta, quantos):
            m = joga(lote, f"lote{k}")
            k += 1
            so += [x for x in lote if m.get(x["n"]) is False]
            resto = [x for x in lote if x["n"] not in m]
            if resto and not m:
                so.append(resto.pop(0))
            volta += resto
        falta = volta
    for x in so:
        joga([x], f"so-{x['id'].replace('#', '-')}")


def disparar(l, copia, destino, da, base, por_partida):
    """{id: "disparou" | "nao disparou" | "sem prova"}; grava a cada partida em destino/resultado.json, para a rodada interrompida continuar"""
    guarda = destino / "resultado.json"
    destino.mkdir(parents=True, exist_ok=True)
    feito = json.loads(guarda.read_text(encoding="utf-8")) if guarda.exists() else {}
    for n, x in enumerate(da):
        x["n"] = n
    por_rot = collections.defaultdict(dict)
    for x in da:
        rot, b = x["id"].split("#")
        por_rot[rot][int(b)] = x["n"]

    def por(arq, dados):
        tmp = arq.with_name(arq.name + ".uv")
        tmp.write_bytes(dados)
        os.replace(tmp, arq)  # arquivo novo: a copia pode dividir o disco com o jogo

    def joga(lote, nome):
        antes = {}
        try:
            for rot in {x["id"].split("#")[0] for x in lote}:
                arq = l.over.get(f"{rot}.bcs") or copia / "override" / f"{rot}.bcs"
                antes[arq] = arq.read_bytes() if arq.exists() else None
                por(arq, marcar(l.ler(rot, "bcs"), por_rot[rot]))
            for area in {x["area"].lower() for x in lote}:
                if vs := {k: v for x in lote for (k, onde), v in x.get("antes", {}).items() if onde.lower() == area == x["area"].lower()}:
                    arq = l.over.get(f"{area}.are") or copia / "override" / f"{area}.are"
                    antes[arq] = arq.read_bytes() if arq.exists() else None
                    por(arq, com_variaveis(l.ler(area, "are"), vs))
            try:
                r = p.rodar(copia, destino, {nome: fases(lote)}, {nome: passos(lote)}, base=base, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=pe.AJUDA, prazo=700)
                erros = [y for y in r[nome] if y.startswith("ERRO")]
            except p.subprocess.TimeoutExpired:
                erros = ["passou do prazo da partida"]
        finally:
            for arq, d in antes.items():
                por(arq, d) if d is not None else arq.unlink(missing_ok=True)
        m = do_lote(ler_marcas(destino / nome), lote)
        print(f"{nome}: {sum(m.values())} de {len(lote)} dispararam, {len(lote) - len(m)} sem leitura" + "".join(f"; {y[:120]}" for y in erros), flush=True)
        return m

    falta = [x for x in da if feito.get(x["id"]) not in ("disparou", "nao disparou")]

    def anota(lote, nome):
        m = joga(lote, nome)
        if nome.startswith("so-"):
            x = lote[0]
            feito[x["id"]] = "sem prova" if x["n"] not in m else "disparou" if m[x["n"]] else "nao disparou"
        feito.update({x["id"]: "disparou" for x in lote if m.get(x["n"])})
        guarda.write_text(json.dumps(feito, indent=1), encoding="utf-8")
        return m
    rodadas(falta, por_partida, anota)
    return feito


def situacao(g, plano, feito, chama):
    """(prova, motivo) de um gatilho de historia; prova: "disparou", "nao disparou", "sem prova" ou "" (nao entra no disparo por variavel, e o motivo diz por que)"""
    x = plano.get(f"{g['roteiro']}#{g['bloco']}")
    if x:
        return ("", x["motivo"]) if x["motivo"] else (feito.get(x["id"], "sem prova"), "")
    if g["roteiro"] in chama:
        quem = sorted(chama[g["roteiro"]])
        ok = [q for q in quem if feito.get(q) == "disparou"]
        return "", f"passo de cena; quem a comeca: {', '.join(quem[:3])}" + (" (disparou em jogo)" if ok else "")
    outras = {q.lstrip("!") for q in g["outras"]}
    if outras & {"walkedtotrigger", "entered", "clicked", "opened"}:
        return "", "depende do jogador: pisar, clicar ou abrir"
    if gc.PROPRIO in g["mortes"]:
        return "", "dispara na morte do dono do roteiro"
    return "", "roteiro de criatura ou do jogo todo, fora do disparo por area"


def documento(gat, plano, feito, conhecidos):
    plano = {x["id"]: x for x in plano}
    chama = collections.defaultdict(set)
    for g in gat:
        for n, alvo in g["faz"]:
            if n in gc.CENA and alvo:
                chama[alvo].add(f"{g['roteiro']}#{g['bloco']}")
    linhas = [(g, *situacao(g, plano, feito, chama)) for g in gat]
    c = collections.Counter(p or "fora do disparo por variavel" for _, p, _ in linhas)
    out = ["# Gatilhos de historia da saga (P169)", "", "Gerado por `ferramentas/provar_gatilhos_area.py COPIA DESTINO --md docs/GATILHOS.md`. Nao editar a mao.", "",
           f"{len(gat)} blocos de roteiro que movem a historia (cena, capitulo, tela de texto, fim de campanha). Em jogo: " + ", ".join(f"{n} {k}" for k, n in c.most_common()) + ".", "",
           "\"Disparou\" = o jogo aberto, as variaveis da condicao postas, e o proprio bloco marcou que rodou. Nao prova que a cena inteira termina bem.", "",
           "## Defeitos conhecidos por relato publico", "", "| Relato | Jogo | Situacao | Prova |", "|---|---|---|---|"]
    out += [f"| {x['relato']} | {x['jogo']} | {x['situacao']} | {x['prova']} |" for x in conhecidos]
    for jogo in sorted({g["jogo"] for g in gat}):
        z = [x for x in linhas if x[0]["jogo"] == jogo]
        out += ["", f"## {jogo} ({len(z)})", "", "| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |", "|---|---|---|---|---|"]
        for g, prova, motivo in z:
            espera = "; ".join([f"morte de {q}" if not q.startswith("!") else f"{q[1:]} vivo" for q in g["mortes"]] + g["vars"] + sorted(set(g["outras"]) - {"true"}))
            out.append(f"| {g['roteiro']}#{g['bloco']} | {espera[:160].replace('|', '/') or 'nada'} | {'; '.join(f'{n} {a}'.strip() for n, a in g['faz'])} | {prova or '-'} | {motivo} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path, nargs="?")
    a.add_argument("--so", type=lambda s: s.lower().split(","))
    a.add_argument("--plano", action="store_true")
    a.add_argument("--md", type=Path)
    a.add_argument("--por-partida", type=int, default=9)
    a.add_argument("--base", type=Path, default=can.BASE)
    a = a.parse_args(argv)
    l, gat, _, _, _, dono, _, usa = gc.levantar(a.copia)
    gc.dar_jogo(gat, dono, usa, {}, {})
    plano = [x for x in planejar(l, gat, dono) if not a.so or x["area"] in a.so]
    da = [x for x in plano if not x["motivo"]]
    print(f"{len(plano)} gatilhos em roteiro de area; {len(da)} da para disparar por variavel ({sum(bool(x['sinal']) for x in da)} com variavel de prova), em {len({x['area'] for x in da})} areas")
    for m, n in collections.Counter(re.sub(r":.*|a variavel \S+", "", x["motivo"]) for x in plano if x["motivo"]).most_common():
        print(f"  {n:3} {m.strip()}")
    for x in plano:
        if x["motivo"].startswith("IMPOSSIVEL"):
            print("  ", x["id"], x["motivo"], x["faz"])
    if a.plano:
        return 0
    if a.md:
        guarda = a.destino / "resultado.json"
        a.md.write_text(documento(gat, planejar(l, gat, dono), json.loads(guarda.read_text(encoding="utf-8")) if guarda.exists() else {}, json.loads(CONHECIDOS.read_text(encoding="utf-8"))), encoding="utf-8")
        print(f"escrito {a.md}")
        return 0
    if not a.destino or not a.copia.resolve().name.startswith("_prova"):
        sys.exit("falta o DESTINO, ou a pasta nao e uma copia _prova-*")
    feito = disparar(l, a.copia.resolve(), a.destino, da, a.base, a.por_partida)
    c = collections.Counter(feito.get(x["id"], "sem prova") for x in da)
    for x in da:
        if feito.get(x["id"]) != "disparou":
            print(f"  {x['id']} ({x['jogo']}): {feito.get(x['id'], 'sem prova')}; faz {x['faz']}, com {x['prep']}")
    impossivel = sum(x["motivo"].startswith("IMPOSSIVEL") for x in plano)
    print(f"{len(da)} gatilhos: {dict(c)}; {impossivel} com condicao impossivel")
    return 1 if c["nao disparou"] or impossivel else 2 if c["sem prova"] else 0


if __name__ == "__main__":
    sys.exit(main())
