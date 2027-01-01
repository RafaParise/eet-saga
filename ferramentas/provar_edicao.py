#!/usr/bin/env python3
"""provar_edicao.py - P47, numa COPIA: personagem editado pelo editar_personagem.py joga, salva, recarrega e so tem de diferente o que foi editado.

Edita uma criada do Rafael (atributos, magia nova, item, XP) num save montado; joga (viaja, descansa), salva; abre o jogo de novo com esse save, salva.
Uso: python3 ferramentas/provar_edicao.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = so o editado mudou, nas duas partidas; 1 = outra coisa mudou; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import editar_personagem as ed  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

QUEM, MAGIA, ITEM = "Elowen Aster", "SPWI204", "bdbook09"
MUDANCAS = {"atributos": [("constituicao", 17), ("carisma", 16)], "aprende": [MAGIA], "itens": [(ITEM, 1)], "xp": 230000}


def lua(anda):
    ev = r.eval_
    fases = ([(9000, f"game:SelectAll() uvC:MoveToArea('BG2300')"), (12000, ev("RestParty()"))] if anda else []) + [(6000, p.OLHA + ev("SaveGame(1)")), (1000, "uvLog('fim')")]
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in [(1500, ev('SetGlobal("UVPROVA","GLOBAL",1)'))] + fases) + "}\n"


def jogar(copia, destino, save, anda):
    menu, alvo = copia / "override" / "ui.menu", copia / "override" / r.LUA
    if alvo.exists():
        sys.exit("outra prova esta usando esta copia")
    original = menu.read_bytes()
    from uma_saida import uma_saida
    signal.signal(signal.SIGTERM, uma_saida)
    try:
        alvo.write_text(lua(anda), encoding="utf-8")
        menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
        v.partida(copia, destino, save, "uvN=1", (v.ABRE + "pula:UVREF.fim espera:2 foto:fim saves:depois,0").split(), ["--sem-depuracao"])
    finally:
        menu.write_bytes(original)
        alvo.unlink(missing_ok=True)


def ficha(save):
    x = pas.ler(save)
    return x["fichas"][QUEM], x["itens"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    puro, editado = a.destino / "puro", a.destino / "editado"
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        for q in (puro, editado):
            shutil.copytree(a.base, q)
        g = v.montar(v.gam_de(puro).read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes())[:3])
        v.gam_de(puro).write_bytes(g)
        v.gam_de(editado).write_bytes(ed.aplicar(bytes(g), QUEM, **MUDANCAS))
        jogar(a.copia, a.destino / "partida1", editado, True)
        if s := v.ultimo(a.destino / "partida1" / "depois"):
            jogar(a.copia, a.destino / "partida2", s, False)
    fim = [v.ultimo(a.destino / q / "depois") for q in ("partida1", "partida2")]
    if None in fim:
        print("SEM PROVA: uma das partidas nao acabou")
        return 2
    (x, _), (y, _) = ficha(puro), ficha(editado)
    print("editado:", *c.diferencas(x, y), f"xp {x['xp']} -> {y['xp']}", sep="\n  ")
    ruim = []
    for i, s in enumerate(fim, 1):
        z, itens = ficha(s)
        ruim += [f"partida {i}: {t}" for t in c.diferencas(y, z)] + ([f"partida {i}: xp {y['xp']} -> {z['xp']}"] if z["xp"] != y["xp"] else [])
        if not itens.get(ITEM.upper()):
            ruim.append(f"partida {i}: o item sumiu")
    print(*ruim or ["jogou, salvou, recarregou e salvou: so mudou o que foi editado"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
