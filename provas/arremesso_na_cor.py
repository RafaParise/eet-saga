#!/usr/bin/env python3
"""arremesso_na_cor.py - P298: adaga, machado e lanca voam com a cor da arma que estava na mao (pc-linux, 27/12/2026)

De fabrica os tiros AXE, DAGGER e SPEAR tem uma cor so para todas as armas, e tres adagas (DAGG05, 12 e 16) voam com desenho de dardo.
Na mao: lamina no lugar 21 e cabo no 20 (efeito 7). No ar: machado lamina 0x124 e cabo 0x128; adaga lamina 0x129 e cabo 0x128; lanca ponta 0x124 e haste 0x128.
Cinco itens usam os tiros "em chamas" 29 (adaga) e 34 (dardo), sem nome no PROJECTL.IDS: em jogo nada aparece no ar. SEM_DESENHO diz o tiro com arquivo que entra no lugar. O 14 (besta), da mesma familia, aparece com fumaca e fica como esta.
Cada par de cores ganha um tiro proprio, copia do que a arma ja usava, com as mesmas imunidades (83) e devolucoes (197). Martelo (tiros PSHAMM do Thrown Hammers): o desenho tem paleta fixa, entao cada par de cores ganha um .bam repintado, com o nome do tiro. Os oito Z0HAMT ficam no martelos_do_norte.tph.
Dardo: nao aparece na mao; se o item tiver os lugares 21 e 20 (os do P300 nascem com eles), voa inteiro na cor do 21 (em jogo, com o cabo marrom, fogo e acido saiam iguais), tambem quando o tiro copiado tem desenho de virote (1DART02). Quem nao tem fica como esta.
Uso: python3 arremesso_na_cor.py JOGO SAIDA.tph      so le o jogo; os .bam dos martelos vao para a pasta bam ao lado do .tph. Saida 0 = gerou; diz o que ficou fora
"""
import struct
import sys
from pathlib import Path
from types import SimpleNamespace

import flecha_na_cor as f
import bam_foto
import gerar_aparencias as g

# desenho na mao: (desenho no ar, byte da lamina, byte do cabo)
VOO = {"AX": ("AXE", 0x124, 0x128), "HB": ("AXE", 0x124, 0x128), "DD": ("DAGGER", 0x129, 0x128), "SP": ("SPEAR", 0x124, 0x128), "dardo": ("DART", 0x124, 0x128)}
# martelo: ponto da paleta do PSHAMMA -> tom (0 = claro); os cinco desenhos tem os mesmos pontos
CABECA = {12: 9, 13: 8, 14: 7, 34: 6, 35: 6, 36: 5, 37: 5, 38: 4, 39: 3, 40: 2, 96: 1}
CABO = {32: 8, 72: 7, 78: 6, 88: 5, 95: 4, 151: 3, 154: 2, 156: 1}
NORTE = {f"Z0HAMT{n}" for n in ("01", "02", "03", "04", "05", "06", "08", "10")}
# tiro do motor sem desenho -> {arma: (.pro que serve de molde, desenho)}; 1DAGG12 = rastro de fogo do Dente de Fogo de fabrica
SEM_DESENHO = {29: {"Z0DAGG81": ("1DAGG12", "DAGGER"), "Z0DAGGPF": ("DAGGER", "DAGGER")}, 34: {n: ("1DAGG12", "DART") for n in ("UDART3A", "UDART5A", "Z0DART97")}}
NEUTRO = {29: ("DAGGER", "DAGGER"), 34: ("DART", "DART")}  # arma fora da lista e sem irma de mesmas cores
TROCA = {"DART"}  # desenho errado que se corrige junto; os outros (raio, acido) ficam


def pro(j, n):
    p = j.k.ov.get(f"{n}.PRO")
    return p.read_bytes() if p else j.k.ler(n, f.PRO) if n and (n, f.PRO) in j.k.r else b""


def cores(b):
    """{lugar: cor} do efeito 7 que vale com a arma na mao"""
    fx, (i, n) = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<HH", b, 0x6E)
    return {struct.unpack_from("<I", b, o + 8)[0]: struct.unpack_from("<I", b, o + 4)[0] for o in range(fx + 48 * i, fx + 48 * (i + n), 48) if struct.unpack_from("<H", b, o)[0] == 7}


def armas(j):
    """({item: (tiro, molde, desenho novo, ((byte, cor), ...))}, {item: motivo de ficar fora})"""
    ids, sim, fora, itens = f.projeteis(j), {}, {}, set(j.nomes(f.cb.ITM))
    for n in sorted(itens):
        b = j.pega(n, f.cb.ITM)
        if len(b) < 0x72 or n in NORTE:
            continue
        mao = "dardo" if struct.unpack_from("<H", b, 0x1C)[0] == 24 else b[0x22:0x24].decode("latin1").upper()
        if mao not in VOO and mao != "WH":
            continue
        oa, na = struct.unpack_from("<IH", b, 0x64)
        ts = sorted({struct.unpack_from("<H", b, oa + 56 * i + 0x2A)[0] for i in range(na) if b[oa + 56 * i] == 2})
        if not ts:
            continue
        c = cores(b)
        if ts[0] in SEM_DESENHO:  # a EET copia itens do Norte com outro nome (UVJ...): a copia segue o original de mesmas cores
            quem = SEM_DESENHO[ts[0]]
            molde, bam = quem.get(n) or next((q for m, q in quem.items() if m in itens and cores(j.pega(m, f.cb.ITM)) == c), NEUTRO[ts[0]])
            sim[n] = ts[0], molde, bam, ((VOO[mao][1], c[21]), (VOO[mao][2], c[20])) if mao == "DD" and {20, 21} <= set(c) else ()
            continue
        p = pro(j, ids.get(ts[0]))
        ve = p[0x104:0x10C].split(b"\0")[0].decode("latin1").upper()
        if mao == "WH":
            if len(ts) > 1 or not ve.startswith("PSHAMM") or not {20, 21} <= set(c):
                fora[n] = f"tiro {ts}, desenho {ve or 'do motor'}"
            else:
                sim[n] = ts[0], ids[ts[0]], "", ((21, c[21]), (20, c[20]))  # desenho vazio = .bam proprio
            continue
        if mao == "dardo" and not {20, 21} <= set(c):
            continue
        bam, lam, cabo = VOO[mao]
        if len(ts) > 1 or ve != bam and ve not in TROCA and (mao, ve) != ("dardo", "BOLT"):
            fora[n] = f"tiro {ts}, desenho {ve or 'do motor'}"
        elif not {20, 21} <= set(c):
            fora[n] = "sem cor na mao"
        elif not (ve == bam and p[lam] == c[21] and p[cabo] == c[21 if mao == "dardo" else 20]):
            sim[n] = ts[0], ids[ts[0]], bam, ((lam, c[21]), (cabo, c[21 if mao == "dardo" else 20]))  # a ponta do dardo so usa os tons quase brancos: a cor aparece no cabo
    return sim, fora


def martelo(j, cabeca, cabo):
    """o PSHAMMA com a paleta nas duas cores"""
    b = bytearray(bam_foto.abre(j.pega("PSHAMMA", f.cb.BAM)))
    p, tons = struct.unpack_from("<I", b, 0x10)[0], g.degrades(SimpleNamespace(k=j.k))
    for pontos, cor in ((CABECA, cabeca), (CABO, cabo)):
        for i, t in pontos.items():
            r, v, a = tons[cor][t]
            b[p + 4 * i:p + 4 * i + 4] = bytes((a, v, r, 0))
    return bytes(b)


def componente(j):
    """(texto do .tph, armas(j)[0], armas(j)[1], {nome do .bam: bytes})"""
    sim, fora = armas(j)
    novos = {}
    for c in sorted(set(sim.values())):
        novos[c] = f"uva{len(novos):02d}"
    barra = f.efeitos(j, {c[0] for c in novos})
    L = ["// gerado por entregas-eet/arremesso_na_cor.py: adaga, machado e lanca voam na cor da arma", "MKDIR ~univo_arremesso~", "OUTER_SET uv_ja = FILE_EXISTS_IN_GAME ~uva00.pro~"]
    bams = {}
    for (_, molde, bam, tinta), nome in novos.items():
        if not bam:
            bams[nome.upper() + ".BAM"] = martelo(j, tinta[0][1], tinta[1][1])
        L += ["ACTION_IF NOT uv_ja BEGIN", f"  COPY_EXISTING ~{molde.lower()}.pro~ ~univo_arremesso/{nome}.pro~", f"    WRITE_ASCIIE 0x104 ~{bam or nome}~ #8",
              *([f"    WRITE_BYTE {o:#x} {c}" for o, c in tinta] if bam else ["    WRITE_LONG 0x100 (THIS BAND (BNOT 1))", "    WRITE_ASCIIE 0x11c ~~ #8"]),
              f"  ADD_PROJECTILE ~univo_arremesso/{nome}.pro~", "END", f"OUTER_SET uv_t_{nome} = IDS_OF_SYMBOL(~projectl~ ~{nome}~) + 1"]
    L += f.herda(barra, {nome: c[0] for c, nome in novos.items()})
    for n, c in sorted(sim.items()):
        L += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{n.lower()}.itm~ BEGIN", f"  COPY_EXISTING ~{n.lower()}.itm~ ~override~", "    READ_LONG 0x64 uv_o READ_SHORT 0x68 uv_q", "    FOR (uv_k = 0; uv_k < uv_q; ++uv_k) BEGIN",
              f"      PATCH_IF BYTE_AT (uv_o + 0x38 * uv_k) = 2 && SHORT_AT (uv_o + 0x38 * uv_k + 0x2a) = {c[0]} BEGIN WRITE_SHORT (uv_o + 0x38 * uv_k + 0x2a) uv_t_{novos[c]} END", "    END", "  BUT_ONLY", "END"]
    return "\n".join(L) + "\n", sim, fora, bams


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(print(__doc__) or 2)
    texto, sim, fora, bams = componente(f.cb.Jogo(Path(sys.argv[1]), f.EET))
    Path(sys.argv[2]).write_text(texto)
    pasta = Path(sys.argv[2]).parent / "bam"
    pasta.mkdir(exist_ok=True)
    for n, b in bams.items():
        (pasta / n).write_bytes(b)
    print(len(sim), "armas,", texto.count("ADD_PROJECTILE"), "tiros novos; fora:", *(f"{n} ({m})" for n, m in fora.items()))
