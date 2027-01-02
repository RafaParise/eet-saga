#!/usr/bin/env python3
"""provar_guia.py - P29 e P184, numa COPIA com o componente 820: o guia abre pelo diario e acerta o lugar e o estado das missoes?

Vai ao lugar de cada missao de MISSOES (uma de outro mod e uma do Unfinished Business), abre a tela do guia e ve a missao por descobrir, em curso e feita, com foto de cada estado.
Na 2a pagina confere que entram tambem as missoes que andam com a equipe (uvGuiaEquipe). A missao e achada pelo NOME: o numero muda a cada montagem.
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
from devolve import devolve, lembra  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

# (titulo no diario, area em que comeca, mod de onde vem: o titulo esta nos .tra dele)
MISSOES = (("A Louca da Ponte Vinho de Fogo", "BG4500", "stratagems"), ("Uma lâmpada mágica?", "AR0700", "ub"))
ESTADOS = ("por descobrir", "em curso", "feita")
GANCHOS = {**r.GANCHOS, "name 'UV_GUIA'": "uvTick()"}
DIZ = """
function uvDiz(rotulo, missao)
  uvLog(rotulo .. ' lugar ' .. uvGuiaLugar() .. ' [' .. uvGuiaTitulo() .. '] ' .. uvGuiaResumo())
  local andam = 0
  for i, x in ipairs(uvGuiaLinhas) do
    if x.anda then andam = andam + 1 end
    if x.missao == missao then uvLog(rotulo .. ' estado ' .. x.estado .. ' linha ' .. i .. ' de ' .. #uvGuiaLinhas .. ': ' .. uvGuiaLinha(i)) end
  end
  uvLog(rotulo .. ' andam ' .. andam)
end
"""


def fases(missoes):
    """[(ms, precisa estar no mundo?, Lua)]; missoes = [(entrada do diario, missao)] na ordem de MISSOES"""
    out = [(1000, True, r.eval_('SetGlobal("UVPROVA","GLOBAL",1)'))]  # liga o console
    fecha = (1500, False, "uvFechar = true")
    for (_nome, area, _mod), (e, q) in zip(MISSOES, missoes):
        abre = f"reinitQuests() uvGuiaAberta[{q}] = true uvGuiaAbre(1) uvDiz('{area} "
        out += [(9000, True, f"game:SelectAll() uvC:MoveToArea('{area}')"), (4000, True, f"{abre}{ESTADOS[0]}', {q})"),
                (3000, False, f"uvGuiaPag = 2 uvGuiaMonta() uvDiz('{area} parte', {q})"), fecha,
                (3000, True, r.eval_(f"AddJournalEntry({e},QUEST)")), (4000, True, f"{abre}{ESTADOS[1]}', {q})"), fecha,
                (3000, True, r.eval_(f"AddJournalEntry({e},QUEST_DONE)")), (4000, True, f"{abre}{ESTADOS[2]}', {q})"), fecha]
    return out + [(1000, False, "uvLog('fim')")]


def achar(copia):
    """([(entrada, missao)] de MISSOES, pelo titulo; {area: quantas missoes andam com a equipe naquela parte da saga})"""
    import missoes as m
    from lojas_itens import Leitor
    from matriz_mods import jogo_da_area
    l = Leitor(copia)
    dia, _de = m.diario(l.over["bgee.lua"].read_text(encoding="utf-8", errors="replace"))
    por_nome = {m.limpo(l.txt(q)): q for q in dia if dia[q]}
    out = []
    for nome, _area, mod in MISSOES:
        if m.limpo(nome) not in por_nome:
            sys.exit(f"a missao '{nome}' ({mod}) nao esta no diario desta copia")
        out.append((dia[por_nome[m.limpo(nome)]][0], por_nome[m.limpo(nome)]))
    return out, equipe_do_guia(l.over["m_uvguia.lua"].read_text(encoding="utf-8"), {a: jogo_da_area(a.lower()) for _n, a, _m in MISSOES})


def equipe_do_guia(lua, jogos):
    linhas = dict(re.findall(r"\{jogo = '(\w+)', nome = 0, andam = true, (.*)\},", lua))
    return {a: len(set(re.findall(r"\{(\d+), \d+\}", linhas.get(j, "")))) for a, j in jogos.items()}


def comparar(log, andam):
    ruim = []
    for nome, a, _mod in MISSOES:
        m = re.search(rf"{a} {ESTADOS[0]} lugar (\d+) \[(.*?)\] (.*)", log)
        if not m or m[1] == "0" or m[3].startswith("Nenhuma"):
            ruim.append(f"{a}: {m[0] if m else 'o guia nao abriu'}")
        for i, estado in enumerate(ESTADOS):
            if not re.search(rf"{a} {estado} estado {i} linha \d+ de \d+: .*{re.escape(nome)}", log):
                ruim.append(f"'{nome}' devia aparecer {estado} em {a}")
        x = re.search(rf"{a} parte andam (\d+)", log)
        if not andam[a] or not x or int(x[1]) != andam[a]:
            ruim.append(f"{a}, 2a pagina: {x[1] if x else 0} missoes que andam com a equipe, esperava {andam[a]} (e mais de zero)")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    missoes, andam = achar(a.copia)
    fs = fases(missoes)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro = v.ABRE
        for i, (_ms, _m, x) in enumerate(fs, 1):
            roteiro += f"log:UVREF.fase.{i}[.] " * 2 + (f"espera:1 foto:guia{i} " if "uvDiz" in x else "clique:POPUP_DETAILS/DONE_BUTTON " if "uvFechar" in x else "")
        corpo = "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fs)
        try:
            alvo.write_text(r.MOTOR + DIZ + "uvP = {\n" + corpo + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    if "UVREF fim" not in log:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    ruim = comparar(log, andam)
    print(*ruim or [f"guia certo: '{n}' ({mod}) passou de por descobrir a em curso e a feita em {ar}" for n, ar, mod in MISSOES], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
