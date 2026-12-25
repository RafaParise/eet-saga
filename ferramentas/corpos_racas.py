#!/usr/bin/env python3
"""corpos_racas.py JOGO [--md ARQ] - que corpo e que figura cada raca, classe e sexo usa, e quais racas dividem o mesmo (P119).

Compara por CONTEUDO (nao por nome) os arquivos de animacao, em cada nivel de armadura, dos modelos novos e dos do BG1.
A figura do inventario e comparada pelo DESENHO (figuras.py): byte igual nao serve, porque so a cabeca trocada ja muda o arquivo.
Le o que esta INSTALADO no jogo, nunca a pasta do gerador (~/Jogos/_corpos): senao aprova um jogo que nem tem os corpos.
Saida 0 = nenhuma raca jogavel divide corpo nem figura com outra (salvo motivo escrito em docs/figuras-motivos.json), e todas tem corpo; 1 = divide ou falta (lista na tela). So le.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figuras  # noqa: E402
import gerar_aparencias as g  # noqa: E402

NOMES = [r[0] for r in g.RACAS]


def resumo(b):
    return hashlib.sha1(b).hexdigest()[:12]


def repetidos(linhas, campo):
    """{(modelo, classe, sexo, nivel): [grupos de racas com o mesmo conteudo]}"""
    d = {}
    for x in linhas:
        if x[campo]:
            d.setdefault((x["era"], x["classe"], x["sexo"], x["nivel"]), {}).setdefault(x[campo], []).append(x["raca"])
    return {k: gs for k, v in d.items() if (gs := [sorted(r) for r in v.values() if len(r) > 1])}


def sem_motivo(repetido, motivos):
    """os casos de repetidos() que ninguem explicou"""
    return {k: r for k, gs in repetido.items() if (r := [x for x in gs if f"{k[0]}:{'='.join(x)}" not in motivos])}


def coleta(f):
    todos = sorted({n for n, t in f.k.r if t == g.BAM} | {n[:-4] for n in f.k.ov if n.endswith(".BAM")})
    linhas = []
    for r in range(len(g.RACAS)):
        for s in (0, 1):
            for c, classe in enumerate(g.CLASSES):
                num = g.numero(r, s, c)
                for era, n in (("novo", num), ("BG1", g.BG1.get(num) if r < 6 else None)):
                    ini = f.ini(n) if n and era == "novo" else (f.np / "bg1_ini" / f"{n:04x}.ini").read_text(encoding="latin1") if n else None
                    if not ini:
                        continue
                    rr, fig = g.valor(ini, "resref"), g.valor(ini, "resref_paperdoll") or g.valor(ini, "resref")
                    if era == "BG1" and rr not in f.bg1:
                        rr = rr[:3] + "S"
                    for nivel in range(1, int(g.valor(ini, "armor_max_code") or 4) + 1):
                        if era == "novo":
                            esp = g.valor(ini, "resref_armor_specific")
                            rn = rr[:3] + esp if nivel == 4 and esp and f.tem(f"{rr[:3]}{esp}4G1", g.BAM) else rr
                            arqs = [f.k.pega(a, g.BAM) for a in todos if a.startswith(f"{rn}{nivel}") and not a.endswith("INV")]
                        else:
                            rn = rr
                            arqs = [f.bg1[rr][a].read_bytes() for a in sorted(f.bg1[rr]) if a.startswith(str(nivel))]
                        # quem manda na figura e o resref_paperdoll do INI; o nome do corpo so serve quando ele falta
                        inv = next((f.figura(x) for q in (fig, rn, rr) if (x := f"{q}{nivel}INV") in f.dolls or f.tem(x, g.BAM)), None)
                        linhas.append(dict(raca=NOMES[r], sexo="HM"[s], classe=classe[0], era=era, nivel=nivel, nome=rn, n=len(arqs),
                                           corpo=resumo(b"".join(arqs)) if arqs else None, figura=resumo(inv) if inv else None))
    return linhas


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo")
    a.add_argument("--md")
    a = a.parse_args()
    f = g.Fonte(a.jogo, corpos=False)
    linhas = coleta(f)
    motivos = json.loads(figuras.MOTIVOS.read_text(encoding="utf-8")) if figuras.MOTIVOS.exists() else {}
    corpo, figura = (sem_motivo(repetidos(linhas, x), motivos) for x in ("corpo", "figura"))
    desenhos, faltam = figuras.coleta(f)
    quase = [x for x in figuras.pares(desenhos) if x["veredito"] and f"{x['era']}:{x['par']}" not in motivos]
    t = ["| Modelo | Classe | Sexo | " + " | ".join(NOMES) + " |", "|" + "---|" * (3 + len(NOMES))]
    for era in ("novo", "BG1"):
        for classe in [c[0] for c in g.CLASSES]:
            for s in "HM":
                cel = [next((f"{x['nome']}" for x in linhas if (x["era"], x["classe"], x["sexo"], x["raca"], x["nivel"]) == (era, classe, s, n, 1)), "-") for n in NOMES]
                if set(cel) != {"-"}:
                    t.append(f"| {era} | {classe} | {s} | " + " | ".join(cel) + " |")
    print("\n".join(t))
    for nome, d in (("corpo", corpo), ("figura do inventario", figura)):
        pares = {}
        for k, gs in d.items():
            for x in gs:
                pares.setdefault(" = ".join(x), []).append(k)
        print(f"\n{nome}: {sum(map(len, d.values()))} caso(s) de racas com o mesmo conteudo")
        for p, ks in sorted(pares.items()):
            print(f"  {p}: {len(ks)} ({', '.join(sorted({f'{k[0]} {k[1]}' for k in ks}))})")
    print(f"\nfigura do inventario com o mesmo desenho: {len(quase)} caso(s) (lista: figuras.py JOGO --md ARQ)")
    for era, sexo, racas in figuras.familias(quase):
        print(f"  {era} {sexo}: {', '.join(racas)}")
    print("\ncom motivo escrito:", "; ".join(motivos) or "nenhum")
    print(f"\nraca jogavel sem corpo neste jogo: {', '.join(faltam) or 'nenhuma'}")
    if a.md:
        Path(a.md).write_text("\n".join(t) + "\n")
    return bool(corpo or figura or quase or faltam)


if __name__ == "__main__":
    sys.exit(main())
