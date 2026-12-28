#!/usr/bin/env python3
"""provar_captura_convidado.py - P227, numa COPIA com o 1650 e 6 na equipe: na captura (Dragonspear > BG2) o convidado sai como os outros.

O Minsc e o Coran entram como 7o e 8o, o Coran com um item que ninguem mais tem; o roteiro da passagem (K#TELBGT) roda de verdade. Cobra: depois dela so o protagonista na
equipe, em area do BG2; nem Minsc nem Coran na lista de convidados, na equipe ou ao lado dele; e o item do Coran guardado, nao perdido.
Uso: python3 ferramentas/provar_captura_convidado.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou.
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_saida_convidado as s  # noqa: E402
import provar_volta as v  # noqa: E402

ITEM = "UVPROVA1"  # copia de um item comum, feita so para a prova
PARADAS = ("antes", "bg2")


def fases():
    ev = r.eval_
    cria = " ".join(f"C:CreateCreature('{s.QUEM[q]}') " + ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JumpToPoint([{1000 + 60 * i}.740]))')
                    for i, q in enumerate(("MINSC", "CORAN")))

    def entra(q):
        return (4000, True, ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JoinParty())')), (3000, False, "uvConvConvida()")
    return [(3000, True, cria), *entra("MINSC"), *entra("CORAN"),  # 1 a 5
            (2000, True, ev(f'ActionOverride("CORAN",CreateItem("{ITEM}",1,0,0))')), (500, True, "uvQuem('dois')"), (3000, True, ev("SaveGame(1)")),  # 6 a 8
            (25000, True, "C:CreateCreature('K#TELBGT')"),  # 9
            (6000, False, "uvQuem('bg2')"), (6000, True, p.OLHA + ev("SaveGame(1)")), (1000, False, "uvLog('fim')")]  # 10 a 12


def lua():
    return r.MOTOR + s.TIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    return (v.ABRE + fase(7) + "foto:dois " + fase(8) + "espera:2 saves:antes,1 " + fase(9) + "espera:4 foto:passagem " + fase(10).replace("log:", "pula:") + "foto:chegou "
            + fase(11) + "espera:4 saves:bg2,2 foto:bg2").split()


def comparar(lidas, log, bruto):
    ruim = []
    a, z = lidas["antes"], lidas["bg2"]
    if len(a["equipe"]) != 6 or ITEM not in a["fora"].get("CORAN", a["fora"].get("Coran", {"itens": []}))["itens"]:
        ruim.append("a partida nao comecou com 6 na equipe e o item com o Coran")
    if not set(z["equipe"]) <= {"Player1", "Imoen2"}:  # a Imoen do calabouco entra pela conversa, que a prova responde sozinha
        ruim.append(f"depois da captura a equipe devia ser so o protagonista (e a Imoen do calabouco): {sorted(z['equipe'])}")
    if not z["equipe"]["Player1"]["area"].startswith("AR"):
        ruim.append(f"o protagonista nao chegou ao BG2: {z['equipe']['Player1']['area']}")
    m = re.search(r"UVREF bg2 (\d+)", log)
    if not m or int(m[1]):
        ruim.append(f"convidados depois da captura: {m and m[0]}")
    # a regua e quem estava numa vaga: o K#TELBGT o deixa no save com a area vazia, fora do mundo. O convidado tem de acabar igual
    x, y = lidas["dele"], z["fora"].get("UVT0")
    if not x or not y or x != [(y["area"], y["ea"])]:
        ruim.append(f"o Coran devia acabar como quem estava numa vaga: {x}, UVT0 {y and (y['area'], y['ea'])}")
    if lidas["dobrados"]:
        ruim.append(f"em dobro no save: {lidas['dobrados']}")
    if ITEM.encode() not in bruto:
        ruim.append("o item do Coran se perdeu")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        ov = a.copia / "override"
        if not convidados.serve(a.copia) or "uvConvAbreEscolha" not in (ov / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            sys.exit("a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        comum = next(x for x in ov.iterdir() if x.suffix.lower() == ".itm" and x.stat().st_size > 114)
        item = ov / f"{ITEM}.itm"
        try:
            item.write_bytes(comum.read_bytes())
            p.jogar(a, lua(), passos(), 5)
        finally:
            item.unlink(missing_ok=True)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:dois|bg2|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(x)
        print(nome, {q: d["area"] for q, d in lidas[nome]["equipe"].items()})
    lidas["dobrados"] = s.dobrados(x)
    g = v.gam_de(x)
    b = g.read_bytes()
    o, n = struct.unpack_from("<II", b, 0x30)
    lidas["dele"] = []  # o Coran da prova, pelo item: o save tem tambem o original, na area dele
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", b, q + 4)
        if ITEM.encode() in b[co:co + ct]:
            lidas["dele"].append((p.c.txt(b[q + 0x18:q + 0x20]).upper(), b[co + 0x270]))
    import provar_passagem as pas
    bruto = g.read_bytes() + b"".join(pas.ler_sav(pas.arquivo(g.parent, "baldur.sav").read_bytes()).values())
    ruim = comparar(lidas, log, bruto)
    print(*ruim or ["na captura os convidados saem com os outros, e o que levavam fica guardado"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
