#!/usr/bin/env python3
"""nomes_trocados_nas_provas.py JOGO - que prova das baterias (regras e partidas antigas) cita feitico ou item que o 2750, o 2770 ou o 2870 tiraram deste jogo, e nao pergunta o nome de hoje? (so le, 1 s; 01/01/2027)

A recrutas-livro e a invocados reprovaram um jogo certo: o poder igual tinha mudado de nome. Rodar ANTES da bateria de quatro horas. Ve so o nome escrito na propria prova, nao o que ela importa.
Saida 0 = nenhuma; 1 = lista prova, nome velho e nome de hoje.
"""
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
NUCLEO = Path.home() / "Projetos/univo-core/entregas-eet"


SABEM = {"provar_classes": "sao os reforcos velhos do 670, que tem mesmo de faltar", "provar_progressao": "os mesmos do 670"}


def citados(texto, nomes):
    """nomes que aparecem em texto de programa; explicacao longa (mais de 400 letras) nao conta"""
    out = set()
    for x in ast.walk(ast.parse(texto)):
        if isinstance(x, ast.Constant) and isinstance(x.value, (str, bytes)):
            v = x.value.decode("latin1") if isinstance(x.value, bytes) else x.value
            if len(v) <= 400:
                out |= {w.lower() for w in re.findall(r"[A-Za-z0-9#_!@$%&\-]{4,8}", v)} & nomes.keys()
    return sorted(out)


def main(argv=None):
    import provas_das_regras as pr
    from enxuga import sairam, trocados
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 1:
        print(__doc__)
        return 2
    nomes = {}
    for c in (("enxuga", 2750), ("enxuga_itens", 2770)):
        nomes |= dict.fromkeys(sairam(a[0], *c), "saiu") | trocados(a[0], *c)
    ruim = vistas = 0
    final = Path(__file__).with_name("provar_final.sh").read_text(encoding="utf-8")  # e as partidas antigas
    for prog in sorted({f"provar_{x[1]}" for x in pr.PROVAS.values()} | {x for x in re.findall(r"(\w+)\.py", final) if x.startswith("prova")}):
        arq = next((p for p in (Path(__file__).with_name(f"{prog}.py"), NUCLEO / f"{prog}.py") if p.exists()), None)
        if arq:
            t, vistas = arq.read_text(encoding="utf-8"), vistas + 1
            if prog not in SABEM and "trocados" not in t and "DepoisDoEnxuga" not in t and (x := citados(t, nomes)):
                ruim += 1
                print(f"{arq.name}: " + ", ".join(f"{n} -> {nomes[n]}" for n in x))
    print(f"{vistas} provas lidas, {len(nomes)} nomes que sairam; {ruim} prova(s) com nome velho")
    return int(bool(ruim) or not vistas)


if __name__ == "__main__":
    sys.exit(main())
