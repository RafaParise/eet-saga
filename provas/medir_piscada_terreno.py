#!/usr/bin/env python3
"""medir_piscada_terreno.py - P334 (EET): o bonus do terreno predileto some por instantes? Num CLONE _prova-*. (univo-core, 29/12/2026)

Na leva 9 duas leituras do Arqueiro sairam sem o bonus. A aura e igual byte a byte nos quatro patrulheiros: ela volta a cada 6 s e o bonus dura 7. Aqui a pessoa fica PARADA num terreno que e dela e a ficha e lida a cada 0,2 s.
  queda curta (menos de 1 s)  = a troca do bonus velho pelo novo, ou a aura que chegou um pouco tarde
  queda de varios segundos    = a aura perdeu uma volta inteira: o prazo teria de cobrir duas
Quem anda na rua (BG0700): nivel 8 com a cidade escolhida (+10) e nivel 18 com os tres terrenos (+20).
--andando = em vez de parada, a pessoa troca de area a cada 14 s (rua e casa no nivel 8; as quatro no 18): na leva 9 as duas leituras que reprovaram foram feitas uns 8 s depois de chegar.
Uso: EET_FERRAMENTAS=gerador do mesmo hash python3 medir_piscada_terreno.py COPIA DESTINO [--kits FERALAN,RANGER] [--prazo N] [--andando]      --prazo troca os 7 s so durante a partida      Saida 0 = nenhuma queda; 1 = houve queda; 2 = falta leitura
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_furtividade_area as f
import provar_poderes_lancados as t
import provar_terreno as p
from medir_arma_vigiada import CONTA

PASSO, LEITURAS, HOJE = 200, 900, 7
POR_VISITA = 70  # 14 s em cada area: mais de duas voltas da aura
VOLTA = {8: (p.CASA, p.RUA), 18: (p.CASA, p.MASMORRA, p.FLORESTA, p.RUA)}  # so onde o certo e o mesmo numero em toda parte
LE = CONTA + "function uvPt(n) uvLog('pt ' .. n .. ' ' .. Infinity_GetScriptVarInt('UVTSOMB') .. ' ' .. Infinity_GetScriptVarInt('UVTSILE') .. ' ' .. Infinity_GetClockTicks() .. ' ' .. uvQuadros .. '.') end\n"


def com_prazo(b, prazo):
    """o feitico com o prazo novo nos efeitos que tem prazo (modo 0)"""
    b = bytearray(b)
    for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b), 48):
        if b[z + 12] == 0 and struct.unpack_from("<i", b, z + 14)[0] == HOJE:
            struct.pack_into("<i", b, z + 14, prazo)
    return bytes(b)


def certo(kit, nivel):
    return tuple(f.CHEIO + x + p.BONUS.get(kit, 0) + (10 if nivel == 8 else 20) for x in p.FIXO)


def ler_log(linhas):
    """[(ms desde a primeira leitura, quadros desde a primeira, (esconder-se, silencio))]"""
    v = sorted(tuple(map(int, z)) for x in linhas for z in re.findall(r"^pt (\d+) (-?\d+) (-?\d+) (\d+) (\d+)\.$", x))
    return [(ms - v[0][3], q - v[0][4], (a, b)) for _, a, b, ms, q in v]


def ler_chegadas(linhas):
    """[(ms desde a primeira leitura, area)] das trocas de area"""
    zero = min((int(z[1]) for x in linhas for z in re.findall(r"^pt (\d+) -?\d+ -?\d+ (\d+) \d+\.$", x)), default=0)
    return sorted((int(ms) - zero, a) for x in linhas for a, ms in re.findall(r"^vai (\w+) (\d+)\.$", x))


def depois_de_chegar(ms, chegadas):
    """(segundos desde a ultima troca de area, area) ou None"""
    antes = [(c, a) for c, a in chegadas if c <= ms]
    return ((ms - antes[-1][0]) / 1000, antes[-1][1]) if antes else None


def quedas(lidas, bom):
    """[(quando comecou em ms, quanto durou em ms, em quadros, [valores])]"""
    out, de, vistos = [], None, []
    for ms, q, v in lidas:
        if v != bom:
            de, vistos = de or (ms, q), vistos + [v]
        elif de:
            out.append((de[0], ms - de[0], q - de[1], sorted(set(vistos))))
            de, vistos = None, []
    if de:
        out.append((de[0], lidas[-1][0] - de[0], lidas[-1][1] - de[1], sorted(set(vistos))))
    return out


def julgar(lidas, bom):
    return 2 if len(lidas) < LEITURAS * .9 else 1 if quedas(lidas, bom) else 0


def fases(E, kit, nivel, b, andando=False):
    da = lambda s: E(f'ActionOverride(Player1,ApplySpellRES("{s}",Myself))')  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (1500, E('ActionOverride(Player1,ChangeAIScript("UVTERR",OVERRIDE))'))]
    out += [(400, da(s)) for s in p.ganha(b, kit == "RANGER", nivel)] or [(2000, E(f"ActionOverride(Player1,AddKit({p.NOME_IDS[kit]}))"))]
    area, onde = p.RUA
    out += [(6500, "uvLog('x')"), (2000, E(f'ActionOverride(Player1,LeaveAreaLUA("{area}","",[{onde[0]}.{onde[1]}],0))')), (3000, "game:SelectAll() game:CenterOnGroupLeader()")]
    if nivel == 8:
        out.append((1500, da(b["escolha1"] + "A")))
    out.append((14000, "uvLog('parado')"))
    for n in range(LEITURAS):
        if andando and n and n % POR_VISITA == 0:
            nova, ponto = VOLTA[nivel][(n // POR_VISITA - 1) % len(VOLTA[nivel])]
            out.append((PASSO, f"uvLog('vai {nova} ' .. Infinity_GetClockTicks() .. '.') " + E(f'ActionOverride(Player1,LeaveAreaLUA("{nova}","",[{ponto[0]}.{ponto[1]}],0))')))
        out.append((PASSO, f"uvPt({n})" + (f" uvLog('marca{n}.')" if n % 100 == 99 else "")))
    return [*out, (500, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--kits", default="FERALAN,RANGER")
    ap.add_argument("--prazo", type=int, default=HOJE)
    ap.add_argument("--andando", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import classes_do_livro as cl
    import poderes_do_livro as pl
    l, o = d.mm.gm.Leitor(a.copia), a.copia / "override"
    kits = a.kits.split(",")
    raizes = {k: p.bases(pl.PODERES, cl.CODIGO, k) for k in kits}
    lugares = [x.lower() for x, _ in ((p.CASA, p.MASMORRA, p.FLORESTA, p.RUA) if a.andando else (p.RUA,))]
    novos = {"uvterr.bcs": d.compilar(a.copia, f.roteiro), **{f"{x}.are": f.vazia(l.ler(x, "are")) for x in lugares}}
    if a.prazo != HOJE:
        novos |= {n: com_prazo(l.ler(n[:-4], "spl"), a.prazo) for k in kits for n in (f"{raizes[k]['aura'].lower()}{x}.spl" for x in "cd")}
    nomes = {q.name.lower(): q for q in o.iterdir()}
    antes = {n: (nomes.get(n, o / n), nomes[n].read_bytes() if n in nomes else None) for n in novos}
    casos, base, quem = {}, {}, {}
    for k in kits:
        for nivel in (8, 18):
            x = f"{k.lower()}{nivel}-{a.prazo}s{'-anda' if a.andando else ''}"
            d.r.shutil.rmtree(a.destino / x, ignore_errors=True)
            base[x], quem[x] = a.destino / f"base-{x}", (k, nivel)
            t.por_base(d, base[x])
            gam = d.v.gam_de(base[x])
            gam.write_bytes(p.patrulheiro(gam.read_bytes(), nivel))
            casos[x] = fases(d.E, k, nivel, raizes[k], a.andando)
    passos = "log:UVREF.parado foto:parado " + " ".join(f"log:UVREF.marca{n}[.]" for n in range(99, LEITURAS, 100)) + " log:UVREF.fim"
    try:
        for n, b in novos.items():
            antes[n][0].write_bytes(b)
        todas = d.p.rodar(a.copia, a.destino, casos, dict.fromkeys(casos, passos), base=base, juntos=2, extra=LE)
    finally:
        for onde, b in antes.values():
            onde.write_bytes(b) if b is not None else onde.unlink(missing_ok=True)
    saidas = []
    for x, (k, nivel) in quem.items():
        d.r.shutil.rmtree(base[x], ignore_errors=True)
        lidas, bom = ler_log(todas[x]), certo(k, nivel)
        saidas.append(julgar(lidas, bom))
        ruins, chegadas = quedas(lidas, bom), ler_chegadas(todas[x])
        if a.andando and len(chegadas) < (LEITURAS - 1) // POR_VISITA:
            saidas[-1] = 2  # sem as trocas de area nao ha o que concluir
        dura = lidas[-1][0] / 1000 if lidas else 0
        print(f"== {k} nivel {nivel}, prazo {a.prazo} s: {('nenhuma queda', 'QUEDA', 'SEM PROVA')[saidas[-1]]}; {len(lidas)} leituras de {LEITURAS} em {dura:.0f} s, {lidas[-1][1] / dura if dura else 0:.0f} quadros por segundo; certo {bom}; trocas de area {len(chegadas)}; quedas {len(ruins)}")
        for de, ms, q, v in ruins[:40]:
            print(f"   aos {de / 1000:6.1f} s, por {ms} ms ({q} quadros): {v}" + (f", {onde[0]:.1f} s depois de ir a {onde[1]}" if (onde := depois_de_chegar(de, chegadas)) else ""))
        print(*(f"   {y}" for y in todas[x] if y.startswith(("ERRO", "nao"))), sep="\n")
    return 1 if 1 in saidas else max(saidas)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
