#!/usr/bin/env python3
"""provar_trono.py - do BG2 ao Trono de Bhaal com a mesma equipe, pela cena do próprio jogo, numa CÓPIA (P82; univo-core, 26/12/2026)

Parte de um save do BG2 (o que a prova da passagem BG1 > Dragonspear > BG2 deixou), dá itens de marca e ouro a cada pessoa, salva, chama a CUT100A,
que é a cena que a Ellesime dispara em Suldanessellar, e salva de novo no Trono (AR4000).
Uso: python3 provar_trono.py COPIA DESTINO [--base SAVE_DO_BG2] [--so-comparar]     ~2 min
Saída 0 = mesma equipe, ficha, experiência, ouro, itens e bolsas; 1 = mudou ou perdeu algo; 2 = a partida não chegou lá
"""
import argparse
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))

import provar_passagem as pp  # noqa: E402

BASE = Path.home() / ".cache/eet-final/passagem/partida/saida"


def fases():
    ev, salva = pp.r.eval_, pp.r.eval_("SaveGame(1)")
    da = " ".join(ev(f'GiveItemCreate("{i}",Player{p},1,0,0)') for p, x in pp.DADOS.items() for i in x) + f" uvC:AddGold({pp.OURO})"
    return [(3000, da), (7000, salva), (45000, ev("StartCutSceneMode()") + " " + ev('StartCutScene("CUT100A")')), (7000, salva), (2000, "uvLog('fim')")]


def lua():
    return (pp.r.MOTOR + "function uvMundo()\n"
            "  if e:GetActiveEngine() ~= worldScreen then e:SelectEngine(worldScreen) uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return true end\n"
            "  if worldScreen:CheckIfPaused() then uvLog('estava pausado') worldScreen:TogglePauseGame(true) end\nend\nuvP = {\n"
            + "".join(f"  {{{ms}, function() if uvMundo() then return end uvLog('faz {i}.') {x} end}},\n" for i, (ms, x) in enumerate(fases(), 1)) + "}\n")


def passos():
    return (pp.v.ABRE + "log:UVREF.faz.2[.] saves:bg2,1 log:UVREF.faz.3[.] espera:3 " + "pula:UVREF.faz.4[.] " * 3 + "saves:trono,2 foto:trono").split()


def comparar(antes, depois):
    ruim = [] if depois["area"] == "AR4000" else [f"a equipe está em {depois['area']}, esperava AR4000"]
    if list(antes["fichas"]) != list(depois["fichas"]):
        ruim.append(f"equipe {list(antes['fichas'])} -> {list(depois['fichas'])}")
    for q, x in antes["fichas"].items():
        if y := depois["fichas"].get(q):
            ruim += [f"{q}: {t}" for t in pp.c.diferencas(x, y) + [f"{k} {x[k]} -> {y[k]}" for k in ("xp", "feitos") if x[k] != y[k]]]
    if falta := pp.perdidos(antes, depois, {"AR4000"}):
        ruim.append(f"sumiu {dict(falta)}")
    if depois["ouro"] < antes["ouro"]:
        ruim.append(f"ouro {antes['ouro']} -> {depois['ouro']}")
    if antes["bolsa"] != depois["bolsa"]:
        ruim.append(f"a bolsa tinha {antes['bolsa']} e tem {depois['bolsa']}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            print("só roda numa cópia chamada _prova-*: mexe no override")
            return 2
        menu, alvo, base = a.copia / "override/ui.menu", a.copia / "override" / pp.r.LUA, a.destino / "base"
        if alvo.exists():
            print("outra prova está usando esta cópia")
            return 2
        origem = a.base if any(p.name.lower() == "baldur.sav" for p in a.base.iterdir()) else pp.v.ultimo(a.base)
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(origem, base)
        original = menu.read_bytes()
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(pp.r.gancho(original.decode("utf-8")).encode("utf-8"))
            pp.v.partida(a.copia, a.destino / "partida", base, "uvN=1", passos(), ["--sem-depuracao"])
        finally:
            menu.write_bytes(original)
            alvo.unlink(missing_ok=True)
    lidas = []
    for nome in ("bg2", "trono"):
        s = pp.v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        x = pp.ler(s)
        lidas.append(x)
        print(f"{nome}: {x['area']}, ouro {x['ouro']}, {len(x['fichas'])} na equipe, {sum(x['itens'].values())} itens com ela, bolsa {dict(x['bolsa'] or {})}")
    ruim = comparar(*lidas)
    print(*ruim or ["mesma equipe, mesmas fichas, nada perdido do BG2 ao Trono de Bhaal"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
