#!/usr/bin/env python3
"""medir_interrupcao.py - que ordem vinda do Lua corta o ataque de quem a recebe? (P127, 25/12/2026). Numa CÓPIA com o univo_item; 1 partida, uns 2 min.

A 1a pessoa ataca as outras cinco, uma por variante, com acerto garantido; a ordem entra depois de 3,5 s de ataque, e a vida do alvo é lida no balão do retrato.
Uso: python3 medir_interrupcao.py COPIA DESTINO [--ao-contrario]     Sai uma linha por variante; saída 1 se o controle não atacou (medida sem valor)."""
import argparse
import re
import sys
from pathlib import Path

import gerar_pintura_item as g
import provar_pintura_item as v

TESTE = "UVJTESTE"  # a tinta da arma com o alvo dado por quem lança (alvo 2), e não o próprio (alvo 1)
VARIANTES = {
    "controle": "",
    "global solta": v.eval_('SetGlobal("UVJX","GLOBAL",1)'),
    "ActionOverride com global": v.faz(1, 'SetGlobal("UVJX","GLOBAL",2)'),
    "ActionOverride com magia": v.faz(1, 'ApplySpellRES("UVI107A",Myself)'),
    "magia solta, alvo na pessoa": v.eval_(f'ApplySpellRES("{TESTE}",Player1)'),
}


def fases(nomes):
    vida = "uvLog('%s: %s ' .. string.gsub(string.match(Infinity_GetPortraitTooltip(%d) or '', '\\n(.*)') or '?', '\\n', ' '))"
    out = [(1200, "uvLog('comeca')"), (500, v.faz(1, 'GiveItemCreate("SW1H01",Myself,1,0,0)')), (900, v.faz(1, 'XEquipItem("SW1H01",Myself,SLOT_WEAPON,EQUIP)')), (900, v.faz(1, "SelectWeaponAbility(SLOT_WEAPON,0)")),
           (300, v.faz(1, "ChangeStat(Myself,THAC0,-60,SET)")), (300, v.faz(1, "ChangeStat(Myself,NUMBEROFATTACKS,3,SET)"))]
    for alvo, n in enumerate(nomes, 1):
        out += [(3500, v.faz(1, f"Attack(Player{alvo + 1})")), (1500, VARIANTES[n] or "uvLog('nada')"), (9000, vida % (n, "antes", alvo)), (300, vida % (n, "depois", alvo)), (300, f"uvLog('feita{alvo}')"), (1200, v.faz(1, "ClearActions(Myself)"))]
    return out + [(500, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--ao-contrario", action="store_true")
    a = ap.parse_args(argv)
    nomes = list(VARIANTES)[::-1 if a.ao_contrario else 1]
    posta = a.copia / "override" / f"{TESTE}.spl"
    posta.write_bytes(g.magia([g.efeito(337, 0x10, 7), g.efeito(7, 122, 0x10)]))
    try:
        passos = " ".join(f"log:UVREF.feita{i}" for i in range(1, 6)) + f" foto:fim {v.p.FIM}"
        linhas = v.p.rodar(a.copia, a.destino, {"corta": fases(nomes)}, {"corta": passos}, base=Path.home() / "Jogos/_fotos-provas/folha-p129/base-escudos")["corta"]
    finally:
        posta.unlink()
    lidas = {tuple(x.split(": ")[0:1]) + (x.split(": ")[1].split()[0],): x for x in linhas if re.search(r": (antes|depois) ", x)}
    controle = False
    for n in nomes:
        va, vb = (int((re.findall(r"-?\d+", lidas.get((n, q), "").split(": ")[-1]) or [0])[0]) for q in ("antes", "depois"))
        print(f"{n}: {va} -> {vb} {'segue atacando' if vb < va else 'PAROU'}")
        controle |= n == "controle" and vb < va
    print(*(x for x in linhas if x.startswith("ERRO")), sep="\n")
    return int(not controle)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
