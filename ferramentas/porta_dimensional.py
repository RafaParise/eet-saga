#!/usr/bin/env python3
"""porta_dimensional.py - P155: onde a Porta Dimensional (spwi402) pula uma barreira, nas areas TODAS do jogo (so le).

Regra tirada do executavel: o clique so vale em chao onde se pisa (OnActionButtonClickGround), SpellPoint exige linha de visao ate o ponto (CGameArea::CheckLOS,
alcance 14*32 = 448) e o efeito 124 pula sem mais nenhuma conferencia. Porta fechada tapa a visao, a nao ser com a marca 0x200 (grade); agua, fosso e parapeito (8, 12, 14 no mapa de busca) deixam ver.
Entao so ha atalho para um lugar que SE VE e onde NAO SE CHEGA a pe. Portas que o jogador abre sozinho contam como abertas; ficam fechadas as de chave, as de
dificuldade 100 e as secretas.
Uso: python3 ferramentas/porta_dimensional.py JOGO [--areas bg2000,ar0602] [--json ARQ] [--doc ARQ.md] [--tudo]     (~20 s com 8 processos)
  --tudo mostra tambem os lugares vazios (sem saida, gente nem bau)
"""
import argparse
import collections
import json
import multiprocessing
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from posicoes_livres import LX, LY, ler_busca  # noqa: E402

PAREDE = {0, 8, 10, 12, 13, 14}  # CGameObject::DEFAULT_TERRAIN_TABLE (0xff)
OPACO = {0, 10, 13}              # CGameObject::DEFAULT_VISIBLE_TERRAIN_TABLE (0xff)
ABERTA, TRANCADA, SECRETA, GRADE = 1, 2, 0x80, 0x200
RAIO = 448 // LX                 # em casas: a vertical do motor ja vem corrigida (12 * 4/3 = 16)
MINIMO = 6                       # casas: menos que isso e sobra de desenho


def ler_portas(d):
    n, p = struct.unpack_from("<II", d, 0xA4)
    vert, = struct.unpack_from("<I", d, 0x7C)
    out = []
    for i in range(n):
        r = p + 200 * i
        marca, = struct.unpack_from("<I", d, r + 0x28)
        ia, na, nf, if_ = struct.unpack_from("<IHHI", d, r + 0x48)
        casas = lambda k, q: [struct.unpack_from("<HH", d, vert + 4 * (k + j)) for j in range(q)]  # noqa: E731
        chave, dif = res(d[r + 0x78:r + 0x80]), struct.unpack_from("<I", d, r + 0x8C)[0]
        presa = not marca & ABERTA and bool(marca & SECRETA or marca & TRANCADA and (chave or dif >= 100))
        out.append({"nome": d[r:r + 32].split(b"\0")[0].decode("latin1"), "marca": marca, "chave": chave, "dif": dif, "presa": presa,
                    "aberta": casas(ia, na), "fechada": casas(if_, nf)})
    return out


def ler_conteudo(d, l):
    """[(tipo, texto, (x, y) em casas)]"""
    out = []
    p, n = struct.unpack_from("<IH", d, 0x54)
    for i in range(n):
        r = p + 272 * i
        x, y = struct.unpack_from("<HH", d, r + 0x20)
        out.append(("gente", res(d[r + 0x80:r + 0x88]), (x // LX, y // LY)))
    n, p = struct.unpack_from("<HI", d, 0x5A)
    vert, = struct.unpack_from("<I", d, 0x7C)
    for i in range(n):
        r = p + 196 * i
        tipo, = struct.unpack_from("<H", d, r + 0x20)
        x1, y1, x2, y2 = struct.unpack_from("<4H", d, r + 0x22)
        nome = d[r:r + 32].split(b"\0")[0].decode("latin1")
        if tipo == 2:
            for x in range(x1 // LX, x2 // LX + 1):
                for y in range(y1 // LY, y2 // LY + 1):
                    out.append(("saida", f"{nome}>{res(d[r + 0x38:r + 0x40])}", (x, y)))
        elif tipo == 0 and res(d[r + 0x7C:r + 0x84]):
            out.append(("gatilho", nome, ((x1 + x2) // 2 // LX, (y1 + y2) // 2 // LY)))
    p, n = struct.unpack_from("<II", d, 0x68)
    for i in range(n):
        x, y = struct.unpack_from("<HH", d, p + 104 * i + 32)
        out.append(("entrada", d[p + 104 * i:p + 104 * i + 32].split(b"\0")[0].decode("latin1"), (x // LX, y // LY)))
    p, n = struct.unpack_from("<IH", d, 0x70)
    for i in range(n):
        r = p + 192 * i
        x, y = struct.unpack_from("<HH", d, r + 0x34)  # de onde se abre
        if (x, y) == (0, 0):
            x, y = struct.unpack_from("<HH", d, r + 0x20)
        if struct.unpack_from("<I", d, r + 0x44)[0]:
            out.append(("bau", d[r:r + 32].split(b"\0")[0].decode("latin1"), (x // LX, y // LY)))
    return out


def grades(busca, portas, tudo_aberto=False):
    """(anda, ve): por casa, com as portas presas fechadas (ou todas abertas)"""
    alt, larg = len(busca), len(busca[0])
    anda = [[c not in PAREDE for c in l] for l in busca]
    ve = [[c not in OPACO for c in l] for l in busca]
    for p in portas:
        fecha = p["presa"] and not tudo_aberto
        for x, y in p["fechada"] if fecha else p["aberta"]:
            if x < larg and y < alt:
                anda[y][x] = False
                ve[y][x] = ve[y][x] and bool(p["marca"] & GRADE)
    return anda, ve


def lugares(anda):
    """casa -> numero do lugar (0 = nao se anda), e o tamanho de cada um; em diagonal so entre casas livres"""
    alt, larg = len(anda), len(anda[0])
    de, tam = [[0] * larg for _ in range(alt)], {}
    for y0 in range(alt):
        for x0 in range(larg):
            if not anda[y0][x0] or de[y0][x0]:
                continue
            k = len(tam) + 1
            pilha, n = [(x0, y0)], 0
            de[y0][x0] = k
            while pilha:
                x, y = pilha.pop()
                n += 1
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= a < larg and 0 <= b < alt and anda[b][a] and not de[b][a]:
                        de[b][a] = k
                        pilha.append((a, b))
            tam[k] = n
    return de, tam


def enxerga(ve, a, b):
    """linha reta sem casa opaca no meio"""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    return all(ve[y0 + round((y1 - y0) * i / n)][x0 + round((x1 - x0) * i / n)] for i in range(1, n + 1))


def atalhos(de, tam, ve, inicio):
    """{lugar: (de onde, para onde)} dos lugares que se veem de `inicio` (conjunto de lugares) e nao fazem parte dele"""
    alt, larg = len(de), len(de[0])
    viz = ((1, 0), (-1, 0), (0, 1), (0, -1))
    beira, alvos = [], collections.defaultdict(list)
    for y in range(alt):
        for x in range(larg):
            borda = any(not (0 <= x + a < larg and 0 <= y + b < alt) or de[y + b][x + a] != de[y][x] for a, b in viz)
            if de[y][x] in inicio:
                if borda:
                    beira.append((x, y))
            elif de[y][x] and tam[de[y][x]] >= MINIMO and borda:
                alvos[de[y][x]].append((x, y))
    por_bloco = collections.defaultdict(list)
    for x, y in beira:
        por_bloco[x // RAIO, y // RAIO].append((x, y))
    out = {}
    for k, cs in alvos.items():
        for x, y in cs:
            for bx in (-1, 0, 1):
                for by in (-1, 0, 1):
                    for a in por_bloco.get((x // RAIO + bx, y // RAIO + by), ()):
                        if (a[0] - x) ** 2 + (a[1] - y) ** 2 <= RAIO ** 2 and enxerga(ve, a, (x, y)):
                            out[k] = (a, (x, y))
                            break
                    if k in out:
                        break
                if k in out:
                    break
            if k in out:
                break
    return out


def lugar_de(de, c, folga=3):
    """o lugar da casa, ou o da casa livre mais perto dela"""
    for r in range(folga + 1):
        for y in range(c[1] - r, c[1] + r + 1):
            for x in range(c[0] - r, c[0] + r + 1):
                if 0 <= y < len(de) and 0 <= x < len(de[0]) and de[y][x]:
                    return de[y][x]
    return 0


def area(l, nome):
    d = l.ler(nome, "are")
    if d[:8] != b"AREAV1.0":
        return None
    b = l.ler(f"{res(d[8:16])}sr", "bmp")
    if not b:
        return None
    busca, portas, conteudo = ler_busca(b), ler_portas(d), ler_conteudo(d, l)
    anda, ve = grades(busca, portas)
    de, tam = lugares(anda)
    aberto, _ = lugares(grades(busca, portas, True)[0])
    onde = collections.defaultdict(set)
    for tipo, texto, c in conteudo:
        k = lugar_de(de, c, 3 if tipo != "saida" else 1)
        if k:
            onde[k].add((tipo, texto))
    entradas = {k for k, v in onde.items() if any(t in ("entrada", "saida") for t, _ in v)}
    out = []
    for k0 in sorted(entradas, key=lambda k: -tam[k]):  # de cada pedaco onde se entra na area
        for k, (a, c) in atalhos(de, tam, ve, {k0}).items():
            tem = collections.defaultdict(set)
            for t, x in onde[k]:
                tem[t].add(x)
            liga = [p["nome"] for p in portas if p["presa"] and {k, k0} <= {de[y + j][x + i] for x, y in p["fechada"] for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)
                                                                             if 0 <= y + j < len(de) and 0 <= x + i < len(de[0])}]
            pa = next(((x, y) for y in range(len(de)) for x in range(len(de[0])) if de[y][x] == k and aberto[y][x]), None)
            abre = pa and aberto[pa[1]][pa[0]] == next((aberto[y][x] for y in range(len(de)) for x in range(len(de[0])) if de[y][x] == k0 and aberto[y][x]), 0)
            out.append({"area": nome, "de": [a[0] * LX + 8, a[1] * LY + 6], "para": [c[0] * LX + 8, c[1] * LY + 6], "casas": tam[k], "partida": tam[k0],
                        "descansa": descansa(d), "porta": liga, "abre": bool(abre), "tem": {t: sorted(v) for t, v in sorted(tem.items())}})
    return out


def tarefa(x):
    global L
    if "L" not in globals():
        L = Leitor(x[0])
    try:
        return x[1], area(L, x[1])
    except Exception as e:  # noqa: BLE001
        return x[1], f"{type(e).__name__}: {e}"


def descansa(d):
    """a area deixa descansar: nao proibe gravar, e cidade so com a marca de estalagem"""
    marca, tipo = struct.unpack_from("<I", d, 0x14)[0], struct.unpack_from("<H", d, 0x48)[0]
    return not marca & 1 and (not tipo & 8 or bool(tipo & 0x80))


def tem_saida(x):
    return any(y.split(">")[1] for y in x["tem"].get("saida", []))


def documento(todos, quantas, sem_mapa):
    porta, ilha = [x for x in todos if x["porta"] and x["casas"] <= x["partida"]], [x for x in todos if not x["porta"] and tem_saida(x) and x["casas"] <= x["partida"]]
    preso = [x for x in todos if not tem_saida(x) and not x["descansa"]]
    def tabela(xs):
        return ["| Área | De | Para | Porta | O que há do outro lado |", "|---|---|---|---|---|"] + [
            f"| {x['area']} | {x['de'][0]},{x['de'][1]} | {x['para'][0]},{x['para'][1]} | {', '.join(x['porta']) or '-'} | "
            + "; ".join(f"{t}: {', '.join(v[:4])}" for t, v in x["tem"].items() if t != "entrada") + " |" for x in xs]
    return "\n".join([
        "# Porta Dimensional: onde ela pula uma barreira (P155)", "", "Gerado por `python3 ferramentas/porta_dimensional.py JOGO --doc docs/PORTA-DIMENSIONAL.md`. Não editar à mão.", "",
        "- Porta maciça fechada segura a magia: o motor exige ver o ponto. Provado em jogo (`provar_porta.py`).",
        "- Grade, água, fosso e parapeito deixam ver, então deixam passar. É o comportamento do jogo original; o Rafael quis manter a magia (P155).",
        "- Só atravessa quem lança. Sair da área em grupo continua pedindo a equipe reunida.",
        f"- {quantas} áreas lidas: {len(todos)} atalhos em {len({x['area'] for x in todos})} áreas, {sum(bool(x['porta']) for x in todos)} por uma porta presa.",
        f"- Sem mapa de busca, não lidas: {', '.join(sem_mapa) or 'nenhuma'}.",
        f"- Lugares sem saída própria e onde não se pode descansar para lançar de novo: {len(preso)}" + (": " + ", ".join(sorted({x['area'] for x in preso})) if preso else "") + ".",
        "- Não conferido por programa: o que cada script faz se o jogador chega antes da hora. Nos lugares abaixo, grave antes de pular.", "",
        f"## Por porta presa ({len(porta)})", "", *tabela(porta), "", f"## Sem porta, para um lugar com saída própria ({len(ilha)})", "", *tabela(ilha), ""])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--areas")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--doc", type=Path)
    ap.add_argument("--tudo", action="store_true")
    a = ap.parse_args(argv)
    nomes = a.areas.lower().split(",") if a.areas else Leitor(a.jogo).nomes("are")
    with multiprocessing.Pool(8) as pool:
        r = dict(pool.imap_unordered(tarefa, [(a.jogo, n) for n in nomes], chunksize=4))
    falhou = {n: x for n, x in r.items() if not isinstance(x, list)}
    todos = [x for n in sorted(r) if isinstance(r[n], list) for x in r[n]]
    if a.json:
        a.json.write_text(json.dumps(todos, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.doc:
        a.doc.write_text(documento(todos, len(r) - len(falhou), sorted(falhou)), encoding="utf-8")
    for x in todos:
        if x["tem"] or a.tudo:
            print(f"{x['area']:8} {x['de']} > {x['para']} {x['casas']} casas {'PORTA ' + ','.join(x['porta']) if x['porta'] else 'abre' if x['abre'] else 'sem caminho'} | "
                  + "; ".join(f"{t}: {', '.join(v[:5])}" for t, v in x["tem"].items()))
    print(f"{len(r)} areas, {len(falhou)} sem mapa ou com erro: {dict(list(falhou.items())[:8])}; {len(todos)} atalhos em {len({x['area'] for x in todos})} areas, "
          f"{sum(bool(x['tem']) for x in todos)} para lugar com alguma coisa, {sum(bool(x['porta']) for x in todos)} por uma porta presa")
    return 0


if __name__ == "__main__":
    sys.exit(main())
