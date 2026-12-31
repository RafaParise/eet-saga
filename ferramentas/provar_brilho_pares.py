#!/usr/bin/env python3
"""provar_brilho_pares.py - P343, em partida, numa COPIA com o 2320 instalado: cada par escola x elemento em foto, e os casos que podem dar errado.

pares:  dez conjuradores neutros em volta do heroi lancam, ao mesmo tempo, uma magia de cada par; duas fotos por lote.
casos:  cinco conjuradores com a mesma magia de tempo 9 (Bola de Fogo sem efeito no alvo): normal; com o tempo de conjurar 6 menor (189); com -10 (instantanea); interrompida por dano; morta no meio. Uma foto por segundo.
As magias da prova sao as DO JOGO, com o efeito que o componente pos; so perdem os efeitos do alvo e ganham tempo 9. Tudo sai da override no fim.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_brilho_pares.py COPIA DESTINO pares|casos|par:evfr [DESENHOS]
DESENHOS: pasta com .bam que so esta prova usa no lugar dos da copia (desenho novo, antes de instalar).
par:SIGLA: ate dez magias diferentes do mesmo par, para saber se a falha e da magia ou do par.
"""
import os
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brilho_das_magias as g  # noqa: E402
import convidados  # noqa: E402
import lugar_aberto as la  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_brilho as pb  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, TEMPO = p.r.eval_, 9
LUGARES = [(x, y) for y in (-130, 130) for x in (-320, -160, 0, 160, 320)]
CASOS = [(x, 90) for x in (-320, -160, 0, 160, 320)]  # em fila, no mesmo pedaco da foto


def lenta(d):
    """a magia do jogo com tempo 9 e sem efeito no alvo; o brilho por cima ganha a mesma conta"""
    d = bytearray(pb.demorada(d, TEMPO))
    f, _, n = struct.unpack_from("<IHH", d, 0x6A)
    for i in range(n):
        if struct.unpack_from("<H", d, f + 48 * i)[0] == 140:
            struct.pack_into("<I", d, f + 48 * i + 0xE, TEMPO * 10 + 4)
    return bytes(d)


def junta(nome, folhas, rotulos=()):
    """as fotos uma embaixo da outra, cada uma com o rotulo"""
    ims = [Image.open(x).convert("RGB") for x in folhas]
    W = Image.new("RGB", (ims[0].width, sum(i.height for i in ims)))
    y = 0
    for i, im in enumerate(ims):
        W.paste(im, (0, y))
        if i < len(rotulos):
            ImageDraw.Draw(W).text((10, y + 8), rotulos[i], fill=(255, 255, 255))
        y += im.height
    W.save(nome)


def folhas(fotos, n=5):
    """as fotos em grupos de n, sem deixar nenhuma: com 101 pares, a 11a foto ficava fora da folha e a prova saia 0 (30/12)"""
    return [fotos[i:i + n] for i in range(0, len(fotos), n)]


def decora(b, magia, circulo):
    """a ficha com a magia de mago sabida e decorada: so o SpellRES, que exige isto, para quando a pessoa leva dano"""
    b, lugares = bytearray(b), [(c, 0) for c in range(7)] + [(c, 1) for c in range(9)] + [(0, 2)]
    sabe = len(b)
    b += magia.encode().ljust(8, b"\0") + struct.pack("<HH", circulo - 1, 1)
    info = len(b)
    for c, tipo in lugares:
        q = int((c, tipo) == (circulo - 1, 1))
        b += struct.pack("<HHHHII", c, q, q, tipo, 0, q)
    mem = len(b)
    b += magia.encode().ljust(8, b"\0") + struct.pack("<I", 1)
    struct.pack_into("<IIIIII", b, 0x2A0, sabe, 1, info, len(lugares), mem, 1)
    return bytes(b)


def main():
    copia, destino, modo = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if not copia.name.startswith("_prova-"):
        sys.exit("so numa copia _prova-*")
    l = Leitor(copia)
    if not la.conferir(l):
        sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
    molde = q.mm.alvo(q.mm.gm.Leitor(copia), "a")
    tab = g.tabela(l)
    um_de = {}
    if modo.startswith("par:"):
        modo, so = "pares", modo[4:]
        do_par = [n for n, par in sorted(tab.items()) if par[4:] == so]
        um_de = {f"uvcg{n}": n for n in do_par[::max(1, len(do_par) // 10)][:10]}
    else:
        for n, par in sorted(tab.items()):
            um_de.setdefault(par, n)
    novos = {f"uvbc{i}.cre": q.bicho(molde, f"uvbc{i}") for i in range(10)}
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreatureObjectOffset("uvbc{i}",Player1,[{x}.{y}]))') for i, (x, y) in enumerate(LUGARES if modo == "pares" else CASOS))
    fases, passos, fotos = la.fases(cria), la.VAZIA, []
    if modo == "pares":
        pares = sorted(um_de)
        novos |= {f"uvbp{i:02}.spl": lenta(l.ler(um_de[x], "spl")) for i, x in enumerate(pares)}
        for k in range(0, len(pares), 10):
            fases.append((8500, " ".join(E(f'ActionOverride("uvbc{i}",ForceSpellRES("uvbp{k + i:02}",Myself))') for i in range(len(pares[k:k + 10])))))
            passos += f" log:UVREF.fase.{len(fases)}[.] espera:1.6 foto:p{k:02}a espera:1.3 foto:p{k:02}b"
            fotos.append((f"p{k:02}", " | ".join(x[4:] for x in pares[k:k + 10])))
    else:
        novos["uvbp00.spl"] = lenta(l.ler("spwi304", "spl"))
        for i, efs in enumerate(((), [(189, 6, 0)], [(189, 10, 0)], (), ())):
            novos[f"uvbc{i}.cre"] = q.bicho(molde, f"uvbc{i}", efs=efs)
            if i > 2:
                novos[f"uvbc{i}.cre"] = decora(novos[f"uvbc{i}.cre"], "uvbp00", 3)
        fases += [(2000, " ".join(E(f'ActionOverride("uvbc{i}",{"Force" if i < 3 else ""}SpellRES("uvbp00",Myself))') for i in range(5))),
                  (9000, E('ActionOverride(Player1,ApplyDamage("uvbc3",5,CRUSHING))') + " " + E('ActionOverride(Player1,Kill("uvbc4"))'))]
        passos += " log:UVREF.fase.5[.] " + " espera:0.6 ".join(f"foto:c{k:02}" for k in range(12))
    fases.append((500, ""))
    sobra = [n for n in novos if (copia / "override" / n).exists()]
    if sobra:
        sys.exit(f"ja existem na copia: {sobra[:5]}")
    log = destino / "brilho.txt"
    destino.mkdir(parents=True, exist_ok=True)
    log.unlink(missing_ok=True)
    os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log.resolve()))
    if len(sys.argv) > 4:
        bams = {f.name: f.read_bytes() for f in Path(sys.argv[4]).glob("*.bam")}
        if not bams or any(not l.ler(n[:-4], "bam") for n in bams):
            sys.exit("DESENHOS: pasta sem .bam, ou com .bam que a copia nao tem")
        novos |= bams
    saida = p.rodar(copia, destino, {modo: fases}, {modo: passos.strip()}, postos={copia.resolve() / "override" / n: d for n, d in novos.items()})
    ruim = [x for a in saida[modo] for x in a if "nao veio" in x or "rror" in x]
    print(*ruim, sep="\n")
    achar = lambda n: next(iter(destino.rglob(f"{n}*.png")), None)  # noqa: E731
    vazia, ocultos = achar("vazia"), []
    if modo == "pares":
        ocultos = [f"{n}{z}: {r.split(' | ')[i]}" for n, r in fotos for z in "ab" if vazia and achar(n + z)
                   for i in la.sumidos(vazia, achar(n + z), LUGARES[:len(r.split(" | "))])]
        faltam = [n + z for n, _ in fotos for z in "ab" if not achar(n + z)]
        for z in "ab":
            for parte, grupo in enumerate(folhas(fotos)):
                fs = [(achar(n + z), r) for n, r in grupo if achar(n + z)]
                if fs:
                    junta(destino / f"pares-{z}{parte}.png", *zip(*fs))
    else:
        fs = sorted(destino.rglob("c[0-9][0-9]*.png"))
        ocultos = [f"{fs[0].name}: lugar {i}" for i in la.sumidos(vazia, fs[0], CASOS)] if vazia and fs else []
        faltam = [] if len(fs) == 12 else [f"{len(fs)} de 12"]
        ims = [Image.open(x).convert("RGB") for x in fs]
        if ims:
            w, h = ims[0].size
            c = [i.crop((w // 2 - 420, h // 2 - 120, w // 2 + 420, h // 2 + 160)).resize((630, 210)) for i in ims]
            W = Image.new("RGB", (1260, 210 * ((len(c) + 1) // 2)))
            for i, x in enumerate(c):
                W.paste(x, (630 * (i % 2), 210 * (i // 2)))
            W.save(destino / "casos.png")
    print("faltam fotos:", faltam + ([] if vazia else ["vazia"]))
    print("conjurador que nao aparece:", ocultos)
    return int(bool(ruim or faltam or ocultos or not vazia))


if __name__ == "__main__":
    sys.exit(main())
