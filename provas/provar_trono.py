#!/usr/bin/env python3
"""provar_trono.py - do BG2 ao Trono de Bhaal com a mesma equipe, pela cena do próprio jogo, numa CÓPIA (P82; univo-core, 26/12/2026)

Parte de um save do BG2 (o que a prova da passagem BG1 > Dragonspear > BG2 deixou), dá itens de marca e ouro a cada pessoa, salva, chama a CUT100A,
que é a cena que a Ellesime dispara em Suldanessellar, e salva de novo no Trono (AR4000).
Uso: python3 provar_trono.py COPIA DESTINO [--base SAVE_DO_BG2] [--convidados [--morta]] [--familiares [--consertado] [--mochila]] [--so-comparar]     ~2 min
     --familiares: três da equipe chamam o familiar antes; ele e a vida extra do dono têm de chegar (P229, P236)
     --consertado: joga com o consertos_familiar_idade.tph posto só durante a prova; a vida extra passa de 12 a 24 (BG2 para o Trono)
     --mochila: o familiar do 2º viaja guardado (como a conversa dele faz) e tem de chegar solto, na forma nova, sem sobrar item dele
     --convidados: o Keldorn e a Mazzy (que já moram no save) vão junto como 7º e 8º (aliança de familiar) e têm de chegar também
     --morta: a Mazzy morre antes da cena e tem de chegar morta, convidada e uma vez só no save (P283; precisa do 1650 com o remendo da morte)
Saída 0 = mesma equipe, ficha, experiência, ouro, itens e bolsas; 1 = mudou ou perdeu algo; 2 = a partida não chegou lá
"""
import argparse
import struct
import os
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))

import guarda_data as md  # noqa: E402
import provar_cenas_presas as cp  # noqa: E402
import provar_dois_convidados as dois  # noqa: E402
import provar_familiar as fam  # noqa: E402
import provar_passagem as pp  # noqa: E402

GUARDADO = ("uvf121", "uvf201")  # o do 2º neste save (coelho): item da forma do BG2 e o da do Trono
DOIS = ("KELDORN", "MAZZY")  # criar gente nova não serve: o save já tem todos os recrutáveis, e a ordem vai para o que está longe
MORTA = "MAZZY"
GLOBAL_DE_NOVO = ("MAZZY",)  # 26/12: dada PRIMEIRO a quem já é global, esta ordem engole as seguintes (Keldorn sem ela virou convidado, Mazzy com ela não); aqui vai por último
BASE = Path.home() / ".cache/eet-final/passagem/partida/saida"
IDADE = (("k#famrem.bcs",), "consertos_familiar_idade.tph")


def fases(convidados=False, familiares=False, mochila=False, morta=False):
    ev, salva = pp.r.eval_, pp.r.eval_("SaveGame(1)")
    da = " ".join(ev(f'GiveItemCreate("{i}",Player{p},1,0,0)') for p, x in pp.DADOS.items() for i in x) + f" uvC:AddGold({pp.OURO})"
    if convidados:
        def em(q, *acoes):
            return " ".join(ev(f'ActionOverride("{q}",{x})') for x in acoes)
        mudos = [f'ChangeAIScript("",{x})' for x in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
        traz = " ".join(ev(f'MoveGlobal("AR0700","{q}",[912.660])') for q in DOIS)
        vira = " ".join(em(q, "ClearActions(Myself)", "SetNumTimesTalkedTo(1)", "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()", *mudos, "JumpToObject(Player1)", *(["MakeGlobalOverride()"] if q in GLOBAL_DE_NOVO else [])) for q in DOIS)
        antes = [(6000, da + " " + traz), (2000, "uvLog('chegaram')"), (6000, vira)]
    else:
        antes = [(1000, da), (1000, "uvLog('sem')"), (2000, "uvLog('convidados')")]
    if familiares:  # TUTFAM01 vem do efeito de conjuração, que lançar por ação pula
        chama = [(5000, ev(f'ActionOverride(Player{p},ReallyForceSpellRES("SPWI123",Player{p}))')) for p in (1, 2, 3)]  # uma de cada vez: juntas, só um nasce
        antes = [(1000, ev('SetGlobal("TUTFAM01","GLOBAL",1)')), *chama] + antes
    if mochila:  # as mesmas ações da conversa "entre na mochila"
        antes += [(4000, ev(f'ActionOverride("uvfam1",GivePartyAllEquipment())') + " " + ev(f'ActionOverride(Player2,GiveItemCreate("{GUARDADO[0]}",Myself,0,0,0))') + " " + ev('ActionOverride("uvfam1",DestroySelf())'))]
    if morta:
        antes += [(7000, ev(f'Kill("{MORTA}")'))]
    return antes + [(7000, salva), (45000, ev("StartCutSceneMode()") + " " + ev('StartCutScene("CUT100A")')), (7000, salva), (2000, "uvLog('fim')")]


def moldura(fases):
    """o Lua que toca as fases, uma por vez, sempre no mundo e sem pausa"""
    return (pp.r.MOTOR + "function uvMundo()\n"
            "  if e:GetActiveEngine() ~= worldScreen then e:SelectEngine(worldScreen) uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return true end\n"
            "  if worldScreen:CheckIfPaused() then uvLog('estava pausado') worldScreen:TogglePauseGame(true) end\nend\nuvP = {\n"
            + "".join(f"  {{{ms}, function() if uvMundo() then return end uvLog('faz {i}.') {x} end}},\n" for i, (ms, x) in enumerate(fases, 1)) + "}\n")


def passos(familiares=False, mochila=False, morta=False):
    a, b, c = (4 + 4 * familiares + mochila + morta + k for k in range(3))
    return (pp.v.ABRE + f"log:UVREF.faz.{a}[.] saves:bg2,1 log:UVREF.faz.{b}[.] espera:3 " + f"pula:UVREF.faz.{c}[.] " * 3 + "saves:trono,2 foto:trono").split()


def comparar(antes, depois):
    ruim = [] if depois["area"] == "AR4000" else [f"a equipe está em {depois['area']}, esperava AR4000"]
    if list(antes["fichas"]) != list(depois["fichas"]):
        ruim.append(f"equipe {list(antes['fichas'])} -> {list(depois['fichas'])}")
    for q, x in antes["fichas"].items():
        if y := depois["fichas"].get(q):
            ruim += [f"{q}: {t}" for t in pp.c.diferencas(x, y) + [f"{k} {x[k]} -> {y[k]}" for k in ("xp", "feitos") if x[k] != y[k]]]
    falta = pp.perdidos(antes, depois, {"AR4000"})
    falta.pop(GUARDADO[0].upper(), None)  # o item do familiar guardado tem conta própria (comparar_mochila)
    if falta:
        ruim.append(f"sumiu {dict(falta)}")
    if depois["ouro"] < antes["ouro"]:
        ruim.append(f"ouro {antes['ouro']} -> {depois['ouro']}")
    if antes["bolsa"] != depois["bolsa"]:
        ruim.append(f"a bolsa tinha {antes['bolsa']} e tem {depois['bolsa']}")
    return ruim


def comparar_convidados(antes, depois):
    """os dois têm de sair e chegar: mesma área da equipe, ainda convidados, com os mesmos itens"""
    ruim = []
    for q in DOIS:
        a, d = ({n.upper(): x for n, x in s["fora"].items()}.get(q) for s in (antes, depois))
        if not a or a["ea"] != dois.FAMILIAR or a["area"] != antes["equipe"]["Player1"]["area"]:
            ruim.append(f"SEM PROVA: {q} não estava com a equipe antes da cena: {a and (a['area'], a['ea'])}")
        elif not d or d["ea"] != dois.FAMILIAR or d["area"] != "AR4000":
            ruim.append(f"{q} não chegou ao Trono: {d and (d['area'], d['ea'])}")
        elif sorted(a["itens"]) != sorted(d["itens"]):
            ruim.append(f"{q}: itens {a['itens']} -> {d['itens']}")
    return ruim


def mortos(save):
    """{nome: [(área, morto?)]} dos convidados da prova no save"""
    g = pp.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x30)
    r = {}
    for q in range(o, o + 352 * n, 352):
        k, = struct.unpack_from("<I", g, q + 4)
        nome = pp.c.txt(g[k + 0x280:k + 0x2A0]).upper()
        if nome in DOIS and g[k + 0x270] == dois.FAMILIAR:
            r.setdefault(nome, []).append((pp.c.txt(g[q + 0x18:q + 0x20]).upper(), bool(struct.unpack_from("<I", g, k + 0x20)[0] & 0x800)))
    return r


def comparar_morta(antes, depois):
    if [m for _, m in antes.get(MORTA, [])] != [True]:
        return [f"SEM PROVA: a {MORTA} não estava morta e convidada antes da cena: {antes}"]
    return [] if depois.get(MORTA) == [("AR4000", True)] else [f"a {MORTA} morta não chegou ao Trono com a equipe, morta e uma vez só: {depois}"]


def vida_certa(ruim, donos, sobe=12):
    """com o conserto, a vida extra de cada um dos `donos` sobe exatamente 12 (idade do BG2 para a do Trono); isso não é defeito, e a falta disso é"""
    if not donos:
        return ruim
    subiu = [x for x in ruim if (m := re.search(r"vida max (\d+) -> (\d+)$", x)) and int(m[2]) - int(m[1]) == sobe]
    return [x for x in ruim if x not in subiu] + ([] if len(subiu) == donos else [f"a vida extra subiu em {len(subiu)} dono(s), esperava {donos}"])


def donos(a):
    """quantos donos de familiar ganham vida no Trono: so ha dono com --familiares (01/01/2027: a morta-trono cobrava tres sem ter chamado nenhum)"""
    return 3 * (a.familiares and (a.consertado or a.instalado))


def bichos(s):
    """{nome: (área, itens)} dos familiares que não são os convidados"""
    return {n: (x["area"], sorted(x["itens"])) for n, x in s["fora"].items() if x["ea"] == dois.FAMILIAR and n.upper() not in DOIS}


def comparar_familiares(antes, depois):
    a, d = bichos(antes), bichos(depois)
    if len(a) < 3:
        return [f"SEM PROVA: só {len(a)} familiar(es) antes da cena: {sorted(a)}"]
    return [f"familiar {n} não chegou ao Trono: {d.get(n)}" for n in sorted(a) if d.get(n, ("",))[0] != "AR4000"]


def comparar_mochila(lidas, gente):
    velho, novo = (x.upper() for x in GUARDADO)
    ruim = [] if lidas[0]["itens"][velho] == 1 and gente[0]["fora"]["uvfam1"]["area"] == "" else [f"SEM PROVA: o familiar não estava na mochila antes da cena ({velho})"]
    if lidas[1]["itens"][novo] or lidas[1]["itens"][velho]:
        ruim.append(f"sobrou item do familiar na mochila: {lidas[1]['itens'][velho]} {velho} e {lidas[1]['itens'][novo]} {novo}")
    if gente[1]["fora"].get("uvfam1", {}).get("vida") != 48:  # 24 no BG2, 48 no Trono
        ruim.append(f"o familiar da mochila chegou na forma errada: {gente[1]['fora'].get('uvfam1')}")
    return ruim


def jogar(a, texto, roteiro):
    """põe o Lua (e o conserto, com --consertado) na cópia, joga e devolve tudo como estava; 2 = nem começou"""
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
    original = md.le(menu)
    troca = {}
    for quais, tph in getattr(a, "consertos", (IDADE,)) if a.consertado else ():
        troca |= cp.consertados(a.copia, quais, tph)
    onde = {n: next(p for p in (a.copia / "override").iterdir() if p.name.lower() == n) for n in troca}
    velhos = {n: md.le(p) for n, p in onde.items()}
    from uma_saida import uma_saida  # da EET: o systemd manda dois SIGTERM, e o 2o cortava o finally
    signal.signal(signal.SIGTERM, uma_saida)
    try:
        for n, d in troca.items():
            onde[n].write_bytes(d)
        alvo.write_text(texto, encoding="utf-8")
        menu.write_bytes(pp.r.gancho(original.decode("utf-8")).encode("utf-8"))
        pp.v.partida(a.copia, a.destino / "partida", base, "uvN=1", roteiro, ["--sem-depuracao"])
    finally:
        md.devolve(menu, original)
        for n, d in velhos.items():
            md.devolve(onde[n], d)
        alvo.unlink(missing_ok=True)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--convidados", action="store_true")
    ap.add_argument("--morta", action="store_true")
    ap.add_argument("--familiares", action="store_true")
    ap.add_argument("--mochila", action="store_true")
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--instalado", action="store_true", help="a cópia já tem o conserto: nada é posto, e a vida extra tem de subir")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if a.morta:
        import convidados
        a.convidados = True
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
    if not a.so_comparar and jogar(a, moldura(fases(a.convidados, a.familiares, a.mochila, a.morta)), passos(a.familiares, a.mochila, a.morta)):
        return 2
    lidas, gente, caidos = [], [], []
    for nome in ("bg2", "trono"):
        s = pp.v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        x = pp.ler(s)
        lidas.append(x)
        gente.append(fam.ler(s))
        caidos.append(mortos(s) if a.morta else {})
        if a.familiares:
            print(nome, "familiares", bichos(gente[-1]))
        if a.convidados:
            print(nome, {n: (y["area"], y["ea"], len(y["itens"])) for n, y in gente[-1]["fora"].items() if n.upper() in DOIS})
        print(f"{nome}: {x['area']}, ouro {x['ouro']}, {len(x['fichas'])} na equipe, {sum(x['itens'].values())} itens com ela, bolsa {dict(x['bolsa'] or {})}")
    ruim = vida_certa(comparar(*lidas), donos(a)) + (comparar_convidados(*gente) if a.convidados else []) + (comparar_familiares(*gente) if a.familiares else []) + (comparar_mochila(lidas, gente) if a.mochila else [])
    if a.morta:
        print("convidados (área, morto?):", *caidos)
        ruim += comparar_morta(*caidos)
    print(*ruim or ["mesma equipe, mesmas fichas, nada perdido do BG2 ao Trono de Bhaal"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
