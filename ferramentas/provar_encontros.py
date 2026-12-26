#!/usr/bin/env python3
"""provar_encontros.py - P240, numa COPIA: quantas criaturas o motor poe em cada ponto de surgimento, por tamanho e nivel da equipe, e se os convidados contam

  python3 provar_encontros.py COPIA DESTINO [--area BG2800] [--entradas 5] [--casos 6n1,6+2n1] [--so-comparar]     ~7 min por caso

A formula saiu do proprio motor (CGameSpawning::DoAIUpdate e ::Spawn, 26/12) e a prova confere cada ponto com ela (`previsto`):
  verba = base x soma dos niveis da EQUIPE / 100; criaturas = verba / poder da criatura (campo 0x18 da ficha), pelo menos 1, no maximo o maximo do ponto. Os convidados nao entram na soma.
  O ponto so dispara FORA DA VISTA, com alguem (convidado serve) a menos de 800 passos, na hora dele, e sorteia a chance uma vez a cada `cadencia` segundos (6 nos do jogo).
A area vira clones na copia (UVE1, UVE2...: cada um e uma primeira entrada, com o sorteio e a hora como sao no jogo; so a cadencia vira 1 s) e um clone de conta (UVF1: todo ponto com um
gibberling so, chance 100, hora toda, maximo 20 e base crescente). Cada criatura de ponto ganha um nome que diz de que ponto saiu; o resto da ficha fica igual.
A equipe nao briga e nao morre: para a 650 passos do ponto, onde ele a sente e ela nao o ve. A contagem sai do save do fim. A 1a metade das entradas e de dia, a outra de noite.
Caso = PESSOAS[+CONVIDADOS]nNIVEL[cNIVEL dos convidados]: 6+2n1c20 = seis de nivel 1 e dois convidados de nivel 20.
Saida 0 = medido e igual a formula; 1 = algum ponto fora dela; 2 = sem prova.
"""
import argparse
import collections
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_feiticos as ef  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
TAM = 200
BASES = (50, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000)
LONGE = 650  # passos: a equipe ve ate uns 450 e o ponto sente ate 800
XP = {1: 0, 5: 16000, 10: 500000, 20: 3000000}  # guerreiro
BICHO = "gibber"


def res(b):
    return b.split(b"\0")[0].decode("latin1")


def pontos(d):
    """[{x, y, quem, base, max, ...}] na ordem do arquivo"""
    o, q = struct.unpack_from("<II", d, 0x60)
    out = []
    for z in range(o, o + TAM * q, TAM):
        x, y = struct.unpack_from("<HH", d, z + 0x20)
        n, base = struct.unpack_from("<HH", d, z + 0x74)
        mx, liga, hora, dia, noite = struct.unpack_from("<HHIHH", d, z + 0x84)
        out.append({"z": z, "x": x, "y": y, "quem": [res(d[z + 0x24 + 8 * j:z + 0x2C + 8 * j]).lower() for j in range(n)], "base": base, "max": mx, "ligado": liga, "hora": hora, "dia": dia, "noite": noite})
    return out


def clone(d, l, conta):
    """(area, {ficha: conteudo}): cada criatura com o ponto dela no nome; `conta` troca o ponto pelo da medida da formula"""
    a, fichas = bytearray(d), {}
    for k, t in enumerate(pontos(d)):
        z, quem = t["z"], [BICHO] if conta else t["quem"]
        for j, c in enumerate(quem):
            nome = f"uv{'f' if conta else 'e'}{k:02d}{j}"
            f = bytearray(l.ler(c, "cre"))
            f[0x280:0x2A0] = f"UV{'F' if conta else 'E'}{k:02d}{j}".encode().ljust(32, b"\0")
            fichas[nome + ".cre"] = bytes(f)
            struct.pack_into("<H", a, z + 0x78, 1)
            a[z + 0x24 + 8 * j:z + 0x2C + 8 * j] = nome.upper().encode().ljust(8, b"\0")
        if conta:
            struct.pack_into("<HH", a, z + 0x74, 1, BASES[k % len(BASES)])
            struct.pack_into("<HHIHH", a, z + 0x84, 20, 1, 0xFFFFFFFF, 100, 100)
    return bytes(a), fichas


def previsto(t, poder, soma):
    """os numeros de criaturas que o motor pode por no ponto, um por criatura sorteada; a que nao cabe na verba vira UMA da primeira da lista"""
    if not t["max"]:
        return {0}
    verba = t["base"] * soma // 100
    return {min(t["max"], max(1, verba // max(1, poder[c]))) for c in t["quem"]}


def ler_caso(nome):
    m = re.fullmatch(r"(\d)(?:\+(\d))?n(\d+)(?:c(\d+))?", nome)
    if not m:
        sys.exit(f"caso que nao entendi: {nome}")
    return int(m[1]), int(m[2] or 0), int(m[3]), int(m[4] or m[3])


def pessoa(eu, nivel, nome=None):
    """guerreiro do nivel pedido, sem item nem roteiro, que nao morre"""
    f = bytearray(pe.vestir(eu, [], nome))
    f[0x248:0x270] = bytes(40)
    f[0x234:0x237], f[0x273] = bytes((nivel, 0, 0)), 2
    struct.pack_into("<I", f, 0x18, XP[nivel])
    struct.pack_into("<HH", f, 0x24, 500, 500)
    efs = [ef.permanente(ef.VIDA_MINIMA, 1, 0)]
    struct.pack_into("<II", f, 0x2C4, len(f), len(efs))
    return bytes(f) + b"".join(efs)


def partida(base, destino, quantos, nivel):
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(base, destino)
    gam = v.gam_de(destino)
    g, eu = gam.read_bytes(), can.equipe(base)[1]
    o, _ = struct.unpack_from("<II", g, 0x20)
    novo = bytearray(v.montar(g, [(g[o:o + 352], pessoa(eu, nivel))] * (quantos - 1)))
    no, _ = struct.unpack_from("<II", novo, 0x20)
    meu = pessoa(eu, nivel)
    struct.pack_into("<II", novo, no + 4, len(novo), len(meu))
    gam.write_bytes(bytes(novo) + meu)


def fases(pts, tam, convidados, nivel_c, areas):
    todos = [f"Player{i}" for i in range(1, 7)] + [f'"UVC{i}"' for i in range(convidados)]
    pula = lambda x, y: " ".join(E(f"ActionOverride({q},JumpToPoint([{x}.{y}]))") for q in todos)  # noqa: E731
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    for i in range(convidados):
        quem = f'ActionOverride("UVC{i}",'
        fs += [(1500, f"C:CreateCreature('UVC{nivel_c}{i}')"), (2000, " ".join(E(quem + a + ")") for a in ("MakeGlobalOverride()", "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()")))]
    for a in areas:
        if a == f"UVE{len(areas) // 2 + 1}":  # areas = a de conta e as entradas
            fs += [(4000, E("AdvanceTime(4200)"))]  # das 8h para as 22h
        fs += [(9000, f"game:SelectAll() uvC:MoveToArea('{a}')")]
        for t in pts:
            dx, dy = tam[0] / 2 - t["x"], tam[1] / 2 - t["y"]
            r = LONGE / max(1, (dx * dx + dy * dy * 16 / 9) ** .5)  # a distancia do motor: o eixo y vale 4/3
            fs += [(4000, pula(round(t["x"] + dx * r), round(t["y"] + dy * r)))]
        fs += [(500, f"uvLog('visto {a}')")]
    fs += [(5000, E("SaveGame(1)")), (500, "uvLog('fim')")]
    return [(ms, pe.SOLTA + x) for ms, x in fs]


def ler(save):
    """({area: {ponto: Counter(nome)}}, convidados que chegaram ao fim, {area: xp})"""
    out, xp = {}, collections.Counter()
    for nome, a in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items():
        if not re.fullmatch(r"UV[EF]\d\.ARE", nome):
            continue
        o, n = struct.unpack_from("<IH", a, 0x54)
        c = out[nome[:4]] = collections.defaultdict(collections.Counter)
        for i in range(n):
            co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
            quem = res(a[co + 0x280:co + 0x2A0]).upper() if ct else ""
            if m := re.fullmatch(r"UV[EF](\d\d)(\d)", quem):
                c[int(m[1])][int(m[2])] += 1
                xp[nome[:4]] += struct.unpack_from("<I", a, co + 0x14)[0]
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x30)
    fora = {res(g[co + 0x280:co + 0x2A0]).upper(): (res(g[z + 0x18:z + 0x20]).upper(), g[co + 0x270], g[co + 0x234]) for z in range(o, o + 352 * n, 352) for co in struct.unpack_from("<I", g, z + 4)}
    return out, {q: x for q, x in fora.items() if q.startswith("UVC")}, xp


def fora_da_formula(pts, poder, lido, soma):
    """[defeito]: na area de conta todo ponto tem de disparar e dar a conta certa; nas entradas, o que disparou"""
    ruim = []
    for a, cs in sorted(lido.items()):
        for k, t in enumerate(pts):
            n = sum(cs[k].values())
            conta = a == "UVF1"
            quer = previsto({"quem": [BICHO], "base": BASES[k % len(BASES)], "max": 20} if conta else t, poder, soma)
            if n not in quer and (conta or n):
                ruim.append(f"{a} ponto {k + 1}: {n} criaturas, a formula da {sorted(quer)}")
    return ruim


def mostrar(caso, pts, poder, lido, xp):
    print(f"== {caso}")
    if "UVF1" in lido:
        print("conta:", *(f"base {BASES[k % len(BASES)]} -> {sum(lido['UVF1'][k].values())}" for k in range(len(pts))), sep="  ")
    ent = sorted(a for a in lido if a.startswith("UVE"))
    for k, t in enumerate(pts):
        quem = " ".join(f"{c}({poder[c]})" for c in t["quem"])
        print(f"ponto {k + 1:2} base {t['base']:3} max {t['max']:2} hora {t['hora']:08x}:", *(f"{sum(lido[a][k].values()):2}" for a in ent), "|", quem)
    print("total   :", *(f"{a} {sum(sum(c.values()) for c in lido[a].values())} criaturas, {xp[a]} XP;" for a in ent))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--area", default="BG2800")
    ap.add_argument("--entradas", type=int, default=5)
    ap.add_argument("--casos", default="6n1,6+2n1")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    l, over, area = Leitor(o.copia), o.copia / "override", o.area.lower()
    casos = {n: ler_caso(n) for n in o.casos.split(",")}
    d = l.ler(area, "are")
    pts = pontos(d)
    poder = {c: struct.unpack_from("<I", l.ler(c, "cre"), 0x18)[0] for t in pts for c in [*t["quem"], BICHO]}
    areas = ["UVF1", *(f"UVE{k}" for k in range(1, o.entradas + 1))]
    if not o.so_comparar:
        wed = l.ler(res(d[8:16]).lower(), "wed")
        zo, = struct.unpack_from("<I", wed, 0x10)
        tam = [64 * x for x in struct.unpack_from("<HH", wed, zo)]
        eu, novos = can.equipe(can.BASE)[1], {}
        for a in areas:
            b, fichas = clone(d, l, a == "UVF1")
            novos |= {f"{a.lower()}.are": b, **fichas}
            for ext, fim in (("bmp", "sr"), ("bmp", "lm"), ("bmp", "ht"), ("mos", "")):
                novos[f"{a.lower()}{fim}.{ext}"] = l.ler(area + fim, ext)
        for _, c, _, nc in casos.values():
            novos |= {f"uvc{nc}{i}.cre": pessoa(eu, nc, f"UVC{i}") for i in range(c)}
        bases = {}
        for n, (q, _, nv, _) in casos.items():
            bases[n] = o.destino / "partida" / n
            partida(can.BASE, bases[n], q, nv)
        try:
            for n, b in novos.items():
                (over / n).write_bytes(b)
            r = p.rodar(o.copia, o.destino, {n: fases(pts, tam, c, nc, areas) for n, (_, c, _, nc) in casos.items()},
                        {n: "".join(f"log:UVREF.visto.{a} " * 2 for a in areas) + "log:UVREF.fim saves:s,1 foto:fim" for n in casos}, base=bases, ganchos=p.CAPITULO, juntos=1, prazo=900)
        finally:
            for n in novos:
                (over / n).unlink(missing_ok=True)
        for n in casos:
            print(n, *(x for x in r[n] if re.match("ERRO|fim|nao veio", x)))
    saida, tudo = 0, {}
    for n, (q, c, nv, nc) in casos.items():
        s = pe.novo_em(o.destino / n / "s", None) if (o.destino / n / "s").is_dir() else None
        if not s:
            print(f"== {n}\nSEM PROVA: a partida nao gravou")
            saida = 2
            continue
        lido, fora, xp = ler(s)
        mostrar(n, pts, poder, lido, xp)
        juntos = sum(ea == ea_f and nv == nc and onde == areas[-1] for (onde, ea, nv), ea_f in ((x, 3) for x in fora.values()))
        if juntos != c or set(lido) != set(areas):
            print(f"SEM PROVA: convidados junto no fim {juntos} de {c} {fora}; areas {sorted(lido)}")
            saida = 2
        if ruim := fora_da_formula(pts, poder, lido, q * nv):
            print(f"FORA DA FORMULA (soma dos niveis {q * nv}):", *ruim, sep="\n  ")
            saida = max(saida, 1)
        else:
            print(f"igual a formula (soma dos niveis {q * nv}, convidados fora dela)")
        tudo[n] = {"convidados": fora, "xp": xp, "areas": {a: {k + 1: {t["quem"][j] if a != "UVF1" else BICHO: q for j, q in lido[a][k].items()} for k, t in enumerate(pts)} for a in lido}}
    (o.destino / f"{area}.json").write_text(json.dumps({"area": area, "pontos": pts, "poder": poder, "bases": BASES, "casos": tudo}, indent=1))
    return saida


if __name__ == "__main__":
    sys.exit(main())
