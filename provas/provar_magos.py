#!/usr/bin/env python3
"""provar_magos.py - P178, numa COPIA: poder de item chama os Magos Encapuzados em Athkatla? (univo-core, 26/12/2026)

O roteiro de cada area da cidade pergunta SpellCast([PC],0) e, se sim, cria o Executor e arma o relogio SpellsBad. Aqui se ve no save se ele foi armado.
  nada    a equipe parada no Calcadao de Waukeen (AR0700): nao pode vir ninguem
  mago    Edwin conjura Nublar: tem de vir (o controle)
  anel    o Anel de Controle do Ar (RING28, 2o poder): o item manda lancar SPWI405, magia de mago
  inata   o mesmo anel mandando lancar uma copia da magia marcada como inata, que e o conserto do autor do EE Fixpack
  golpe       o Arauto (SW2H07) com a Bola de Fogo dele saindo em todo golpe: chama? Tres figurantes ao lado se queimam, e isso prova que ela saiu
  golpe-novo  o mesmo com o conserto do encapuzados.py: nao pode chamar
  anel-novo   o anel com o conserto do encapuzados.py: nao pode chamar
Uso: python3 provar_magos.py COPIA DESTINO [--casos nada,mago,anel,inata,golpe,golpe-novo,anel-novo] [--so-comparar]     ~1 min por caso
Saida 0 = tudo como se espera; 2 = controle falhou, poder nao saiu ou resposta diferente da esperada.
"""
import argparse
import struct
import sys
from pathlib import Path

import encapuzados
import provar_cenas_presas as c
import provar_dificuldade as d
from provar_contrafeiticos import efeitos

E = c.E
CASOS = ("nada", "mago", "anel", "inata", "golpe", "golpe-novo", "anel-novo")
ESPERA = {"anel": True, "inata": False, "golpe": True, "golpe-novo": False, "anel-novo": False}  # tem de chamar?
PERTO = ("uvper1", "uvper2", "uvper3")
MAGO = "edwin9"  # a saga nao tem edwin8: em 26/12 o controle correu sem mago nenhum


def fases(caso):
    ini = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')"), (9000, E('SetGlobal("Chapter","GLOBAL",14)') + " uvC:MoveToArea('AR0700')")]
    faz = {
        "nada": [(3000, "uvLog('nada')")],
        "mago": [(3000, f"uvC:CreateCreature('{MAGO}') " + E('ActionOverride("Edwin",SetNumTimesTalkedTo(1))') + " " + E('ActionOverride("Edwin",JoinParty())')), (3000, E('ActionOverride("Edwin",SpellNoDec(Myself,WIZARD_BLUR))'))],
        "anel": [(3000, E('ActionOverride(Player1,CreateItem("RING28",5,5,5))')), (2500, E('ActionOverride(Player1,XEquipItem("RING28",Myself,SLOT_RING_LEFT,1))')), (3000, E('ActionOverride(Player1,UseItemSlotAbility(Myself,SLOT_RING_LEFT,1))'))],
    }
    faz["inata"] = faz["anel-novo"] = faz["anel"]
    if caso.startswith("golpe"):
        cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[-1.-1],0))') for n in ("uvalvo", *PERTO))
        faz[caso] = [(2000, cria + " " + E('ActionOverride(Player1,CreateItem("SW2H07",0,0,0))')), (2500, E('ActionOverride(Player1,XEquipItem("SW2H07",Myself,SLOT_WEAPON0,1))')),
                     (14000, E('ActionOverride(Player1,Attack("uvalvo"))'))]
    return ini + [(500, "uvLog('chegou')")] + faz[caso] + [(9000, "uvLog('fez')"), (500, "uvLog('foto')"), (3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.fez " * 3 + "log:UVREF.foto foto:depois log:UVREF.fim saves:s0,1"


def inato(ler):
    """{arquivo: bytes}: o anel lancando uma copia da SPWI405 que e inata"""
    anel, magia = ler("ring28", "itm"), bytearray(ler("spwi405", "spl"))
    assert anel.upper().count(b"SPWI405\0") == 1
    struct.pack_into("<H", magia, 0x1C, 4)
    i = anel.upper().index(b"SPWI405\0")
    return {"ring28.itm": anel[:i] + b"UVPROVA\0" + anel[i + 8:], "uvprova.spl": bytes(magia)}


def consertado(ler, quem):
    """{arquivo: bytes} do item `quem` como o encapuzados.py o deixa, com a copia da magia"""
    pega = lambda n, t: ler(n, t) or b""  # noqa: E731
    return encapuzados.montar([quem], pega, lambda n: False)


def sempre(item):
    """a mesma arma, com a magia saindo em todo golpe"""
    b = bytearray(item)
    for z, *_ in encapuzados.efeitos(item):
        b[z + 18], b[z + 19] = 100, 0
    return bytes(b)


def arquivos(caso, copia):
    """{arquivo: bytes} que o caso poe na copia, so durante a partida"""
    ler = c.Leitor(copia).ler
    if caso == "inata":
        return inato(ler)
    if caso == "anel-novo":
        return consertado(ler, "ring28")
    if not caso.startswith("golpe"):
        return {}
    molde, out = d.mm.alvo(d.mm.gm.Leitor(copia), "a"), {"sw2h07.itm": ler("sw2h07", "itm")} if caso == "golpe" else consertado(ler, "sw2h07")
    out["sw2h07.itm"] = sempre(out["sw2h07.itm"])
    for n in ("uvalvo", *PERTO):
        b = bytearray(d.ficha(molde, n, 5))
        struct.pack_into("<hh", b, 0x46, 20, 20)  # todo golpe acerta
        out[n + ".cre"] = bytes(b)
    return out


def ler(pasta):
    """{o que importa} do save, ou None"""
    g = next((x / "BALDUR.gam" for x in Path(pasta).glob("000000001*") if (x / "BALDUR.gam").is_file()), None)
    if not g:
        return None
    b = g.read_bytes()
    v = {k.lower(): n for k, n in c.provar_boo.variaveis(b).items()}
    # so na ficha da equipe: o nome da magia esta em todo save, e em 26/12 "o poder pegou" saiu ate no caso em que nada foi usado
    po, pn = struct.unpack_from("<II", b, 0x20)
    fontes = set()
    for z in range(po, po + 0x160 * pn, 0x160):
        q, n = struct.unpack_from("<II", b, z + 4)
        fontes |= {e[10] for e in efeitos(b[q:q + n])}
    gente = d.pr.por_nome(g.parent)
    queimados = sum(struct.unpack_from("<H", gente[n], 0x24)[0] < d.NEUTRA for n in PERTO if n in gente)
    return {"relogio": v.get("spellsbad", 0), "anel invisivel": queimados == len(PERTO) or bool(fontes & {"SPWI405", "UVPROVA"} or any(x.startswith("UVMENC") for x in fontes)), "mago conjurou": "SPWI201" in fontes}


def julgar(m, pedidos=()):
    """[(ok, texto)] dos controles e do que se queria saber"""
    if not m.get("nada") or not m.get("mago"):
        return [(None, "falta o save de um controle")]
    out = [(m["nada"]["relogio"] == 0, f"nada: relogio {m['nada']['relogio']}"), (m["mago"]["relogio"] > 0, f"mago: relogio {m['mago']['relogio']}{'' if m['mago'].get('mago conjurou', True) else ', e o Nublar NAO pegou: a prova falhou'}")]
    for k, tem in ESPERA.items():
        if not m.get(k) and k in pedidos:
            out.append((None, f"{k}: falta o save"))
        elif m.get(k):
            out.append((None if not m[k]["anel invisivel"] else bool(m[k]["relogio"]) == tem, f"{k}: {'CHAMA' if m[k]['relogio'] else 'nao chama'} os Magos Encapuzados; o poder {'pegou' if m[k]['anel invisivel'] else 'NAO pegou'}"))
    return out


def forca(base, destino):
    """a mesma partida com 400 de vida no heroi: a Bola de Fogo pega nele tambem"""
    outra = destino / "_base-forte" / base.name
    d.r.shutil.rmtree(outra, ignore_errors=True)
    d.r.shutil.copytree(base, outra)
    gam = d.v.gam_de(outra)
    gam.write_bytes(d.mm.forte(gam.read_bytes()))
    return outra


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
            por = arquivos(caso, copia)
            nomes = {x.name.lower(): x for x in over.iterdir()}
            guarda = {n: (nomes.get(n, over / n), nomes[n].read_bytes() if n in nomes else None) for n in por}
            try:
                for n, b in por.items():
                    guarda[n][0].write_bytes(b)
                print(f"{caso}:", *c.p.rodar(copia, a.destino, {caso: fases(caso)}, {caso: PASSOS}, base=forca(base, a.destino) if caso.startswith("golpe") else base, juntos=1)[caso], sep="\n   ", flush=True)
            finally:
                for x, b in guarda.values():
                    x.write_bytes(b) if b is not None else x.unlink(missing_ok=True)
    js = julgar({k: ler(a.destino / k / "s0") for k in CASOS}, a.casos.split(","))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 0 if all(ok for ok, _ in js) else 2


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
