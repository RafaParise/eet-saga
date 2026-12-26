#!/usr/bin/env python3
"""provar_magos.py - P178, numa COPIA: poder de item chama os Magos Encapuzados em Athkatla? (univo-core, 26/12/2026)

O roteiro de cada area da cidade pergunta SpellCast([PC],0) e, se sim, cria o Executor e arma o relogio SpellsBad. Aqui se ve no save se ele foi armado.
  nada    a equipe parada no Calcadao de Waukeen (AR0700): nao pode vir ninguem
  mago    Edwin conjura Nublar: tem de vir (o controle)
  anel    o Anel de Controle do Ar (RING28, 2o poder): o item manda lancar SPWI405, magia de mago
  inata   o mesmo anel mandando lancar uma copia da magia marcada como inata, que e o conserto do autor do EE Fixpack
Uso: python3 provar_magos.py COPIA DESTINO [--casos nada,mago,anel,inata] [--so-comparar]     ~1 min por caso
Saida 0 = controles certos (a resposta sai escrita); 2 = controle falhou, nada se conclui.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_cenas_presas as c

E = c.E
CASOS = ("nada", "mago", "anel", "inata")
MAGO = "edwin9"  # a saga nao tem edwin8: em 26/12 o controle correu sem mago nenhum


def fases(caso):
    ini = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')"), (9000, E('SetGlobal("Chapter","GLOBAL",14)') + " uvC:MoveToArea('AR0700')")]
    faz = {
        "nada": [(3000, "uvLog('nada')")],
        "mago": [(3000, f"uvC:CreateCreature('{MAGO}') " + E('ActionOverride("Edwin",SetNumTimesTalkedTo(1))') + " " + E('ActionOverride("Edwin",JoinParty())')), (3000, E('ActionOverride("Edwin",SpellNoDec(Myself,WIZARD_BLUR))'))],
        "anel": [(3000, E('ActionOverride(Player1,CreateItem("RING28",5,5,5))')), (2500, E('ActionOverride(Player1,EquipItem("RING28"))')), (3000, E('ActionOverride(Player1,UseItemAbility("RING28",Myself,SLOT_RING_LEFT,1))'))],
    }
    faz["inata"] = faz["anel"]
    return ini + [(500, "uvLog('chegou')")] + faz[caso] + [(9000, "uvLog('fez')"), (500, "uvLog('foto')"), (3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.foto foto:depois log:UVREF.fim saves:s0,1"


def inato(ler):
    """{arquivo: bytes}: o anel lancando uma copia da SPWI405 que e inata"""
    anel, magia = ler("ring28", "itm"), bytearray(ler("spwi405", "spl"))
    assert anel.upper().count(b"SPWI405\0") == 1
    struct.pack_into("<H", magia, 0x1C, 4)
    i = anel.upper().index(b"SPWI405\0")
    return {"ring28.itm": anel[:i] + b"UVPROVA\0" + anel[i + 8:], "uvprova.spl": bytes(magia)}


def ler(pasta):
    """{o que importa} do save, ou None"""
    g = next((x / "BALDUR.gam" for x in Path(pasta).glob("000000001*") if (x / "BALDUR.gam").is_file()), None)
    if not g:
        return None
    b = g.read_bytes()
    v = {k.lower(): n for k, n in c.provar_boo.variaveis(b).items()}
    return {"relogio": v.get("spellsbad", 0), "anel invisivel": b"SPWI405" in b.upper() or b"UVPROVA\0" in b.upper(), "mago conjurou": b"SPWI201" in b.upper()}


def julgar(m):
    """[(ok, texto)] dos controles e do que se queria saber"""
    if not m.get("nada") or not m.get("mago"):
        return [(None, "falta o save de um controle")]
    out = [(m["nada"]["relogio"] == 0, f"nada: relogio {m['nada']['relogio']}"), (m["mago"]["relogio"] > 0, f"mago: relogio {m['mago']['relogio']}{'' if m['mago'].get('mago conjurou', True) else ', e o Nublar NAO pegou: a prova falhou'}")]
    for k in ("anel", "inata"):
        if m.get(k):
            out.append((None if not m[k]["anel invisivel"] else True, f"{k}: {'CHAMA' if m[k]['relogio'] else 'nao chama'} os Magos Encapuzados; o poder {'pegou' if m[k]['anel invisivel'] else 'NAO pegou'}"))
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--casos", default=",".join(CASOS))
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.so_comparar:
        if not c.Leitor(copia).ler(MAGO, "cre"):
            sys.exit(f"{MAGO}.cre nao existe neste jogo")
        base, over = c.provar_boo.base_bg2(a.destino / "_base-bg2/000000007-Prova"), copia / "override"
        for caso in a.casos.split(","):
            por = inato(c.Leitor(copia).ler) if caso == "inata" else {}
            nomes = {x.name.lower(): x for x in over.iterdir()}
            guarda = {n: (nomes.get(n, over / n), nomes[n].read_bytes() if n in nomes else None) for n in por}
            try:
                for n, b in por.items():
                    guarda[n][0].write_bytes(b)
                print(f"{caso}:", *c.p.rodar(copia, a.destino, {caso: fases(caso)}, {caso: PASSOS}, base=base, juntos=1)[caso], sep="\n   ", flush=True)
            finally:
                for x, b in guarda.values():
                    x.write_bytes(b) if b is not None else x.unlink(missing_ok=True)
    js = julgar({k: ler(a.destino / k / "s0") for k in CASOS})
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 0 if all(ok for ok, _ in js) else 2


if __name__ == "__main__":
    sys.exit(main())
