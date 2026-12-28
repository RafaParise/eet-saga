#!/usr/bin/env python3
"""provar_avisos.py - P30, numa COPIA com o componente 840: o aviso aparece antes do navio para Brynnlaw, e da para ficar?

Traz o Aran, poe o enredo no ponto em que ele pergunta se o jogador esta pronto (AranJob e LassalVampires em 3) e conversa pela tela duas vezes:
na primeira escolhe ficar (nada parte), na segunda parte, e a conversa seguinte ja e a do Saemon, no porto. Foto do aviso.
Uso: python3 ferramentas/provar_avisos.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = certo; 1 = aviso ausente, ou ficar partiu, ou partir nao partiu; 2 = a partida nao acabou.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_convite as conv  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

DIZ = "uvLog('{} enredo ' .. Infinity_GetScriptVarInt('LassalVampires'))"


def fases():
    ev = r.eval_
    fala = ev('ActionOverride("aran",StartDialogNoSet(Player1))')
    poe = " ".join(ev(x) for x in ('SetGlobal("AranJob","GLOBAL",3)', 'SetGlobal("LassalVampires","GLOBAL",3)', 'SetGlobal("Chapter","GLOBAL",15)'))
    return [(3000, "C:CreateCreature('aran') " + poe), (2000, ev('ActionOverride("aran",SetNumTimesTalkedTo(1))') + " " + ev('ActionOverride("aran",SetGlobal("spokeTrip","LOCALS",1))')),
            (9000, "uvAcha = {'pronto para partir', 'assuntos a resolver'} " + fala), (1500, DIZ.format("ficou")),
            (25000, "uvAcha = {'pronto para partir', 'Pode mandar zarpar'} " + fala), (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + conv.FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    t = v.ABRE
    for i, (_ms, x) in enumerate(fases()[:-1], 1):
        t += f"log:UVREF.fase.{i}[.] " * 2 + (f"espera:1 foto:conversa{i} " if "StartDialog" in x else "")
        if i == 3:
            t += "log:responde.*partir foto:aviso "
    return (t + "log:capit log:capit foto:navio").split()


def comparar(log):
    """linhas de falha; None = a partida nao foi longe o bastante"""
    ficou, partiu, navio = (log.find(x) for x in ("UVREF ficou enredo 3", "Pode mandar zarpar", "capitão"))
    if ficou < 0 or partiu < 0:
        return None
    ruim = [] if 0 <= log.find("assuntos a resolver") < ficou else ["o aviso nao ofereceu ficar"]
    if 0 <= navio < partiu:
        ruim.append("escolheu ficar e o navio partiu")
    if log.find("capitão", partiu) < 0:
        ruim.append("escolheu partir e o Saemon nao apareceu")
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
        p.jogar(a, lua(), passos(), 1)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    ruim = comparar(log)
    if ruim is None:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    print(*ruim or ["aviso visto antes do navio; ficar nao partiu, partir partiu"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
