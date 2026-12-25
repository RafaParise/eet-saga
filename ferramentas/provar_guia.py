#!/usr/bin/env python3
"""provar_guia.py - P29, numa COPIA com o componente 820: o guia abre pelo diario e acerta o lugar e o estado das missoes?

Vai a LUGARES, abre a tela do guia, fotografa e escreve no log cada linha; poe no diario uma missao em curso e depois feita, e confere a mudanca.
Uso: python3 ferramentas/provar_guia.py COPIA DESTINO --base SAVE_DO_EET [--equipe SAVE, ignorada] [--so-comparar]   (~2 min)
Saida 0 = certo; 1 = lugar, contagem ou estado errado; 2 = a partida nao acabou.
"""
import argparse
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

LUGARES = ("BG3300", "AR0300")
GANCHOS = {**r.GANCHOS, "name 'UV_GUIA'": "uvTick()"}
DIZ = """
function uvDiz(rotulo)
  uvLog(rotulo .. ' lugar ' .. uvGuiaLugar() .. ' [' .. uvGuiaTitulo() .. '] ' .. uvGuiaResumo())
  for i = 1, math.min(6, #uvGuiaLinhas) do uvLog(rotulo .. ' linha ' .. uvGuiaLinha(i)) end
end
"""



def fases(entradas):
    """[(ms, precisa estar no mundo?, Lua)]; entradas = (entrada do diario, missao) de uma missao do 1o lugar"""
    e, q = entradas
    out = [(1000, True, r.eval_('SetGlobal("UVPROVA","GLOBAL",1)'))]  # liga o console
    for a in LUGARES:
        out += [(9000, True, f"game:SelectAll() uvC:MoveToArea('{a}')"), (6000, True, f"reinitQuests() uvGuiaAbre(1) uvDiz('{a}')")]
        if a == LUGARES[0]:
            out += [(3000, False, f"uvGuiaAberta[{q}] = true uvDiz('pista')"), (3000, False, "uvGuiaPag = 2 uvGuiaMonta() uvDiz('parte')"), (1500, False, "uvFechar = true"),
                    (3000, True, r.eval_(f"AddJournalEntry({e},QUEST)")), (3000, True, "uvGuiaAbre(1) uvDiz('em curso')"), (1500, False, "uvFechar = true"),
                    (3000, True, r.eval_(f"AddJournalEntry({e},QUEST_DONE)")), (3000, True, "uvGuiaAbre(1) uvDiz('feita')"), (1500, False, "uvFechar = true")]
    return out + [(1000, False, "uvLog('fim')")]


def entrada_de(copia, grupo):
    """uma missao que o guia mostra naquele lugar, com a 1a entrada dela no diario"""
    import missoes as m
    from lojas_itens import Leitor
    l = Leitor(copia)
    linhas, _sem, dia = m.levantar(l)
    q = next(x["missao"] for x in linhas if m.grupo(x["area"]) == grupo and dia[x["missao"]] and x["quem"] > 0)
    return dia[q][0], q, l.txt(q).splitlines()[0]


def comparar(log, nome):
    ruim = []
    for a in LUGARES:
        m = re.search(rf"{a} lugar (\d+) \[(.*?)\] (.*)", log)
        if not m or m[1] == "0" or m[3].startswith("Nenhuma"):
            ruim.append(f"{a}: {m[0] if m else 'o guia nao abriu'}")
    if not re.search(rf"em curso linha Em curso: {re.escape(nome)}", log):
        ruim.append(f"'{nome}' devia aparecer em curso")
    if not re.search(r"UVREF feita lugar .*0 em curso, \d+ por descobrir, 1 feitas", log):
        ruim.append(f"'{nome}' devia aparecer feita")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    e, q, nome = entrada_de(a.copia, LUGARES[0][:4].lower())
    fs = fases((e, q))
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original = menu.read_bytes()
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
        roteiro = v.ABRE
        for i, (_ms, _m, x) in enumerate(fs, 1):
            roteiro += f"log:UVREF.fase.{i}[.] " * 2 + (f"espera:1 foto:guia{i} " if "uvDiz" in x else "clique:POPUP_DETAILS/DONE_BUTTON " if "uvFechar" in x else "")
        corpo = "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fs)
        try:
            alvo.write_text(r.MOTOR + DIZ + "uvP = {\n" + corpo + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            menu.write_bytes(original)
            alvo.unlink(missing_ok=True)
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    if "UVREF fim" not in log:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    ruim = comparar(log, nome)
    print(*ruim or [f"guia certo em {', '.join(LUGARES)}; '{nome}' passou de por descobrir a em curso e a feita"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
