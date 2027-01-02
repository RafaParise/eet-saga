#!/usr/bin/env python3
"""provar_classes_unidas.py - P65 do comeco ao fim, numa COPIA e sem mexer em arquivo durante a partida: a classe nova passa a antiga DENTRO do jogo,
o jogador salva, o vigia do lancador (classe_dupla.vigiar) poe o save "Classes unidas" ao lado com o jogo ainda aberto, ele aparece na tela Carregar,
e carregado: com o XP seguinte as DUAS classes sobem. Salva, sai da equipe, salva, volta e salva: a ficha tem de ser a mesma. Sem teclado: o motor uvTick() do provar_reforma.py.

Uso: python3 ferramentas/provar_classes_unidas.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--sem-depuracao] [--so-comparar]   (~2 min)
Saida 0 = passou (guerreiro 8, mago 8 > 9, unidas, 9 e 10); 1 = outra coisa; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import classe_dupla as k  # noqa: E402
import comparar_personagem as c  # noqa: E402
import foto_jogo as f  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

# a tela Carregar tambem abre no menu principal, onde salvar derruba o jogo: ali o motor so anda depois da 1a fase
GANCHOS = {**d.GANCHOS, "name 'LOAD'": "uvN > 1 and uvTick() or ''"}
QUEM = f"{v.MARCA}0"
XP, GANHO1, GANHO2 = 125000, 10001, 2 * 115000  # mago 9 = 135000; depois, 250001 por classe = guerreiro 9 e mago 10
ESPERADO = {"antes": ((8, 8), k.GUERREIRO), "subiu": ((8, 9), k.GUERREIRO), "depois": ((9, 10), 0)}


def sobe(xp):
    # espera o mundo: com a maquina cheia o save ainda esta carregando, e comando sem area derruba o jogo (queda 20261223-223428)
    mundo = "if e:GetActiveEngine() ~= worldScreen then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "
    return [(2500, mundo + r.eval_(f'AddXPObject("{QUEM}",{xp})')), (2000, "e:SelectEngine(characterScreen)"), (2000, "Infinity_OnPortraitLClick(1)"),
            (2500, "uvLog('sobe ' .. tostring(characterScreen:IsLevelUpButtonClickable())) " + d.SOBE),
            (2000, "uvGasta()"), (2000, "uvPoder()"), (2500, "createCharScreen:OnDoneButtonClick()"), (3500, d.MUNDO)]


def fases():
    salva = r.eval_("SaveGame(1)")
    acha = ("for _, s in pairs(gameSaves.files) do uvLog('save ' .. tostring(s.fileName) .. ' | ' .. tostring(s.slotName)) "
            f"if s.fileName:find('{k.UNIDAS}') then uvSave = s.fileName end end uvLog('achou ' .. tostring(uvSave))")
    return [(6000, salva), *sobe(GANHO1), (9000, salva), (2000, "e:SelectEngine(optionsScreen)"), (3000, "optionsScreen:LoadGame()"), (3000, acha), (12000, "loadScreen:LoadGame(uvSave)"),
            *sobe(GANHO2), (7000, salva), (9000, r.eval_(f'ActionOverride("{QUEM}",LeaveParty())')), (7000, salva),
            (6000, r.eval_(f'ActionOverride("{QUEM}",JoinParty())')), (7000, salva), (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + d.GASTA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    n = len(fases())
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(9) * 2 + fase(10) + "saves:subiu,2 " + fase(13) + "foto:lista " + fase(14) + "espera:8 foto:carregou "
            + fase(18) + "foto:sobe " + fase(22) * 2 + fase(n - 5) + "saves:depois,3 " + fase(n - 3) * 2 + "saves:fora,4 foto:fora " + fase(n - 1) * 2 + "saves:volta,5 foto:fim").split()


def ligar_vigia(destino, parar):
    """espera a partida criar o perfil de mentira e vigia os saves dele, como o crash_eet.py faz com o do Rafael"""
    ja = set((Path.home() / ".cache").glob("foto-eet-*"))

    def anda():
        while not parar.wait(1):
            for casa in set((Path.home() / ".cache").glob("foto-eet-*")) - ja:
                saves = casa / f.PERFIL / "save"
                if any(saves.glob("*-Prova")):
                    with (destino / "vigia.log").open("a", encoding="utf-8") as log:
                        k.vigiar(saves, destino / "vigia.json", parar, lambda s, linhas: print(time.strftime("%H:%M:%S"), s.name, *linhas, file=log, flush=True))
                    return
    t = threading.Thread(target=anda, daemon=True)
    t.start()
    return t


def ficha_de(save):
    g = v.gam_de(save).read_bytes()
    for _, co, ct in k.registros(g):
        x = c.ler_cre(g[co:co + ct])
        if x["interno"] == QUEM:
            return x, struct.unpack_from("<I", g, co + 0x10)[0] & k.MARCAS
    return None, None


def na_equipe(save):
    return any(v.c.txt(f_[0x280:0x2A0]) == QUEM for _, f_ in v.criados(v.gam_de(save).read_bytes()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--sem-depuracao", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == 2 and struct.unpack_from("<I", x[1], 0x244)[0] == d.KENSAI)
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, d.caso(ficha, 7, k.GUERREIRO, d.KENSAI, (8, 8), XP))]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original, parar = lembra(menu), threading.Event()
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        t = ligar_vigia(a.destino, parar)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", passos(), ["--sem-depuracao"] if a.sem_depuracao else [])
        finally:
            parar.set()
            t.join(5)
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruim, vida = 0, []
    for quando, (niveis, marca) in ESPERADO.items():
        s = v.ultimo(a.destino / "partida" / quando)
        x, m = ficha_de(s) if s else (None, None)
        if not x:
            print("SEM PROVA: a partida nao chegou ao fim")
            return 2
        certo = (tuple(x["niveis"][:2]), m) == (niveis, marca)
        ruim |= not certo
        vida.append(x["vida max"])
        print(quando, "certo" if certo else f"ERRADO, esperava {niveis} marca {marca:#x}", "| niveis", x["niveis"], "marca", hex(m), "xp", x["xp"], "vida", x["vida max"])
    if not vida[0] <= vida[1] <= vida[2]:
        print("ERRADO: perdeu vida")
        ruim = 1
    lidas = {}
    for quando, dentro in (("depois", True), ("fora", False), ("volta", True)):
        s = v.ultimo(a.destino / "partida" / quando)
        lidas[quando] = ficha_de(s) if s else (None, None)
        if not lidas[quando][0] or na_equipe(s) != dentro:
            print(f"SEM PROVA: em {quando} {QUEM} devia estar {'na equipe' if dentro else 'fora dela'}")
            return 2
    mudou = c.diferencas(lidas["depois"][0], lidas["volta"][0]) + [f"{q}: {lidas['depois'][0][q]} -> {lidas['volta'][0][q]}" for q in ("xp",) if lidas["depois"][0][q] != lidas["volta"][0][q]]
    if lidas["volta"][1] != lidas["depois"][1]:
        mudou.append(f"marca de classe dupla {lidas['depois'][1]:#x} -> {lidas['volta'][1]:#x}")
    print("saiu da equipe e voltou:", *mudou or ["ficha igual"], sep=" ")
    ruim |= bool(mudou)
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
