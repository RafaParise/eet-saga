#!/usr/bin/env python3
"""provar_toques.py - P385 a P388, componente 2730, em partida, numa COPIA: o que a subida de nivel (provar_recrutaveis_nivel.py) nao mostra.

1. Shar-Teel: os dois efeitos 179 dela (sexo, gender.ids) postos em quatro pessoas dao +1 contra homem, -1 contra mulher e nada contra bicho; quem nao os tem da 0 sempre. O alvo e o mesmo ogro que nao morre, que muda de sexo a cada etapa.
   O motor nao soma dois efeitos 179 que servem no mesmo alvo: vale um, e o da arma ganha do da ficha (31/12, medido: com a SW1H01, +2 contra grande, os guerreiros deram 2 nas tres etapas). Por isso todos batem com arma sem esse efeito.
   No jogo: contra criatura GRANDE, com arma que tem bonus contra grande, o toque dela nao conta; contra gente conta.
2. Aerie: a mesma pessoa leva Teia e Emaranhar primeiro com o Asas sem Jaula (nenhum efeito 157 nem 154) e, passado ele, sem (fica presa); com ela livre, outra esta presa. Le dos dois saves.
   Ela tem as salvaguardas em -30 (UVRSAL): em 31/12 passou em todas por sorte, e a prova nao provou nada.
   O Emaranhar e lancado de verdade: so aplicado (ApplySpellRES) ele nao pegou em ninguem.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_toques.py COPIA DESTINO [--ms 30000] [--so-comparar]     (~3 min)
Saida 0 = tudo certo; 1 = diferente; 2 = sem golpes bastantes ou a partida nao acabou.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))

import toques_na_ficha as tf  # noqa: E402
import saves_rapidos as sr  # noqa: E402

ETAPAS = {"bicho": (4, 0), "mulher": (2, -1), "homem": (1, 1)}  # sexo do alvo, bonus certo
SEM = "ladrao"  # a pessoa de comparacao, sem os efeitos
PRENDE = {157, 154}
ARMA = {"SW1H01": "DAGG02", "DAGG01": "DAGG02", "BLUN04": "BLUN05", "STAF01": "STAF02"}  # a espada longa tem o efeito 179 contra o ogro (raca 113); as comuns quebram: em 31/12 a adaga quebrou, ele passou para a SW2H01 (+5 contra ogro) e a prova reprovou a toa
LANCA = ("UVT1", "UVT2", "DYNAHEIR")
LIVRE = "UVT4"  # quem usa o poder da Aerie: a guerreira, que sem ele falha nas tres salvaguardas quase sempre


def com_especial(b, valor):
    """a magia de um efeito so, com o campo special"""
    b = bytearray(b)
    struct.pack_into("<i", b, struct.unpack_from("<I", b, 0x6A)[0] + 0x2C, valor)
    return bytes(b)


def julgar_golpes(golpes):
    """(linhas, falhas, faltas); golpes = [(etapa, classe, bonus)]"""
    linhas, ruim, falta = [], [], []
    for etapa, (_, certo) in ETAPAS.items():
        for grupo, quer in (("com", certo), ("sem", 0)):
            x = [b for e, c, b in golpes if e == etapa and (c == SEM) == (grupo == "sem")]
            linhas.append(f"{etapa}, {grupo} o toque: {len(x)} golpes, bonus {sorted(set(x))}, certo {quer}")
            if len(x) < (3 if grupo == "com" else 1):
                falta.append(f"SEM PROVA: {etapa}, {grupo} o toque")
            elif set(x) != {quer}:
                ruim.append(f"DIFERENTE: {etapa}, {grupo} o toque")
    return linhas, ruim, falta


def julgar_presos(depois, antes):
    """(linhas, falhas, faltas); cada um = {quem: {efeitos que prendem}}, com e sem o poder"""
    linhas = [f"{n} o poder: {', '.join(f'{q} {sorted(e)}' for q, e in x.items())}" for n, x in (("sem", antes), ("com", depois))]
    if LIVRE not in antes or LIVRE not in depois:
        return linhas, [], [f"SEM PROVA: {LIVRE} fora do save"]
    falta = [f"SEM PROVA: {LIVRE} sem o poder nao foi preso pelo efeito {o}" for o in sorted(PRENDE - antes[LIVRE])]
    falta += [] if any(e for q, e in depois.items() if q != LIVRE) else ["SEM PROVA: com o poder ligado ninguem mais foi preso"]
    return linhas, [f"DIFERENTE: {LIVRE} com o poder da Aerie foi preso"] if depois[LIVRE] else [], falta


def roteiro(mc, ms):
    ev, quem = mc.r.eval_, [g[0] for g in mc.GENTE]
    em = lambda q, *acoes: " ".join(ev(f'ActionOverride("{q}",{a})') for a in acoes)  # noqa: E731
    x, y = mc.ONDE
    cria, vira = mc.d.fases()[1:3]
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    sem = next(g[0] for g in mc.GENTE if g[1] == SEM)
    fs = [(cria[0], cria[1]), (vira[0], vira[1]),
          (3000, f"if game:GetPartyAI() then game:ToggleAI() end C:CreateCreature('OGRE01') {em(mc.ALVO, *parado, f'JumpToPoint([{x}.{y}])')} "
           + em("UVT0", *(f'ApplySpellRES("{s}","{mc.ALVO}")' for s in ("UVRVIVE", "UVRABRE"))) + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")),
          (3000, " ".join(em(g[0], f'CreateItem("{ARMA.get(g[2], g[2])}",1,0,0)', *(('ApplySpellRES("UVRSXH",Myself)', 'ApplySpellRES("UVRSXM",Myself)') if g[0] != sem else ())) for g in mc.GENTE)),
          (3000, " ".join(em(g[0], f'XEquipItem("{ARMA.get(g[2], g[2])}",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)") for g in mc.GENTE)),
          (2000, " ".join(em(q, f"JumpToPoint([{x + dx}.{y + dy}])") for q, (dx, dy) in zip(quem, mc.VOLTA)))]
    mostra = []
    for nome, (sexo, _) in ETAPAS.items():
        fs += [(1500, "uvLog('ETAPA troca') " + " ".join(em(q, "ClearActions(Myself)") for q in quem) + " " + em(mc.ALVO, f"ChangeGender(Myself,{sexo})")),
               (ms, f"uvLog('ETAPA {nome}') " + " ".join(em(q, f'Attack("{mc.ALVO}")') for q in quem))]
        mostra.append(len(fs))
    prende = [(5000, " ".join(em(q, f'ReallyForceSpellRES("SPPR105","{LIVRE}")') for q in LANCA)), (1000, " ".join(em(q, *('ApplySpellRES("SPWI215",Myself)',) * 3) for q in quem)), (4000, ev("SaveGame(1)"))]
    fs += [(8000, "uvLog('ETAPA fim') " + " ".join(em(q, "ClearActions(Myself)") for q in quem) + " " + em(LIVRE, 'ApplySpellRES("UVRSAL",Myself)')), (1500, em(LIVRE, 'ApplySpellRES("UVTAER",Myself)')), *prende]
    salvos = [len(fs)]
    fs += [(30000, "uvLog('solta')"), *prende]
    salvos.append(len(fs))
    fs += [(1000, "uvLog('fim')")]
    lua = mc.r.MOTOR + mc.OUVE + "uvP = {\n" + "".join(f"  {{{t}, function() {mc.p.PRONTO}{c} end}},\n" for t, c in fs) + "}\n"
    passos = mc.v.ABRE + "".join(f"log:UVREF.fase.{n}[.] " * (2 + ms // 40000) + f"espera:5 foto:g{i} " for i, n in enumerate(mostra)) + "".join(f"log:UVREF.fase.{n}[.] " * 2 + f"saves:s{i},{i + 1} " for i, n in enumerate(salvos)) + f"log:UVREF.fase.{len(fs)}[.] " * 2 + f"pula:UVREF.fase.{len(fs)}[.]"
    return lua, passos.split()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--ms", type=int, default=30000)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    import medir_regras_combate as mc  # noqa: PLC0415
    from provar_fossos_da_equipe import equipe  # noqa: PLC0415
    a.copia = a.copia.resolve()
    if not a.so_comparar:
        if not a.copia.name.startswith("_prova"):
            sys.exit("so numa copia _prova-*: mexe no override")
        m = mc.magias()
        toque = {n: com_especial(mc.des.magia(op, v, tipo), esp) for n, (op, v, tipo, esp) in zip(("UVRSXH", "UVRSXM"), tf.TOQUES["sharteel"])}
        if not mc.mv.jogar(a, {**{n: m[n] for n in ("UVRVIVE", "UVRABRE")}, **toque, "UVRSAL": mc.des.magia(325, -30, 0)}, *roteiro(mc, a.ms)):
            return 2
    arq = a.destino / "partida/jogo.log"
    if not arq.is_file():
        print("SEM PROVA: nao ha partida")
        return 2
    nomes = mc.nomes(mc.v.gam_de(mc.ida.equipe()).read_bytes())
    golpes = [(etapa, classe, d.get("Special Bonus", 0)) for etapa, classe, _c, _a, d in mc.registro(arq.read_text(encoding="utf-8", errors="replace"), nomes) if d and etapa in ETAPAS]
    presos = []
    for n in ("s0", "s1"):
        saves = sr.em_ordem(x.parent for x in (a.destino / "partida" / n).rglob("*") if x.name.lower() == "baldur.gam")
        if not saves:
            print(f"SEM PROVA: a partida nao gravou {n}")
            return 2
        presos.append({})
        for _, c in equipe(sr.gam_de(saves[-1]).read_bytes()):
            o, k = struct.unpack_from("<II", c, 0x2C4)
            presos[-1][c[0x280:0x2A0].split(b"\0")[0].decode("latin-1").upper()] = {struct.unpack_from("<I", c, p + 8)[0] for p in range(o, o + 264 * k, 264)} & PRENDE
    linhas, ruim, falta = (x + y for x, y in zip(julgar_golpes(golpes), julgar_presos(*presos)))
    print(*linhas, *ruim, *falta, sep="\n")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
