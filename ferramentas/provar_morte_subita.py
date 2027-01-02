#!/usr/bin/env python3
"""provar_morte_subita.py - P169 e P82, numa COPIA: chefe morto de uma vez por magia do proprio jogo ainda chama a cena dele? (componente 1930)

A vida minima segura o dano; nao segura morte, pedra, desintegracao nem aprisionamento. chefes_morte_subita.py achou tres casos sem saida: Poquelin (fim do Icewind Dale 1), o Irenicus do Inferno (fim do
Baldur's Gate 2) e os gemeos Isair e Madae (fim do Icewind Dale 2). As magias da prova sao as do jogo SEM teste de resistencia, oito vezes, porque eles tem 50 a 60% de resistencia a magia.
  poquelin-desintegrar, poquelin-pedra, poquelin-morte, poquelin-prisao: ele esta na ID8013; certo = a equipe chega a Easthaven (ID1100)
  irenicus-desintegrar, isair-desintegrar, isair-prisao, madae-desintegrar: criados na AR2900; certo = de pe depois das oito, ou, no Irenicus, a cena do fim do BG2 (SOA_COMPLETE) (so vale com o mesmo caso saindo 1 na copia sem o conserto)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_morte_subita.py COPIA DESTINO --caso CASO [--so-comparar]     ~2 min cada
Saida 0 = certo; 1 = ele caiu e a cena nao veio, ou o jogo caiu; 2 = sem prova
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_mina as mina  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from provar_gatilhos_iwd import IMORTAL  # noqa: E402

pr, ce, t, E = mina.pr, mina.ce, mina.t, mina.E
ALVO = "uvalvo"  # os gemeos so tem nome de roteiro na area deles: a prova usa uma copia da ficha, com nome
POQ, IRE = ("ID8013", (790, 1120), "Poquelin"), ("AR2900", (1900, 1330))
CASOS = {"poquelin-desintegrar": (*POQ, "SPWI056"), "poquelin-pedra": (*POQ, "SPWI053"), "poquelin-morte": (*POQ, "SPWI054"), "poquelin-prisao": (*POQ, "SPWI910"), "irenicus-desintegrar": (*IRE, "hellslay", "SPWI056"),
         "isair-desintegrar": (*IRE, ALVO, "SPWI056"), "isair-prisao": (*IRE, ALVO, "SPWI910"), "madae-desintegrar": (*IRE, ALVO, "SPWI056")}
FICHA = {"isair": "63isarn", "madae": "63madan"}
VEZES = 8
# o fim duas vezes: cada espera vale 40 s, e com uma so a folga era de 1,4 vez (02/01/2027)
PASSOS = ("log:UVREF.chegou log:UVREF.chegou espera:3 foto:chegou espera:12 foto:magias tecla:Escape espera:4 tecla:Escape log:UVREF.lancadas foto:lancadas log:UVREF.espera.a.cena espera:9 foto:cena "
          "log:UVREF.fim log:UVREF.fim saves:fim,1 foto:fim")


def fases(caso):
    area, (x, y), quem, magia = CASOS[caso]
    vai = " ".join(E(f'ActionOverride(Player{i},LeaveAreaLUA("{area}","",[{x + 25 * i}.{y}],0))') for i in range(1, 7))
    ire = quem != "Poquelin"
    antes = " ".join(E(f'SetGlobal("{v}","{q}",{n})') for v, q, n in (("FinalBattle", "AR2906", 1), ("JonSpawn", "AR2906", 1), ("DefeatedJon", "GLOBAL", 0))) if ire else ""
    cria = E(f'CreateCreature("{quem}",[{x + 90}.{y + 30}],0)') if ire else ""
    olha = E(f'SetGlobal("UVDEPE","GLOBAL",0)') + " " + E(f'ActionOverride("{quem}",SetGlobal("UVDEPE","GLOBAL",1))')
    lanca = E(f'ActionOverride(Player1,ClearActions(Myself))') + " " + E(f'ActionOverride(Player1,ReallyForceSpellRES("{magia}","{quem}"))')
    # o Irenicus matou o protagonista antes da 8a magia (27/12): heroi com vida minima 1 e alvo neutro
    calmo = [(700, E(f'ActionOverride("{quem}",ChangeEnemyAlly(Myself,NEUTRAL))')), *IMORTAL] if ire else []
    # o tempo e o que se espera DEPOIS da linha. No Poquelin a cena certa e um filme: os passos o pulam com Escape
    return [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')), (14000, f"uvAcha = {{}} uvUltima = true uvLog('viaja') {antes} {vai}"),
            (2500, f"game:SelectAll() game:CenterOnGroupLeader() uvLog('chegou') {cria}"), *calmo, (800, olha), (300, "uvLog('antes ' .. Infinity_GetScriptVarInt('UVDEPE'))"),
            *[(1300, f"uvLog('magia {k}') " + lanca) for k in range(VEZES)], (4000, "uvLog('lancadas')"),
            (800, olha), (300, "uvLog('depois ' .. Infinity_GetScriptVarInt('UVDEPE'))"), (22000, "uvLog('espera a cena')"), (12000, E("SaveGame(1)")), (2000, "uvLog('fim')")]


def com_nome(cre):
    """a mesma ficha, com o nome de roteiro ALVO"""
    if cre[:8] != b"CRE V1.0":
        raise ValueError("ficha de outro formato")
    return cre[:0x280] + ALVO.encode().ljust(32, b"\0") + cre[0x2A0:]


def lua(caso):
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + ce.div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases(caso)) + "}\n"


def julgar(caso, log, area, variaveis):
    """(saida, o que dizer)"""
    if "UVREF ERRO" in log:
        return 2, "SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]
    if "(o jogo morreu)" in log:
        return 1, "o jogo CAIU"
    if (m := re.search(r"UVREF antes (-?\d+)", log)) and m[1] != "1":
        return 2, "SEM PROVA: ele nem estava la antes da magia"
    if caso.startswith("poquelin") and (area or "").upper() == "ID1100":
        return 0, "a cena veio"
    if caso.startswith("irenicus") and "m_sGlobalName=SOA_COMPLETE,m_nValue=1" in log:
        return 0, "ele caiu e a cena do fim do Baldur's Gate 2 veio"  # a cena toma a tela: a partida nao chega aos passos do fim (01/01/2027)
    if not re.search(r"UVREF fim\b", log):
        # a magia saiu e o prazo inteiro passou sem a linha seguinte: preso. Antes da magia nao ha o que culpar
        return (1, "ele caiu e o jogo prendeu, sem interface e sem cena") if caso.startswith("poquelin") and "UVREF magia " in log and mina.prendeu(log) else (2, "SEM PROVA: a partida parou antes do fim")
    if (m := re.search(r"UVREF depois (-?\d+)", log)) and m[1] == "1":
        return (2, "SEM PROVA: ele aguentou as oito magias") if caso.startswith("poquelin") else (0, "de pe depois das oito magias")
    if not caso.startswith("poquelin"):
        return 1, "ele morreu de uma vez: a cena do fim, que espera a vida dele baixar, nao vem mais"
    return 1, f"ele caiu e a cena NAO veio: a equipe ficou em {area}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", choices=CASOS, required=True)
    ap.add_argument("--so", type=Path, default=ce.MEDIDOR)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        os.environ["UVABRIU_SO"] = str(a.so)
        a.equipe = t.equipe()
        with tempfile.TemporaryDirectory() as tmp:
            a.base = Path(tmp) / "base"
            shutil.copytree(t.BASE, a.base)
            gam = t.v.gam_de(a.base)
            gam.write_bytes(ce.mm.forte(gam.read_bytes()))
            ficha, novo = FICHA.get(a.caso.split("-")[0]), a.copia / f"override/{ALVO}.cre"
            if ficha:
                novo.write_bytes(com_nome(Leitor(a.copia).ler(ficha, "cre")))
            try:
                t.p.jogar(a, lua(a.caso), (t.v.ABRE + PASSOS).split(), 4)
            finally:
                novo.unlink(missing_ok=True)
    fim = a.destino / "partida/fim"
    save = t.v.ultimo(fim) if fim.is_dir() else None
    s, diz = julgar(a.caso, (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"), pr.area_do_save(a.destino), mina.do_save(save)[0] if save else {})
    print(f"{a.caso}: {diz}")
    return s


if __name__ == "__main__":
    sys.exit(main())
