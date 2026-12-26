#!/usr/bin/env python3
"""armadilhas.py - P275: toda armadilha da saga (chao, bau, porta), a dificuldade e o que ela faz, para separar magica de mecanica. So le.

Uso: python3 ferramentas/armadilhas.py JOGO [--json ARQ] [--magias]     --magias: conta por magia lancada, com o nome
O arquivo da area nao diz o tipo; sai do roteiro dela, pelo que ele lanca:
  magica    feitico com nome proprio (Teia, Bola de Fogo, Glifo de Protecao)
  mecanica  efeito sem nome, ou chamado so "Armadilha", com dano fisico, de projetil ou veneno (dardo, flecha, lamina)
  duvidosa  efeito sem nome sem nada disso (so fogo, acido, atordoar): fica a parte; as que sao armadilha estao em DECIDIDAS, as outras sao cenario e ninguem as desarma por aqui
  nenhuma   nao lanca nada: alarme de roubo, conversa, porta, cena. Nao e armadilha de desarmar
Dificuldade 100 ou mais: o jogo quis que ninguem desarme.
Saida 0 = lista feita; 2 = nao e jogo.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontes_armadilha import efeitos  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from matriz_mods import jogo_da_area  # noqa: E402

TIPOS = ("magica", "mecanica", "duvidosa", "nenhuma")
# dano (metade alta do parametro 2 do efeito 12): 0 esmagar, 0x10 perfurar, 0x20 veneno, 0x80 projetil, 0x100 cortar
# as 71 sem regra, vistas uma a uma em 26/12: acido que paralisa (spin708) e medo (spin772) sao armadilha; o resto e cenario ou cena (lodo da Durlag, fossos do Trono, passagens do Icewind Dale 2)
DECIDIDAS = {"spin708": "mecanica", "spin772": "magica"}
FISICO = {0, 0x10, 0x20, 0x80, 0x100}

# lugar da tabela, quantos (e o formato), tamanho; e dentro de cada um: marca de armada, dificuldade de achar, de desarmar, roteiro
TABELAS = {"chao": (0x5C, 0x5A, "H", 0xC4, 0x6C, 0x68, 0x6A, 0x7C), "bau": (0x70, 0x74, "H", 0xC0, 0x30, 0x2C, 0x2E, 0x48), "porta": (0xA8, 0xA4, "I", 0xC8, 0x70, 0x6C, 0x6E, 0x80)}


def da_area(d):
    """[(tipo, nome, achar, desarmar, roteiro)] das armadas; no chao so o tipo 0 (gatilho com armadilha)"""
    if d[:8] != b"AREAV1.0":
        return []
    out = []
    for t, (o, n, f, tam, arm, ach, des, rot) in TABELAS.items():
        ini, q = struct.unpack_from("<I", d, o)[0], struct.unpack_from("<" + f, d, n)[0]
        for i in range(q):
            b = d[ini + i * tam:ini + (i + 1) * tam]
            if len(b) < tam or not struct.unpack_from("<H", b, arm)[0] or t == "chao" and struct.unpack_from("<H", b, 0x20)[0]:
                continue
            out.append((t, b[:32].split(b"\0")[0].decode("latin1"), struct.unpack_from("<H", b, ach)[0], struct.unpack_from("<H", b, des)[0], res(b[rot:rot + 8])))
    return out


def acoes(bcs, nomes):
    """[(acao, [textos])] de um roteiro compilado; a magia dada por numero (SPELL.IDS) vira nome de arquivo"""
    out = []
    for n, resto in re.findall(rb"AC\n(\d+)(OB.*?)AC\n", bcs, re.S):
        n, tx = nomes.get(int(n), n.decode()), [x.decode("latin1").lower() for x in re.findall(rb'"([^"]*)"', resto) if x]
        num = re.findall(rb"OB\n(-?\d+) ", resto)
        if "Spell" in n and num and 1000 <= int(num[-1]) < 5000:
            tx.append(("", "sppr", "spwi", "spin", "spcl")[int(num[-1]) // 1000] + num[-1].decode()[1:])
        out.append((n, tx))
    return out


def classe(magias, nome, efs):
    """a armadilha que lanca um feitico de verdade e magica mesmo com dardo junto"""
    if not magias:
        return "nenhuma"
    if any(nome[m] and nome[m] != "Armadilha" for m in magias):
        return "magica"
    if any(o == 12 and modo >> 16 in FISICO or o == 25 for m in magias for o, _, modo, _ in efs(m)):
        return "mecanica"
    return next((DECIDIDAS[m] for m in magias if m in DECIDIDAS), "duvidosa")


def levantar(l):
    ids = {}
    for x in l.ler("action", "ids").decode("latin1").splitlines():
        if m := re.match(r"\s*(\d+)\s+(\w+)\(", x):
            ids.setdefault(int(m[1]), m[2])
    ha, spl, feitos, out, nome_de, efs_de = set(l.nomes("bcs")), set(l.nomes("spl")), {}, [], {}, {}
    for a in l.nomes("are"):
        for t, nome, ach, des, r in da_area(l.ler(a, "are")):
            if r not in feitos:
                ac = acoes(l.ler(r, "bcs"), ids) if r in ha else None
                feitos[r] = (None, None) if ac is None else (sorted({s for n, tx in ac if "Spell" in n for s in tx if s in spl}), sorted({n for n, _ in ac}))
            m, f = feitos[r]
            for s in m or ():
                if s not in nome_de:
                    d = l.ler(s, "spl")
                    nome_de[s], efs_de[s] = l.txt(struct.unpack_from("<i", d, 8)[0]) if len(d) > 12 else "", efeitos(d, "spl")
            out.append({"area": a, "tipo": t, "nome": nome, "achar": ach, "desarmar": des, "roteiro": r, "magias": m, "acoes": f, "classe": classe(m, nome_de, efs_de.get), "jogo": jogo_da_area(a) or "fora"})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--magias", action="store_true")
    a = ap.parse_args()
    if not (a.jogo / "chitin.key").is_file():
        print(f"{a.jogo}: nao e pasta de jogo")
        return 2
    l = Leitor(a.jogo)
    v = levantar(l)
    if a.json:
        a.json.write_text(json.dumps(v, ensure_ascii=False, indent=0))
    print(len(v), "armadilhas:", dict(collections.Counter(x["tipo"] for x in v)), "| sem roteiro", sum(x["magias"] is None for x in v), "| com magia", sum(bool(x["magias"]) for x in v),
          "| so outras acoes", sum(x["magias"] == [] for x in v), "| nao se desarma (100)", sum(x["desarmar"] >= 100 for x in v))
    c = collections.Counter((x["jogo"], x["classe"], x["desarmar"] < 100) for x in v)
    print("| Jogo |", *(f"{t} |" for t in TIPOS)), print("|" + "---|" * (len(TIPOS) + 1))
    for j in sorted({x["jogo"] for x in v}):
        print(f"| {j} |", *(f"{c[j, t, True]} (+{c[j, t, False]} de dificuldade 100) |" if c[j, t, False] else f"{c[j, t, True]} |" for t in TIPOS))
    for x in sorted({(x["jogo"], x["area"], x["tipo"], x["nome"], " ".join(x["magias"])) for x in v if x["classe"] == "duvidosa"}):
        print("duvidosa:", *x)
    if a.magias:
        c = collections.Counter(m for x in v for m in x["magias"] or ())
        nome = {m: l.txt(struct.unpack_from("<i", l.ler(m, "spl"), 8)[0]) for m in c}
        print(*(f"{m}={nome[m]}:{n}" for m, n in c.most_common()), sep=" | ")
        print("sem magia:", collections.Counter(" ".join(x["acoes"])[:110] for x in v if x["magias"] == []).most_common(14))
    return 0


if __name__ == "__main__":
    sys.exit(main())
