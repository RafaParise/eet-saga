#!/usr/bin/env python3
"""medir_sem_armadura.py - P99: quem nao veste armadura fica pior que o guerreiro em tudo? Numa COPIA _prova-*. (univo-core, 29/12/2026)

Treze pessoas por partida, uma partida por nivel (1, 10, 20, 30; 5 e 15 com --niveis) e coluna. O jogo da o kit (AddKit) ou, em classe pura, os poderes da tabela dela.
  sem item  a melhor protecao comum que a classe pode vestir; ninguem tem magia
  com item  mais um anel de protecao para todos, e bracadeiras para quem nao veste armadura (o livro nao deixa juntar anel e armadura magica: a armadura segue comum)
Do MOTOR saem: Classe de Armadura, ataques por rodada, resistencia a corte (CheckStat) e, golpe a golpe, o bonus de acerto e o de dano ("Extra Feedback"). O dado e o da arma na mao.
Conta igual para todos: dano por rodada contra a armadura do nivel (ALVO do medir_classes.py) e quantas rodadas a vida aguenta de um inimigo do nivel (INIMIGO, regua nossa).
O alvo tem arma na mao (contra desarmado o motor da +4 a todo golpe) e a arma de quem bate nao quebra (o ferro podre do primeiro jogo): copia com a marca de magica, sem bonus.
Todos com 10 em cada atributo, vida cheia do dado. Metamorfo ja transformado. NAO conta magia lancada, controle nem poder que se liga: diz quantas magias e poderes cada um tem ao lado.
Uso: ~/.cache/eet-vaga.sh python3 medir_sem_armadura.py COPIA DESTINO [--niveis 1,10] [--colunas sem,com] [--grupo ilmater] [--so-comparar]    ~1 min por partida, duas por vez
Saida 0 = medido e ninguem pior que o guerreiro em tudo; 1 = alguem pior em tudo; 2 = falta medida
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_arma_vigiada as w
import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import fases as cena_de

ESPADA, MACA, CIMITARRA, CAJADO = "SW1H04", "BLUN04", "SW1H20", "STAF01"
# (nome, classe, kit, arma, veste armadura?, veste escudo?). O voto de Ilmater e trava do feitico, e nao marca do item: por isso escrito aqui
GENTE = (("guerreiro", 2, "", ESPADA, 1, 1), ("clerigo", 3, "", MACA, 1, 1), ("druida", 11, "", CIMITARRA, 1, 1), ("patrulheiro", 12, "", ESPADA, 1, 1), ("metamorfo", 11, "SHAPESHIFTER", "", 1, 0),
         ("monge", 20, "", "", 0, 0), ("monge da Lua Negra", 20, "DARK_MOON", "", 0, 0), ("monge da Alma do Sol", 20, "SUN_SOUL", "", 0, 0), ("monge da Velha Ordem", 20, "OLD_ORDER", "", 0, 0),
         ("monge dos Alquebrados", 20, "BROKEN_ONES", "", 0, 0), ("kensai", 2, "KENSAI", ESPADA, 1, 0), ("feiticeiro", 19, "", CAJADO, 0, 0), ("Ilmater", 3, "OHILMATER", MACA, 0, 0))
# por que o Ilmater so acerta um golpe em 26 s? Ele em tres vagas, outros deuses, e o clerigo comum com um pedaco so do kit (29/12/2026)
_C = lambda nome, kit="", veste=0: (nome, 3, kit, MACA, veste, 0)  # noqa: E731
ILMATER = (_C("Ilmater na vaga 0", "OHILMATER"), _C("clerigo vestido", veste=1), _C("clerigo sem armadura"), _C("clerigo com o voto"), _C("clerigo com as maos limpas"), _C("clerigo com os dois"), _C("Ilmater na vaga 6", "OHILMATER"),
           _C("Tyr", "OHTYR", 1), _C("Bane", "OHBANE", 1), _C("Oghma", "OHOGHMA", 1), _C("Tempus", "OHTEMPUS", 1), _C("Ilmater na vaga 11", "OHILMATER"), _C("clerigo na vaga 12"))
A_MAIS = {"clerigo com o voto": ("UVIM07A",), "clerigo com as maos limpas": ("UVIM02A",), "clerigo com os dois": ("UVIM02A", "UVIM07A")}
GRUPOS = {"p99": GENTE, "ilmater": ILMATER}
NOMES = (*w.NOMES, 1078)
NIVEIS, COLUNAS = (1, 10, 20, 30), ("sem", "com")
TODOS = (*NIVEIS, 5, 15)  # 5 e 15 so com --niveis (o P304 pede o 5); inimigo a meio caminho dos vizinhos, armadura do 1 no 5, itens do 10 no 15
INIMIGO = {1: (19, 1, 4.5), 5: (15, 1.5, 6.5), 15: (6, 2.5, 11), 10: (10, 2, 9), 20: (2, 3, 13), 30: (-5, 3, 16)}  # TAC0, ataques, dano medio
ARMADURAS = {1: ("PLAT01", "CHAN01", "LEAT04", "LEAT01"), 10: ("PLAT05", "CHAN01", "LEAT05", "LEAT04", "LEAT01")}  # da melhor para a pior; a primeira que a classe pode vestir
ESCUDOS = ("SHLD05", "SHLD03", "SHLD01")  # grande, medio, pequeno: os comuns
ANEL, BRACO = {1: None, 5: "RING06", 15: "RING06", 10: "RING06", 20: "RING07", 30: "RING07"}, {1: None, 5: "BRAC02", 15: "BRAC03", 10: "BRAC03", 20: "BRAC15", 30: "BRAC15"}
NO_CORPO, NO_ESCUDO, NAS_MAOS, NO_ANEL = 1, 2, 3, 4  # ordem dos lugares na ficha: elmo, corpo, escudo, maos, anel
FORMA = ((13, "UVSS02"), (1, "UVSS01"))
LUTA = 26000
MEIO_DA_CENA = "1155.700"
LE = (("A", "NUMBEROFATTACKS", range(11), 0), ("C", "ARMORCLASS", range(-30, 21), 40), ("R", "RESISTSLASHING", range(0, 101), 1))


def firme(b):
    """a arma com a marca de magica (0x40 em 0x18): nao quebra no meio da luta; dado, acerto e encanto ficam"""
    b = bytearray(b)
    b[0x18] |= 0x40
    return bytes(b)


FIRMES = {n: f"UVFI{i}" for i, n in enumerate((ESPADA, MACA, CIMITARRA, CAJADO))}


def no_nivel(b, nivel):
    """o feitico so com o bloco que vale no nivel, pedindo nivel 1: ApplySpellRES lanca como nivel 1, e o SPCL822 (fixa a CA do monge pelo nivel) deixava o monge puro com CA 9 ate o 30"""
    b = bytearray(b)
    o, n = struct.unpack_from("<IH", b, 0x64)
    vale = [i for i in range(n) if struct.unpack_from("<H", b, o + 40 * i + 0x10)[0] <= nivel]
    if n > 1 and vale:
        b[o:o + 40] = b[o + 40 * vale[-1]:o + 40 * vale[-1] + 40]
        struct.pack_into("<H", b, o + 0x10, 1)
        struct.pack_into("<H", b, 0x68, 1)
    return bytes(b)


def primeiro(nomes, ler, pode):
    """o primeiro item da lista que existe e a pessoa pode usar"""
    return next((n for n in nomes if n and len(b := ler(n.lower(), "itm")) >= 0x72 and pode(b)), None)


def enxoval(pessoa, nivel, coluna, ler, pode, lugares):
    """[(lugar, item)]"""
    _, _, _, arma, veste, escudo = pessoa
    tem = [(lugares["arma"], arma)] if arma else []
    corpo = primeiro(ARMADURAS[1 if nivel < 10 else 10], ler, pode) if veste else None
    if corpo:
        tem.append((lugares["corpo"], corpo))
    if escudo and (e := primeiro(ESCUDOS, ler, pode)):
        tem.append((lugares["escudo"], e))
    if coluna == "com":
        if a := primeiro((ANEL[nivel],), ler, pode):
            tem.append((lugares["anel"], a))
        if not corpo and (b := primeiro((BRACO[nivel],), ler, pode)):
            tem.append((lugares["maos"], b))
    return tem


def roteiro():
    return "".join(f"""IF
  !Global("UVN{g}XX","GLOBAL",{x + mais + 1})
  CheckStat(Myself,{x},{stat})
THEN
  RESPONSE #100
    SetGlobal("UVN{g}XX","GLOBAL",{x + mais + 1})
    Continue()
END
""" for g, stat, valores, mais in LE for x in valores)


def leitura(linhas):
    """{letra: [valor ou None]} da ultima leitura"""
    out = {}
    for x in linhas:
        if z := re.match(r"num([ACR]) (.*?) ?\.$", x):
            mais = next(k for g, _, _, k in LE if g == z[1])
            out[z[1]] = [int(float(y)) - mais - 1 if float(y) else None for y in z[2].split()]
    return out


def golpes(log):
    """{nome: [(bonus de acerto, jogada do dano, dano que saiu)]}; o acerto vem da linha antes da conta do dano"""
    acerto, dado, out = {}, {}, {}
    for x in log.splitlines():
        if z := re.search(r"UVREF REG (.*)", x):
            for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", z[1]).split("//"):
                nome, _, resto = y.strip().partition(": ")
                if resto.startswith("Roll:") and "DamageMod" in resto:
                    dado[nome] = int(re.match(r"Roll:(\d+)", resto)[1])
                elif resto.startswith("Roll:") and (k := re.search(r"\+Right:([+-]?\d+)", resto)):
                    acerto[nome] = int(k[1])
                elif (k := re.match(r"(.+?) causou (\d+) de dano", resto)) and k[1] in dado and k[1] in acerto:
                    out.setdefault(k[1], []).append((acerto[k[1]], dado.pop(k[1]), int(k[2])))
    return out


def media(b):
    """o dado medio do primeiro ataque do item, com o bonus dele (a jogada do registro ja vem com o bonus)"""
    h, = struct.unpack_from("<I", b, 0x64)
    return b[h + 0x18] * (b[h + 0x16] + 1) / 2 + struct.unpack_from("<h", b, h + 0x1A)[0]


def chance(tac0, ca):
    return min(max((21 - (tac0 - ca)) / 20, .05), .95)


def conta(nivel, tac0, vida, ca, ataques, resiste, dado, vistos, alvo):
    """(dano por rodada, rodadas que aguenta)"""
    mais = min(g[0] for g in vistos)
    fixo = min(g[2] - g[1] for g in vistos)  # o critico dobra: o menor e o golpe comum
    dpr = ataques * (dado + fixo) * chance(tac0 - mais, alvo)
    t0, n, d = INIMIGO[nivel]
    return round(dpr, 1), round(vida / (n * d * (1 - resiste / 100) * chance(t0, ca)), 1)


def dominados(linhas):
    """quem e igual ou pior que o guerreiro em todos os olhos e pior em algum. linhas = {nome: (dano, rodadas, salvaguardas (menor melhor), resistencia a magia, magias, poderes)}"""
    g = linhas.get("guerreiro")
    if not g:
        return []
    olhos = lambda x: (x[0], x[1], -x[2], *x[3:])  # noqa: E731
    return [n for n, x in linhas.items() if n != "guerreiro" and all(a <= b for a, b in zip(olhos(x), olhos(g))) and olhos(x) != olhos(g)]


def fases(E, cria, letra, nivel, poderes, gente):
    nomes = [n for n, _ in cria if n[3] == "a"]
    junto = lambda xs, ms=100: [(ms, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    kits = [f'ActionOverride("{n}",AddKit({g[2]}))' for n, g in zip(nomes, gente) if g[2]] + [f'ActionOverride("{n}",ApplySpellRES("{s}",Myself))' for n, g in zip(nomes, gente) for s in poderes.get(g[0], ())]
    forma = [f'ActionOverride("{n}",ApplySpellRES("{next(s for k, s in FORMA if nivel >= k)}",Myself))' for n, g in zip(nomes, gente) if g[2] == "SHAPESHIFTER"]
    luta = [f'ActionOverride("{n}",Attack("uv{letra}c{n[4:]}"))' for n in nomes]
    le = "".join(f"uvLog('num{g} '" + "".join(f"..Infinity_GetScriptVarInt('UVN{g}{i:02}')..' '" for i in range(len(nomes))) + "..'.') " for g, *_ in LE)
    heroi = (1500, E(f"ActionOverride(Player1,JumpToPoint([{MEIO_DA_CENA}]))"))  # longe do heroi o jogo atende menos quem nao e da equipe: a vaga 12 dava 1 golpe em 26 s (29/12/2026)
    return [*antes, heroi, *junto(kits), (3000 + 200 * max(map(len, poderes.values()), default=0), "uvLog('kits')"), *junto(forma), *junto([f'ActionOverride("{n}",SelectWeaponAbility(SLOT_WEAPON0,0))' for n, g in zip(nomes, gente) if g[3]]), (5000, "uvLog('prontos')"),
            *junto(luta), (LUTA, "uvLog('lutam')"), (100, le), (1200, E("SaveGame(1)")), (1500, "uvLog('salvo1.')"), fim]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--niveis", default=",".join(map(str, NIVEIS)))
    ap.add_argument("--colunas", default=",".join(COLUNAS))
    ap.add_argument("--grupo", choices=tuple(GRUPOS), default="p99")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    gente = GRUPOS[a.grupo]
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as rc
    import provar_talentos_dados as d
    import juiz_classes as jc
    import medir_classes as mc
    med = mc.Medidor(a.copia)
    ler = lambda n, x: med.l.ler(n, x) or b""  # noqa: E731
    kits = {r["ROWNAME"].upper(): r for r in med.tab("kitlist").values()}
    quais = [(int(n), c) for n in a.niveis.split(",") for c in a.colunas.split(",")]
    lugares = {"arma": d.pt.ARMA1, "corpo": NO_CORPO, "escudo": NO_ESCUDO, "anel": NO_ANEL, "maos": NAS_MAOS}
    mascara = lambda g: int(kits[g[2]]["UNUSABLE"], 16) & ~0x4000 if g[2] else 0  # noqa: E731
    pode = lambda g: lambda b: jc.usavel(b, jc.BIT[mc.PURAS[g[1]]], mascara(g))  # noqa: E731
    corpo = {}
    for nivel, coluna in quais:
        for g in gente:
            r = med.medir(g[2] or mc.PURAS[g[1]], g[1], kits[g[2]]["ABILITIES"].lower() if g[2] else mc.CLAB[g[1]] if g[1] != 19 else "", nivel)
            corpo[nivel, g[0]] = r
    a.destino.mkdir(parents=True, exist_ok=True)
    chave = lambda nivel, coluna: f"{'' if a.grupo == 'p99' else a.grupo + '-'}n{nivel}-{coluna}"  # noqa: E731
    letra = {q: "defghijklmno"[(TODOS.index(q[0]) * 2 + COLUNAS.index(q[1]))] for q in quais}
    if not a.so_comparar:
        molde, arq, cenas, bases = d.mm.alvo(d.mm.gm.Leitor(a.copia), "a"), {f"{y.lower()}.itm": firme(ler(x.lower(), "itm")) for x, y in FIRMES.items()}, {}, {}
        bcs = d.compilar(a.copia, roteiro)
        for i in range(len(gente)):
            b = bcs
            for g, *_ in LE:
                b = b.replace(f"UVN{g}XX".encode(), f"UVN{g}{i:02}".encode())
            arq[f"uvnp{i:02}.bcs"] = b
        for q in quais:
            (nivel, coluna), z, cria, poderes = q, letra[q], [], {}
            for i, g in enumerate(gente):
                x, y = m.LUGARES[i]
                r = corpo[nivel, g[0]]
                ficha = {**d.FICHA, 0x46: 10, 0x48: 10, 0x52: int(med.tab("thac0")[mc.PURAS[g[1]]][str(nivel)]) & 255, 0x234: nivel, 0x235: 0, 0x236: 0, **dict.fromkeys((0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E), 10), 0x239: 0, 0x271: 1, 0x272: 1, 0x273: g[1], 0x275: 1}
                itens = [(k, FIRMES.get(z_, z_)) for k, z_ in enxoval(g, nivel, coluna, ler, pode(g), lugares)]
                efs = [(233, r["estrelas"], ler(g[3].lower(), "itm")[0x31])] if g[3] else []
                f = bytearray(d.pt.bicho(molde, f"uv{z}a{i:02}", efs, ficha=ficha, itens=itens))
                f[0x248:0x250] = f"UVNP{i:02}".encode().ljust(8, b"\0")
                struct.pack_into("<II", f, 8, NOMES[i], NOMES[i])
                arq |= {f"uv{z}a{i:02}.cre": bytes(f), f"uv{z}c{i:02}.cre": d.pt.bicho(molde, f"uv{z}c{i:02}", [*d.pt.IMORTAL, (0, -30, 0)], itens=[(d.pt.ARMA1, FIRMES[ESPADA])])}
                cria += [(f"uv{z}a{i:02}", (x, y)), (f"uv{z}c{i:02}", (x, y + 45))]
                if not g[2] and g[1] != 19:
                    poderes[g[0]] = [v[3:] for n in range(1, nivel + 1) for h in med.tab(mc.CLAB[g[1]]).values() if (v := h.get(str(n), "")).upper().startswith("AP_")] + [*A_MAIS.get(g[0], ())]
            troco = {}
            for s in sorted({x.lower() for v in poderes.values() for x in v}):
                if (b := ler(s, "spl")) and (c := no_nivel(b, nivel)) != b:
                    troco[s] = f"uvn{z}{len(troco):02}"
                    arq[troco[s] + ".spl"] = c
            poderes = {n: [troco.get(x.lower(), x).upper() for x in v] for n, v in poderes.items()}
            nome = chave(*q)
            bases[nome] = a.destino / f"base-{nome}"
            t.por_base(d, bases[nome])
            cenas[nome] = fases(d.E, cria, z, nivel, poderes, gente)
        over = a.copia / "override"
        ja = [n for n in arq if (over / n).exists()]
        if ja:
            sys.exit(f"ja existe na copia: {ja[:5]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            passos = "log:UVREF.prontos espera:8 foto:luta log:UVREF.salvo1[.] saves:s1,0 log:UVREF.fim"
            for nome, linhas in d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, passos), base=bases, juntos=2, extra=rc.OUVE).items():
                (a.destino / nome / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
                print(*(f"   {nome}: {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    falta, ruins = 0, 0
    for nivel, coluna in quais:
        aqui = a.destino / chave(nivel, coluna)
        ditas = (aqui / "linhas.txt").read_text(encoding="utf-8").splitlines() if (aqui / "linhas.txt").is_file() else []
        num, vistos = leitura(ditas), golpes((aqui / "jogo.log").read_text(encoding="utf-8", errors="replace")) if (aqui / "jogo.log").is_file() else {}
        alvo, linhas = mc.referencia(nivel)[0], {}
        print(f"== nivel {nivel}, {coluna} item; inimigo TAC0 {INIMIGO[nivel][0]}, {INIMIGO[nivel][1]} ataques de {INIMIGO[nivel][2]}; armadura do alvo {alvo}")
        for i, g in enumerate(gente):
            r = corpo[nivel, g[0]]
            ca, at, rs = ((num.get(k) or [None] * len(gente))[i] for k in "CAR")
            v = vistos.get(w.nome_na_tela(a.copia, NOMES[i]), [])
            if a.grupo == "ilmater":
                print(f"   {g[0]:28} CA {ca}  ataques {m.ATAQUES.get(at)}  golpes que acertaram {len(v)}")
                falta += ca is None
                continue
            if ca is None or at is None or len(v) < 3:
                falta += 1
                print(f"SEM MEDIDA {g[0]}: CA {ca}, ataques {at}, {len(v)} golpes")
                continue
            if g[2] == "SHAPESHIFTER":
                forma = next(s for k, s in FORMA if nivel >= k)
                garra = next((x[4] for x in mc.efeitos_spl(ler(forma.lower(), "spl"), nivel) if x[0] == 111), "")
                dado = media(ler(garra, "itm")) if garra else 0
            else:
                dado = media(ler(g[3].lower(), "itm")) if g[3] else med.punho(nivel)[1]
            dpr, dura = conta(nivel, int(med.tab("thac0")[mc.PURAS[g[1]]][str(nivel)]), r["vida"], ca, m.ATAQUES[at], rs or 0, dado, v, alvo)
            linhas[g[0]] = (dpr, dura, r["prot"], r["rm"], r["magias"], r["usos"])
            print(f"{g[0]:22} CA {ca:4}  ataques {m.ATAQUES[at]:3}  vida {r['vida']:3}  dano/rodada {dpr:5}  aguenta {dura:6} rodadas | protecoes {r['prot']:5}  resistencia a magia {r['rm']:3}  magias {r['magias']:3}  poderes {r['usos']:2} | "
                  f"golpe: +{min(x[0] for x in v)} acerto, dado {dado} mais {min(x[2] - x[1] for x in v)}, {len(v)} golpes; veste {' '.join(x for _, x in enxoval(g, nivel, coluna, ler, pode(g), lugares)) or 'nada'}")
        pior = dominados(linhas)
        ruins += len(pior)
        print("PIOR QUE O GUERREIRO EM TUDO:", ", ".join(pior) or "ninguem")
    return 2 if falta else 1 if ruins else 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
