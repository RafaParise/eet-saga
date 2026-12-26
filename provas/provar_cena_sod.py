#!/usr/bin/env python3
"""provar_cena_sod.py - P235, numa COPIA: a abertura do Siege of Dragonspear com a equipe do Rafael (pc-linux, 26/12/2026)

Com o ponto da historia logo depois da tumba, a partida chama a cena do proprio jogo (BDCUT00Z), espera a Imoen acordar o heroi, ouve a conversa, ve a equipe entrar, vai para a sala, luta, e guarda um save em cada passo.
  antes-6        o jogo como esta: os cinco deitados no chao
  depois-1/3/6   com o cena_sod.tph, com 1, 3 e 6 na equipe; a de 6 segue ate a noite da visita da Skie, que usa o mesmo esconder
  antes-morto, depois-morto   6 na equipe, o terceiro morto antes da cena
Uso: ~/.cache/eet-vaga.sh python3 provar_cena_sod.py COPIA DESTINO --equipe SAVE [--casos a,b] [--so-comparar]      6 partidas de ~3 min. OLHAR AS FOTOS.
Saida 0 = em todo save a equipe esta inteira, sem repetido, no quarto, e ninguem ficou escondido; 1 = nao; 2 = falta prova. Quem esta deitado ou nao so se ve na foto 'dorme'.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_kuldahar as k
import provar_saidas as q
import roteiro_consertado

import provar_volta as v

p, E = q.p, q.E
CASOS = {"antes-6": 6, "depois-1": 1, "depois-3": 3, "depois-6": 6, "antes-morto": 6, "depois-morto": 6}
ROTEIROS, MAGIAS = ("bd0103", "bdcut01"), ("bdhide.spl", "bdunhide.spl")
ESCONDE, FIM = 271, {"depois-6": ("dentro", "entrou", "lutou", "skie")}
SALVA = E("SaveGame(1)")
TODOS = [f"Player{i}" for i in range(1, 7)]


def paradas(caso):
    return FIM.get(caso, ("dentro", "entrou", "lutou"))


def fases(caso):
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"),
           (12000, E('SetGlobal("Chapter","GLOBAL",8)') + " " + E('SetGlobal("bd_plot","GLOBAL",40)') + " game:SelectAll() uvC:MoveToArea('BG2300')"),  # entrar na tumba (BD0120) abre o filme da campanha
           (2500, "uvSegue(true)"), (2500, "uvSegue(true)"),
           (2000, " ".join(E(f'ActionOverride({x},ApplySpellRES("uvvive",Myself))') for x in TODOS))]
    if "morto" in caso:
        out += [(3000, E('ActionOverride(Player3,ApplySpellRES("uvmata",Myself))'))]
    out += [(4000, SALVA), (500, "uvLog('dentro.')"), (14000, E('StartCutSceneEx("bdcut00z",FALSE)')), (500, "uvLog('tumba')")]
    out += [(3000, f"uvLog('dorme{i}.')") for i in range(4)]
    out += [(2000, "uvVe('imoen')"), (300, "uvLog('imoen.')")] + [(1500, "uvSegue(true)")] * 12 + [(6000, "uvLog('saiu')"), (5000, "game:SelectAll() game:CenterOnGroupLeader()"), (2500, SALVA), (500, "uvLog('entrou.')")]
    out += [(12000, E("ActionOverride(Player1,JumpToPoint([666.600]))")), (12000, "uvLog('luta')"), (500, "game:CenterOnGroupLeader() uvLog('luta2.')")]
    out += [(3500, k.BATE)] * 6 + [(500, "uvLog('mortos')")] + [(3000, "uvSegue(true)")] * 10 + [(500, "uvLog('conversou')")] + [(1500, "uvSegue(true)")] * 12 + [(4000, SALVA), (500, "uvLog('lutou.')")]
    if caso == "depois-6":
        out += [(14000, E('SetGlobal("BD_MDD007","BD0103",2)') + " " + E('SetGlobal("BD_plot","GLOBAL",54)') + " uvC:MoveToArea('BD0103')"), (500, "uvLog('noite')"), (14000, "uvVe('skie')"), (300, "uvLog('visita.')")]
        out += [(1500, "uvSegue(true)")] * 16 + [(14000, "uvLog('manha')"), (3000, "game:SelectAll() game:CenterOnGroupLeader()"), (2500, SALVA), (500, "uvLog('skie.')")]
    return out + [(8000, "uvLog('fim')")]


def passos(caso):
    t = "log:UVREF.dentro[.] saves:dentro,0 log:UVREF.tumba " + " ".join(f"log:UVREF.dorme{i}[.] foto:dorme{i}" for i in range(4))
    t += " log:UVREF.imoen[.] foto:imoen log:UVREF.saiu foto:saiu log:UVREF.entrou[.] foto:entrou saves:entrou,0 log:UVREF.luta log:UVREF.luta2[.] foto:luta log:UVREF.mortos log:UVREF.conversou log:UVREF.lutou[.] foto:lutou saves:lutou,0"
    if caso == "depois-6":
        t += " log:UVREF.noite log:UVREF.visita[.] foto:visita log:UVREF.manha log:UVREF.skie[.] foto:skie saves:skie,0"
    return t + " log:UVREF.fim"


def equipe(gam):
    """[(ordem, nome, area, (x, y), morto?, escondido?)] de quem esta na equipe"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = []
    for i in range(n):
        r = gam[o + 352 * i:o + 352 * (i + 1)]
        c, t = struct.unpack_from("<II", r, 4)
        cre = gam[c:c + t]
        eo, en = struct.unpack_from("<II", cre, 0x2C4)
        escondido = any(struct.unpack_from("<I", cre, eo + 264 * j + 8)[0] == ESCONDE for j in range(en))
        out.append((struct.unpack_from("<H", r, 2)[0], v.c.txt(r[0xC0:0xE0]), v.c.txt(r[0x18:0x20]).upper(), struct.unpack_from("<HH", r, 0x20), bool(struct.unpack_from("<I", cre, 0x20)[0] & 0x800), escondido))
    return sorted(out)


def ler(pasta):
    g = max((x for x in pasta.rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime, default=None)
    return equipe(g.read_bytes()) if g else None


def julgar(caso, st):
    """(certo? ou None, linhas); st = {parada: ler()}"""
    if any(st.get(x) is None for x in paradas(caso)):
        return None, ["falta save: " + ", ".join(x for x in paradas(caso) if st.get(x) is None)]
    n, ruim, linhas = CASOS[caso], [], []
    nomes = [x[1] for x in st["dentro"]]
    if len(nomes) != n or ("morto" in caso) != any(x[4] for x in st["dentro"]):
        return None, [f"a partida nem comecou como devia: {len(nomes)} na equipe"]
    if len({x[2] for x in st["dentro"] if not x[4]}) != 1:
        return None, ["a equipe comecou separada, em mais de uma area"]
    for x in paradas(caso)[1:]:
        e = st[x]
        if sorted(y[1] for y in e) != sorted(nomes):
            ruim.append(f"{x}: a equipe mudou, {len(e)} de {n}")
        ruim += [f"{x}: o {y[0] + 1}o ficou em {y[2] or 'lugar nenhum'}" for y in e if y[2] != ("NO_AREA" if y[4] else "BD0103")]  # o morto fica sem area no save, no jogo original tambem (antes-morto)
        ruim += [f"{x}: o {y[0] + 1}o ficou escondido" for y in e if y[5]]
        linhas.append(f"{x}: {len(e)} na equipe, em {[y[3] for y in e]}, mortos {[y[0] + 1 for y in e if y[4]]}")
    return not ruim, linhas + ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path, help="pasta do save com os criados do Rafael, so lida")
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia, casos = o.copia.resolve(), o.casos.split(",")
    if not copia.name.startswith("_prova") or set(casos) - set(CASOS) or not (o.so_comparar or o.equipe):
        ap.error(f"so em copia _prova-*, com --equipe; os casos sao {list(CASOS)}")
    if not o.so_comparar:
        criados = v.criados(v.gam_de(o.equipe).read_bytes())
        if len(criados) < 5:
            ap.error("o save de --equipe precisa de cinco criados")
        novo = roteiro_consertado.consertar(copia, Path(__file__).with_name("cena_sod.tph"), ROTEIROS, 1, (), MAGIAS)
        arqs = {n: q.achar(copia / "override", f"{n}.bcs") for n in ROTEIROS}
        antes = {n: f.read_bytes() for n, f in arqs.items()}
        extra = {**k.golpe("comum"), **k.VIVE, "uvmata.spl": k.provar_resistencias.magia([(208, 0, 0, 1, 0, 0), (13, 0, 4, 1, 0, 0)])}
        try:
            for n, b in extra.items():
                (copia / "override" / n).write_bytes(b)
            for c in casos:
                base = o.destino / f"base-{c}" / "000000007-Base"
                g = v.gam_de(q.pb.base_bg2(base))
                b = bytearray(v.montar(g.read_bytes(), criados[:CASOS[c] - 1]))
                b[0x94:0x9C] = b"SOD".ljust(8, b"\0")
                g.write_bytes(b)
                for n, f in arqs.items():
                    f.write_bytes(novo[n][0] if c.startswith("depois") else antes[n])
                for z in p.rodar(copia, o.destino, {c: fases(c)}, {c: passos(c)}, base={c: base}, juntos=1, extra=q.TELA, prazo=600, ganchos=p.CAPITULO).values():
                    print(f"== {c}", *(y[:160] for y in z if y.startswith(("FALA", "ERRO", "nao"))), sep="\n   ")
        finally:
            for n in extra:
                (copia / "override" / n).unlink(missing_ok=True)
            for n, f in arqs.items():
                f.write_bytes(antes[n])
    r = []
    for c in casos:
        certo, linhas = julgar(c, {x: ler(o.destino / c / x) for x in paradas(c)})
        r.append(certo)
        print(f"{'SEM PROVA' if certo is None else 'ok' if certo else 'ERRADO'} {c}", *linhas, sep="\n   ")
    return 2 if None in r else int(not all(r))


if __name__ == "__main__":
    sys.exit(main())
