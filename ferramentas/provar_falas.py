#!/usr/bin/env python3
"""provar_falas.py - P11, numa COPIA com o party-banter: dois companheiros comentam os lugares do Vale do Vento Gelado, em portugues.

Recruta Yeslick e Branwen, leva a equipe ao templo de Tempus (ID1001) e a forja de Kuldahar (ID2103) e confere no save que cada comentario aconteceu; as fotos mostram a fala na tela.
Le o texto de cada fala no roteiro instalado e exige que esteja em portugues.
Uso: python3 ferramentas/provar_falas.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min)
Saida 0 = as duas falas vieram; 1 = faltou fala ou veio em ingles; 2 = a partida nao acabou.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

RECRUTAS = {"Yeslick": "yeslic5", "Branwen": "branwe5"}
FALAS = (("ID1001", "WIBranTempleTempus"), ("ID2103", "WIYeslConlanSmith"))  # o templo e a forja: ninguem briga la
INGLES = re.compile(r"\b(the|and|you|is|are|this|that)\b", re.I)


def marcas(copia):
    """[(area, variavel, texto)] das falas de RECRUTAS nos roteiros instalados das areas de FALAS"""
    l, out = Leitor(copia), []
    for area, _ in FALAS:
        for bloco in l.ler(area.lower(), "bcs").decode("latin-1").split("CR\n"):
            var = re.search(r'"' + area + r'(WI\w+)"|"(WI\w+)' + area + r'"', bloco)
            quem = [n for n in RECRUTAS if f'"{n.lower()}"' in bloco.lower()]
            if quem and "WI" in bloco:
                nums = [int(x) for x in re.findall(r"\b(\d{6})\b", bloco)]
                out.append((area, quem[0], var and (var[1] or var[2]), [t for t in map(l.txt, nums) if t]))
    return out


def lua():
    ev = r.eval_
    recruta = " ".join(f"C:CreateCreature('{f}') " + ev(f'ActionOverride("{n}",JoinParty())') for n, f in RECRUTAS.items())
    fases = [(4000, recruta)]
    for area, _ in FALAS:
        fases += [(5000, f"game:SelectAll() uvC:MoveToArea('{area}') uvLog('sala {area}')"), (5000, f"uvLog('foto {area}.')")]
    fases += [(6000, p.OLHA + ev("SaveGame(1)")), (1000, "uvLog('fim')")]
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases) + "}\n"


def variaveis(save):
    """{nome: valor} globais e das areas do save (as das areas estao no .sav)"""
    import provar_passagem as pas
    out = {}
    for n, b in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items():
        if n.endswith(".ARE"):
            o, = struct.unpack_from("<I", b, 0x88)
            q, = struct.unpack_from("<I", b, 0x8C)
            for i in range(q):
                x = o + 84 * i
                out[n[:-4], b[x:x + 32].split(b"\0")[0].decode("latin-1").upper()] = struct.unpack_from("<i", b, x + 0x28)[0]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.jogar(a, lua(), (v.ABRE + "".join(f"log:UVREF.foto.{x}[.] foto:{x} " for x, _ in FALAS) + "log:UVREF.fim saves:depois,0").split(), 0)
    s = v.ultimo(a.destino / "partida" / "depois")
    if not s:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    tem, ruim = variaveis(s), []
    ditas = {k for k, x in tem.items() if x and k[1].startswith("WI")}
    for area, _ in FALAS:
        if not any(k[0] == area for k in ditas):
            ruim.append(f"{area}: ninguem comentou o lugar")
    for area, quem, _var, textos in marcas(a.copia):
        print(area, quem, (textos or ["sem texto"])[0][:110])
        if not textos or INGLES.search(textos[0]):
            ruim.append(f"{area} {quem}: fala sem texto ou em ingles")
    print(*ruim or [f"falas ouvidas: {sorted(ditas)}"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
