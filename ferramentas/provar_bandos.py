#!/usr/bin/env python3
"""provar_bandos.py - P239 e P240, numa COPIA: os bandos do encontros_montar.py saem um por vez, no tamanho da conta, e o conjurador lanca magia?

  python3 provar_bandos.py COPIA DESTINO --montado PASTA [--areas BG2800,BG2700] [--casos 6n1,6n3] [--entradas 3] [--so-comparar]     ~9 min por area e caso

PASTA e a saida do `encontros_montar.py montar COPIA PASTA` (nao precisa estar no override: a prova poe e tira). Cada ponto ganha colunas so dele no spawngrp.2da, iguais as dos bandos, com
fichas de nome UBppbl (ponto, bando, lugar na fila): o save conta de onde veio cada criatura. A equipe para fora da vista de cada ponto e depois passa perto de todos, sem brigar nem morrer.
Conta do motor (docs/ENCONTROS-FORMULA.md): comeca no Difficulty, soma o poder de cada um, e quem faz a conta chegar a verba ainda nasce. A menos que a conta so se anota: quem cairia a vista e descartado.
Lancou magia = ha magia gasta na memoria dela no save do fim.
Saida 0 = um bando por ponto, ninguem alem da conta, bandos variados e todo tipo de conjurador que nasceu lancou; 1 = nao; 2 = sem prova.
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_encontros as e  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

e.XP.setdefault(3, 4000)
CONJURA = {"uvencbc": "acolita", "uvencbm": "maga", "uvencem": "mago dos mortos", "uvencks": "xama kobold"}


class Montado:
    """le primeiro da pasta montada, depois da copia"""
    def __init__(self, pasta, copia):
        self.novos, self.l = {x.name.lower(): x for x in pasta.iterdir()}, Leitor(copia)

    def ler(self, nome, ext):
        x = self.novos.get(f"{nome}.{ext}".lower())
        return x.read_bytes() if x else self.l.ler(nome, ext)


def grupos(texto):
    """{nome: (difficulty, [fichas])}"""
    ls = [x.split() for x in texto.splitlines()[2:] if x.strip()]
    lin = {x[0].lower(): x[1:] for x in ls[1:]}
    out = {}
    for k, nome in enumerate(ls[0]):
        fila = []
        for r in range(1, len(ls)):
            c = lin.get(str(r), [])[k:k + 1]
            if not c or c[0] == "*":
                break
            fila.append(c[0].lower())
        out[nome.lower()] = (int(lin["difficulty"][k]), fila)
    return out


def com_colunas(texto, novas):
    """o spawngrp.2da com mais colunas: {nome: (difficulty, [fichas])}"""
    ls = texto.splitlines()
    out = [*ls[:2], ls[2] + "".join(f" {n}" for n in novas)]
    for x in ls[3:]:
        if x.strip():
            r = x.split()[0]
            out.append(x + "".join(f" {d}" if r.lower() == "difficulty" else f" {f[int(r) - 1] if int(r) <= len(f) else '*'}" for d, f in novas.values()))
    return "\n".join(out) + "\n"


def quantos(dif, poderes, verba):
    conta = dif
    for n, x in enumerate(poderes, 1):
        conta += x
        if conta >= verba:
            return n
    return len(poderes)


def poder(b):
    return struct.unpack_from("<I", b, 0x18)[0]


def clone(d, m, gs):
    """(area, {ficha: conteudo}, {coluna: (difficulty, fichas)})"""
    a, fichas, colunas = bytearray(d), {}, {}
    for k, t in enumerate(e.pontos(d)):
        struct.pack_into("<H", a, t["z"] + 0x78, 1)
        for j, c in enumerate(t["quem"]):
            fila = gs[c][1] if c in gs else [c]
            nomes = [f"ub{k:02d}{j}{i}" for i in range(len(fila))]
            for n, x in zip(nomes, fila):
                f = bytearray(m.ler(x, "cre"))
                f[0x280:0x2A0] = n.upper().encode().ljust(32, b"\0")
                fichas[n + ".cre"] = bytes(f)
            novo = nomes[0]
            if c in gs:
                novo = f"rdu{k:02d}{j}"  # o motor so reconhece grupo pelo RD no comeco do nome
                colunas[novo] = (gs[c][0], nomes)
            z = t["z"] + 0x24 + 8 * j
            a[z:z + 8] = novo.upper().encode().ljust(8, b"\0")
    return bytes(a), fichas, colunas


def longe_de(t, tam, passos):
    """o lugar a tantos passos do ponto, para o lado do meio da area"""
    dx, dy = tam[0] / 2 - t["x"], tam[1] / 2 - t["y"]
    r = passos / max(1, (dx * dx + dy * dy * 16 / 9) ** .5)
    return round(t["x"] + dx * r), round(t["y"] + dy * r)


def fases(pts, tam, areas):
    pula = lambda x, y: " ".join(e.E(f"ActionOverride(Player{i},JumpToPoint([{round(x)}.{round(y)}]))") for i in range(1, 7))  # noqa: E731
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    for i, a in enumerate(areas):
        if i == len(areas) // 2:
            fs += [(4000, e.E("AdvanceTime(4200)"))]
        x, y = longe_de(pts[0], tam, e.LONGE)
        # um por um: com o MoveToArea do console a BG4900 perdeu a segunda troca de area com 3 e com 6 pessoas (a OH3000 nao, 30/12); assim as duas trocam
        fs += [(9000, " ".join(e.E(f'ActionOverride(Player{i},LeaveAreaLUA("{a}","",[{x}.{y}],0))') for i in range(1, 7)))]
        for longe, ms in ((e.LONGE, 4000), (220, 9000)):  # fora da vista, para nascerem; perto, para o conjurador ver a equipe
            for t in pts:
                fs += [(ms, pula(*longe_de(t, tam, longe)))]
        fs += [(500, f"uvLog('visto {a}') uvLog('estava em ' .. tostring(currentAreaResref))")]
    return [(ms, pe.SOLTA + x) for ms, x in [*fs, (5000, e.E("SaveGame(1)")), (500, "uvLog('fim')")]]


def sem_rd(gs, listas):
    """[grupo] citado numa lista que o motor procuraria como ficha: so nome comecado por RD vai ao spawngrp.2da (lido no executavel, 26/12)"""
    return sorted({c for quem in listas for c in quem if c in gs and not c.startswith("rd")})


def gastou(cre):
    o, n = struct.unpack_from("<II", cre, 0x2B0)
    return any(cre[z] and not struct.unpack_from("<H", cre, z + 8)[0] & 1 for z in range(o, o + 12 * n, 12))


def ler(save):
    """{area: [(ponto, bando, lugar na fila, gastou magia?, experiencia)]}"""
    out = {}
    for nome, a in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items():
        if re.fullmatch(r"UVB\d\.ARE", nome):
            o, n = struct.unpack_from("<IH", a, 0x54)
            out[nome[:4]] = []
            for z in range(o, o + 272 * n, 272):
                co, ct = struct.unpack_from("<II", a, z + 0x88)
                if ct and (m := re.fullmatch(r"UB(\d\d)(\d)(\d)", e.res(a[co + 0x280:co + 0x2A0]).upper())):
                    out[nome[:4]].append((int(m[1]), int(m[2]), int(m[3]), gastou(a[co:co + ct]), struct.unpack_from("<I", a, co + 0x14)[0]))
    return out


def julgar(lido, pts, gs, m, soma):
    """([linha], [defeito], {conjurador: [nasceram, lancaram]})"""
    linhas, ruim, magia, vistos = [], [], collections.defaultdict(lambda: [0, 0]), collections.defaultdict(set)
    for a, gente in sorted(lido.items()):
        for k, t in enumerate(pts):
            aqui = [x for x in gente if x[0] == k]
            onde, bandos = f"{a} ponto {k + 1}", {x[1] for x in aqui}
            if not aqui or t["quem"][min(bandos)] not in gs:
                continue
            if len(bandos) > 1 or len({x[2] for x in aqui}) < len(aqui):
                ruim.append(f"{onde}: mais de um bando de uma vez ({len(aqui)} criaturas)")
            b = t["quem"][min(bandos)]
            dif, fila = gs[b]
            quer, lugares = quantos(dif, [poder(m.ler(c, "cre")) for c in fila], t["base"] * soma // 100), sorted(x[2] for x in aqui)
            vistos[k].add(b)
            linhas.append(f"{onde}: {b} {len(aqui)} (conta {quer} de {len(fila)})" + (f", faltou {sorted(set(range(1, quer + 1)) - {x + 1 for x in lugares})}" if len(aqui) < quer else ""))
            if lugares[-1] >= quer:
                ruim.append(f"{onde}: {b} trouxe o {lugares[-1] + 1}o da fila ({fila[lugares[-1]]}), a conta para no {quer}o")
            for x in aqui:
                if fila[x[2]] in CONJURA:
                    magia[fila[x[2]]][0] += 1
                    magia[fila[x[2]]][1] += x[3]
    if not linhas:
        ruim.append("nenhum bando nasceu: o jogo nao aceitou as colunas, ou nenhum ponto disparou")
    elif len({b for v in vistos.values() for b in v}) < 2:
        ruim.append("so um tipo de bando em todas as entradas")
    return linhas, ruim, dict(magia)


def sem_magia(casos):
    """[conjurador que nasceu e nunca lancou] na SOMA dos casos: num caso so a amostra e pequena (02/01/2027: a xama kobold nasceu 2 vezes e nao lancou num caso, e lancou 7 de 7 nos outros)"""
    soma = collections.defaultdict(lambda: [0, 0])
    for magia in casos:
        for c, (n, q) in magia.items():
            soma[c][0] += n
            soma[c][1] += q
    return [f"{CONJURA[c]} ({c}) nasceu {n} vezes e nunca lancou magia" for c, (n, q) in sorted(soma.items()) if n and not q]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--montado", type=Path, required=True)
    ap.add_argument("--areas", default="BG2800,BG2700")
    ap.add_argument("--casos", default="6n1,6n3")
    ap.add_argument("--entradas", type=int, default=3)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    m, over = Montado(o.montado, o.copia), o.copia / "override"
    texto = m.ler("spawngrp", "2da").decode("latin1")
    gs, casos, saida = grupos(texto), {n: e.ler_caso(n) for n in o.casos.split(",")}, 0
    magias = []
    entradas = [f"UVB{k}" for k in range(1, o.entradas + 1)]
    for area in o.areas.lower().split(","):
        d, destino = m.ler(area, "are"), o.destino / area
        pts = e.pontos(d)
        if ruim := sem_rd(gs, [t["quem"] for t in pts]):
            print(f"{area}: ERRADO, grupo sem RD no comeco do nome: {ruim}")
            saida = max(saida, 1)
            continue
        if not o.so_comparar:
            wed = m.ler(e.res(d[8:16]).lower(), "wed")
            zo, = struct.unpack_from("<I", wed, 0x10)
            tam = [64 * x for x in struct.unpack_from("<HH", wed, zo)]
            a, novos, colunas = clone(d, m, gs)
            novos["spawngrp.2da"] = com_colunas(texto, colunas).encode("latin1")
            for x in entradas:
                novos[f"{x.lower()}.are"] = a
                for ext, fim in (("bmp", "sr"), ("bmp", "lm"), ("bmp", "ht"), ("mos", "")):
                    novos[f"{x.lower()}{fim}.{ext}"] = m.ler(area + fim, ext)
            bases = {n: destino / "partida" / n for n in casos}
            for n, (q, _, nv, _) in casos.items():
                e.partida(can.BASE, bases[n], q, nv)
            ja = {x.name.lower(): x for x in over.iterdir()}
            onde = {ja.get(n, over / n): b for n, b in novos.items()}
            antes = {x: lembra(x) for x in onde}
            try:
                for x, b in onde.items():
                    x.write_bytes(b)
                r = p.rodar(o.copia, destino, {n: fases(pts, tam, entradas) for n in casos}, {n: "".join(f"log:UVREF.visto.{x} " * 8 for x in entradas) + "log:UVREF.fim saves:s,1 foto:fim" for n in casos},
                            base=bases, ganchos=p.CAPITULO, juntos=1, prazo=1200)
            finally:
                for x in onde:
                    devolve(x, antes[x])
            for n in casos:
                print(area, n, *(x for x in r[n] if re.match("ERRO|fim|nao veio", x)))
        for n, (q, _, nv, _) in casos.items():
            s = pe.novo_em(destino / n / "s", None) if (destino / n / "s").is_dir() else None
            lido = ler(s) if s else {}
            print(f"== {area} {n}")
            if set(lido) != set(entradas):
                log = destino / n / "jogo.log"
                print(f"SEM PROVA: o save tem {sorted(lido)} de {entradas}; a equipe estava em", re.findall(r"UVREF estava em (\S+)", log.read_text(errors="replace")) if log.is_file() else "?")
                saida = 2
                continue
            linhas, ruim, magia = julgar(lido, pts, gs, m, q * nv)
            print(*linhas, sep="\n")
            print("experiencia por entrada:", *(f"{a} {len(g)} criaturas {sum(x[4] for x in g)};" for a, g in sorted(lido.items())))
            magias.append(magia)
            print("magia (nasceram, lancaram):", {CONJURA[c]: tuple(v) for c, v in magia.items()})
            print(*(["ERRADO:", *ruim] if ruim else ["certo"]), sep="\n  ")
            saida = max(saida, int(bool(ruim)))
    if mudos := sem_magia(magias):
        print("ERRADO, na soma dos casos:", *mudos, sep="\n  ")
        saida = max(saida, 1)
    return saida


if __name__ == "__main__":
    sys.exit(main())
