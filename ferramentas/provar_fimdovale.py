#!/usr/bin/env python3
"""provar_fimdovale.py - P30, numa COPIA com o componente 890: o aviso antes do fim do Icewind Dale 1, do Heart of Winter e do 2.

Leva a equipe a cada antessala (ID1104, ID9603, IW6201) e confere no log que o roteiro avisou, uma vez so. Foto de cada uma.
Uso: python3 ferramentas/provar_fimdovale.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min)
Saida 0 = os tres avisos vieram, uma vez cada; 1 = faltou ou repetiu; 2 = a partida nao acabou.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

SALAS = (("ID1104", "UVFIM1"), ("IW6201", "UVFIM3"), ("ID9603", "UVFIM2"))  # a dos sahuagins por ultimo: la a equipe de teste apanha


def lua():
    vai = [(1500, r.eval_('SetGlobal("UVPROVA","GLOBAL",1)'))] + [(7000, f"game:SelectAll() uvC:MoveToArea('{a}') uvLog('sala {a}')") for a, _ in SALAS]
    # o log so mostra a marca quando alguem a le: a leitura final prova o valor
    le = [(2000, " ".join(f"uvLog('{m}=' .. tostring(Infinity_GetScriptVarInt('{m}')))" for _, m in SALAS)), (1000, "uvLog('fim')")]
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in vai + le) + "}\n"


def passos():
    return (v.ABRE + "".join(f"log:UVREF.fase.{i}[.] espera:5 foto:{a} " for i, (a, _) in enumerate(SALAS, 2)) + "log:UVREF.fim").split()


def comparar(log):
    ruim = [f"{a}: sem aviso ({m})" for a, m in SALAS if not re.search(rf"UVREF {m}=1\b", log)]
    return ruim + [f"{a}: o aviso repetiu" for a, m in SALAS if len(re.findall(rf"m_sGlobalName={m},m_nValue=1\b", log)) > 1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    if "UVREF fim" not in log:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    ruim = comparar(log)
    print(*ruim or ["os tres avisos vieram, uma vez cada"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
