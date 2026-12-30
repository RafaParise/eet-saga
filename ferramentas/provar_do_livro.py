#!/usr/bin/env python3
"""provar_do_livro.py - P336, componente 2290 (parte 11), em partida: o que as seis magias e as Muralhas de Fogo ganharam do livro, e que so cai em inimigo. No lugar aberto (BG5600), alvos parados de 3000 de vida; a perda e lida no save.

  muralhas     um golpe por rodada, cinco rodadas, a 60 pontos do centro; a 160, nenhum
  incinerador  o inimigo leva 3d6 e mais 3d6 seis segundos depois; o neutro, so o primeiro
  jato, toque  Jato de Espinhos 1d3 por nivel no inimigo (nivel 7 e 20) e 2d10 no neutro; Causar Ferimentos Medios inteira no inimigo que sempre se salva, e metade no neutro
  lamina       +2 em morto-vivo OU vulneravel ao fogo, uma vez so; quem so arma magica fere (morto-vivo ou nao) segue sem dano
  toque        poe em fuga o morto-vivo (1d4 rodadas + 1 por nivel de quem bate), nao o vivo; na mao da equipe dura o do livro, na de outro um turno
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_do_livro.py COPIA DESTINO [--arquivos PASTA] [--so-comparar]     ~2 min
  --arquivos PASTA: copia sem a parte 11: o que ha na PASTA e difere dela entra so durante a prova (o que havia fica em DESTINO/antes e volta no fim)
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import lugar_aberto as la  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
VIDA, MAGO, CLERIGO, NEUTRO, AMIGO, MAU = 3000, 1, 3, 128, pi.ALIADO, pi.INIMIGO
MORTO = {0x271: 4}
SO_MAGICA, SO_MAIS_TRES = (120, 0, 2), (120, 2, 0)  # imune a arma sem a marca de magica; imune a encanto ate +2
FOGO = (30, -50, 1)
# lote -> alvo: (x, y, lado, ficha, efeitos, se salva?)
ALVOS = {
    "a": {"muro1": (200, 250, MAU, {}, (), 0), "muro2": (260, 250, MAU, {}, (), 0), "muro3": (360, 250, MAU, {}, (), 0), "muro4": (950, 200, MAU, {}, (), 0),
          "inci1": (585, 800, MAU, {}, (), 0), "inci2": (1000, 620, NEUTRO, {}, (), 0)},
    "b": {"jato1": (200, 250, MAU, {}, (), 0), "jato2": (950, 200, NEUTRO, {}, (), 0), "jato3": (585, 800, MAU, {}, (), 0),
          "feri1": (1000, 620, MAU, {}, (), 1), "feri2": (1000, 420, NEUTRO, {}, (), 1),
          "bra1": (420, 450, MAU, {}, (), 0), "bra2": (490, 450, MAU, MORTO, (), 0), "bra3": (560, 450, MAU, {}, (FOGO,), 0), "bra4": (630, 450, MAU, MORTO, (FOGO,), 0)},
    "c": {"lam1": (200, 250, MAU, MORTO, (SO_MAIS_TRES,), 0), "lam2": (500, 250, MAU, MORTO, (SO_MAGICA,), 0), "lam3": (950, 200, MAU, {}, (SO_MAIS_TRES,), 0),
          "toq1": (585, 800, MAU, MORTO, (), 0), "toq2": (1000, 620, MAU, {}, (), 0)}}
# quem lanca: alvo, distancia, classe, nivel, magia, em si (e depois bate)?
QUEM = {
    "a": {"cm1": ("muro1", -110, MAGO, 20, "spwi435", 0), "cm4": ("muro4", 110, CLERIGO, 20, "sppr528", 0), "ci1": ("inci1", 90, MAGO, 20, "spwi217", 0), "ci2": ("inci2", 90, MAGO, 20, "spwi217", 0)},
    "b": {"cj1": ("jato1", 90, CLERIGO, 20, "sppr426", 0), "cj2": ("jato2", 90, CLERIGO, 20, "sppr426", 0), "cj3": ("jato3", 90, CLERIGO, 7, "sppr426", 0), "cf1": ("feri1", 45, CLERIGO, 20, "sppr328", 0), "cf2": ("feri2", 45, CLERIGO, 20, "sppr328", 0)},
    "c": {"cl1": ("lam1", 45, CLERIGO, 20, "sppr206", 1), "cl2": ("lam2", 45, CLERIGO, 20, "sppr206", 1), "cl3": ("lam3", 45, CLERIGO, 20, "sppr206", 1), "ct1": ("toq1", 45, MAGO, 20, "spwi117", 1), "ct2": ("toq2", 45, MAGO, 20, "spwi117", 1)}}
# alvo: em cada save em que ele esta, (perda minima, maxima)
PERDA = {"muro1": ((22, 32), (110, 160)), "muro2": ((22, 32), (110, 160)), "muro3": ((0, 0), (0, 0)), "muro4": ((24, 36), (120, 180)), "inci1": ((3, 54), (6, 72)), "inci2": ((3, 54), (3, 54)),
         "jato1": ((20, 60),), "jato2": ((2, 20),), "jato3": ((7, 21),), "feri1": ((14, 14),), "feri2": ((7, 7),), "bra1": ((0, 0),), "bra2": ((2, 2),), "bra3": ((3, 3),), "bra4": ((3, 3),),
         "lam1": ((0, 0),), "lam2": ((0, 0),), "lam3": ((0, 0),), "toq1": ((1, VIDA),), "toq2": ((2, VIDA),)}


def montar(molde):
    arq = {}
    for t in ALVOS:
        for n, (_, _, lado, ficha, efs, salva) in ALVOS[t].items():
            b = bytearray(q.bicho(molde, f"uvq{n}", {0x270: lado, 0x234: 20, 0x273: 2, **ficha}, efs=((185, 0, 2), *efs)))
            struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
            b[0x54:0x59] = bytes([0 if salva else 40] * 5)
            arq[f"uvq{n}.cre"] = bytes(b)
        for n, (_, _, classe, nivel, _, _) in QUEM[t].items():
            b = bytearray(q.bicho(molde, f"uvq{n}", {0x270: AMIGO, 0x234: nivel, 0x273: classe, 0x52: 0xF6, 0x53: 2}))
            struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
            arq[f"uvq{n}.cre"] = bytes(b)
    assert all(len(n) <= 12 for n in arq), "nome de criatura com mais de 8 letras derruba o jogo (29/12/2026)"
    return arq


def fases():
    s, f = E("SaveGame(1)"), [*la.fases("uvLog('area')")]
    for t in ALVOS:
        poe = [E(f'ActionOverride(Player1,CreateCreature("uvq{n}",[{x}.{y}],0))') for n, (x, y, *_) in ALVOS[t].items()]
        poe += [E(f'ActionOverride(Player1,CreateCreature("uvq{n}",[{ALVOS[t][a][0] + dx}.{ALVOS[t][a][1]}],0))') for n, (a, dx, *_) in QUEM[t].items()]
        lanca = [E(f'ActionOverride("uvq{n}",ReallyForceSpellRES("{m}",{"Myself" if eu else chr(34) + "uvq" + a + chr(34)}))') for n, (a, _, _, _, m, eu) in QUEM[t].items()]
        if t == "b":
            lanca += [E(f'ActionOverride(Player1,ApplySpellRES("uvlamg","uvqbra{k}"))') for k in (1, 2, 3, 4)]
        if t == "c":
            lanca += [E('ActionOverride(Player1,ReallyForceSpellRES("spwi117",Myself))')]
        f += [(2500, " ".join(poe)), (300, " ".join(lanca))]
        if t == "a":
            f += [(4300, "uvLog('meio')"), (2500, s)] + [(9000, f"uvLog('corre{j}')") for j in range(4)]
        elif t == "b":
            f += [(5000, "uvLog('jato')")]
        else:
            f += [(3000, " ".join(E(f'ActionOverride("uvq{n}",Attack("uvq{a}"))') for n, (a, *_) in QUEM[t].items()))] + [(10000, f"uvLog('bate{j}')") for j in range(2)]
        f += [(2500, s), (500, f"uvLog('lote{t}')"), (1200, " ".join(E(f'ActionOverride("uvq{n}",DestroySelf())') for n in (*ALVOS[t], *QUEM[t])))]
    return f + [(800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def efeitos(f):
    """[(codigo, segundo do jogo em que acaba, recurso)] de uma ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(struct.unpack_from("<I", f, z + 8)[0], struct.unpack_from("<I", f, z + 0x20)[0] / 15, f[z + 0x28:z + 0x30].split(b"\0")[0].decode("latin-1").lower()) for z in range(o, o + 264 * n, 264)]


def ler(pasta):
    """[(segundo, {nome: ficha}, ficha do protagonista)] na ordem do relogio"""
    out = {}
    for s in Path(pasta).glob("s*/000000001-*"):
        g = q.v.gam_de(s).read_bytes()
        o, t = struct.unpack_from("<II", g, struct.unpack_from("<I", g, 0x20)[0] + 4)
        out[struct.unpack_from("<I", g, 8)[0]] = ({n: f for n, (_, _, f) in pi.gente(s)[0].items()}, g[o:o + t])
    return [(t, *out[t]) for t in sorted(out)]


def julgar(saves):
    """[(certo?, texto)]"""
    out = []
    for t in ALVOS:
        for n in ALVOS[t]:
            v = [VIDA - struct.unpack_from("<h", g[f"uvq{n}"], 0x24)[0] for _, g, _ in saves if f"uvq{n}" in g]
            quer = PERDA[n]
            out.append((None if len(v) != len(quer) else all(a <= x <= b for x, (a, b) in zip(v, quer)), f"{n}: perdeu {v}; a regra e {quer}"))
    v = [VIDA - struct.unpack_from("<h", g["uvqinci1"], 0x24)[0] for _, g, _ in saves if "uvqinci1" in g]
    out.append((None if len(v) != 2 else 3 <= v[1] - v[0] <= 18, f"incinerador: o inimigo queima mais 3d6 na rodada seguinte: {v}"))
    v = [VIDA - struct.unpack_from("<h", g["uvqinci2"], 0x24)[0] for _, g, _ in saves if "uvqinci2" in g]
    out.append((None if len(v) != 2 else v[1] == v[0], f"incinerador: o neutro nao: {v}"))
    foge = {n: [(z - s) for s, g, _ in saves if n in g for o, z, _ in efeitos(g[n]) if o == 24] for n in ("uvqtoq1", "uvqtoq2")}
    sem = not any("uvqtoq1" in g for _, g, _ in saves)
    # 1 a 4 rodadas + 20; ate 24 s se passaram, e a fuga renovada soma de novo
    out.append((None if sem else bool(foge["uvqtoq1"]) and all(126 - 26 <= x <= 144 + 1 for x in foge["uvqtoq1"]), f"toque: o morto-vivo foge por mais {[round(x) for x in foge['uvqtoq1']]} s (21 a 24 rodadas ao ser tocado)"))
    out.append((None if sem else not foge["uvqtoq2"], f"toque: o vivo nao foge: {foge['uvqtoq2']}"))
    mao = lambda f, s: [round(z - s) for o, z, r in efeitos(f) if o == 112 and r == "chillt"]  # noqa: E731
    for quem, f, s in [("equipe", p, s) for s, g, p in saves[-1:]] + [("de fora", g["uvqct1"], s) for s, g, _ in saves if "uvqct1" in g]:
        nivel = max(f[0x234:0x237])
        cheio = max(60, 6 * (3 + nivel)) if quem == "equipe" else 60
        v = mao(f, s)
        out.append((None if not v else all(cheio - 28 <= x <= cheio for x in v), f"toque na mao, {quem}, nivel {nivel}: faltam {v} s de {cheio}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--arquivos", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    l = Leitor(a.copia)
    if not a.so_comparar:
        if not a.arquivos and (fs := c.do_livro(l)):
            print(f"a copia nao tem a parte 11 do 2290 (use --arquivos): {fs[0][:200]}")
            return 2
        if not la.conferir(l):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        base, over = a.destino / "base", a.copia / "override"
        if (a.destino / "antes").exists():
            sys.exit(f"{a.destino / 'antes'} ficou de uma prova interrompida: devolva os arquivos a copia e apague")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        g = bytearray(q.mm.forte(gam.read_bytes()))
        o, = struct.unpack_from("<I", g, struct.unpack_from("<I", g, 0x20)[0] + 4)
        g[o + 0x234], g[o + 0x273] = 20, MAGO  # no nivel 1 o prazo do livro empata com o de antes
        gam.write_bytes(g)
        arq = montar(q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
        ha = {x.name.lower(): x for x in over.iterdir()}
        if ruim := [n for n in arq if n in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        are = bytearray(l.ler("bg5600", "are"))
        are[0x14] &= 0xFE  # a area aberta proibe salvar: liberada so durante a prova
        troca = {pi.AREA: bytes(are)} | {x.name.lower(): x.read_bytes() for x in (a.arquivos.iterdir() if a.arquivos else ()) if x.read_bytes() != l.ler(*x.name.lower().split("."))}
        (a.destino / "antes").mkdir()
        for n in troca:
            if n in ha:
                shutil.copy2(ha[n], a.destino / "antes" / ha[n].name)
        try:
            for n, b in (arq | troca).items():
                ha.get(n, over / n).write_bytes(b)
            vigia = la.VAZIA + " log:UVREF.meio foto:muro" + "".join(f" log:UVREF.corre{j}" for j in range(4)) + " log:UVREF.lotea log:UVREF.jato foto:jato log:UVREF.loteb log:UVREF.bate0 foto:luta log:UVREF.bate1 log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
            for y in q.p.rodar(a.copia, a.destino, {"livro": fases()}, {"livro": vigia}, base=base, juntos=1)["livro"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
            for n in troca:
                if n in ha:
                    shutil.copy2(a.destino / "antes" / ha[n].name, ha[n])
                else:
                    (over / n).unlink(missing_ok=True)
        shutil.rmtree(a.destino / "antes")
    saves = ler(a.destino / "livro")
    linhas = julgar(saves)
    for certo, texto in linhas:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[certo], texto)
    print(f"{sum(x is True for x, _ in linhas)} de {len(linhas)}, {len(saves)} save(s)")
    return 1 if any(x is False for x, _ in linhas) else 2 if any(x is None for x, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
