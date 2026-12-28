#!/usr/bin/env python3
"""provar_invento_jan.py - P175, numa COPIA: a cena em que o Jan mostra as flechas novas (Banter Pack, 750 mil de experiencia) prende o jogo? (relato banter-2; 27/12/2026)

O relato (https://forums.pocketplane.net/index.php?topic=30023.0): a conversa abre, a cena comeca, nada anda e nao da para sair. Aqui o Jan entra na equipe com experiencia de sobra e o
roteiro dele faz o resto: 1a conversa, cena (J#JANBOL), 2a conversa. As respostas sao sempre a ultima. Depois, pausa e despausa duas vezes e salva; no save o Jan tem de ter a habilidade.
Uso: ~/.cache/eet-vaga.sh python3 provar_invento_jan.py COPIA DESTINO [--so-comparar]     ~3 min
Saida 0 = as duas conversas, a interface a vista ate o fim e a habilidade no Jan; 1 = prendeu ou faltou algo; 2 = sem prova (a 1a conversa nao abriu)
"""
import argparse
import math
import os
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

import provar_cena_escondida as ce

E, t = ce.E, ce.t
FICHA = "JAN11"


def fases():
    # a inteligencia da equipe fica LIGADA: quem abre a conversa e o roteiro do Jan (a 1a rodada, 27/12, a desligava e ele nao abriu a boca)
    pausa = "worldScreen:TogglePauseGame(true)"
    return [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')), (3000, "uvAcha = {} uvUltima = true if not game:GetPartyAI() then game:ToggleAI() end uvLog('ia ' .. tostring(game:GetPartyAI()))"),
            (2000, E(f'CreateCreature("{FICHA}",[-1.-1],0)')), (3000, E('ActionOverride("Jan",JoinParty())')), 
            # CreateCreature o poe no canto da area, e a cena pede o Player1 a 25 passos: em 27/12 ele ficou longe e mudo nas duas primeiras rodadas
            (3000, E('ActionOverride("Jan",JumpToObject(Player1))')), (3000, E('AddXPObject("Jan",900000)')),
            # o tempo e o que se espera DEPOIS da linha
            (70000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('jan na equipe')"), (2000, "uvLog('depois da cena')"),
            *[(4000, f"uvLog('{x}') {pausa}") for x in ("pausa", "despausa", "pausa", "despausa")], (6000, E("SaveGame(1)")), (12000, "uvLog('fim')")]


def lua():
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + ce.div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def julgar(log, jan):
    """(saida, o que dizer); jan = a ficha dele no save, ou None"""
    # conta desde antes de ele entrar: perto do protagonista, o Jan fala assim que ganha a experiencia, antes da marca "jan na equipe" (3a rodada, 27/12)
    d = log[max(log.find("UVREF ia "), 0):]
    if "UVREF ERRO" in log:
        return 2, "SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]
    falas = len(re.findall(r"menu Push WORLD_DIALOG", d))
    if not falas and "UVREF responde" not in d:
        return 2, "SEM PROVA: a 1a conversa do Jan nao abriu"
    ruim = []
    if not re.search(r"UVREF fim\b", d):
        ruim.append(f"o jogo prendeu depois de: {(re.findall(r'UVREF (depois da cena|pausa|despausa)', d) or ['a conversa'])[-1]}")
    if contas := [int(x) for x in re.findall(r"UVREF divida (-?\d+) ", d)]:
        if contas[-1]:
            ruim.append(f"sobrou conta da interface: {contas[-1]}")
    if not ruim and jan is None:
        ruim.append("o Jan nao esta no save")
    if not ruim and b"J#JANBOL" not in jan.upper():
        ruim.append("a cena nao deu a habilidade ao Jan")
    if not ruim and falas == 1:
        ruim.append("a 2a conversa nao abriu")
    return int(bool(ruim)), "; ".join(ruim) or f"{falas} conversas, interface a vista ate o fim e a habilidade no Jan"


def equipe(gam):
    """[(vaga, nome de roteiro em maiusculas, (x, y), ficha)] de quem esta na equipe"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    r = []
    for i in range(n):
        b = gam[o + 0x160 * i:o + 0x160 * (i + 1)]
        onde, tam = struct.unpack_from("<II", b, 4)
        cre = gam[onde:onde + tam]
        r.append((struct.unpack_from("<H", b, 2)[0], cre[0x280:0x2A0].split(b"\0")[0].upper(), struct.unpack_from("<HH", b, 0x20), cre))
    return r


def distancia(gam):
    """pontos entre o Jan e o Player1 no save, ou None: diz por que a conversa nao abriu"""
    onde = {"JAN" if nome == b"JAN" else vaga: p for vaga, nome, p, _ in equipe(gam)}
    return round(math.dist(onde["JAN"], onde[0])) if "JAN" in onde and 0 in onde else None


def do_save(pasta):
    """a ficha do Jan no save, ou None"""
    save = t.v.ultimo(pasta / "partida/fim")
    return next((c for _, nome, _, c in equipe(t.v.gam_de(save).read_bytes()) if nome == b"JAN"), None) if save else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", type=Path, default=ce.MEDIDOR)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.base, a.equipe = t.BASE, t.equipe()
    if not a.so_comparar:
        os.environ["UVABRIU_SO"] = str(a.so)
        with tempfile.TemporaryDirectory() as tmp:
            forte = Path(tmp) / "base"
            shutil.copytree(a.base, forte)
            gam = t.v.gam_de(forte)
            gam.write_bytes(ce.mm.forte(gam.read_bytes()))
            a.base = forte
            # passo "log" repetido espera o dobro (40 s cada)
            passos = t.v.ABRE + "log:UVREF.jan.na.equipe foto:jan espera:15 foto:cena1 espera:15 foto:cena2 espera:15 foto:cena3 log:UVREF.depois.da.cena log:UVREF.depois.da.cena foto:depois log:UVREF.fim log:UVREF.fim saves:fim,1 foto:fim"
            t.p.jogar(a, lua(), passos.split(), 4)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    s, diz = julgar(registro.read_text(encoding="utf-8", errors="replace"), do_save(a.destino))
    if s == 2 and (save := t.v.ultimo(a.destino / "partida/fim")):
        diz += f"; o Jan estava a {distancia(t.v.gam_de(save).read_bytes())} pontos do protagonista (25 passos sao perto de 400)"
    print(f"invento do Jan: {diz}")
    return s


if __name__ == "__main__":
    sys.exit(main())
