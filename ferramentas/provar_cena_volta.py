#!/usr/bin/env python3
"""provar_cena_volta.py - P50, numa COPIA: a cena que devolve a equipe do Icewind Dale 1 (IDTOEET1) devolve tambem a interface, toda vez?

  python3 provar_cena_volta.py COPIA DESTINO --base SAVE_NA_BG1001 [--sem-conserto] [--vezes 8] [--so-comparar]     ~3 min

Uma partida repete so a cena final e a fala do mago (a viagem inteira leva 5 min por amostra). O relogio da prova mora na barra do jogo: se a interface nao volta, ele para, e a
volta seguinte nao e anotada. O mago e criado de novo a cada vez; o gatilho dele de primeira conversa (NumTimesTalkedTo(0)) sai do caminho, porque na volta ele ja falou antes.
--sem-conserto e o controle: joga com o roteiro como esta no jogo.
Saida 0 = a interface voltou todas as vezes; 1 = travou; 2 = sem prova.
"""
import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import prova_rapida as p  # noqa: E402

E, TPH = p.r.eval_, Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/volta_sem_trava.tph"
GANCHOS = {"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}
CALADO = 'COPY_EXISTING ~fciwdelm.bcs~ ~override~\n  DECOMPILE_AND_PATCH BEGIN\n    REPLACE_TEXTUALLY ~NumTimesTalkedTo(0)~ ~False()~\n  END\n'


def fases(vezes):
    fs = [(3000, E('ActionOverride("FCIWDELM",DestroySelf())')), (2000, "uvLog('comeca')")]
    for k in range(1, vezes + 1):
        fs += [(2500, E('SetGlobal("FC_GLOBAL_IWD_VARIABLE","GLOBAL",4)') + " " + E('ActionOverride(Player1,CreateCreature("FCIWDELM",[332.466],NW))')),
               (4000, E("StartCutSceneMode()") + " " + E('StartCutScene("IDTOEET1")')),
               (3000, "if uvLe('FC_GLOBAL_IWD_VARIABLE') ~= 6 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end"),
               (1000, f"uvLog('volta {k}')")]
    return [*fs, (1000, "uvLog('fim')")]


def julgar(linhas, falas, vezes):
    """(sem prova?, voltas com a interface); falas = quantas vezes o mago terminou a conversa. Travou = a fala acabou e a interface nao voltou; sem a fala, a cena nao aconteceu e nada se provou"""
    n = sum(f"volta {k}" in linhas for k in range(1, vezes + 1))
    return "comeca" not in linhas or n < vezes and falas <= n, n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--sem-conserto", action="store_true")
    ap.add_argument("--vezes", type=int, default=8)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    nome = "sem" if o.sem_conserto else "com"
    guarda = o.destino / f"{nome}.txt"
    if not o.so_comparar:
        import roteiro_consertado as rc
        with tempfile.TemporaryDirectory() as t:
            tph = Path(t) / "x.tph"
            tph.write_text(CALADO + ("" if o.sem_conserto else TPH.read_text(encoding="utf-8")), encoding="utf-8")
            novos = {n: x[0] for n, x in rc.consertar(o.copia, tph, ["fciwdelm", "idtoeet1"], juntos=["iwtoeet1.bcs"]).items()}
        over = o.copia / "override"
        onde = {next((x for x in over.iterdir() if x.name.lower() == f"{n}.bcs"), over / f"{n}.bcs"): b for n, b in novos.items()}
        antes = {x: x.read_bytes() for x in onde if x.exists()}
        passos = "log:UVREF.comeca " + "".join(f"log:UVREF.volta.{k}[^0-9]* log:UVREF.volta.{k}[^0-9]* " for k in range(1, o.vezes + 1)) + "foto:fim"
        try:
            for x, b in onde.items():
                x.write_bytes(b)
            linhas = p.rodar(o.copia, o.destino, {nome: fases(o.vezes)}, {nome: passos}, base=o.base, ganchos=GANCHOS, juntos=1, prazo=120 + 60 * o.vezes)[nome]
        finally:
            for x in onde:
                x.write_bytes(antes[x]) if x in antes else x.unlink(missing_ok=True)
        guarda.write_text("\n".join(linhas), encoding="utf-8")
    log = (o.destino / nome / "jogo.log").read_text(encoding="utf-8", errors="replace")
    sem, n = julgar(guarda.read_text(encoding="utf-8").splitlines(), log.count("FC_GLOBAL_IWD_VARIABLE,m_nValue=6"), o.vezes)
    print(f"{nome} conserto:", f"SEM PROVA, parou na {n + 1}a cena sem a fala do mago" if sem else f"a interface voltou {n} de {o.vezes}" + ("" if n == o.vezes else f"; travou na {n + 1}a"))
    return 2 if sem else int(n < o.vezes)


if __name__ == "__main__":
    sys.exit(main())
