#!/usr/bin/env python3
"""flecha_na_cor.py - P296: a flecha na corda com as cores da flecha que vai voar (pc-linux, 27/12/2026; leva seguinte a final)

O componente 1070 da EET desenha a flecha nos arcos (???BWSA, ???BSSA) com as faixas do proprio arco: couro (52 e 63, a haste) e metal (4 e 5, ponta e penas).
Aqui os MESMOS pontos passam para as faixas que o arco nao usa: haste na 17 (cor menor) e ponta e penas na 18 (cor maior). Quem da a cor e a flecha, pelo efeito 7 nos lugares 17 e 18.
As cores saem do projetil da flecha: no ar, pena e a faixa 18 e haste e a 20 (ARARROW); na flecha em chamas (SPFLMARR), as duas do fogo.
Uso: python3 flecha_na_cor.py JOGO SAIDA      le o jogo com o 1070; grava SAIDA/bam/*.BAM e SAIDA/cores.tph. Saida 0 = gerou; diz as que ficaram fora
"""
import re
import struct
import sys
from pathlib import Path

import numpy as np

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.append(str(EET))
import cobertura_bonecos as cb  # noqa: E402
import gerar_corpos as gc  # noqa: E402

PRO, FLECHA, VIROTE = 0x3FD, 5, 31
# numero de cor na faixa do arco -> na faixa da municao; haste = couro 52..63, ponta e penas = metal 4..15. Tons do meio: no mais claro quase toda cor vira branco (a AROW10 dourada saiu cinza, 27/12)
HASTE = {52: 20, 63: 25}
PONTA = {4: 31, 5: 33}
SIMPLES = {"IAROW01", "IBOLT01"}
# aljava e estojo sem fim mostram a flecha que dao, nao a cor da bolsa do icone
DADA = {"CDQBOW": "AROW02", "QUIVER01": "AROW02", "QUIVER03": "AROW11", "CDQXBOW": "BOLT02", "QUIVER02": "BOLT02", "QUIVER04": "BOLT06"}
ELEMENTO = {"F": 216, "G": 68, "A": 69, "E": 151}  # fogo, gelo, acido, eletricidade: as cores dos itens uvr* da EET (P300)
COMUNS = {2, 5, 6, 12, 16}  # os tiros que muita flecha divide: a cor deles e a da flecha comum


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


def virote(q):
    """o virote deitado na coronha da besta: do lado do arco para tras, um ponto de largura, so por cima de ponto que ja e da coronha. A silhueta nao muda"""
    m, cx, cy = q
    ys, xs = np.nonzero((m >= 52) & (m < 64))  # couro: a coronha
    ay, ax = np.nonzero((m >= 64) & (m < 76))  # armadura: o arco da besta
    if len(xs) < 6 or len(ax) < 3:
        return m, cx, cy
    p = np.stack([xs, ys], 1).astype(float)
    meio, arco = p.mean(0), np.array([ax.mean(), ay.mean()])
    eixo = np.linalg.svd(p - meio, full_matrices=False)[2][0]
    if (arco - meio) @ eixo < 0:
        eixo = -eixo
    ao_longo, fora = (p - meio) @ eixo, np.abs((p - meio) @ np.array([-eixo[1], eixo[0]]))
    frente, tras = ao_longo.max(), ao_longo.min()
    if frente - tras < 5:  # apontada para quem olha: nao ha coronha a vista
        return m, cx, cy
    novo = m.copy()
    na_linha = (fora <= .8) & (ao_longo >= frente - .65 * (frente - tras))
    for (x, y), d in zip(p[na_linha].astype(int), ao_longo[na_linha]):
        novo[y, x] = 31 if d > frente - 2 else 20  # a ponta na faixa 18, a haste na 17
    return novo, cx, cy


def bestas(j):
    """{arquivo: bytes}: a besta carregada ate a posicao do disparo (0 a 6 de 14; 0 a 4 de 12 nos corpos antigos); depois do tiro o virote nao esta mais la"""
    out = {}
    for n in sorted(x for x in j.nomes(cb.BAM) if re.fullmatch(r"W(?!P)\w\wCBSX|WP[LMS]CBSXE?", x)):  # corpos antigos do BG1 (WP*): um quadro carregado por direcao
        b = gc.le_quadros(j.pega(n, cb.BAM))
        antes = {i for c in b[1] for i in c[:len(c) // 2]} - {i for c in b[1] for i in c[len(c) // 2:]}
        qs = [virote(q) if i in antes else q for i, q in enumerate(b[0])]
        if any((x[0] != y[0]).any() for x, y in zip(qs, b[0])):
            out[n + ".BAM"] = gc.grava_bam(qs, b[1], b[2])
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
    desenho, c = b[0x104:0x10C].split(b"\0")[0].upper(), b[0x124:0x12B]
    if desenho in (b"ARARROW", b"BOLT") and c[2] and c[4]:
        return c[4], c[2]
    if desenho == b"SPFLMARR" and c[0] and c[1]:
        return c[1], c[0]
    return None


def tabela(j):
    """as 256 cores do jogo, 12 tons cada, em Lab"""
    import io  # noqa: PLC0415

    from PIL import Image  # noqa: PLC0415
    p = j.k.ov.get("RANGES12.BMP")
    return lab(np.array(Image.open(io.BytesIO(p.read_bytes() if p else j.k.ler("RANGES12", 1))).convert("RGB")))


def lab(c):
    c = np.asarray(c, float) / 255
    c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def do_icone(j, icone, tab):
    """(haste, pena) tiradas do desenho: a pena e a parte mais viva, a haste e o resto"""
    q, _, p, *_ = gc.le_quadros(j.pega(icone, cb.BAM))
    a = np.concatenate([x[0].ravel() for x in q])
    c = lab(np.frombuffer(p, np.uint8, 1024).reshape(256, 4)[a[a > 1]][:, 2::-1])
    c = c[c[:, 0] > 12]  # sem o contorno
    vivo = np.hypot(c[:, 1], c[:, 2])
    corte = np.percentile(vivo, 70)
    perto = lambda x: int((np.hypot(*(tab[:, 3:9, 1:].mean(1) - x[:, 1:].mean(0)).T) + .35 * abs(tab[:, 3:9, 0].mean(1) - x[:, 0].mean())).argmin())  # noqa: E731
    return perto(c[vivo <= corte]), perto(c[vivo >= corte])


def cores(j, tipo=FLECHA):
    """{item: (tiro de hoje, haste, pena, precisa de tiro novo)}; None = nao e flecha (pedra, raio, magia)"""
    ids, itens, de_icone, tab = projeteis(j), {}, {}, tabela(j)
    for n in sorted(j.nomes(cb.ITM)):
        b = j.pega(n, cb.ITM)
        if len(b) < 0x72 or struct.unpack_from("<H", b, 0x1C)[0] != tipo:
            continue
        oa, na = struct.unpack_from("<IH", b, 0x64)
        tiros = sorted({struct.unpack_from("<H", b, oa + 56 * i + 0x2A)[0] for i in range(na)})
        icone = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
        achou = None
        for t in tiros:
            nome = ids.get(t)
            p = j.k.ov.get(f"{nome}.PRO")
            if c := cor_do_tiro(p.read_bytes() if p else j.k.ler(nome, PRO) if (nome, PRO) in j.k.r else None):
                achou = t, *c
                break
        itens[n] = icone, achou
        if achou and achou[0] not in COMUNS and re.fullmatch(r"(AROW|BOLT)\d\d", n):
            de_icone.setdefault(icone, achou[1:])
    out = {}
    for n, (icone, achou) in itens.items():
        if not achou:
            out[n] = None
        elif achou[0] not in COMUNS or icone in SIMPLES or (icone, cb.BAM) not in j.k.r and f"{icone}.BAM" not in j.k.ov:
            out[n] = (*achou, False)
        else:
            out[n] = (achou[0], *(de_icone.get(icone) or do_icone(j, icone, tab)), True)
    for n, c in out.items():  # no icone eletrico a ponta sairia salmao, e no de gelo, oliva: a ponta e a cor do elemento
        if c and c[3] and (e := re.fullmatch(r"UVR[FV]\d([FGAE])", n)):
            out[n] = (*c[:2], ELEMENTO[e[1]], True)
    for n, flecha in DADA.items():
        if out.get(n) and out.get(flecha):
            out[n] = (out[n][0], *out[flecha][1:3], True)
    return out


def barram(j, tiros):
    """{tiro: [arquivo.ext]} de quem e imune (83) ou devolve (197) cada tiro; o efeito guarda o numero menos 1"""
    out = {t: set() for t in tiros}
    for num, e in ((cb.ITM, "itm"), (0x3EE, "spl")):
        for n in {n for n, t in j.k.r if t == num} | {n[:-4] for n in j.k.ov if n.endswith("." + e.upper())}:
            p = j.k.ov.get(f"{n}.{e.upper()}")
            b = p.read_bytes() if p else j.k.ler(n, num)
            for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48) if len(b) > 0x71 else ():
                op, v = struct.unpack_from("<H", b, o)[0], struct.unpack_from("<i", b, o + 8)[0] + 1
                if op in (83, 197) and v in out:
                    out[v].add(f"{n.lower()}.{e}")
    return {t: sorted(x) for t, x in out.items()}


def efeitos(j, tiros):
    """{tiro: {arquivo: [83, 197]}}: so os efeitos que o arquivo tem mesmo contra aquele tiro"""
    out = {t: {} for t in tiros}
    for t, quem in barram(j, tiros).items():
        for x in quem:
            nome, e = x.upper().split(".")
            p = j.k.ov.get(f"{nome}.{e}")
            b = p.read_bytes() if p else j.k.ler(nome, cb.ITM if e == "ITM" else 0x3EE)
            ops = {struct.unpack_from("<H", b, o)[0] for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48) if struct.unpack_from("<i", b, o + 8)[0] + 1 == t}
            out[t][x] = sorted(ops & {83, 197})
    return out


def herda(barra, novos):
    """o trecho do .tph em que quem barra (83) ou devolve (197) o tiro antigo faz o mesmo com o novo. Cada arquivo se abre uma vez so: abrir a cada tiro custava minutos. novos = {nome: tiro antigo}"""
    L = ["ACTION_IF NOT uv_ja BEGIN"]
    for x in sorted({x for l in barra.values() for x in l}):
        L += [f"  ACTION_IF FILE_EXISTS_IN_GAME ~{x}~ BEGIN", f"    COPY_EXISTING ~{x}~ ~override~"]
        L += [f"      LPF CLONE_EFFECT INT_VAR silent = 1 match_opcode = {op} match_parameter2 = {t - 1} parameter2 = uv_t_{nome} - 1 END" for nome, t in novos.items() if x in barra[t] for op in barra[t][x]]
        L += ["    BUT_ONLY", "  END"]
    return L + ["END"]


def componente(j):
    """(texto do .tph, {item: cores})"""
    cs = cores(j) | cores(j, VIROTE)
    ids, novos = projeteis(j), {}
    for c in cs.values():
        if c and c[3]:
            novos.setdefault(c[:3], f"uvt{len(novos):02d}")
    barra = efeitos(j, {c[0] for c in novos})
    L = ["// gerado por entregas-eet/flecha_na_cor.py: a cor de cada flecha e virote na arma (efeito 7, lugares 17 = haste e 18 = pena) e no ar", "MKDIR ~univo_tiro~", "OUTER_SET uv_ja = FILE_EXISTS_IN_GAME ~uvt00.pro~"]
    for (t, h, p), nome in novos.items():
        L += ["ACTION_IF NOT uv_ja BEGIN", f"  COPY_EXISTING ~{ids[t].lower()}.pro~ ~univo_tiro/{nome}.pro~", f"    WRITE_BYTE 0x126 {p}", f"    WRITE_BYTE 0x128 {h}",
              f"  ADD_PROJECTILE ~univo_tiro/{nome}.pro~", "END", f"OUTER_SET uv_t_{nome} = IDS_OF_SYMBOL(~projectl~ ~{nome}~) + 1"]
    L += herda(barra, {nome: c[0] for c, nome in novos.items()})
    for n, c in cs.items():
        if not c:
            continue
        L += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{n.lower()}.itm~ BEGIN", f"  COPY_EXISTING ~{n.lower()}.itm~ ~override~", "    LPF DELETE_EFFECT INT_VAR check_headers = 0 match_opcode = 7 END",
              *(f"    LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 parameter1 = {v} parameter2 = {onde} END" for v, onde in ((c[1], 17), (c[2], 18)))]
        if c[3]:
            L += ["    READ_LONG 0x64 uv_o READ_SHORT 0x68 uv_q", "    FOR (uv_k = 0; uv_k < uv_q; ++uv_k) BEGIN",
                  f"      PATCH_IF SHORT_AT (uv_o + 0x38 * uv_k + 0x2a) = {c[0]} BEGIN WRITE_SHORT (uv_o + 0x38 * uv_k + 0x2a) uv_t_{novos[c[:3]]} END", "    END"]
        L += ["  BUT_ONLY", "END"]
    return "\n".join(L) + "\n", cs


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    j, saida = cb.Jogo(Path(argv[0]), EET), Path(argv[1])
    (saida / "bam").mkdir(parents=True, exist_ok=True)
    bams, (texto, cs) = arcos(j) | bestas(j), componente(j)
    for n, b in bams.items():
        (saida / "bam" / n).write_bytes(b)
    (saida / "cores.tph").write_text(texto)
    falta = [n for n, c in cs.items() if not c]
    print(len(bams), "arcos e bestas;", sum(bool(c) for c in cs.values()), "flechas e virotes com cor,", len({c[:3] for c in cs.values() if c and c[3]}), "tiros novos; fora (pedra, raio, magia):", " ".join(falta) or "nenhuma")
    return int(not bams)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
