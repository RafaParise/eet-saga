#!/usr/bin/env python3
"""provar_trono.py - P50, P51 e P56, numa COPIA: a passagem do fim do BG2 (CUT100A, a cena depois da rainha em Suldanessellar) ao Trono de Bhaal.

Protagonista, tres criados do Rafael e dois recrutaveis (um do BG1 e um do BG2), com uma bolsa cheia, itens de marca, XP e ouro. A cena e a do jogo;
a prova so a dispara. Confere equipe, fichas, XP, abates, itens, bolsa e ouro antes e depois.
Uso: python3 ferramentas/provar_trono.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--grupo N] [--so-comparar]   (~2 min)
Saida 0 = tudo igual; 1 = perdeu ou mudou algo; 2 = a partida nao acabou.
"""
import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_lote as lote  # noqa: E402
import provar_fossos as fo  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

PARADAS = (("antes", "BG2600"), ("trono", "AR4000"))
RECRUTAS = {"Kivan": "kivan6", "Keldorn": "keldor8"}  # {nome de roteiro: ficha}
# P57: todos os outros recrutaveis, quatro por partida (--grupo N); os do BG1 e do Dragonspear vem do provar_lote
DO_BG2 = {"Aerie": "aerie10", "Anomen": "anomen10", "Cernd": "cernd10", "Edwin": "edwin11", "HaerDalis": "haer10", "Jaheira": "jaheir11", "Jan": "jan10",
          "Keldorn": "keldor10", "Korgan": "korgan11", "Mazzy": "mazzy11", "Minsc": "minsc10", "Nalia": "nalia10", "Valygar": "valyg11", "Viconia": "viconi11",
          "Neera": "neera10", "Rasaad": "rasaad10", "Dorn": "dorn10", "Hexxat": "ohhex10", "Imoen2": "imoen10", "Wilson": "wilson13"}
# ganho do original, nao perda: os roteiros *25.BCS do BG2 elevam a 2.500.000 de XP quem chega ao Trono com menos, e o HAER25 da uma pericia ao Haer'Dalis;
# o 2140 da a Mudanca para Matador (SPIN822), uma vez, a quem chega sem ela, como o heroi desta prova, que pula o BG2: so ele, o primeiro da equipe; duas, perde-la ou um companheiro com ela reprovam (31/12)
# o roteiro da Hexxat troca o amuleto dela (OHHEXAM1 a 5) conforme o sol e o manto
GANHOS = re.compile(r"HaerDalis: efeitos: \+\{\(233, \d, 'HAERPROF'\): \d+\} -\{\}|\w+: xp \d{1,7} -> 2500000|sumiu \{'OHHEXAM[1-5]': 1\}")
MATADOR = re.compile(r"(?:sabe|memo): \+\{'SPIN822': 1\} -\{\}")
TODOS = {**lote.FICHAS, **DO_BG2}
GRUPOS = [dict(list(TODOS.items())[i:i + 4]) for i in range(0, len(TODOS), 4)]
ITENS = ("sw2h08_", "ring37", "bdbook09", "misc4f")  # unico, anel, livro e um objeto sem uso: nenhum pode sumir


def ganho(x, heroi):
    """o jogo da isto, ou a passagem estragou?"""
    return bool(GANHOS.fullmatch(x) or (x.startswith(f"{heroi}: ") and MATADOR.fullmatch(x[len(heroi) + 2:])))


def fases(recrutas=RECRUTAS):
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    recruta = " ".join(f"C:CreateCreature('{f}') " + ev(f'ActionOverride("{n}",JoinParty())') for n, f in recrutas.items())
    da = " ".join(ev(f'ActionOverride(Player2,CreateItem("{i}",1,0,0))') for i in ("BAG01", *ITENS)) + " " + ev("AddexperienceParty(60000)") + " " + ev("GiveGoldForce(5000)")
    espera = "if Infinity_GetScriptVarInt('Chapter') ~= 20 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "
    return [(4000, recruta), (4000, da), (6000, salva), (12000, ev("StartCutSceneMode()") + " " + ev('StartCutScene("CUT100A")')), (8000, espera), (6000, salva), (1000, "uvLog('fim')")]


def lua(recrutas=RECRUTAS):
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases(recrutas)) + "}\n"


def passos():
    return (v.ABRE + "log:UVREF.fase.3[.] espera:4 foto:antes saves:antes,0 log:UVREF.fase.4[.] espera:12 "
            "pula:UVREF.fase.6[.] espera:4 foto:trono saves:trono,0 log:UVREF.fim").split()


def comparar(lidas, recrutas=RECRUTAS):
    ruim = [f"{n}: a equipe esta em {lidas[n]['area']}, esperava {area}" for n, area in PARADAS if lidas[n]["area"] != area]
    foi = " ".join(lidas["antes"]["fichas"]).lower() + " " + " ".join(str(x.get("interno", "")) for x in lidas["antes"]["fichas"].values()).lower()
    ruim += [f"{n} nao entrou na equipe: a prova nao vale para recrutavel" for n in recrutas if n.lower() not in foi]
    heroi = next(iter(lidas["antes"]["fichas"]), "")
    return ruim + [x for x in fo.diferencas(lidas["antes"], lidas["trono"]) if not ganho(x, heroi)]


def tabela(pasta):
    """linhas da tabela recrutavel x jogo, das saidas dos grupos ja comparados"""
    linhas, ruim = ["| Recrutavel | Do BG1 ou Dragonspear ao BG2 | Do BG2 ao Trono de Bhaal |", "|---|---|---|"], 0
    for i, g in enumerate(GRUPOS, 1):
        d = pasta / f"eet-trono-g{i}"
        lidas = fo.ler_paradas(d, PARADAS) if d.is_dir() else None
        certo = bool(lidas) and not comparar(lidas, g)
        ruim += not certo
        for n in g:
            linhas.append(f"| {n} | {'chega igual (`provar_lote.py`)' if n in lote.FICHAS else 'recrutado no BG2 (ou nele de novo)'} | {'chega igual (grupo %d)' % i if certo else 'FALHOU'} |")
    return linhas, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--grupo", type=int, help=f"1 a {len(GRUPOS)}: quatro recrutaveis por partida, com um criado")
    ap.add_argument("--tabela", type=Path, help="escreve a tabela dos 42 nesse .md; `destino` = a pasta com os eet-trono-gN")
    a = ap.parse_args(argv)
    if a.tabela:
        linhas, ruim = tabela(a.destino)
        a.tabela.write_text("# Quem vai ate o fim da saga (P57)\n\nGerado por `ferramentas/provar_trono.py --tabela`: partidas jogadas numa copia, fichas comparadas "
                            "campo a campo.\nPersonagem criado: provado em `provar_passagem.py` e em toda partida destas.\n\n" + "\n".join(linhas) + "\n", encoding="utf-8")
        print(f"{len(TODOS)} recrutaveis, {ruim} grupo(s) com falha")
        return int(bool(ruim))
    quem = GRUPOS[a.grupo - 1] if a.grupo else RECRUTAS
    if not a.so_comparar:
        with tempfile.TemporaryDirectory() as t:
            base = Path(t) / "base"
            shutil.copytree(a.base, base)
            fo.com_bolsa(a.copia, base)
            a.base = base
            p.jogar(a, lua(quem), passos(), 1 if a.grupo else 3)
    lidas = fo.ler_paradas(a.destino, PARADAS)
    if not lidas:
        return 2
    ruim = comparar(lidas, quem)
    print(*ruim or ["do BG2 ao Trono de Bhaal: equipe, fichas, XP, abates, itens, bolsa e ouro iguais"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
