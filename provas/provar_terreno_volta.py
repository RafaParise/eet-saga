#!/usr/bin/env python3
"""provar_terreno_volta.py - P334 (EET): o +10 do terreno predileto que ficava na masmorra, com o feitico de hoje e com o conserto, num CLONE _prova-*. (univo-core, 29/12/2026)

Conserto em prova: o feitico da perda (raiz + B) tira tambem o do ganho (D), e o do ganho tira o da perda. So durante a partida.
  Cada partida: um patrulheiro de nivel 8 mede o cheio ao ar livre, escolhe UM terreno e anda sem recarregar: rua, masmorra, rua, mata, masmorra.
  No fim, na masmorra: a aura sai, espera-se o ganho de 7 s vencer e a aura roda UMA vez so; a leitura de segundo em segundo diz se o +10 vence (prazo) ou fica.
O numero e o Esconder-se e o Silencio do motor, que ja trazem o bonus do kit; o MTPBONUS vai ao lado, sem somar. Metade certa = cheio menos 40 (metade dos 80 da ficha) menos a metade do kit.
Uso: EET_FERRAMENTAS=gerador do mesmo hash python3 provar_terreno_volta.py COPIA DESTINO [--so hoje|conserto|instalado] [--kits RANGER,...]      --so instalado: copia que ja traz o conserto (leva 9 em diante): nada e trocado, os doze casos, e julga      Saida 0 = passou (ou, com --so hoje, tudo medido); 1 = diferenca; 2 = falta
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_furtividade_area as f
import provar_poderes_lancados as t
import provar_terreno as p
from provar_menu_duplo import heroi

ESCOLHA = {"cidade": "A", "subterraneo": "B", "natureza": "C"}
CAMINHO = ((p.RUA, "cidade"), (p.MASMORRA, "subterraneo"), (p.RUA, "cidade"), (p.FLORESTA, "natureza"), (p.MASMORRA, "subterraneo"))
MENOS = p.MENOS  # a metade do bonus do kit, arredondada a favor de quem joga
GANHO, SEGUNDOS = 10, 12
LER = "uvLog('ve {} {} '" + "".join(f"..Infinity_GetScriptVarInt('{g}')..' '" for g in f.LIDOS) + "..'.')"


def quanto(cheio, lugar, escolhido, kit):
    """(esconder-se, silencio) certos num lugar destes"""
    return tuple(c + GANHO if lugar == escolhido else c if lugar == "natureza" else c - f.CHEIO // 2 - MENOS[kit] for c in cheio)


def com_tira(b, nomes):
    """o feitico com um 321 a mais por nome, antes de tudo; so para feitico de uma forma e sem efeito de lancamento"""
    b = bytearray(b)
    ha, nh, fo, gi, gq = (*struct.unpack_from("<IH", b, 0x64), *struct.unpack_from("<IHH", b, 0x6A))
    if nh != 1 or gq or fo != len(b) - 48 * struct.unpack_from("<H", b, ha + 0x1E)[0]:
        raise ValueError("feitico de outro formato")
    struct.pack_into("<H", b, ha + 0x1E, struct.unpack_from("<H", b, ha + 0x1E)[0] + len(nomes))
    return bytes(b[:fo]) + b"".join(f.efeito(321, res=n, modo=1) for n in nomes) + bytes(b[fo:])


def conserto(ler, raiz):
    """{arquivo: bytes}: B tira D e C; D tira B (o C so vem de dentro do D)"""
    return {f"{(raiz + x).lower()}.spl": com_tira(ler((raiz + x).lower(), "spl"), nomes) for x, nomes in (("B", (raiz + "D", raiz + "C")), ("D", (raiz + "B",)))}


def tem_conserto(ler, raiz):
    """a copia ja traz os 321 cruzados? (B tira D; D tira B)"""
    def tira(x):
        b = ler((raiz + x).lower(), "spl") or b""
        o, n = struct.unpack_from("<I", b, 0x6A)[0], (len(b) - struct.unpack_from("<I", b, 0x6A)[0]) // 48
        return {b[z + 20:z + 28].split(b"\0")[0].decode("latin1").upper() for z in range(o, o + 48 * n, 48) if struct.unpack_from("<H", b, z)[0] == 321}
    return raiz + "D" in tira("B") and raiz + "B" in tira("D")


def fases(E, kit, b, escolhido):
    da = lambda s: E(f'ActionOverride(Player1,ApplySpellRES("{s}",Myself))')  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (1500, E('ActionOverride(Player1,ChangeAIScript("UVTERR",OVERRIDE))'))]
    out += [(400, da(s)) for s in p.ganha(b, kit == "RANGER", 8)] or [(2000, E(f"ActionOverride(Player1,AddKit({p.NOME_IDS[kit]}))"))]
    out += [(7000, "uvLog('x')"), (100, LER.format(0, 0)), (1500, da(b["escolha1"] + ESCOLHA[escolhido]))]
    for k, ((area, onde), _) in enumerate(CAMINHO, 1):
        out += [(2000, E(f'ActionOverride(Player1,LeaveAreaLUA("{area}","",[{onde[0]}.{onde[1]}],0))')), (7000, "game:SelectAll() game:CenterOnGroupLeader()"), (3000, LER.format(k, 0)), (100, LER.format(k, 1))]
    out += [(1200, E("SaveGame(1)")), (900, "uvLog('salvo1.')"), (1500, "uvLog('copia1')")]
    out += [(9000, da("UVXTIRA")), (100, LER.format(8, 0)), (900, da(b["aura"] + "H"))]
    return out + [(1000, LER.format(9, n)) for n in range(1, SEGUNDOS + 1)] + [(1000, "uvLog('fim')")]


def ler_log(linhas):
    """{(parada, leitura): (esconder-se, silencio, bonus de um, bonus do outro)}"""
    return {(int(a), int(b)): tuple(int(float(y)) for y in v.split()) for x in linhas for a, b, v in re.findall(r"^ve (\d+) (\d+) (.*?) ?\.$", x)}


def julgar(lidos, kit, escolhido):
    """([erros], [sem prova])"""
    falta = [f"sem leitura {k}" for k in [(0, 0), *((k, n) for k in range(1, len(CAMINHO) + 1) for n in (0, 1))] if len(lidos.get(k, ())) != 4]
    if falta:
        return [], falta
    cheio, erros = lidos[0, 0][:2], []
    if min(cheio) < f.CHEIO:
        return [], [f"o cheio saiu {cheio}"]
    for k, ((area, _), lugar) in enumerate(CAMINHO, 1):
        certo = quanto(cheio, lugar, escolhido, kit)
        for n in (0, 1):
            if any(abs(x - y) > 1 for x, y in zip(lidos[k, n][:2], certo)):
                erros.append(f"parada {k} ({area}), leitura {n + 1}: {lidos[k, n][:2]}, o certo e {certo}")
    return erros, []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", choices=("hoje", "conserto", "instalado"))
    ap.add_argument("--kits", default=",".join(p.KITS))
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import classes_do_livro as cl
    import poderes_do_livro as pl
    l, o, pior = d.mm.gm.Leitor(a.copia), a.copia / "override", 0
    kits = a.kits.split(",")
    raizes = {k: p.bases(pl.PODERES, cl.CODIGO, k) for k in kits}
    comuns = {"uvterr.bcs": d.compilar(a.copia, f.roteiro), **{f"{x.lower()}.are": f.vazia(l.ler(x.lower(), "are")) for x, _ in (p.RUA, p.MASMORRA, p.FLORESTA)},
              "uvxtira.spl": f.feitico(l.ler("sppr101", "spl"), *(f.efeito(321, res=raizes[k]["aura"] + x, modo=1) for k in kits for x in "ABCD"))}
    if a.so == "instalado" and (sem := [k for k in kits if not tem_conserto(l.ler, raizes[k]["aura"])]):
        print(f"a copia nao traz o conserto do terreno em: {sem}")
        return 1
    for versao in [a.so] if a.so else ["hoje", "conserto"]:
        quais = [(k, e) for k in kits for e in ESCOLHA] if versao != "hoje" else [(k, e) for k in kits[:2] for e in ("cidade",)]  # hoje: o defeito ja foi visto nos quatro
        novos = {**comuns, **({n: b for k in kits for n, b in conserto(l.ler, raizes[k]["aura"]).items()} if versao == "conserto" else {})}
        nomes = {q.name.lower(): q for q in o.iterdir()}
        antes = {n: (nomes.get(n, o / n), nomes[n].read_bytes() if n in nomes else None) for n in novos}
        casos, base, passos = {}, {}, {}
        for k, e in quais:
            x = f"{versao}-{k.lower()}-{e}"
            d.r.shutil.rmtree(a.destino / x, ignore_errors=True)
            base[x] = a.destino / f"base-{x}"
            t.por_base(d, base[x])
            gam = d.v.gam_de(base[x])
            gam.write_bytes(p.patrulheiro(gam.read_bytes(), 8))
            casos[x], passos[x] = fases(d.E, k, raizes[k], e), " ".join(f"log:UVREF.ve.{n}.1" for n in range(1, len(CAMINHO) + 1)) + " log:UVREF.salvo1[.] saves:s1,0 log:UVREF.fim"
        try:
            for n, b in novos.items():
                antes[n][0].write_bytes(b)
            todas = d.p.rodar(a.copia, a.destino, casos, passos, base=base, juntos=2)
        finally:
            for onde, b in antes.values():
                onde.write_bytes(b) if b is not None else onde.unlink(missing_ok=True)
        for (k, e), x in zip(quais, casos):
            d.r.shutil.rmtree(base[x], ignore_errors=True)
            lidos = ler_log(todas[x])
            erros, falta = julgar(lidos, k, e)
            print(f"== {versao}, {k}, so {e}: {'ERRO' if erros else 'SEM PROVA' if falta else 'ok'}", *(f"\n   {y}" for y in [*erros, *falta][:10]))
            print("   cheio", lidos.get((0, 0)), "|", *(f"{area} {lidos.get((n, 1))}" for n, ((area, _), _) in enumerate(CAMINHO, 1)))
            print("   sem a aura", lidos.get((8, 0)), "| uma volta so, por segundo:", *(lidos.get((9, n), ("-",))[0] for n in range(1, SEGUNDOS + 1)))
            for s in (a.destino / x).glob("s1/000000001-*"):
                print("   ficha na masmorra:", [(z[0], z[1], z[2], z[5]) for z in t.efeitos(heroi(d.v.gam_de(s).read_bytes())) if z[0] in (59, 272, 275)])
            print(*(f"   {y}" for y in todas[x] if y.startswith(("ERRO", "nao"))), sep="\n")
            if versao == "conserto" or a.so:
                pior = max(pior, (2 if falta else 0) if versao == "hoje" else 2 if falta else 1 if erros else 0)
            sys.stdout.flush()
    return pior


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
