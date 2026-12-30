#!/usr/bin/env python3
"""provar_dragonspear_convidados.py - P227, P283 e P1, numa COPIA com o 1650: o que a abertura do Siege of Dragonspear faz com os dois convidados.

Seis na equipe, mais o Minsc (vivo, com as coisas dele) e o Coran (morto logo antes). Roda a cena do proprio jogo (BDSODTRN) ate o palacio (BD0103), que dispensa pelo nome todo
recrutavel do BG1, vivo ou morto, esteja numa vaga ou nao: isso e do jogo. O que se cobra: a equipe criada chega inteira, os dois saem de vez (nem convidados, nem em dobro) e
tudo o que o Minsc levava esta no bau do quarto, como a mochila de quem estava numa vaga.
Uso: python3 provar_dragonspear_convidados.py COPIA DESTINO [--consertado] [--so-comparar]      ~3 min
     --consertado: com o convidados_palacio.tph posto so durante a prova
Saida 0 = tudo isso; 1 = nao; 2 = sem prova
"""
import argparse
import os
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import provar_captura_morto as cm
import provar_cenas_presas as cp
import provar_ida_ao_vale as ida
from chave_jogo import K

cap = cm.cap
originais = cap.fases  # antes de o main() trocar
ev, FAMILIAR, CHEGA, CONSERTO = cap.r.eval_, 3, "BD0103", ("bd0103.bcs", "pdialog.2da")


# o Escape que pula o filme, dado tarde, abre as Opcoes, e a etapa seguinte esperava o mundo para sempre (27/12, 2 de 2 na candidata)
FECHA = "if optionsScreen and e:GetActiveEngine() == optionsScreen then e:SelectEngine(worldScreen) end "


def fases():
    """a partida da captura da EET, em Candlekeep (e de la que a cena sai), com as duas mortes junto da ultima ordem antes do save"""
    fs = originais()
    i = next(i for i, x in enumerate(fs) if "uvQuem('dois')" in x[2])
    fs[i] = (5000, True, fs[i][2] + " " + " ".join(ev(f'Kill("{q}")') for q in cm.MARCA))
    i = next(i for i, x in enumerate(fs) if "K#TELBGT" in x[2])
    return [*fs[:i], (55000, True, ev("StartCutSceneMode()") + " " + ev('StartCutScene("BDSODTRN")')), *fs[i + 1:]]


def nomes(b, o, n):
    return Counter(cap.p.c.txt(b[o + 20 * k:o + 20 * k + 8]).upper() for k in range(n))


def ler(save):
    """{equipe: {vaga: area}, MINSC e CORAN: [(morto?, itens)] dos convidados, chao: itens guardados na area da chegada}"""
    g = cap.v.gam_de(save).read_bytes()
    s = {"equipe": {}, "MINSC": [], "CORAN": [], "chao": Counter()}
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, q + 4)
            b = g[co:co + ct]
            nome = cap.p.c.txt(b[0x280:0x2A0]).upper()
            if desloc == 0x20:
                s["equipe"][struct.unpack_from("<H", g, q + 2)[0]] = cap.p.c.txt(g[q + 0x18:q + 0x20]).upper()
            elif nome in ("MINSC", "CORAN") and b[0x270] == FAMILIAR:
                s[nome].append((bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800), nomes(b, *struct.unpack_from("<II", b, 0x2BC))))
    b, k = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes(), 8
    while k < len(b):
        t, = struct.unpack_from("<I", b, k)
        nome = cap.p.c.txt(b[k + 4:k + 4 + t]).upper()
        _, c = struct.unpack_from("<II", b, k + 4 + t)
        k += 12 + t
        if nome == CHEGA + ".ARE":
            a = zlib.decompress(b[k:k + c])
            s["chao"] = nomes(a, struct.unpack_from("<I", a, 0x78)[0], struct.unpack_from("<H", a, 0x76)[0])
        k += c
    return s


def presos(copia, quais):
    """os itens que o jogo nao deixa ninguem largar (marca 0x4 apagada), como o Boo: vao embora com o dono, de vaga ou convidado, e nunca caem no bau"""
    k = K(copia)
    return {i for i in quais if not struct.unpack_from("<I", k.pega(i, 0x3ED), 0x18)[0] & 4}


def comparar(antes, depois, preso=()):
    if len(antes["equipe"]) != 6 or [x[0] for x in antes["MINSC"]] != [False] or [x[0] for x in antes["CORAN"]] != [True] or not antes["MINSC"][0][1]:
        return [f"SEM PROVA: antes deviam ser 6, o Minsc vivo com itens e o Coran morto, convidados: {antes}"]
    if depois["equipe"].get(0) != CHEGA:
        return [f"SEM PROVA: a cena nao levou o protagonista a {CHEGA}: {depois['equipe']}"]
    ruim = []
    if set(depois["equipe"].values()) != {CHEGA} or len(depois["equipe"]) != 6:
        ruim.append(f"a equipe devia estar inteira em {CHEGA}: {depois['equipe']}")
    for q in ("MINSC", "CORAN"):
        if depois[q]:
            ruim.append(f"{q}: o jogo dispensa os recrutaveis do BG1 no palacio, e ele continua convidado")
    falta = Counter({i: n for i, n in (antes["MINSC"][0][1] - depois["chao"]).items() if i not in preso})
    if falta:
        ruim.append(f"coisas que o Minsc levava e nao estao no bau: {dict(falta)}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        ov = a.copia / "override"
        if not cap.convidados.serve(a.copia) or "uvConvAbreEscolha" not in (ov / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            print("SEM PROVA: a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
            return 2
        os.environ["UVABRIU_SO"] = str(cap.convidados.compilar())
        a.base, a.equipe = ida.BASE, ida.equipe()
        cap.fases = fases  # lua() e passos() da EET leem dali
        item, velho = ov / f"{cap.ITEM}.itm", {}
        try:
            if a.consertado:
                novo = cp.consertados(a.copia, CONSERTO, "convidados_palacio.tph")["bd0103.bcs"]
                alvo = next(x for x in ov.iterdir() if x.name.lower() == "bd0103.bcs")
                velho[alvo] = alvo.read_bytes()
                alvo.write_bytes(novo)
            item.write_bytes(next(x for x in ov.iterdir() if x.suffix.lower() == ".itm" and x.stat().st_size > 114).read_bytes())
            cap.p.jogar(a, cap.lua().replace(cap.p.PRONTO, FECHA + cap.p.PRONTO), cap.passos(), 5)
        finally:
            item.unlink(missing_ok=True)
            for x, b in velho.items():
                x.write_bytes(b)
    s = [cap.v.ultimo(a.destino / "partida" / n) for n in cap.PARADAS]
    if not all(s):
        print("SEM PROVA: a partida nao gravou os dois saves")
        return 2
    antes, depois = map(ler, s)
    preso = presos(a.copia, antes["MINSC"][0][1]) if antes["MINSC"] else set()
    print("vao com o dono, por nao se poderem largar:", *sorted(preso) or ["nenhum"])
    ruim = comparar(antes, depois, preso)
    print(*ruim or ["a equipe chega inteira, o jogo dispensa os dois recrutaveis e tudo o que o Minsc levava esta no bau do palacio"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
