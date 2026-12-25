#!/usr/bin/env python3
"""Le o Icewind Dale 2 do Rafael (KEY, BIF, CHU, MOS, BAM, TLK) e desenha as telas dele em PNG, de referencia para a interface P83.

telas_iwd2.py listar                    telas (CHU), janelas e controles
telas_iwd2.py desenhar SAIDA [CHU ...]  um PNG por janela, mais INDICE.json com posicao, tamanho e arte de cada controle
telas_iwd2.py extrair SAIDA NOME.EXT .. MOS vira PNG; BAM vira um PNG por quadro; o resto sai como e

So le o jogo. A arte e comprada: a SAIDA tem de ficar fora do projeto (e recusada dentro dele).
"""
import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
JOGO = RAIZ / "Icewind Dale 2"
TIPOS = {"BMP": 1, "WAV": 4, "BAM": 0x3E8, "CHU": 0x3EA, "MOS": 0x3EC, "ITM": 0x3ED, "SPL": 0x3EE, "IDS": 0x3F0, "2DA": 0x3F4, "PVRZ": 0x404}
CONTROLES = {0: "botao", 2: "deslizante", 3: "edicao", 5: "texto", 6: "rotulo", 7: "rolagem"}


def nome(b):
    return b.split(b"\0")[0].decode("latin1").strip().upper()


def achar(raiz, relativo):
    """Caminho sem ligar para maiusculas; None se faltar."""
    p = Path(raiz)
    for parte in relativo.replace("\\", "/").strip("/").split("/"):
        if not p.is_dir():
            return None
        p = next((f for f in p.iterdir() if f.name.lower() == parte.lower()), None)
        if p is None:
            return None
    return p


def abrir_bif(d):
    if d[:8] != b"BIFCV1.0":
        return d
    total, = struct.unpack_from("<I", d, 8)
    p, partes = 12, []
    while p < len(d):
        _, n = struct.unpack_from("<II", d, p)
        partes.append(zlib.decompress(d[p + 8:p + 8 + n]))
        p += 8 + n
    r = b"".join(partes)
    if len(r) != total:
        raise ValueError(f"BIFC com {len(r)} bytes, esperado {total}")
    return r


def descomprimir(d):
    """BAMC e MOSC viram BAM e MOS."""
    return zlib.decompress(d[12:]) if d[:4] in (b"BAMC", b"MOSC") else d


class Jogo:
    def __init__(self, raiz=JOGO):
        self.raiz = Path(raiz)
        d = achar(self.raiz, "CHITIN.KEY").read_bytes()
        nb, nr, ob, ore = struct.unpack_from("<4I", d, 8)
        self.bifs = []
        for i in range(nb):
            _, o, n, _ = struct.unpack_from("<IIHH", d, ob + i * 12)
            self.bifs.append(d[o:o + n].split(b"\0")[0].decode("latin1"))
        self.recursos = {}
        for i in range(nr):
            r, t, loc = struct.unpack_from("<8sHI", d, ore + i * 14)
            self.recursos[(nome(r), t)] = loc
        ov = achar(self.raiz, "Override")
        self.override = {f.name.upper(): f for f in ov.iterdir()} if ov else {}
        self._bif, self._tlk = {}, None

    def nomes(self, ext):
        k = {n for n, t in self.recursos if t == TIPOS[ext]}
        return sorted(k | {n[:-4] for n in self.override if n.endswith("." + ext)})

    def ler(self, n, ext):
        n = n.upper()
        if f"{n}.{ext}" in self.override:
            return self.override[f"{n}.{ext}"].read_bytes()
        loc = self.recursos.get((n, TIPOS[ext]))
        if loc is None:
            return None
        b = loc >> 20
        if b not in self._bif:
            rel = self.bifs[b]
            f = next((x for x in (achar(self.raiz, p + rel) for p in ("", "CD2/")) if x), None)
            if f is None:
                raise FileNotFoundError(rel)
            d = abrir_bif(f.read_bytes())
            q, _, o = struct.unpack_from("<3I", d, 8)
            self._bif[b] = d, {e[0] & 0x3FFF: e[1:3] for e in (struct.unpack_from("<4I", d, o + i * 16) for i in range(q))}
        d, tab = self._bif[b]
        o, t = tab[loc & 0x3FFF]
        return d[o:o + t]

    def fala(self, ref):
        if self._tlk is None:
            self._tlk = achar(self.raiz, "dialog.tlk").read_bytes()
        d = self._tlk
        q, base = struct.unpack_from("<II", d, 10)
        if ref >= q:
            return ""
        o, t = struct.unpack_from("<II", d, 18 + ref * 26 + 18)
        return d[base + o:base + o + t].decode("cp1252", "replace")


def paleta(d, o, bam=False):
    """256 cores RGBA. Verde puro e transparente; no BAM a cor 0 tambem."""
    r = []
    for i in range(256):
        b, g, v, _ = d[o + i * 4:o + i * 4 + 4]
        r.append(bytes((v, g, b, 0 if (v, g, b) == (0, 255, 0) or (bam and i == 0) else 255)))
    return r


def mos(d):
    d = descomprimir(d)
    if d[:8] != b"MOS V1  ":
        raise ValueError("MOS desconhecido")
    w, h, c, l, bl, op = struct.unpack_from("<4H2I", d, 8)
    ot = op + c * l * 1024
    od = ot + c * l * 4
    im = Image.new("RGBA", (w, h))
    for i in range(c * l):
        x, y = i % c * bl, i // c * bl
        tw, th = min(bl, w - x), min(bl, h - y)
        p = paleta(d, op + i * 1024)
        o = od + struct.unpack_from("<I", d, ot + i * 4)[0]
        im.paste(Image.frombytes("RGBA", (tw, th), b"".join(p[v] for v in d[o:o + tw * th])), (x, y))
    return im


class Bam:
    def __init__(self, d):
        self.d = d = descomprimir(d)
        if d[:8] != b"BAM V1  ":
            raise ValueError("BAM desconhecido")
        nq, nc, self.rle, of, op, ol = struct.unpack_from("<HBB3I", d, 8)
        self.quadros = [struct.unpack_from("<HHhhI", d, of + i * 12) for i in range(nq)]
        self.ciclos = []
        for i in range(nc):
            n, p = struct.unpack_from("<HH", d, of + nq * 12 + i * 4)
            self.ciclos.append(list(struct.unpack_from(f"<{n}H", d, ol + p * 2)))
        self.pal = paleta(d, op, True)

    def quadro(self, i):
        w, h, _, _, o = self.quadros[i]
        t, cru, o = w * h, o >> 31, o & 0x7FFFFFFF
        if not t:
            return Image.new("RGBA", (1, 1))
        if cru:
            px = self.d[o:o + t]
        else:
            px = bytearray()
            while len(px) < t:
                v = self.d[o]
                o += 1
                if v == self.rle:
                    px += bytes([v]) * (self.d[o] + 1)
                    o += 1
                else:
                    px.append(v)
            px = px[:t]
        return Image.frombytes("RGBA", (w, h), b"".join(self.pal[v] for v in px))

    def do_ciclo(self, c, n):
        if c >= len(self.ciclos) or n >= len(self.ciclos[c]) or self.ciclos[c][n] >= len(self.quadros):
            return None
        return self.ciclos[c][n]


def chu(d):
    """[janela], cada uma com posicao, fundo e controles."""
    if d[:8] != b"CHUIV1  ":
        raise ValueError("CHU desconhecido")
    n, oc, oj = struct.unpack_from("<3I", d, 8)
    js = []
    for i in range(n):
        j, _, x, y, w, h, tem, q, m, pri, _ = struct.unpack_from("<8H8s2H", d, oj + i * 28)
        cs = []
        for k in range(pri, pri + q):
            o, _ = struct.unpack_from("<II", d, oc + k * 8)
            ident, cx, cy, cw, ch, t = struct.unpack_from("<I4HB", d, o)
            c = {"id": ident & 0xFFFF, "tipo": CONTROLES.get(t, f"tipo{t}"), "x": cx, "y": cy, "w": cw, "h": ch}
            o += 14
            if t == 0:
                b, ciclo, _, solto, _, preso, _, sel, _, des, _ = struct.unpack_from("<8s10B", d, o)
                c.update(bam=nome(b), ciclo=ciclo, solto=solto, preso=preso, selecionado=sel, desligado=des)
            elif t == 2:
                f, b, ciclo, solto, preso, kx, ky, passo, vezes = struct.unpack_from("<8s8s7H", d, o)
                c.update(mos=nome(f), bam=nome(b), ciclo=ciclo, solto=solto, preso=preso, kx=kx, ky=ky, passo=passo, vezes=vezes)
            elif t == 3:
                c["mos"] = nome(d[o:o + 8])
            elif t == 5:
                c["fontes"] = [nome(d[o:o + 8]), nome(d[o + 8:o + 16])]
            elif t == 6:
                ref, f, c1, c2, al = struct.unpack_from("<I8s2IH", d, o)
                c.update(ref=ref, fonte=nome(f), cor=c1, alinhar=al)
            elif t == 7:
                b, *q6, alvo = struct.unpack_from("<8s8H", d, o)
                c.update(bam=nome(b), ciclo=q6[0], quadros=q6[1:], alvo=alvo)
            cs.append(c)
        js.append({"id": j, "x": x, "y": y, "w": w, "h": h, "mos": nome(m) if tem else "", "controles": cs})
    return js


class Desenho:
    def __init__(self, jogo):
        self.jogo, self.bams, self.faltas = jogo, {}, set()

    def bam(self, n):
        if n not in self.bams:
            d = self.jogo.ler(n, "BAM") if n else None
            self.bams[n] = Bam(d) if d else None
            if n and not d:
                self.faltas.add(n + ".BAM")
        return self.bams[n]

    def mos(self, n):
        d = self.jogo.ler(n, "MOS") if n else None
        if n and not d:
            self.faltas.add(n + ".MOS")
        return mos(d) if d else None

    def por(self, im, b, ciclo, n, x, y):
        q = b.do_ciclo(ciclo, n) if b else None
        if q is not None:
            f = b.quadro(q)
            im.alpha_composite(f, (x, y)) if x < im.width and y < im.height else None

    def escrever(self, im, c, texto):
        b = self.bam(c["fonte"])
        if not b:
            return
        letras = []
        for v in texto.encode("cp1252", "replace"):
            q = b.do_ciclo(v - 1, 0) if v else None
            if q is not None:
                letras.append((b.quadro(q), b.quadros[q]))
        larg = sum(q[0] for _, q in letras)
        al = c["alinhar"]
        x = c["x"] + (0 if al & 8 else c["w"] - larg if al & 16 else (c["w"] - larg) // 2)
        base = c["y"] + (c["h"] + max((q[3] for _, q in letras), default=0)) // 2
        for f, q in letras:
            if 0 <= x < im.width:
                im.alpha_composite(f, (x, max(0, base - q[3])))
            x += q[0]

    def janela(self, j):
        im = Image.new("RGBA", (max(j["w"], 1), max(j["h"], 1)))
        f = self.mos(j["mos"])
        if f:
            im.alpha_composite(f.crop((0, 0, *im.size)))
        for c in j["controles"]:
            t = c["tipo"]
            if t == "botao":
                self.por(im, self.bam(c["bam"]), c["ciclo"], c["solto"], c["x"], c["y"])
            elif t == "deslizante":
                f = self.mos(c["mos"])
                if f and c["x"] < im.width and c["y"] < im.height:
                    im.alpha_composite(f, (c["x"], c["y"]))
                self.por(im, self.bam(c["bam"]), c["ciclo"], c["solto"], c["x"] + c["kx"], c["y"] + c["ky"])
            elif t == "rolagem":
                b = self.bam(c["bam"])
                self.por(im, b, c["ciclo"], c["quadros"][0], c["x"], c["y"])
                q = b.do_ciclo(c["ciclo"], c["quadros"][2]) if b else None
                if q is not None:
                    self.por(im, b, c["ciclo"], c["quadros"][2], c["x"], max(0, c["y"] + c["h"] - b.quadros[q][1]))
            elif t == "rotulo" and c["ref"] != 0xFFFFFFFF:
                c["texto"] = self.jogo.fala(c["ref"])
                self.escrever(im, c, c["texto"])
        return im


def fora_do_projeto(p):
    p = Path(p).expanduser().resolve()
    if p == RAIZ or RAIZ in p.parents:
        raise SystemExit("ERRO: arte comprada nao entra no projeto; escolha outra pasta")
    p.mkdir(parents=True, exist_ok=True)
    return p


def desenhar(jogo, saida, quais=()):
    saida, des, indice = fora_do_projeto(saida), Desenho(jogo), {}
    for n in [q.upper() for q in quais] or jogo.nomes("CHU"):
        d = jogo.ler(n, "CHU")
        if d is None:
            raise SystemExit(f"ERRO: {n}.CHU nao existe")
        try:
            indice[n] = chu(d)
        except struct.error:
            des.faltas.add(n + ".CHU (ilegivel)")
            continue
        for j in indice[n]:
            des.janela(j).save(saida / f"{n}-{j['id']:03d}.png")
    (saida / "INDICE.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
    return indice, sorted(des.faltas)


def extrair(jogo, saida, nomes):
    saida, faltas = fora_do_projeto(saida), 0
    for a in nomes:
        n, _, ext = a.upper().rpartition(".")
        d = jogo.ler(n, ext) if ext in TIPOS else None
        if d is None:
            print("FALTA", a)
            faltas += 1
        elif ext == "MOS":
            mos(d).save(saida / f"{n}.png")
        elif ext == "BAM":
            b = Bam(d)
            for i in range(len(b.quadros)):
                b.quadro(i).save(saida / f"{n}-{i:03d}.png")
        else:
            (saida / a.upper()).write_bytes(d)
    return faltas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--jogo", default=JOGO)
    s = p.add_subparsers(dest="acao", required=True)
    s.add_parser("listar")
    a = s.add_parser("desenhar")
    a.add_argument("saida")
    a.add_argument("chu", nargs="*")
    a = s.add_parser("extrair")
    a.add_argument("saida")
    a.add_argument("nomes", nargs="+")
    a = p.parse_args(argv)
    jogo = Jogo(a.jogo)
    if a.acao == "extrair":
        return 1 if extrair(jogo, a.saida, a.nomes) else 0
    if a.acao == "desenhar":
        ind, faltas = desenhar(jogo, a.saida, a.chu)
        print(f"{len(ind)} telas, {sum(map(len, ind.values()))} janelas em {a.saida}; arte que falta: {', '.join(faltas) or 'nenhuma'}")
        return 0
    for n in jogo.nomes("CHU"):
        try:
            js = chu(jogo.ler(n, "CHU"))
        except struct.error:
            print(n, "ILEGIVEL")
            continue
        print(n, " ".join(f"{j['id']}:{j['w']}x{j['h']}+{j['x']}+{j['y']}({j['mos'] or '-'},{len(j['controles'])})" for j in js))
    return 0


if __name__ == "__main__":
    sys.exit(main())
