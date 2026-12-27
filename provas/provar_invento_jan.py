#!/usr/bin/env python3
"""provar_invento_jan.py - P175, numa COPIA: a cena em que o Jan mostra as flechas novas (Banter Pack, 750 mil de experiencia) prende o jogo? (relato banter-2; 27/12/2026)

O relato (https://forums.pocketplane.net/index.php?topic=30023.0): a conversa abre, a cena comeca, nada anda e nao da para sair. Aqui o Jan entra na equipe com experiencia de sobra e o
roteiro dele faz o resto: 1a conversa, cena (J#JANBOL), 2a conversa. As respostas sao sempre a ultima. Depois, pausa e despausa duas vezes e salva; no save o Jan tem de ter a habilidade.
Uso: ~/.cache/eet-vaga.sh python3 provar_invento_jan.py COPIA DESTINO [--so-comparar]     ~3 min
Saida 0 = as duas conversas, a interface a vista ate o fim e a habilidade no Jan; 1 = prendeu ou faltou algo; 2 = sem prova (a 1a conversa nao abriu)
"""
import argparse
import os
import re
import shutil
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
            (2000, E(f'CreateCreature("{FICHA}",[-1.-1],0)')), (3000, E('ActionOverride("Jan",JoinParty())')), (3000, E('AddXPObject("Jan",900000)')),
            (2000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('jan na equipe')"), (70000, "uvLog('depois da cena')"),
            *[(4000, f"uvLog('{x}') {pausa}") for x in ("pausa", "despausa", "pausa", "despausa")], (6000, E("SaveGame(1)")), (12000, "uvLog('fim')")]


def lua():
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + ce.div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def julgar(log, jan):
    """(saida, o que dizer); jan = a ficha dele no save, ou None"""
    d = log[max(log.find("UVREF jan na equipe"), 0):]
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


def do_save(pasta):
    save = t.v.ultimo(pasta / "partida/fim")
    if not save:
        return None
    for b, cre in t.v.criados(t.v.gam_de(save).read_bytes()):
        if b"J#JANBOL" in cre.upper() or cre[0x280:0x2A0].split(b"\0")[0].upper() == b"JAN":
            return cre
    return None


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
    s, diz = julgar((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"), do_save(a.destino))
    print(f"invento do Jan: {diz}")
    return s


if __name__ == "__main__":
    sys.exit(main())
