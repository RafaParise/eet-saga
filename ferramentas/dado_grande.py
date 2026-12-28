#!/usr/bin/env python3
"""dado_grande.py - P308: o dado contra criaturas grandes do livro (Player's Handbook, tabela 44, coluna S-M / L), que o jogo nunca teve.

O item so guarda um dado. A diferenca entre a media do dado grande e a do dado da arma no jogo entra como o efeito 179 (dano por tipo de criatura), que o motor soma no golpe ("Special Bonus", provar_contra_raca.py, 28/12).
Quem e grande: docs/tamanho-dos-monstros.json (Monstrous Manual, raca e classe). Regras de conta, escritas aqui para nao se perderem:
- meio ponto arredonda para cima: o efeito so aceita numero inteiro, e para cima ou para baixo erra-se o mesmo meio ponto;
- arma que no livro PERDE contra grandes (clava, maca, martelo, adaga, dardo) fica como esta: o pedido e que nenhuma arma original perca forca (P309). Desvio escrito em docs/ARMAS-LIVROS.md;
- tamanho misturado numa classe so: vale o da maioria das criaturas (gnoll e wyvern contam como grandes; observador e demonio, nao). Sem fonte: nao e grande.
Vale para os inimigos tambem: e a mesma arma. Com duas armas, o bonus da mao direita entra no golpe da esquerda (medido): e do motor.

Uso: python3 ferramentas/dado_grande.py montar JOGO PASTA --tph ARQ     (antes de instalar o componente 2110, depois do 2100)
     python3 ferramentas/dado_grande.py conferir JOGO                   saida 0 = toda arma da tabela tem o bonus certo contra cada raca grande, e o texto diz
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
TAMANHOS = AQUI.parent / "docs/tamanho-dos-monstros.json"
RACA, CLASSE = 4, 5
MAIORIA = {"GNOLL": "GNOLL/GNOLL", "WYVERN": "WYVERN/WYVERN"}  # classe misturada em que a maioria e grande
# (pericia, duas maos): (dado do jogo, dado do livro contra grandes); dado = (quantos, faces, mais)
TABELA = {(90, False): ((1, 8, 0), (1, 12, 0)),   # longa
          (89, False): ((2, 4, 0), (1, 12, 0)),   # bastarda em uma mao
          (89, True): ((2, 4, 0), (2, 8, 0)),     # bastarda em duas maos (componente 2100)
          (93, True): ((1, 10, 0), (3, 6, 0)),    # de duas maos
          (94, False): ((1, 10, 0), (1, 12, 0)),  # katana
          (91, False): ((1, 6, 0), (1, 8, 0)),    # curta
          (98, True): ((1, 8, 1), (2, 6, 0)),     # lanca de duas maos (componente 2070)
          (99, True): ((1, 10, 0), (2, 6, 0)),    # alabarda
          (97, True): ((2, 4, 0), (1, 10, 0))}    # malho (Combat & Tactics)
MANGUAL = ((1, 6, 1), (2, 4, 0))  # tipo 23; a estrela da manha (22) e do mesmo grupo e perde
LINHA = "Dano contra criaturas grandes"


def media2(d):
    """o dobro da media, para nao haver fracao"""
    n, f, b = d
    return n * (f + 1) + 2 * b


def ganho(b):
    """quanto a arma ganha contra grandes; 0 = nada a fazer"""
    if b[:4] != b"ITM " or len(b) < 0x72:
        return 0
    o, n = struct.unpack_from("<IH", b, 0x64)
    tipos = [b[o + 0x38 * i] for i in range(n)]
    if not tipos or tipos[0] != 1 or 2 in tipos:  # a que se arremessa tem o dado de uma mao so
        return 0
    if b[0x31] == 100:
        par = MANGUAL if struct.unpack_from("<H", b, 0x1C)[0] == 23 else None
    else:
        par = TABELA.get((b[0x31], bool(struct.unpack_from("<I", b, 0x18)[0] & 2)))
    return max(0, (media2(par[1]) - media2(par[0]) + 1) // 2) if par else 0


def marcas(d=None):
    """[(numero, arquivo IDS, e grande?)] na ordem: as classes primeiro, porque o motor fica com a primeira que serve"""
    d = d or json.loads(TAMANHOS.read_text())
    sim = lambda v: v.get("grande") == "sim"  # noqa: E731
    racas = {k: v for k, v in d["raca"].items() if sim(v) or k in MAIORIA}
    por_classe = {}
    for k, v in d["classe"].items():
        raca, _, _ = k.partition("/")
        if v["tamanho"] == "sem fonte":
            continue
        grande = sim(v) or k in MAIORIA.values()
        por_classe.setdefault(v["id"], {})[raca] = (grande, v.get("criaturas") or 0)
    mistas = {k for k, v in d["raca"].items() if v.get("grande") == "depende da classe"}
    # raca mista: vale a raca inteira se a maioria das criaturas dela e grande, e as classes pequenas saem com 0; senao, so as classes grandes
    fora, dentro = [], []
    for r in sorted(mistas):
        cs = [(i, *x[r]) for i, x in por_classe.items() if r in x]
        v = d["raca"][r]  # quem nao tem classe na tabela segue o tamanho da ficha da raca; sem ficha, nao conta
        resto = v["criaturas"] - v["sem_fonte"] - sum(q for _, _, q in cs)
        base = 1 if re.search(r"\((?:[^():]*: )?(?:L|H|G|Large|Huge)\b", v["fonte"]) else -1 if re.search(r"\((?:[^():]*: )?(?:T|S|M)\b", v["fonte"]) else 0
        if resto * base + sum(q if g else -q for _, g, q in cs) > 0:
            racas[r] = d["raca"][r]
            fora += [i for i, g, _ in cs if not g]
        else:
            dentro += [i for i, g, _ in cs if g]
    # a classe e um numero so para todas as racas: so entra se nenhuma outra raca a usa no sentido contrario com mais criaturas
    def saldo(i):
        return sum(q if g else -q for g, q in por_classe[i].values())
    return ([(i, CLASSE, False) for i in sorted(set(fora)) if i != 255 and saldo(i) <= 0] + [(i, CLASSE, True) for i in sorted(set(dentro)) if i > 21 and i != 255 and saldo(i) > 0]
            + sorted((v["id"], RACA, True) for v in racas.values()))


def e_grande(raca, classe, ms):
    """o alvo recebe o bonus? a primeira marca que serve decide, como no motor"""
    return next((g for i, ids, g in ms if (i, ids) in ((raca, RACA), (classe, CLASSE))), False)


def marcar(b, mais, ms):
    """o .itm com um efeito 179 por marca, enquanto a arma esta na mao"""
    b = bytearray(b)
    oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
    fx = b"".join(struct.pack("<HBBiIBBIBB8sIIiII", 179, 1, 0, i, ids, 2, 0, 0, 100, 0, b"", 0, 0, 0, 0, mais if g else 0) for i, ids, g in ms)
    p = oe + 0x30 * (ini + q)
    b[p:p] = fx
    struct.pack_into("<H", b, 0x70, q + len(ms))
    o, n = struct.unpack_from("<IH", b, 0x64)
    for i in range(n):  # os golpes guardam o numero do primeiro efeito deles
        k = o + 0x38 * i + 0x20
        if (v := struct.unpack_from("<H", b, k)[0]) >= ini + q:
            struct.pack_into("<H", b, k, v + len(ms))
    if o > p:
        struct.pack_into("<I", b, 0x64, o + len(fx))
    return bytes(b)


def tem(b):
    """[(numero, arquivo IDS, bonus)] dos 179 que valem com a arma na mao"""
    oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
    out = []
    for i in range(ini, ini + q):
        p = oe + 0x30 * i
        if struct.unpack_from("<H", b, p)[0] == 179:
            out.append((*struct.unpack_from("<iI", b, p + 4), struct.unpack_from("<I", b, p + 0x2C)[0]))
    return out


def texto(t, mais):
    """a linha nova logo abaixo da do dano; descricao sem ficha fica como esta"""
    if LINHA in t:
        return t
    return re.sub(r"(?m)^( *)(Dano(?: \([^)\n]*\))? *: *\d+[dD]\d+.*)$", lambda m: f"{m[0]}\n{m[1]}{LINHA}: +{mais}", t, count=1)


def armas(l):
    for n in l.nomes("itm"):
        b = l.ler(n, "itm")
        if g := ganho(b):
            yield n, b, g


def montar(jogo, pasta, arq):
    from lojas_itens import Leitor
    l, ms = Leitor(jogo), marcas()
    pasta.mkdir(parents=True)
    L = ["// dado_grande.tph - P308, gerado na hora por ferramentas/dado_grande.py montar; nao editar a mao", "COPY ~univo_eet/dado_grande~ ~override~"]
    conta, sem, vistos = {}, 0, {}
    for n, b, g in armas(l):
        (pasta / f"{n}.itm").write_bytes(marcar(b, g, ms))
        conta[g] = conta.get(g, 0) + 1
        ref, = struct.unpack_from("<i", b, 0x54)
        t = l.txt(ref)
        novo = texto(t, g)
        if novo == t:
            sem += bool(t)
        elif "~" in t:
            sys.exit(f"{n}: til solto na descricao")
        else:
            vistos.setdefault((ref, g), (novo, []))[1].append(n)
    for novo, ns in vistos.values():
        L += [f"COPY_EXISTING ~{ns[0]}.itm~ ~override~", f"  SAY DESC ~{novo}~", "  READ_LONG 0x54 uv_ref"] + [f"COPY_EXISTING ~{x}.itm~ ~override~ WRITE_LONG 0x54 uv_ref" for x in ns[1:]]
    arq.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{sum(conta.values())} armas ({', '.join(f'+{k}: {v}' for k, v in sorted(conta.items()))}), {len(ms)} marcas em cada; {sem} com descricao sem ficha")
    return 0


def conferir(jogo):
    from lojas_itens import Leitor
    l, ms, ruins, vistas = Leitor(jogo), marcas(), [], 0
    for n, b, g in armas(l):
        vistas += 1
        certo = [(i, ids, g if s else 0) for i, ids, s in ms]
        if tem(b)[-len(ms):] != certo:
            ruins.append(f"{n}: {len(tem(b))} marcas, o certo sao {len(ms)} com +{g}")
        t = l.txt(struct.unpack_from("<i", b, 0x54)[0])
        if texto(t, g) != t or (LINHA in t and f"{LINHA}: +{g}" not in t):
            ruins.append(f"{n}: o texto nao diz +{g}")
    print(*ruins[:40], f"{vistas} armas, {len(ruins)} erro(s)", sep="\n")
    return 1 if ruins or not vistas else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["montar", "conferir", "marcas"])
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--tph", type=Path)
    a = ap.parse_args(argv)
    if a.acao == "marcas":
        d = json.loads(TAMANHOS.read_text())
        nome = {(v["id"], RACA): k for k, v in d["raca"].items()} | {(v["id"], CLASSE): k for k, v in d["classe"].items()}
        print(*(f"{'classe' if ids == CLASSE else 'raca':6} {i:3} {nome[i, ids]:28} {'grande' if g else 'nao'}" for i, ids, g in marcas()), sep="\n")
        return 0
    if a.acao == "conferir":
        return conferir(a.jogo)
    if not a.pasta or not a.tph:
        ap.error("montar pede PASTA e --tph")
    return montar(a.jogo, a.pasta, a.tph)


if __name__ == "__main__":
    sys.exit(main())
