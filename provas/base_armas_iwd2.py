#!/usr/bin/env python3
"""base_armas_iwd2.py - P308: o dado de base de cada arma que veio do Icewind Dale 2, contra o da arma comum do BG e o do Player's Handbook (so le; ~10 s).

Origem: os itens que o mod iwd2_eet CRIOU (o UNINSTALL dele); as copias a venda (uvj*) seguem o original. Arma comum: lida da propria copia, nunca escrita aqui.
Magia da arma = o bonus de acerto do golpe; na obra-prima (encanto 0 no campo 0x60) o acerto pode nao somar no dano. O campo 0x60 nao serve de magia: neste mod ele diz so contra quem a arma
acerta (5 numa arma +1). Base = dano menos magia. A arma que se arremessa e comparada com a de arremesso tambem no golpe de perto.
Uso: python3 base_armas_iwd2.py COPIA PASTA_DE_SAIDA     Saida 0 = escrito; 2 = faltou o mod, a arma comum ou o tipo de alguma arma
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
FONTE = "https://regalgoblins.com/2erules/PHB/DD01624.htm"
SEM = "não está na tabela"
# (pericia, categoria, duas maos, modo): (tipo, arma comum do BG, dado do livro contra medio)
BASE = {(89, 20, False, "corpo"): ("espada bastarda", "sw1h01", "1d8 em uma mão, 2d4 em duas"), (90, 20, False, "corpo"): ("espada longa", "sw1h04", "1d8"),
        (91, 19, False, "corpo"): ("espada curta", "sw1h07", "1d6"), (92, 25, False, "corpo"): ("machado de batalha", "ax1h01", "1d8"),
        (92, 25, False, "arremesso"): ("machado de arremesso", "ax1h04", "1d6"), (92, 25, True, "corpo"): ("machado de duas mãos", "cdax2h1", SEM), (92, 25, True, "arremesso"): ("machado de duas mãos", "cdax2h1", SEM),
        (93, 20, True, "corpo"): ("montante", "sw2h01", "1d10"), (94, 20, False, "corpo"): ("katana", "sw1h43", SEM), (95, 20, False, "corpo"): ("cimitarra", "sw1h20", "1d8"),
        (96, 16, False, "corpo"): ("adaga", "dagg01", "1d4"), (96, 16, False, "arremesso"): ("adaga de arremesso", "dagg05", "1d4"),
        (97, 21, False, "corpo"): ("martelo de guerra", "hamm01", "1d4+1"), (97, 21, False, "arremesso"): ("martelo de arremesso", "hamm01", "1d4+1"),
        (98, 29, True, "corpo"): ("lança", "sper01", "1d6 em uma mão"), (99, 30, True, "corpo"): ("alabarda", "halb01", "1d10"),
        (100, 22, False, "corpo"): ("estrela da manhã", "blun06", "2d4"), (100, 23, False, "corpo"): ("mangual", "blun02", "1d6+1"), (101, 17, False, "corpo"): ("maça", "blun04", "1d6+1"),
        (102, 26, True, "corpo"): ("cajado", "staf01", "1d6"), (102, 26, False, "corpo"): ("cajado", "staf01", "1d6"), (106, 24, False, "arremesso"): ("dardo", "dart01", "1d3"), (115, 17, False, "corpo"): ("clava", "blun01", "1d6")}
FALTA, DADO, JULGAR, IGUAL = "falta a base", "outro dado", "a julgar", "igual"


def golpes(d):
    """[(modo, dados, faces, bonus, acerto)] de corpo e de arremesso, sem repetir"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    out = []
    for p in range(o, o + 0x38 * n, 0x38):
        if d[p] in (1, 2):
            acerto, faces = struct.unpack_from("<hB", d, p + 0x14)
            g = ("corpo" if d[p] == 1 else "arremesso", d[p + 0x18], faces, struct.unpack_from("<h", d, p + 0x1A)[0], acerto)
            if g not in out:
                out.append(g)
    return out


def julgar(g, enc, comum):
    """(classe, bonus que devia ter ou None) de um golpe; comum = (dados, faces, bonus)"""
    _, n, f, b, acerto = g
    if (n, f) != comum[:2]:
        return DADO, None
    magia = {acerto} | ({0} if not enc else set())
    if b - comum[2] in magia:
        return IGUAL, b
    if comum[2] > 0 and b in magia:  # so a magia: a soma da arma comum ficou de fora
        return FALTA, b + comum[2]
    return JULGAR, None


def rotulo(tipo, modo):
    if "arremesso" in tipo:
        return tipo + (", golpe de perto" if modo == "corpo" else "")
    return tipo + (" (arremessado)" if modo == "arremesso" else "")


def escreve(n, f, b):
    return f"{n}d{f}" + (f"{b:+d}" if b else "")


def do_mod(copia):
    """os itens que o iwd2_eet criou, pelo registro de desinstalar; os que ele so mudou tem copia de seguranca ao lado"""
    z = copia / "weidu_external/iwd2_eet/backup/0"
    velhos = {x.name.lower() for x in z.iterdir()}
    return {i for i in re.findall(r"override[/\\]([^/\\\s]+)\.itm", (z / "UNINSTALL.0").read_text(encoding="latin-1").lower()) if i + ".itm" not in velhos}


def medir(l, itens, gemeas):
    """[{...}] uma linha por golpe de arma, mais o que ficou de fora {motivo: [item]}"""
    comum = {}
    for tipo, i, _ in BASE.values():
        d = l.ler(i, "itm")
        if len(d) < 0x72 or struct.unpack_from("<I", d, 0x60)[0]:
            raise LookupError(f"{i} ({tipo}) nao e a arma comum nesta copia")
        comum[i] = golpes(d)[0][1:4]
    out, fora = [], collections.defaultdict(list)
    for i in itens:
        d = l.ler(i, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72 or not (89 <= d[0x31] <= 110 or d[0x31] == 115):
            continue
        if not golpes(d):
            fora["lançador: o dado está na munição"].append(i)
            continue
        flags, cat = struct.unpack_from("<IH", d, 0x18)
        enc, texto = struct.unpack_from("<I", d, 0x60)[0], l.txt(struct.unpack_from("<i", d, 0x54)[0])
        joga = any(g[0] == "arremesso" for g in golpes(d))
        for g in golpes(d):
            b = BASE.get((d[0x31], cat, bool(flags & 2), "arremesso" if joga else g[0]))
            if not b:
                fora["tipo sem arma comum"].append(i)
                continue
            classe, devia = julgar(g, enc, comum[b[1]])
            out.append({"item": i, "nome": (l.txt(struct.unpack_from("<i", d, 0xC)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0])).strip(), "tipo": b[0], "modo": g[0], "encanto": enc, "acerto": g[4],
                        "hoje": escreve(*g[1:4]), "comum": escreve(*comum[b[1]]), "livro": b[2], "classe": classe, "devia": None if devia is None else escreve(*comum[b[1]][:2], devia),
                        "texto": re.findall(r"Dano[^:\n]*: *(\d+[dD]\d+(?: *\+ *\d+)?)", texto)[-1:], "copias": sorted(gemeas.get(i, [])), "larga": bool(flags & 4)})
    return out, dict(fora)


def pagina(linhas, fora, controle):
    cai = [x for x in linhas if x["larga"]]
    conta = collections.defaultdict(collections.Counter)
    for x in cai:
        conta[x["tipo"], x["modo"], x["comum"], x["livro"]][x["classe"]] += 1
    t = ["# Dado de base das armas do Icewind Dale 2 (P308)", "", "Gerado por `entregas-eet/base_armas_iwd2.py` do univo-core. Não editar à mão. **Traz nomes de itens do Icewind Dale 2, que ele ainda não jogou.**", "",
         f"Livro: Player's Handbook, tabela 44, dano contra médios ({FONTE}). A arma comum é a do BG, lida da mesma cópia do jogo.",
         "Base = dano do golpe menos a magia; magia = bônus de acerto. A coluna \"BG\" é o controle: as armas do resto da saga, pela mesma conta.", "",
         "**Machado de arremesso:** o 1d6 do IWD2 é o do livro; quem soma 1 é o do BG. Igualar é escolha, não conserto. **Maça, mangual e martelo:** o livro e o BG somam 1, e o IWD2 não.",
         "Golpe com 0 dados tira o dano de um efeito do item: ler o texto. A machadinha (`z0ax1h12`, `z0ax1h90`) não se arremessa, e o 1d6 dela é o da machadinha do livro.", "", "| Arma | Comum do BG | Livro | Armas do IWD2 | Igual | Falta a base | Outro dado | A julgar | BG: igual à comum |", "|---|---|---|---|---|---|---|---|---|"]
    for k, c in sorted(conta.items(), key=lambda z: (-z[1][FALTA], z[0])):
        b = controle.get(k[:2], {})
        t.append(f"| {rotulo(*k[:2])} | {k[2]} | {k[3]} | {sum(c.values())} | " + " | ".join(str(c[q] or "") for q in (IGUAL, FALTA, DADO, JULGAR)) + f" | {b.get(IGUAL, 0)} de {sum(b.values())} |")
    for classe, titulo in ((FALTA, "Falta a base"), (DADO, "Outro dado"), (JULGAR, "A julgar: a soma não é a da base nem a da magia")):
        t += ["", f"## {titulo}", "", "| Item | Nome | Arma | Encanto / acerto | Hoje | Devia | O texto diz | Cópias à venda |", "|---|---|---|---|---|---|---|---|"]
        t += [f"| `{x['item']}` | {x['nome'].replace('|', '/')} | {rotulo(x['tipo'], x['modo'])} | {x['encanto']} / {x['acerto']} | {x['hoje']} | {x['devia'] or ''} | {' '.join(x['texto'])} | {', '.join(x['copias'])} |"
              for x in sorted(cai, key=lambda x: (x["tipo"], x["item"])) if x["classe"] == classe]
    monstro = collections.Counter((x["tipo"], x["comum"], x["hoje"]) for x in linhas if not x["larga"] and x["classe"] != IGUAL)
    t += ["", "## Armas de criatura, que não se largam", "", f"{sum(not x['larga'] for x in linhas)} golpes, {sum(monstro.values())} diferentes da arma comum (item a item no `.json`):", "",
          "| Arma | Comum do BG | Na criatura | Golpes |", "|---|---|---|---|"] + [f"| {a} | {b} | {c} | {n} |" for (a, b, c), n in sorted(monstro.items())]
    t += ["", "## Fora da conta", ""]
    t += [f"- {m}: {len(set(v))} itens" + (f" ({', '.join('`' + i + '`' for i in sorted(set(v)))})" if m.startswith("tipo") else "") + "." for m, v in sorted(fora.items())]
    return "\n".join(t) + "\n"


def main():
    if len(sys.argv) != 3 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    from gemeas import DE
    from lojas_itens import Leitor
    copia, saida = Path(sys.argv[1]), Path(sys.argv[2])
    gemeas = collections.defaultdict(list)
    for c, o in DE.items():
        gemeas[o].append(c)
    try:
        nossos, l = do_mod(copia), Leitor(str(copia))
        linhas, fora = medir(l, sorted(nossos), gemeas)
        bg, _ = medir(l, [i for i in l.nomes("itm") if i not in nossos and i not in DE and i[:2] != "uv"], {})
    except (OSError, LookupError) as e:
        print("SEM PROVA:", e)
        return 2
    controle = collections.defaultdict(collections.Counter)
    for x in bg:
        if x["larga"]:
            controle[x["tipo"], x["modo"]][x["classe"]] += 1
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "ARMAS-DO-IWD2-BASE.md").write_text(pagina(linhas, fora, controle), encoding="utf-8")
    (saida / "armas-do-iwd2-base.json").write_text(json.dumps({"fonte": FONTE, "golpes": linhas, "fora": fora}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(linhas)} golpes de {len({x['item'] for x in linhas})} armas;", dict(collections.Counter(x["classe"] for x in linhas if x["larga"])), "| fora:", {m: len(set(v)) for m, v in fora.items()})
    return 2 if not linhas or "tipo sem arma comum" in fora else 0


if __name__ == "__main__":
    sys.exit(main())
