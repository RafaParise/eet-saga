#!/usr/bin/env python3
"""provar_descanso.py - P239 e P240, numa COPIA: quem interrompe o sono sai como o encontros_montar.py quer (um bando por vez, ou misturado, dentro do maximo), sem congelar o jogo?

  python3 provar_descanso.py COPIA DESTINO --montado PASTA [--areas BG2900,ID9700] [--casos 6n1,6n5] [--entradas 4] [--so-comparar]     ~8 min por caso

PASTA e a saida do `encontros_montar.py montar COPIA PASTA` (a prova poe no override e tira). Cada area vira clones sem ninguem e com chance 100, e cada criatura da lista leva no nome a
posicao dela: UDalf (area, lugar na lista, lugar na fila do bando). A equipe dorme uma vez em cada clone, pelo BOTAO: a acao RestParty() de roteiro nunca sorteia encontro
(CInfGame::RestPartyPrivate pula o CheckRestEncounter quando quem manda e o roteiro; lido no executavel, 26/12).
Conta do motor (docs/ENCONTROS-FORMULA.md, Descanso): verba = dificuldade x soma dos niveis, sem dividir por 100.
Saida 0 = veio alguem em toda noite, bando so um e no tamanho da conta, lista misturada e dentro do maximo; 1 = nao; 2 = sem prova (a partida nao chegou ao fim: ver a ultima noite no log).
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_bandos as b  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_encontros as e  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402

BANDO, MISTURA, PESOS, UMA_VEZ, NEUTRO = 0x80, 0x40, 0x20, 2, 128
AZAR = 0.01
TENTA = 4  # "Voce nao pode descansar agora" passa sozinho (26/12: 5 de 16 noites recusadas no 1o clique, com a equipe junta)
HORA = "worldScreen:GetCurrentTimeString()"


def descanso(d):
    """{z, quem, base, max, modo} do bloco de descanso, ou None"""
    z, = struct.unpack_from("<I", d, 0xC0)
    n, base = struct.unpack_from("<HH", d, z + 0x98) if z else (0, 0)
    if not n:
        return None
    return {"z": z, "quem": [e.res(d[z + 0x48 + 8 * j:z + 0x50 + 8 * j]).lower() for j in range(min(n, 10))], "base": base,
            "max": struct.unpack_from("<H", d, z + 0xA4)[0], "modo": struct.unpack_from("<H", d, z + 0xAC)[0], "pesos": list(d[z + 0xAE:z + 0xAE + min(n, 10)])}


def chance_mistura(poderes, pesos, verba, maximo):
    """chance de UMA noite de lista que mistura trazer dois tipos (CheckRestEncounter, lido no executavel em 01/01/2027): cada sorteada soma o poder dela; a que passa da verba encerra a noite, e se for a
    primeira do dia vem uma so, da primeira da lista; soma igual a verba tambem encerra"""
    def segue(soma, n, tipo):
        if n >= maximo or soma == verba:
            return 0
        total = 0
        for i, (p, w) in enumerate(zip(poderes, pesos)):
            if (n or i) and soma + p > verba:
                continue  # encerra; na primeira sorteada, vem uma so da primeira da lista: um tipo
            total += w * (1 if n and i != tipo else segue(soma + p, n + 1, i))
        return total / (sum(pesos) or 1)
    return segue(0, 0, None)


def clone(d, m, gs, letra):
    """(area vazia que sempre acorda a equipe, {ficha: conteudo}, {coluna: (difficulty, fichas)}); letra = a area no nome das fichas"""
    a, fichas, colunas, t = bytearray(d), {}, {}, descanso(d)
    struct.pack_into("<H", a, 0x58, 0)  # sem moradores: inimigo a vista nao deixa dormir
    struct.pack_into("<I", a, 0x64, 0)  # sem pontos de surgimento
    a[0x94:0x9C] = bytes(8)
    struct.pack_into("<HHHH", a, t["z"] + 0xA6, 1, 100, 100, t["modo"] | UMA_VEZ)  # uma vez: os cliques a mais nao trazem outro encontro
    for j, c in enumerate(t["quem"]):
        fila = gs[c][1] if c in gs else [c]
        nomes = [f"ud{letra}{j}{i}" for i in range(len(fila))]
        for n, x in zip(nomes, fila):
            f = bytearray(m.ler(x, "cre"))
            f[0x280:0x2A0] = n.upper().encode().ljust(32, b"\0")
            f[0x248:0x270], f[0x270] = bytes(40), NEUTRO  # hostil, segurava alguem na noite anterior, e equipe dividida nao dorme (26/12: 10 de 16 noites perdidas)
            fichas[n + ".cre"] = bytes(f)
        novo = nomes[0]
        if c in gs:
            novo = f"rdv{letra}{j}"  # o motor so reconhece grupo pelo RD no comeco do nome
            colunas[novo] = (gs[c][0], nomes)
        z = t["z"] + 0x48 + 8 * j
        a[z:z + 8] = novo.upper().encode().ljust(8, b"\0")
    return bytes(a), fichas, colunas


def fases(noites):
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    for a in noites:
        fs += [(9000, f"game:SelectAll() uvC:MoveToArea('{a}')"), (1000, f"uvLog('deita {a} ' .. {HORA})"), *[(8000, "worldScreen:OnRestButtonClick()")] * TENTA, (500, f"uvLog('visto {a} ' .. {HORA})")]
    return [(ms, pe.SOLTA + x) for ms, x in [*fs, (5000, e.E("SaveGame(1)")), (500, "uvLog('fim')")]]


def sem_sono(log):
    """[noite] em que o relogio nao andou. O encontro pode sair no primeiro sorteio, na mesma hora: so a noite VAZIA sem hora andada e que nao prova nada"""
    h = {(q, a): x.split() for q, a, x in re.findall(r"UVREF (deita|visto) (UVD\d\d) ([^\n]*\n[^\n]*)", log)}  # "Dia 0" e "Hora 7" vem em duas linhas
    return [a for q, a in h if q == "deita" and h[q, a] == h.get(("visto", a))]


def ler(save):
    """{noite: [(lugar na lista, lugar na fila, experiencia)]}"""
    out = {}
    for nome, a in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items():
        if re.fullmatch(r"UVD\d\d\.ARE", nome):
            o, n = struct.unpack_from("<IH", a, 0x54)
            out[nome[:5]] = []
            for z in range(o, o + 272 * n, 272):
                co, ct = struct.unpack_from("<II", a, z + 0x88)
                if ct and (m := re.fullmatch(r"UD\d(\d)(\d)", e.res(a[co + 0x280:co + 0x2A0]).upper())):
                    out[nome[:5]].append((int(m[1]), int(m[2]), struct.unpack_from("<I", a, co + 0x14)[0]))
    return out


def julgar(lido, t, gs, poder, soma):
    """([linha], [defeito]) das noites de uma area; poder(ficha)"""
    linhas, ruim, verba, maior = [], [], t["base"] * soma, 0
    for a, gente in sorted(lido.items()):
        if not gente:
            ruim.append(f"{a}: a noite passou e ninguem veio, com chance 100")
            continue
        conta = collections.Counter(t["quem"][x[0]] for x in gente)
        maior = max(maior, len(conta))
        linhas.append(f"{a}: {len(gente)} ({', '.join(f'{n} {c}' for c, n in conta.items())}), {sum(x[2] for x in gente)} XP")
        bandos = [c for c in conta if c in gs]
        if bandos:
            dif, fila = gs[bandos[0]]
            quer = b.quantos(dif, [poder(c) for c in fila], verba)
            linhas[-1] += f"; a conta da {quer} de {len(fila)}"
            if len(conta) > 1 or len({x[1] for x in gente}) < len(gente):
                ruim.append(f"{a}: mais de um bando de uma vez")
            elif len(gente) != quer:
                ruim.append(f"{a}: {bandos[0]} trouxe {len(gente)}, a conta da {quer}")
        else:
            gasto = sum(poder(c) * n for c, n in conta.items())
            linhas[-1] += f"; maximo {t['max']}, poder {gasto} de {verba}"
            if len(gente) > t["max"]:
                ruim.append(f"{a}: {len(gente)} criaturas, o maximo e {t['max']}")
    if t["modo"] & MISTURA and len(set(t["quem"])) > 1 and maior == 1:
        pesos = t.get("pesos") if t["modo"] & PESOS else None
        azar = (1 - chance_mistura([poder(c) for c in t["quem"]], pesos or [1] * len(t["quem"]), verba, t["max"])) ** sum(map(bool, lido.values()))
        if azar < AZAR:
            ruim.append(f"a lista e de misturar e nenhuma noite trouxe dois tipos (por acaso, so {azar:.2%} das vezes)")
        else:  # verba curta: 01/01/2027, seis de nivel 1 na ID9700, 44% das rodadas certas nao misturam em 4 noites
            linhas.append(f"nenhuma noite trouxe dois tipos, e com esta verba isso acontece em {azar:.0%} das vezes: nao e defeito")
    if t["modo"] & BANDO and len(t["quem"]) > 1 and len({t["quem"][x[0]] for g in lido.values() for x in g}) == 1:
        ruim.append("so um tipo de bando em todas as noites")
    return linhas, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--montado", type=Path, required=True)
    ap.add_argument("--areas", default="BG2900,ID9700")
    ap.add_argument("--casos", default="6n1,6n5")
    ap.add_argument("--entradas", type=int, default=4)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    m, over = b.Montado(o.montado, o.copia), o.copia / "override"
    texto = m.ler("spawngrp", "2da").decode("latin1")
    gs, casos, saida = b.grupos(texto), {n: e.ler_caso(n) for n in o.casos.split(",")}, 0
    areas = o.areas.lower().split(",")
    blocos = {x: descanso(m.ler(x, "are")) for x in areas}
    for x, t in blocos.items():
        if not t or (ruim := b.sem_rd(gs, [t["quem"]])):
            print(f"{x}: ERRADO, " + (f"grupo sem RD no comeco do nome: {ruim}" if t else "sem lista de descanso"))
            return 1
    noites = {x: [f"UVD{i}{k}" for k in range(1, o.entradas + 1)] for i, x in enumerate(areas)}
    if not o.so_comparar:
        novos, colunas = {}, {}
        for i, x in enumerate(areas):
            a, fichas, cs = clone(m.ler(x, "are"), m, gs, i)
            novos |= fichas
            colunas |= cs
            for n in noites[x]:
                novos[f"{n.lower()}.are"] = a
                for ext, fim in (("bmp", "sr"), ("bmp", "lm"), ("bmp", "ht"), ("mos", "")):
                    if arte := m.ler(x + fim, ext):  # ID9700 nao tem o .mos: arquivo vazio nao se escreve
                        novos[f"{n.lower()}{fim}.{ext}"] = arte
        novos["spawngrp.2da"] = b.com_colunas(texto, colunas).encode("latin1")
        bases = {n: o.destino / "partida" / n for n in casos}
        for n, (q, _, nv, _) in casos.items():
            e.partida(can.BASE, bases[n], q, nv)
        todas = [n for x in zip(*noites.values()) for n in x]  # uma de cada area por vez
        ja = {x.name.lower(): x for x in over.iterdir()}
        onde = {ja.get(n, over / n): c for n, c in novos.items()}
        antes = {x: x.read_bytes() for x in onde if x.exists()}
        try:
            for x, c in onde.items():
                x.write_bytes(c)
            r = p.rodar(o.copia, o.destino, {n: fases(todas) for n in casos}, {n: "".join(f"log:UVREF.visto.{x} " * 3 + f"foto:{x} " for x in todas) + "log:UVREF.fim saves:s,1 foto:fim" for n in casos},
                        base=bases, ganchos=p.CAPITULO, juntos=1, prazo=900)
        finally:
            for x in onde:
                x.write_bytes(antes[x]) if x in antes else x.unlink(missing_ok=True)
        for n in casos:
            print(n, *(x for x in r[n] if re.match("ERRO|fim|nao veio", x)), "| ultima noite:", next((x for x in reversed(r[n]) if re.match("deita|visto", x)), "nenhuma"))
    for n, (q, _, nv, _) in casos.items():
        arq = o.destino / n / "jogo.log"
        acordados = sem_sono(arq.read_text(errors="replace")) if arq.is_file() else []
        s = pe.novo_em(o.destino / n / "s", None) if (o.destino / n / "s").is_dir() else None
        lido = ler(s) if s else {}
        for x in areas:
            print(f"== {x} {n}: {' '.join(blocos[x]['quem'])} | verba {blocos[x]['base'] * q * nv}")
            meu = {a: g for a, g in lido.items() if a in noites[x]}
            if set(meu) != set(noites[x]):
                print(f"SEM PROVA: o save tem {sorted(meu)} de {noites[x]}")
                saida = 2
                continue
            if nao := [a for a in noites[x] if a in acordados and not meu[a]]:
                print(f"SEM PROVA: o jogo nao deixou dormir em {nao}: ver as fotos")
                saida = 2
                meu = {a: g for a, g in meu.items() if a not in nao}
            linhas, ruim = julgar(meu, blocos[x], gs, lambda c: b.poder(m.ler(c, "cre")), q * nv)
            print(*linhas, sep="\n")
            print(*(["ERRADO:", *ruim] if ruim else ["certo" if meu else "nenhuma noite valeu"]), sep="\n  ")
            saida = max(saida, int(bool(ruim)))  # 2 = sem prova, ate com defeito achado
    return saida


if __name__ == "__main__":
    sys.exit(main())
