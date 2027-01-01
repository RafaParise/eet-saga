#!/usr/bin/env python3
"""provar_monstro_do_guia.py - P395, em partida: um personagem da equipe, montado SO com o texto do guia dos monstros, faz o que o monstro faz?

Tres lado a lado no lugar aberto (BG5600): Khalid com a receita do Carnical (na equipe), o Carnical do jogo e o Khalid sem receita (na equipe, controle). Cada um bate no seu alvo,
que falha em toda salvaguarda; depois os tres levam veneno e paralisia; no fim o montado usa em si um poder do guia (SPIN746, Cura Completa).
Certo = o montado e o do jogo iguais em corpo, paralisar o alvo, resistir ao veneno e a paralisia; o controle diferente em todos; e a cura lancada pelo montado.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_monstro_do_guia.py COPIA DESTINO [--guia GUIA.md] [--so-comparar]      ~1,5 min. Sem --guia, ele e gerado da propria copia
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guia_monstros as gm  # noqa: E402
import lugar_aberto as la  # noqa: E402
import medir_estados as me  # noqa: E402
import provar_estados as pe  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
MONSTRO, BASE, PODER = "ghoul", "khalid", "spin746"
QUEM = {"uvqm": "montado", "uvqg": "do jogo", "uvqc": "controle"}
VIDA, CHEIA = 200, 400


def na_equipe(gam):
    """{nome: ficha} de quem esta na equipe"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    fichas = (gam[c:c + t] for c, t in (struct.unpack_from("<II", gam, o + 352 * i + 4) for i in range(n)))
    return {f[0x280:0x2A0].split(b"\0")[0].decode("latin1").lower(): f for f in fichas}


def efeitos(f):
    """os opcodes guardados na ficha (formato de 264 ou de 48 bytes)"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [struct.unpack_from("<I", f, o + 264 * i + 8)[0] for i in range(n)] if f[0x33] else [struct.unpack_from("<H", f, o + 48 * i)[0] for i in range(n)]


def montar(copia, guia):
    l = Leitor(copia)
    receita = gm.ler_guia(guia)[MONSTRO]
    base = l.ler(BASE, "cre")
    molde = q.mm.alvo(q.mm.gm.Leitor(copia), "a")
    fichas = {"uvqm": (gm.montar(gm.Guia(copia), base, receita), pe.NEUTRO), "uvqg": (l.ler(MONSTRO, "cre"), pe.NEUTRO), "uvqc": (base, pe.NEUTRO)}
    arq = {f"{n}.cre": pe.ficha(d, n, lado, vida=(VIDA, CHEIA), scripts=()) for n, (d, lado) in fichas.items()}
    arq |= {f"uvqa{i}.cre": pe.ficha(molde, f"uvqa{i}", pe.INIMIGO, vida=(CHEIA, CHEIA), scripts=()) for i in range(3)}
    um = lambda *es: pe.cl.cabeca([(1, b"".join(es))], alvo=5, alcance=1)  # noqa: E731
    arq["uvqven.spl"] = um(me.ef(25, 1, 2, 0, 15))
    arq["uvqpar.spl"] = um(me.ef(109, 0, 3, 0, 60))
    are = bytearray(l.ler("bg5600", "are"))
    are[0x14] &= 0xFE
    return arq | {pi.AREA: bytes(are)}


def fases():
    nasce = lambda n, x, y: E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))')  # noqa: E731
    todos = lambda texto: " ".join(E(texto.format(n=n, i=i)) for i, n in enumerate(QUEM))  # noqa: E731
    return [*la.fases(E("ActionOverride(Player1,JumpToPoint([150.850]))")),
            (2000, " ".join(nasce(n, 650 + 150 * i, 330) + " " + nasce(f"uvqa{i}", 650 + 150 * i, 250) for i, n in enumerate(QUEM))),
            (2000, E('ActionOverride("uvqm",JoinParty())') + " " + E('ActionOverride("uvqc",JoinParty())')), (1500, "uvLog('cena0.')"),
            (24000, todos('ActionOverride("{n}",Attack("uvqa{i}"))')), (500, "uvLog('cena1.')"), (2500, pe.SALVA),
            (18000, todos('ApplySpellRES("uvqven","{n}")') + " " + todos('ApplySpellRES("uvqpar","{n}")')), (500, "uvLog('cena2.')"), (2500, pe.SALVA),
            (9000, E('ActionOverride("uvqm",ClearActions(Myself))') + " " + E(f'ActionOverride("uvqm",SpellRES("{PODER}",Myself))')), (2500, pe.SALVA), (2500, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def ler(destino):
    """[{nome: ficha}] de cada save, na ordem do tempo de jogo; quem entrou na equipe sai do .gam"""
    out = {}
    for s in (destino / "m/s0").glob("000000001-*"):
        gam = q.v.gam_de(s).read_bytes()
        out[struct.unpack_from("<I", gam, 8)[0]] = {n: f for n, (_, _, f) in pi.gente(s)[0].items()} | na_equipe(gam)
    return [out[t] for t in sorted(out)]


def julgar(saves):
    """[(certo? ou None = sem prova, frase)]"""
    if len(saves) != 3 or any(n not in s for s in saves for n in QUEM) or any(f"uvqa{i}" not in saves[0] for i in range(3)):
        return [(None, f"{len(saves)} de 3 saves, com {[sorted(s) for s in saves]}")]
    luta, males, cura = saves
    ve = {n: {"corpo": struct.unpack_from("<I", luta[n], 0x28)[0], "feriu": pe.vida(luta[f"uvqa{i}"]) < CHEIA, "paralisou o alvo": 109 in efeitos(luta[f"uvqa{i}"]),
              "perdeu vida no veneno": pe.vida(males[n]) < pe.vida(luta[n]), "ficou paralisado": 109 in efeitos(males[n])} for i, n in enumerate(QUEM)}
    fim = []
    for k in ve["uvqm"]:
        m, g, c = (ve[n][k] for n in QUEM)
        fim.append((None if k == "feriu" and not (m and g and c) else m == g and (k == "feriu" or c != m), f"{k}: " + ", ".join(f"{QUEM[n]} {ve[n][k]}" for n in QUEM)))
    antes, depois = pe.vida(males["uvqm"]), pe.vida(cura["uvqm"])
    fim.append((depois > antes, f"{PODER} lancado pelo montado: vida {antes} -> {depois}"))
    return fim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--guia", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        if not la.conferir(Leitor(a.copia)):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        g = gm.Guia(a.copia)
        guia = a.guia.read_text(encoding="utf-8") if a.guia else gm.documento(g, g.levantar())
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        vigia = la.VAZIA + "".join(f"{f' log:UVREF.cena{i}[.]' * 2} foto:cena{i}" for i in range(3)) + " log:UVREF.salvo[.]" * 2 + " foto:fim saves:s0,0 log:UVREF.fim"
        saiu = q.p.rodar(a.copia, a.destino, {"m": fases()}, {"m": vigia}, base=base, postos={a.copia / "override" / n: d for n, d in montar(a.copia, guia).items()})
        print("".join(f"{x}\n" for x in saiu["m"] if x.startswith(("ERRO", "nao"))), end="")
    fim = julgar(ler(a.destino))
    for certo, texto in fim:
        print({True: "certo", False: "ERRADO", None: "SEM PROVA"}[certo], texto)
    return 2 if any(x is None for x, _ in fim) else int(any(x is False for x, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
