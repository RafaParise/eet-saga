#!/usr/bin/env python3
"""chefes_presos.py - criatura com vida minima (efeito 208) que o roteiro so solta abaixo de N de vida: o golpe final pode nao chamar a cena (P169, 27/12/2026)

O caso que deu a regra: Irenicus no Inferno, minimo 1, gatilho HPLT(Myself,2) e 6 de vida por segundo; o fim saia em 16 de 31 (GATILHOS.md). Aqui, TODAS as criaturas do jogo:
  nunca    um gatilho de vida baixa pede N que nao passa da vida minima: a condicao nunca vale
  janela   ela se regenera e passa de N em 1 segundo ou menos
  sem      nenhum roteiro le a vida dela: a ver se outra coisa a solta (conversa, tempo, item tirado)
So le.  python3 ferramentas/chefes_presos.py JOGO [--json ARQ] [--tudo]     saida 0 = nenhum "nunca" nem "janela"; 1 = ha
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

HP, HPGT, HPLT, PCT, PCTLT, PCTGT = 0x4010, 0x4011, 0x4012, 0x402C, 0x402D, 0x402E
TRIG = re.compile(rb'(?m)^(1640[0]|16402|16428|16429) (-?\d+) (\d+) [^"\n]*"[^"\n]*" "[^"\n]*" OB\n([-\d ]*?)"([^"\n]*)"OB')
MINIMO, REGENERA = 208, 98
EQUIPADOS = [*range(0, 13), 17, 37]  # do elmo as botas, armas, capa e arma magica; aljava e mochila nao contam
JANELA = 1.0  # segundos: com 8 de vida contra 6 por segundo o Irenicus saiu 32 de 32


def res(b):
    return b.split(b"\0")[0].decode("latin1").lower()


def efeitos_itm(d):
    """[(efeito, p1, p2)] que valem enquanto o item esta vestido"""
    if d[:4] != b"ITM " or len(d) < 0x72:
        return []
    o, = struct.unpack_from("<I", d, 0x6A)
    i, n = struct.unpack_from("<HH", d, 0x6E)
    return [(struct.unpack_from("<H", d, k)[0], *struct.unpack_from("<ii", d, k + 4)) for k in range(o + 48 * i, o + 48 * (i + n), 48) if k + 48 <= len(d)]


def efeitos_cre(d):
    o, n = struct.unpack_from("<II", d, 0x2C4)
    if d[0x33]:
        return [(struct.unpack_from("<I", d, k + 8)[0], *struct.unpack_from("<ii", d, k + 0x14)) for k in range(o, o + 264 * n, 264) if k + 264 <= len(d)]
    return [(struct.unpack_from("<H", d, k)[0], *struct.unpack_from("<ii", d, k + 4)) for k in range(o, o + 48 * n, 48) if k + 48 <= len(d)]


def vestidos(d):
    s, i, n = struct.unpack_from("<III", d, 0x2B8)
    r = []
    for e in EQUIPADOS:
        if s + 2 * e + 2 <= len(d):
            k, = struct.unpack_from("<h", d, s + 2 * e)
            if 0 <= k < n and i + 20 * k + 8 <= len(d):
                r.append(res(d[i + 20 * k:i + 20 * k + 8]))
    return r


def por_segundo(p1, p2):
    """vida por segundo do efeito 98 (IESDP: 2 = p1 por segundo, 3 = 1 a cada p1 segundos, 4 = p1 por rodada; 0 e 1 = p1 por cento, raros)"""
    return {2: p1, 3: 1 / p1 if p1 > 0 else 0, 4: p1 / 6}.get(p2 & 0xFFFF, 0)


def limites(d):
    """[(quem, N)] que o roteiro compilado le de vida BAIXA: quem = "" para ela mesma ou o nome escrito; N = vida maxima em que a condicao ainda vale, mais 1"""
    r = []
    for t, n, nega, obj, nome in TRIG.findall(d.replace(b"\r", b"")):
        if int(nega) & 1:
            continue
        o = obj.split()
        eu = not nome and b"1" in o[7:12] and not any(int(x) for x in o[:7])
        if eu or nome:
            t, n = int(t), int(n)
            r.append((nome.decode("latin1").lower(), n if t in (HPLT, PCTLT) else n + 1, t in (PCT, PCTLT)))
    return r


def atores(d):
    """{ficha: {roteiros que a AREA da a ela}}: nos Icewind Dale o roteiro do chefe mora no ator da area, nao na ficha"""
    r = collections.defaultdict(set)
    if d[:8] == b"AREAV1.0":
        o, = struct.unpack_from("<I", d, 0x54)
        n, = struct.unpack_from("<H", d, 0x58)
        for k in range(o, o + 0x110 * n, 0x110):
            if k + 0x110 <= len(d):
                r[res(d[k + 0x80:k + 0x88])] |= {res(d[x:x + 8]) for x in range(k + 0x50, k + 0x80, 8)} - {"", "none"}
    return r


def julgar(minimo, cura, le):
    """(tipo, [gatilhos ruins]) olhando CADA gatilho: o de combate (tomar pocao a 50%) nao pode esconder o da cena, que e sempre o de N baixo"""
    if not le:
        return "sem", []
    nunca = sorted({f"{b}<{v}" for b, v in le if v <= minimo and v > 1})
    janela = sorted({f"{b}<{v}" for b, v in le if v > minimo and cura and (v - minimo) / cura <= JANELA})
    return ("nunca" if nunca else "janela" if janela else "certo"), nunca + janela


def levantar(l):
    lidos, por_nome = {}, collections.defaultdict(list)
    for n in l.nomes("bcs"):
        lidos[n] = limites(l.ler(n, "bcs"))
        for quem, v, pct in lidos[n]:
            if quem:
                por_nome[quem].append((n, v, pct))
    da_area = collections.defaultdict(set)
    for n in l.nomes("are"):
        for c, v in atores(l.ler(n, "are")).items():
            da_area[c] |= v
    itens, r = {}, []
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] != b"CRE V1.0":
            continue
        fx = [(x, "ficha") for x in efeitos_cre(d)]
        for i in vestidos(d):
            if i not in itens:
                itens[i] = efeitos_itm(l.ler(i, "itm"))
            fx += [(x, i) for x in itens[i]]
        minimo = max(((x[1], de) for x, de in fx if x[0] == MINIMO and x[1] > 0), default=None)
        if not minimo:
            continue
        nome, vida = res(d[0x280:0x2A0]), struct.unpack_from("<H", d, 0x26)[0]
        rot = [res(d[k:k + 8]) for k in (0x248, 0x250, 0x258, 0x260, 0x268)]
        rot += sorted(da_area[n] - set(rot))
        le = [(b, v, p) for b in rot for q, v, p in lidos.get(b, []) if not q] + (por_nome.get(nome, []) if nome not in ("", "none") else [])
        cura = sum(por_segundo(*x[1:]) for x, _ in fx if x[0] == REGENERA)
        certo = [(b, max(1, vida * v // 100) if p else v) for b, v, p in le]
        tipo, ruins = julgar(minimo[0], cura, certo)
        r.append({"cre": n, "nome": nome, "texto": l.txt(struct.unpack_from("<i", d, 8)[0]), "vida": vida, "inimigo": d[0x270] >= 200, "minimo": minimo[0], "de": minimo[1], "por_segundo": round(cura, 2),
                  "le": sorted({f"{b}<{v}" for b, v in certo}), "tipo": tipo, "ruins": ruins, "roteiros": [x for x in rot if x and x != "none"]})
    return r


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("jogo", type=Path)
    a.add_argument("--json", type=Path)
    a.add_argument("--tudo", action="store_true", help="lista tambem as certas e as sem leitura de vida")
    a = a.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).parent))
    from lojas_itens import Leitor
    r = levantar(Leitor(a.jogo))
    if a.json:
        a.json.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    for x in r:
        if a.tudo or x["tipo"] in ("nunca", "janela"):
            print(f"{x['tipo']:6} {x['cre']:8} {x['texto'][:28]:28} vida {x['vida']}, minimo {x['minimo']} ({x['de']}), cura {x['por_segundo']}/s, ruins {' '.join(x['ruins']) or '-'}, roteiros {' '.join(x['roteiros'])}")
    c = collections.Counter(x["tipo"] for x in r)
    print(f"{len(r)} criaturas com vida minima: {dict(c)}")
    return int(bool(c["nunca"] or c["janela"]))


if __name__ == "__main__":
    sys.exit(main())
