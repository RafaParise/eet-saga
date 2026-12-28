#!/usr/bin/env python3
"""provar_opcoes.py - P157, numa COPIA: cada opcao da pagina Todas as Opcoes muda pelo jogo e continua mudada depois de sair da partida.

Na partida, abre a pagina, vira TODAS (o que o clique na caixa chama), aperta Pronto, sai da partida para o menu inicial (e ali que o motor regrava as opcoes). Le o Baldur.lua que o jogo deixou.
Uso: python3 ferramentas/provar_opcoes.py COPIA DESTINO [--so-comparar]     (~1 min)
Saida 0 = todas viraram e ficaram; 1 = alguma nao; 2 = a partida nao chegou a pagina.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
from opcoes_motor import TELA  # noqa: E402

FASES = [(1500, "Infinity_PushMenu('OPTIONS_UVTODAS')"),
         (800, "for i, v in ipairs(ui2Todas) do uvLog('antes ' .. v[8] .. ' = ' .. v[5]) cellNumber = 2 ui2CliqueOpcao(ui2Todas, i) uvLog('virou ' .. v[8] .. ' = ' .. v[5]) end"),
         (1500, "uvLog('foto.')"), (800, "ui2GravaTodas() Infinity_PopMenu('OPTIONS_UVTODAS')"), (500, "uvLog('gravou.')")]
SAI = f"{f.OPCOES} espera:2 clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 espera:6 foto:menu"


def gravado(lua):
    """{(secao, opcao): valor} do Baldur.lua; gravada duas vezes vale a ultima. A secao conta: 'Univo Opcoes' repete os nomes, com 1 = "ja teve o valor de fabrica\""""
    return {(s, n): v for s, n, v in re.findall(r"SetPrivateProfileString\('([^']*)',\s*'([^']*)',\s*'([^']*)'\)", lua)}


def comparar(linhas, lua):
    antes, virou = (dict(re.findall(rf"^{q} (.+) = (\d)$", "\n".join(linhas), re.M)) for q in ("antes", "virou"))
    tem, ruim = gravado(lua), []
    for secao, nome, *_ in TELA:
        if nome not in virou:
            ruim.append(f"{nome}: nao esta na pagina")
        elif virou[nome] == antes[nome]:
            ruim.append(f"{nome}: o clique nao mudou ({antes[nome]})")
        elif (tem.get((secao, nome), "0") != "0") != (virou[nome] != "0"):
            ruim.append(f"{nome}: era {antes[nome]}, virou {virou[nome]}, ficou {tem.get((secao, nome))}")
    return virou, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if a.so_comparar:
        registro = a.destino / "opcoes/jogo.log"
        if not registro.is_file():
            print(f"SEM PROVA: não há jogo.log em {registro.parent}")
            return 2
        linhas = re.findall(r"UVREF (.*)", (a.destino / "opcoes/jogo.log").read_text(errors="replace"))
    else:
        linhas = p.rodar(a.copia, a.destino, {"opcoes": FASES}, {"opcoes": f"log:UVREF.foto[.] foto:pagina log:UVREF.gravou[.] {SAI}"})["opcoes"]
    if "gravou." not in linhas:
        print("SEM PROVA: a partida nao chegou a pagina", *linhas[-3:], sep="\n  ")
        return 2
    virou, ruim = comparar(linhas, (a.destino / "opcoes/Baldur.lua").read_text(encoding="utf-8", errors="replace"))
    print(*ruim, sep="\n")
    print(f"{len(virou)} opcoes viradas na pagina, {len(ruim)} com defeito")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
