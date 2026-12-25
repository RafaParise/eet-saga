#!/usr/bin/env python3
"""pacote_de_modelos.py - P104: um pacote de modelos (pasta com BAMs) traz desenho que o jogo ainda não tem? (só lê, nunca instala)

Uso: python3 pacote_de_modelos.py PACOTE JOGO [--por LETRAS] [--originais] [--consertar SAIDA]
  --por N        junta os arquivos pelas N primeiras letras do nome (5 = corpo e nível; 4 = corpo)
  --consertar P  grava na pasta P (fora do jogo e do pacote) cópia dos arquivos quebrados com a citação trocada por quadro que existe
  --originais    compara com os arquivos de fábrica do jogo, sem o que os mods puseram no override
Por arquivo: igual (byte a byte), mesmo desenho (só paleta ou compressão mudam), outro desenho (o jogo tem o nome, com outro conteúdo),
novo (o jogo não tem o nome) ou ilegível. Também conta as direções que o jogo tem vazias e o pacote desenha (completa) e as que o jogo
desenha e o pacote deixa vazias (perde). Arquivo do motor EE nasce com direções vazias (G1 e irmãos se dividem): vazio sozinho não é defeito.
Quebrado: o arquivo cita quadro que não existe nele. Consertar antes de instalar, seja qual for o movimento.
Saída 0 = nada novo, instalar não muda nada; 1 = há desenho novo ou diferente; 2 = não deu para ler.
NÃO prova: que o desenho é bonito, nem que o motor o aceita. Isso é foto em jogo.
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

BAM = 1000


def quadros(b):
    """[[quadro de cada posição] de cada movimento]; quadro = (largura, altura, centro x, centro y, pontos) ou None se vazio
    (sem ponto pintado, ou de 1 ponto só, que é como o jogo marca a direção que não usa)"""
    import bam_foto
    b = bam_foto.abre(b)
    if b[:4] != b"BAM " or b[4:8] != b"V1  ":
        raise ValueError("não é BAM V1")
    inicio, ja, out = struct.unpack_from("<I", b, 12)[0], {}, []
    n = struct.unpack_from("<H", b, 8)[0]
    for ciclo in bam_foto.ciclos(b):
        linha = []
        for q in ciclo:
            if q >= n:
                linha.append(None)
                continue
            if q not in ja:
                (w, h), px, _ = bam_foto.cru(b, q)
                ja[q] = (w, h, *struct.unpack_from("<hh", b, inicio + 12 * q + 4), px) if w * h > 1 and any(px) else None
            linha.append(ja[q])
        out.append(linha)
    return out


def quebrados(b):
    """[(movimento, posições)] que citam quadro inexistente; 0xFFFF não conta, é o vazio legítimo"""
    import bam_foto
    b = bam_foto.abre(b)
    n = struct.unpack_from("<H", b, 8)[0]
    conta = ((i, sum(q >= n and q != 0xFFFF for q in c)) for i, c in enumerate(bam_foto.ciclos(b)))
    return [(i, m) for i, m in conta if m]


def conserta(b):
    """o mesmo BAM com cada citação de quadro inexistente trocada pelo último quadro bom do movimento (ou o 0)"""
    import bam_foto
    b = bytearray(bam_foto.abre(b))
    nf, nc, _, of, _, ol = struct.unpack_from("<HBBIII", b, 8)
    for i in range(nc):
        n, ini = struct.unpack_from("<HH", b, of + 12 * nf + 4 * i)
        bom = 0
        for j in range(ol + 2 * ini, ol + 2 * (ini + n), 2):
            q = struct.unpack_from("<H", b, j)[0]
            if q < nf:
                bom = q
            elif q != 0xFFFF:
                struct.pack_into("<H", b, j, bom)
    return bytes(b)


def compara(novo, velho):
    """(situação, direções que o pacote completa, direções que ele perde)"""
    if velho is not None and novo == velho:
        return "igual", 0, 0
    a = quadros(novo)
    if velho is None:
        return "novo", 0, 0
    try:
        b = quadros(velho)
    except (ValueError, struct.error, IndexError):
        return "outro desenho", 0, 0
    tem_a, tem_b = [any(c) for c in a], [any(c) for c in b]
    tem_a += [False] * (len(b) - len(a))
    tem_b += [False] * (len(a) - len(b))
    return ("mesmo desenho" if a == b else "outro desenho",
            sum(x and not y for x, y in zip(tem_a, tem_b)), sum(y and not x for x, y in zip(tem_a, tem_b)))


def varre(pacote, pega, letras=5):
    """{grupo: Counter de situações}, com as direções que o pacote 'completa' e 'perde' somadas"""
    grupos = collections.defaultdict(collections.Counter)
    for p in sorted(x for x in Path(pacote).rglob("*") if x.suffix.lower() == ".bam"):
        nome = p.stem.upper()
        try:
            b = p.read_bytes()
            sit, completa, perde = compara(b, pega(nome))
            if sit != "igual" and quebrados(b):
                grupos[nome[:letras]]["quebrado"] += 1
        except (ValueError, struct.error, IndexError):
            sit, completa, perde = "ilegível", 0, 0
        grupos[nome[:letras]][sit] += 1
        for chave, n in (("completa", completa), ("perde", perde)):
            if n:
                grupos[nome[:letras]][chave] += n
    return grupos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pacote", type=Path)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--por", type=int, default=5)
    ap.add_argument("--originais", action="store_true")
    ap.add_argument("--consertar", type=Path)
    o = ap.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import chave_jogo
    if not o.pacote.is_dir() or not (o.jogo / "chitin.key").is_file():
        print("não achei a pasta do pacote ou o chitin.key do jogo", file=sys.stderr)
        return 2
    if o.consertar:
        saida = o.consertar.resolve()
        if any(saida.is_relative_to(x.resolve()) for x in (o.jogo, o.pacote)):
            print("--consertar: a saída não pode ficar dentro do jogo nem do pacote", file=sys.stderr)
            return 2
        saida.mkdir(parents=True, exist_ok=True)
        for p in sorted(x for x in o.pacote.rglob("*") if x.suffix.lower() == ".bam"):
            b = p.read_bytes()
            if b[:3] == b"BAM" and quebrados(b):
                (saida / f"{p.stem.upper()}.BAM").write_bytes(conserta(b))
                print("consertado:", p.stem.upper())
    k = chave_jogo.K(o.jogo)

    def pega(nome):
        try:
            return k.ler(nome, BAM) if o.originais else k.pega(nome, BAM)
        except KeyError:
            return None
    grupos = varre(o.pacote, pega, o.por)
    if not grupos:
        print("nenhum BAM no pacote", file=sys.stderr)
        return 2
    total = collections.Counter()
    for g, c in sorted(grupos.items()):
        total.update(c)
        if set(c) != {"igual"}:
            print(f"{g}: " + ", ".join(f"{s} {n}" for s, n in c.items()))
    print("TOTAL: " + ", ".join(f"{s} {n}" for s, n in total.most_common()))
    if total["ilegível"]:
        return 2
    return int(bool(total["novo"] or total["outro desenho"]))


if __name__ == "__main__":
    sys.exit(main())
