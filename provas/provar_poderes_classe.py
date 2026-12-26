#!/usr/bin/env python3
"""provar_poderes_classe.py - P205, parte 2, numa COPIA: os tres poderes que o poderes_classe.tph conserta, vistos EM JOGO e lidos no save (pc-linux, 26/12/2026).

  Destruir o Mal   paladino de nivel 9 e de 30, cada um contra o seu alvo: mau perde 4d6 e 11d6; bom e neutro nao perdem nada
  Elementais       druida de nivel 24 com pouca vida vira Elemental do Fogo ou da Terra e volta: ganha 3d10; quem vira Aranha Espada (controle) nao ganha esses 3d10
  Salamandra       a forma da 3 sopros, 3 lancamentos gastam os 3, e quem volta sem soprar fica sem nenhum
Uso: python3 provar_poderes_classe.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min. Num jogo SEM o conserto tem de sair 1.
Saida 0 = como o original; 1 = diferente; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_talentos as t

p, v, mm, r, E, pr = t.p, t.v, t.mm, t.r, t.E, t.pr
PALADINO, DRUIDA = 6, 11
BOM, NEUTRO, MAU = 0x11, 0x22, 0x33  # ALIGNMEN.IDS: leal e bom, neutro, caotico e mau
CASTIGO, SOPRO, VOLTA = "CDIPLSE", "SPIN160", "SPINHUM"
CHEIA, POUCA = 400, 40
#         rotulo: (nivel, tendencia do alvo, dados de 6 lados)
CASTIGOS = {"nivel 9 contra mau": (9, MAU, 4), "nivel 30 contra mau": (30, MAU, 11), "nivel 30 contra bom": (30, BOM, 0), "nivel 30 contra neutro": (30, NEUTRO, 0)}
POR_GRUPO = 10
#       rotulo: (magia, dados de 10 lados ao voltar)
FORMAS = {"Elemental do Fogo": ("SPPR731", 3), "Elemental da Terra": ("SPPR732", 3), "Aranha Espada (controle)": ("SPCL632", 0)}
POR_FORMA = 6
SALAMANDRAS = {"sopra 3 vezes": 3, "volta sem soprar": 0}
POR_SALAMANDRA = 3


def gente(molde):
    """({arquivo: bytes}, [criar], [(quem, alvo)] do castigo, [(quem, magia, rotulo)] das formas, [(quem, alvo, rotulo)] das salamandras)"""
    arq, cria, castigo, formas, sala = {}, [], [], [], []

    def poe(nome, ficha, vida, x, y):
        b = bytearray(t.bicho(molde, nome, (), ficha, (), vida))
        b[0x59:0x64] = bytes(11)  # sem resistencia nenhuma
        arq[nome + ".cre"] = bytes(b)
        cria.append(E(f'ActionOverride(Player1,CreateCreature("{nome}",[{x}.{y}],0))'))
    i = 0
    for g, (nivel, tendencia, _) in enumerate(CASTIGOS.values()):
        for k in range(POR_GRUPO):
            x, y = 880 + 62 * (i % 10), 500 + 44 * (i // 10)
            poe(f"uvpp{i:02}", {0x273: PALADINO, 0x234: nivel, 0x27B: BOM}, (CHEIA, CHEIA), x, y)
            poe(f"uvpa{i:02}", {0x273: 2, 0x234: 1, 0x27B: tendencia}, (CHEIA, CHEIA), x + 28, y)
            castigo.append((f"uvpp{i:02}", f"uvpa{i:02}", list(CASTIGOS)[g]))
            i += 1
    druida = {0x273: DRUIDA, 0x234: 24, 0x27B: NEUTRO}
    for g, (rotulo, (magia, _)) in enumerate(FORMAS.items()):
        for k in range(POR_FORMA):
            n = f"uvpf{g}{k}"
            poe(n, druida, (POUCA, CHEIA), 900 + 70 * k, 690 + 44 * g)
            formas.append((n, magia, rotulo))
    for g, rotulo in enumerate(SALAMANDRAS):
        for k in range(POR_SALAMANDRA):
            n = f"uvps{g}{k}"
            poe(n, druida, (CHEIA, CHEIA), 1340 + 40 * k, 690 + 60 * g)
            poe(n + "a", {0x273: 2, 0x234: 1}, (CHEIA, CHEIA), 1340 + 40 * k, 720 + 60 * g)
            sala.append((n, n + "a", rotulo))
    return arq, cria, castigo, formas, sala


def fases(cria, castigo, formas, sala):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    salva = (2500, E("SaveGame(1)"))
    manda = lambda quem, acao: E(f'ActionOverride("{quem}",{acao})')  # noqa: E731
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), salva]
    out += junto([manda(a, f'ForceSpellRES("{CASTIGO}","{b}")') for a, b, _ in castigo], 200)
    out += junto([manda(a, f'ForceSpellRES("{m}",Myself)') for a, m, _ in formas] + [manda(a, 'ForceSpellRES("SPCL634",Myself)') for a, _, _ in sala], 200)
    out += [(7000, "uvLog('forma')"), salva]
    out += junto([manda(a, f'ForceSpellRES("{VOLTA}",Myself)') for a, _, _ in formas], 200)
    for _ in range(3):  # SpellRES gasta o poder, uma por rodada
        out += [*junto([manda(a, f'SpellRES("{SOPRO}","{b}")') for a, b, rotulo in sala if SALAMANDRAS[rotulo]], 200), (5500, "uvLog('sopro')")]
    out += [salva] + junto([manda(a, f'ForceSpellRES("{VOLTA}",Myself)') for a, _, _ in sala], 200)
    return out + [(5000, "uvLog('voltou')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def vida(f):
    return struct.unpack_from("<h", f, 0x24)[0]


def sopros(f):
    """quantos sopros prontos a ficha tem"""
    o, q = struct.unpack_from("<II", f, 0x2B0)
    return sum(v.c.txt(f[z:z + 8]).upper() == SOPRO and f[z + 8] & 1 for z in range(o, o + 12 * q, 12))


def dos_saves(pasta):
    out = {struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0]: s for s in Path(pasta).glob("s0/000000001-*")}
    return [pr.por_nome(out[z]) for z in sorted(out)]


def julgar(ss, castigo, formas, sala):
    """[(certo? ou None, texto)] a partir dos 4 saves: criados, na forma, depois dos sopros, de volta"""
    ini, na, soprou, fim = ss
    out = []
    for rotulo, (_, _, dados) in CASTIGOS.items():
        d = [vida(ini[b]) - vida(fim[b]) for _, b, g in castigo if g == rotulo and b in ini and b in fim]
        diz = f"Destruir o Mal, {rotulo}: tirou {min(d, default=None)} a {max(d, default=None)} (media {sum(d) / max(1, len(d)):.1f}); esperado {dados}d6"
        if len(d) < POR_GRUPO:
            out.append((None, f"{diz}, so {len(d)} alvos lidos"))
        else:
            folga = 3 * (35 / 12 * dados / len(d)) ** 0.5
            out.append((all(dados <= z <= 6 * dados for z in d) and abs(sum(d) / len(d) - 3.5 * dados) <= folga, diz))
    for rotulo, (_, dados) in FORMAS.items():
        d = [vida(fim[a]) - vida(na[a]) for a, _, g in formas if g == rotulo and a in na and a in fim]
        diz = f"{rotulo}: ao voltar, {min(d, default=None):+} a {max(d, default=None):+} de vida; esperado {dados}d10" if d else f"{rotulo}: ninguem lido"
        out.append((None if len(d) < POR_FORMA else all(dados <= z <= 10 * dados for z in d), diz))
    for rotulo, usa in SALAMANDRAS.items():
        d = [(sopros(na[a]), sopros(soprou[a]), sopros(fim[a])) for a, _, g in sala if g == rotulo and all(a in z for z in (na, soprou, fim))]
        diz = f"Salamandra que {rotulo}: sopros prontos na forma, depois e de volta {sorted(set(d))}; esperado (3, {3 - usa}, 0)"
        out.append((None if len(d) < POR_SALAMANDRA else set(d) == {(3, 3 - usa, 0)}, diz))
        if usa:
            q = [vida(ini[b]) - vida(soprou[b]) for a, b, g in sala if g == rotulo and b in ini and b in soprou]
            out.append((None if len(q) < POR_SALAMANDRA else all(6 <= z <= 36 for z in q), f"dano dos 3 sopros no alvo: {q}; esperado 6d6"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    arq, cria, *grupos = gente(mm.alvo(mm.gm.Leitor(o.copia), "a"))
    if not o.so_comparar:
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            for z in p.rodar(o.copia, o.destino, {"classe": fases(cria, *grupos)}, {"classe": "log:UVREF.criados foto:antes log:UVREF.forma foto:forma log:UVREF.salvo[.] foto:fim saves:s0,0 log:UVREF.fim"}, base=base, juntos=1).values():
                print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    ss = dos_saves(o.destino / "classe")
    if len(ss) != 4:
        print(f"SEM PROVA: {len(ss)} saves de 4")
        return 2
    js = julgar(ss, *grupos)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
