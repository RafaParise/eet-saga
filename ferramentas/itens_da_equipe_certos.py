#!/usr/bin/env python3
"""itens_da_equipe_certos.py - P379 a P382: o componente 2660 esta inteiro no jogo montado? So le.

Confere cada um dos 41 itens contra a base e o docs/objetos/itens.json (efeitos, golpe, cores, figura, icone, nome, historia, estatisticas, preco 0), as seis fichas com a marca UVSEIS, os dois montes da oh9310
(o do 730 como era, o deles igual ao monte.json e desligado), o roteiro que troca um pelo outro, se o dono usa o item com QUALQUER kit da classe dele que nao o proiba de proposito (P385),
e se nenhum outro roteiro, conversa ou tabela cita os nossos arquivos (as passagens so tiram item citado pelo nome).
Uso: python3 ferramentas/itens_da_equipe_certos.py JOGO     (~20 s)     Saida 0 = certo; 1 = o que falta
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_itens_da_equipe as g  # noqa: E402
import objetos_das_biografias as o  # noqa: E402
from conferir_arsenal import monte as ler_monte  # noqa: E402
from equipe_padrao import Ficha, variavel  # noqa: E402
from icones_da_equipe import cores_da_ficha  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LUGAR = {7: 0x30, 0x0C: 0x20}
PARTE = {v: k for k, v in o.PARTES.items()}
DESLIGADO = 0x20
PROPRIO = "oh9310"


def res(d, a):
    return d[a:a + 8].split(b"\0")[0].decode("latin-1").lower()


def golpes(d):
    p, n = struct.unpack_from("<IH", d, 0x64)
    return [d[p + 56 * i:p + 56 * i + 0x1E] + d[p + 56 * i + 0x22:p + 56 * i + 56] for i in range(n)]  # sem o numero do primeiro efeito, que anda quando entra um


def efeitos_dos_golpes(d):
    p, n = struct.unpack_from("<IH", d, 0x64)
    e, = struct.unpack_from("<I", d, 0x6A)
    out = []
    for i in range(n):
        q, k = struct.unpack_from("<HH", d, p + 56 * i + 0x1E)
        out.append([d[e + 48 * z:e + 48 * z + 48] for z in range(k, k + q)])
    return out


def faltas_do_item(jogo, k, x, ficha):
    n = g.arquivo(k, x)
    d, b = jogo.ler(n, "itm"), jogo.ler(x["base"], "itm")
    if not d or not b:
        yield "nao existe" if b else f"a base {x['base']} nao existe"
        return
    num = lambda a: struct.unpack_from("<I", d, a)[0]  # noqa: E731
    so = x["tipo"] == "bônus"
    certo = [] if so else [e for e in o.efeitos(b) if e[0] != 7]
    certo += [tuple(x["efeito"])] if "efeito" in x else []
    if sorted(e for e in o.efeitos(d) if e[0] != 7) != sorted(certo):
        yield f"efeitos {[e for e in o.efeitos(d) if e[0] != 7]}, e nao {certo}"
    lugar, dado = LUGAR.get(struct.unpack_from("<H", b, 0x1C)[0], 0x10), x.get("cores", {})
    pintar = {} if so else {e[2]: ficha[e[2] % 16] for e in o.efeitos(b) if e[0] == 7 and e[2] % 16 < 7}
    pintar |= {lugar + PARTE[p]: c for p, c in dado.items()}
    if (tem := {e[2]: e[1] for e in o.efeitos(d) if e[0] == 7 and e[2] % 16 < 7}) != pintar:
        yield f"cores {tem}, e nao {pintar}"
    velhos = [bytearray(z) for z in golpes(b)]
    for z in velhos:
        struct.pack_into("<h", z, 0x14, struct.unpack_from("<h", z, 0x14)[0] + x.get("soma", 0))
    if golpes(d) != velhos or efeitos_dos_golpes(d) != efeitos_dos_golpes(b):
        yield "o golpe nao e o da base mais o do dado"
    if num(0x34):
        yield f"preco {num(0x34)}, e nao 0"
    for a, z in ((0x18, 0x22), (0x24, 0x34), (0x38, 0x3A), (0x42, 0x44), (0x4C, 0x50), (0x60, 0x64)):
        if d[a:z] != b[a:z]:
            yield f"o campo 0x{a:x} mudou"
    if "figura" in x and d[0x22:0x24].decode("latin-1") != x["figura"] or "figura" not in x and d[0x22:0x24] != b[0x22:0x24]:
        yield "figura no corpo errada"
    if res(d, 0x3A) != n or not jogo.ler(n, "bam"):
        yield "sem o icone"
    if not jogo.ler(res(d, 0x58), "bam"):
        yield f"a imagem da descricao {res(d, 0x58)} nao existe"
    if {jogo.txt(num(8)), jogo.txt(num(0xC))} != {x["nome"]}:
        yield f"nome {jogo.txt(num(0xC))!r}"
    for a in (0x50, 0x54):
        t = jogo.txt(num(a))
        est = t[t.find("ESTATÍSTICAS:"):] if "ESTATÍSTICAS:" in t else ""
        if not t.startswith(x["descricao"] + "\n\nESTATÍSTICAS:\n\n"):
            yield f"texto 0x{a:x}: {t[:60]!r}"
        if ("diz" in x and f"- {x['diz']}\n" not in est) or (x.get("soma") and f"PACA0: +{x['soma']}\n" not in est) or not est.endswith(f"Peso: {num(0x4C)}"):
            yield f"estatisticas 0x{a:x}: {est!r}"


def fichas(pasta):
    return {f.stem.upper(): f.read_bytes() for f in (pasta / "characters").iterdir() if f.suffix.lower() == ".chr" and f.stem.upper() in o.QUEM}


def faltas(jogo, pasta, itens, monte):
    todas = fichas(pasta)
    for n, i in g.NUM.items():
        if n not in todas:
            yield f"sem a ficha {n}"
            return
        p, t = struct.unpack_from("<II", todas[n], 0x28)
        marcas = [struct.unpack_from("<I", e, 0x14)[0] for e in Ficha(todas[n][p:p + t]).efeitos if variavel(e) == g.MARCA]
        if marcas != [i] or p + t != len(todas[n]):
            yield f"{n}: marca {marcas}, e nao [{i}]"
    gente = o.da_pasta(jogo, pasta)
    for k, x in itens.items():
        yield from (f"{k} ({g.arquivo(k, x)}): {f}" for f in faltas_do_item(jogo, k, x, cores_da_ficha(todas[x["dono"]])))
        d, p = jogo.ler(g.arquivo(k, x), "itm"), gente[x["dono"]]
        if d and (o.barrado(d, p) or o.barrado(d, (*p[:2], 0, *p[3:]))):
            yield f"{k}: {o.QUEM[x['dono']]} nao pode usar"
    are = jogo.ler(PROPRIO, "are")
    if (tem := ler_monte(are, g.MONTE)) != g.lista_do_monte(itens, monte):
        yield f"o monte deles tem {len(tem or [])} itens, e nao os {len(monte)} do monte.json na ordem"
    co, cn = struct.unpack_from("<IH", are, 0x70)
    ligado = {are[c:c + 32].split(b"\0")[0].decode("latin-1").upper(): not struct.unpack_from("<I", are, c + 0x28)[0] & DESLIGADO for c in range(co, co + 192 * cn, 192)}
    if ligado.get("UVARSEN") is not True or ligado.get(g.MONTE) is not False or len(ligado) != cn:
        yield f"montes ligados: {ligado}"
    if len(ler_monte(are) or []) < 40:
        yield "o monte do 730 perdeu itens"
    if jogo.ler(PROPRIO, "bcs").count(g.MONTE.encode()) < 38:
        yield "o roteiro da oh9310 nao troca os montes"
    nossos = re.compile(b"(?i)(?<![a-z0-9_])(" + b"|".join(g.arquivo(k, x).encode() for k, x in itens.items()) + b")(?![a-z0-9_])")
    for t in ("bcs", "dlg", "2da"):
        yield from (f"{n}.{t} cita {m[1].decode()}" for n in jogo.nomes(t) if (m := nossos.search(jogo.ler(n, t))))


def main(argv=None):
    pasta = Path((argv or sys.argv[1:])[0]).expanduser()
    itens, monte = o.ler()[4], json.loads((o.DADOS / "monte.json").read_text(encoding="utf-8"))["monte"]
    r = list(faltas(Leitor(pasta), pasta, itens, monte))
    print(*r, f"{len(itens)} itens e {len(monte)} pecas no monte; {len(r)} falta(s)", sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
