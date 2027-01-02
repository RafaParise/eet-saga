#!/usr/bin/env python3
"""provar_hla.py - P12 e P13, numa COPIA: em cada jogo da saga, quem passa do limite antigo de XP sobe de nivel e recebe a tela de habilidades de alto nivel.

Cinco fichas nuas de nivel 1 ao lado do protagonista. Uma para em cada jogo (PARADAS): a equipe viaja, ganha XP, sobe pela tela do proprio jogo e escolhe os
poderes; salva. A prova sai do save (area do protagonista, niveis da ficha) e do log (quantos poderes a tabela mostrou e quais entraram).
Uso: python3 ferramentas/provar_hla.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--com-depuracao]   (~2 min)
Saida 0 = todas; 1 = alguma sem poder, sem nivel ou na area errada; 2 = a partida nao acabou.
"""
import argparse
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_classes as k  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402

# (jogo, area, classe da ficha, nome, quantas classes, XP total, nivel minimo de cada uma no fim). Limite antigo do BG1: 161.000.
PARADAS = (("BG1", "BG2600", 2, "guerreiro", 1, 4000001, 20), ("IWD1", "ID1000", 1, "mago", 1, 5000001, 20), ("IWD2", "IW1000", 3, "clerigo", 1, 4000001, 20),
           ("Dragonspear", "BD0120", 7, "guerreiro/mago", 2, 8000002, 18), ("BG2", "AR0700", 4, "ladrao", 1, 4000001, 20))
LIMITE_BG1 = 161000


def fases():
    salva = r.eval_("SaveGame(1)")
    out = [(1000, "uvLog('comeca')")]
    for i, (jogo, area, _, _, _, xp, _) in enumerate(PARADAS):
        if i:
            out.append((7000, f"uvC:MoveToArea('{area}')"))
        out += [(500, f"uvLog('PARADA {i}')"), (500, r.eval_(f'AddXPObject("{v.MARCA}{i}",{xp})')), (800, f"uvVai({i + 1})"), (1000, "characterScreen:OnLevelUpButtonClick()"),
                (600, "uvAnda()"), (800, f"uvVai({i + 1})"), (1200, "e:SelectEngine(worldScreen)"), (4500, salva)]
    return out + [(1000, "uvLog('fim')")]


def lua():
    return (r.MOTOR + d.GASTA + t.AJUDA + k.AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n")


def passos():
    texto, n = v.ABRE, 0
    for i, (_, x) in enumerate(fases(), 1):
        if "SaveGame" in x:
            texto += f"log:UVREF.fase.{i}[.] " * 3 + f"saves:parada{n},{n + 1} "
            n += 1
        elif "OnLevelUp" in x:
            texto += f"log:UVREF.fase.{i}[.] " * 3
        elif "worldScreen)" in x:
            texto += f"log:UVREF.fase.{i - 1}[.] " * 3 + f"foto:ficha{n} "
    return (texto + "foto:fim").split()


def poderes(log):
    """{parada: (tamanho da maior tabela mostrada, {poder: vezes})}"""
    out = {}
    for trecho in re.split(r"UVREF PARADA ", log)[1:]:
        nomes = re.findall(r"UVREF poder ([^\r\n]+)", trecho)
        out[int(trecho[0])] = (max(map(int, re.findall(r"poderes na tabela (\d+)", trecho)), default=0), {x: nomes.count(x) for x in dict.fromkeys(nomes)})
    return out


def conferir(i, area, niveis, tabela, escolhidos):
    _, deve, _, _, classes, xp, minimo = PARADAS[i]
    return [m for ruim, m in ((area != deve, f"area {area}, esperava {deve}"), (min(niveis[:classes]) < minimo, f"niveis {niveis}, esperava {minimo} ou mais"),
                              (not tabela, "a tela de alto nivel nao abriu"), (not escolhidos, "nenhum poder entrou"), (xp <= LIMITE_BG1, "XP abaixo do limite antigo")) if ruim]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--com-depuracao", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == 2)
        base = a.destino / "base"
        shutil.copytree(a.base, base)
        gam = v.gam_de(base)
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, k.nua(ficha, p[2], 0, (1, 1))) for p in PARADAS]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), k.GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", base, "uvN=1", passos(), [] if a.com_depuracao else ["--sem-depuracao"])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    pasta, ruim = a.destino / "partida", 0
    registro = pasta / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    achou = poderes((pasta / "jogo.log").read_text(encoding="utf-8", errors="replace"))
    for i, p in enumerate(PARADAS):
        s = v.ultimo(pasta / f"parada{i}")
        if not s:
            print(f"SEM PROVA: a partida nao chegou a parada {p[0]}")
            return 2
        g = v.gam_de(s).read_bytes()
        o = int.from_bytes(g[0x20:0x24], "little")
        area = g[o + 0x18:o + 0x20].split(b"\0")[0].decode("latin-1").upper()
        niveis = next(tuple(f[0x234:0x236]) for _, f in v.criados(g) if v.c.txt(f[0x280:0x2A0]) == f"{v.MARCA}{i}")
        tabela, escolhidos = achou.get(i, (0, {}))
        erros = conferir(i, area, niveis, tabela, escolhidos)
        ruim += bool(erros)
        print(f"{p[0]} ({area}): {p[3]} nivel {'/'.join(map(str, niveis[:p[4]]))}, tabela com {tabela} poderes, escolheu {sum(escolhidos.values())}: "
              + ", ".join(list(escolhidos)[:4]) + (" FALHOU: " + "; ".join(erros) if erros else " ok"))
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
