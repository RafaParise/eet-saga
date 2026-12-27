#!/usr/bin/env python3
"""flecha_na_cor.py - P296: a flecha na corda com as cores da flecha que vai voar (pc-linux, 27/12/2026; leva seguinte a final)

O componente 1070 da EET desenha a flecha nos arcos (???BWSA, ???BSSA) com as faixas do proprio arco: couro (52 e 63, a haste) e metal (4 e 5, ponta e penas).
Aqui os MESMOS pontos passam para as faixas que o arco nao usa: haste na 17 (cor menor) e ponta e penas na 18 (cor maior). Quem da a cor e a flecha, pelo efeito 7 nos lugares 17 e 18.
As cores saem do projetil da flecha: no ar, pena e a faixa 18 e haste e a 20 (ARARROW); na flecha em chamas (SPFLMARR), as duas do fogo.
Uso: python3 flecha_na_cor.py JOGO SAIDA      le o jogo com o 1070; grava SAIDA/bam/*.BAM e SAIDA/cores.tph. Saida 0 = gerou; 1 = flecha sem cor (diz quais)
"""
import struct
import sys
from pathlib import Path

import numpy as np

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.append(str(EET))
import cobertura_bonecos as cb  # noqa: E402
import gerar_corpos as gc  # noqa: E402

PRO, FLECHA, VIROTE = 0x3FD, 5, 31
# numero de cor na faixa do arco -> na faixa da municao (mesmo tom); haste = couro 52..63, ponta e penas = metal 4..15
HASTE = {52: 16, 63: 27}
PONTA = {4: 28, 5: 29}


def quadro(q, limpo):
    """os pontos que so existem por causa da flecha vao para as faixas 17 e 18. q e limpo = (matriz, cx, cy): com flecha e de fabrica"""
    (a, ax, ay), (b, bx, by) = q, limpo
    fundo = np.zeros_like(a)
    for y, x in zip(*np.nonzero(b)):
        Y, X = y - by + ay, x - bx + ax
        if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1]:
            fundo[Y, X] = b[y, x]
    novo = a.copy()
    for de, para in {**HASTE, **PONTA}.items():
        novo[(a == de) & (fundo != a)] = para
    return novo, ax, ay


def arcos(j):
    out = {}
    for n in sorted(x[:-4] for x in j.k.ov if x.endswith(".BAM") and x[3:7] in ("BWSA", "BSSA") and len(x) in (11, 12)):
        if (n, cb.BAM) not in j.k.r:
            continue
        com, sem = gc.le_quadros(j.k.ov[n + ".BAM"].read_bytes()), gc.le_quadros(j.k.ler(n, cb.BAM))
        qs = [quadro(q, s) for q, s in zip(com[0], sem[0])]
        if any((q[0] != c[0]).any() for q, c in zip(qs, com[0])):
            out[n + ".BAM"] = gc.grava_bam(qs, com[1], com[2])
    return out


def projeteis(j):
    out = {}
    for x in (l.split() for l in j.k.ov["PROJECTL.IDS"].read_text("latin1").splitlines()):
        if len(x) > 1 and x[0][:1].isdigit():
            out.setdefault(int(x[0], 0) + 1, x[1].upper())
    return out


def cor_do_tiro(b):
    """(haste, pena) do .pro, ou None"""
    if not b or len(b) < 0x130:
        return None
    desenho, c = b[0x104:0x10C].rstrip(b"\\0").strip(b"\0").upper(), b[0x124:0x12B]
    if desenho in (b"ARARROW", b"BOLT") and c[2] and c[4]:
        return c[4], c[2]
    if desenho == b"SPFLMARR" and c[0] and c[1]:
        return c[1], c[0]
    return None


def cores(j, tipo=FLECHA):
    """{item: (haste, pena) ou None}"""
    ids, out = projeteis(j), {}
    for n in sorted(j.nomes(cb.ITM)):
        b = j.pega(n, cb.ITM)
        if len(b) < 0x72 or struct.unpack_from("<H", b, 0x1C)[0] != tipo:
            continue
        oa, na = struct.unpack_from("<IH", b, 0x64)
        tiros = {struct.unpack_from("<H", b, oa + 56 * i + 0x2A)[0] for i in range(na)}
        achou = None
        for t in sorted(tiros):
            nome = ids.get(t)
            p = j.k.ov.get(f"{nome}.PRO")
            achou = achou or cor_do_tiro(p.read_bytes() if p else j.k.ler(nome, PRO) if (nome, PRO) in j.k.r else None)
        out[n] = achou
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    j, saida = cb.Jogo(Path(argv[0]), EET), Path(argv[1])
    (saida / "bam").mkdir(parents=True, exist_ok=True)
    bams, cs = arcos(j), cores(j)
    for n, b in bams.items():
        (saida / "bam" / n).write_bytes(b)
    linhas = [f"  ~{n.lower()}~ => {h * 256 + p}" for n, c in cs.items() if c for h, p in [c]]
    (saida / "cores.tph").write_text("""// gerado por entregas-eet/flecha_na_cor.py: flecha => 256 * cor da haste + cor da pena, as do tiro dela
ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_flecha BEGIN
""" + "\n".join(linhas) + """
END
ACTION_PHP_EACH uv_flecha AS uv_i => uv_c BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_i%.itm~ BEGIN
    COPY_EXISTING ~%uv_i%.itm~ ~override~
      LPF DELETE_EFFECT INT_VAR check_headers = 0 match_opcode = 7 END
      LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 parameter1 = uv_c / 256 parameter2 = 17 END
      LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 parameter1 = uv_c MODULO 256 parameter2 = 18 END
    BUT_ONLY
  END
END
""")
    falta = [n for n, c in cs.items() if not c]
    print(len(bams), "arcos;", len(linhas), "flechas com cor; sem cor:", " ".join(falta) or "nenhuma")
    return int(bool(falta) or not bams)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
