#!/usr/bin/env python3
"""provar_mina.py - P169 e P82, numa COPIA: a mina da Floresta do Manto inundada com o Davaeorn vivo ainda vira o capitulo 5? (componente 1920)

A equipe entra no lado de fora da mina (BG1800), por onde se sai do rio, no capitulo 4 e com a mina ja inundada; o Davaeorn nao morreu. Sem o 1920 o capitulo fica no 4 e a saga para.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_mina.py COPIA DESTINO [--so-comparar]     ~2 min
Saida 0 = capitulo 5, com a anotacao dele no diario; 1 = ficou no 4, ou o jogo caiu ou prendeu; 2 = sem prova (a equipe nao chegou, ou alguem matou o Davaeorn)
"""
import argparse
import os
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import provar_prisao_candlekeep as pr  # noqa: E402

ce, t, E = pr.ce, pr.t, pr.E
AREA, PONTO, ANOTACAO = "BG1800", (3247, 793), 215839


# cada espera vale 40 s e as iguais seguidas se somam: com uma so, a folga ate o fim era de 1,8 vez, e maquina cheia virava "o jogo prendeu" (02/01/2027)
PASSOS = "log:UVREF.viaja espera:8 foto:capitulo clique:500,657 espera:2 clique:500,657 log:UVREF.chegou log:UVREF.chegou espera:2 foto:chegou log:UVREF.fim log:UVREF.fim saves:fim,1 foto:fim"


def prendeu(log):
    """de pe, e sem a linha que se esperou o prazo inteiro. Sem esse aviso quem parou foi a prova (alguem a encerrou), nao o jogo"""
    return "nao veio no log: UVREF" in log and "(o jogo morreu)" not in log


def fases():
    vai = " ".join(E(f'ActionOverride(Player{i},LeaveAreaLUA("{AREA}","",[{PONTO[0] + 25 * i}.{PONTO[1]}],0))') for i in range(1, 7))
    # o tempo e o que se espera DEPOIS da linha. A tela do capitulo so fecha no "Pronto": sem o clique a prova culpou o jogo (27/12)
    return [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')),
            (25000, "uvAcha = {} uvUltima = true uvLog('viaja') " + E('SetGlobal("FLOODED","GLOBAL",1)') + " " + E('SetGlobal("Chapter","GLOBAL",4)') + " " + vai),
            (12000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('chegou')"), (12000, E("SaveGame(1)")), (2000, "uvLog('fim')")]


def lua():
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + ce.div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def do_save(save):
    """({variavel: valor}, {numero de cada anotacao do diario})"""
    g = t.v.gam_de(save).read_bytes()
    (o, n), (nd, od) = struct.unpack_from("<II", g, 0x38), struct.unpack_from("<II", g, 0x4C)
    return ({g[i:i + 32].split(b"\0")[0].decode("latin1").upper(): struct.unpack_from("<i", g, i + 0x28)[0] for i in range(o, o + 84 * n, 84)},
            {struct.unpack_from("<I", g, od + 12 * i)[0] for i in range(nd)})


def julgar(log, area, variaveis, diario):
    """(saida, o que dizer)"""
    if "UVREF ERRO" in log:
        return 2, "SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]
    if "(o jogo morreu)" in log:
        return 1, "o jogo CAIU"
    if not re.search(r"UVREF fim\b", log):
        return (1, "o jogo prendeu antes do fim") if prendeu(log) and "UVREF viaja" in log else (2, "SEM PROVA: a partida parou antes do fim")
    if (area or "").upper() != AREA:
        return 2, f"SEM PROVA: a equipe esta em {area}, e nao em {AREA}"
    if variaveis.get("SPRITE_IS_DEADDAVAEORN") or not variaveis.get("FLOODED"):
        return 2, "SEM PROVA: o Davaeorn morreu ou a mina nao foi inundada"
    c = variaveis.get("CHAPTER")
    if c != 5:
        return 1, f"mina inundada, Davaeorn vivo, e o capitulo ficou no {c}: a saga para aqui"
    if ANOTACAO not in diario:
        return 1, "o capitulo virou sem a anotacao dele no diario"
    return 0, "mina inundada com o Davaeorn vivo: capitulo 5, com a anotacao no diario"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", type=Path, default=ce.MEDIDOR)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        os.environ["UVABRIU_SO"] = str(a.so)
        a.equipe = t.equipe()
        with tempfile.TemporaryDirectory() as tmp:  # ha um guarda da mina perto da chegada
            a.base = Path(tmp) / "base"
            shutil.copytree(t.BASE, a.base)
            gam = t.v.gam_de(a.base)
            gam.write_bytes(ce.mm.forte(gam.read_bytes()))
            t.p.jogar(a, lua(), (t.v.ABRE + PASSOS).split(), 4)
    fim = a.destino / "partida/fim"
    save = t.v.ultimo(fim) if fim.is_dir() else None
    registro = a.destino / "partida/jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    s, diz = julgar((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"), pr.area_do_save(a.destino), *(do_save(save) if save else ({}, set())))
    print(f"mina inundada: {diz}")
    return s


if __name__ == "__main__":
    sys.exit(main())
