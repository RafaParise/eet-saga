#!/usr/bin/env python3
"""pacotes_modelos.py - P104: os 16 corpos do Sentrizeal 1.6 e do Moinesse como opcao a mais na janela de aparencia (pc-linux, 26/12/2026)

Os arquivos dos pacotes sao de terceiros (o Sentrizeal so permite uso pessoal): moram em PASTA, fora de qualquer git, e nada daqui os copia para um projeto. Sem a pasta, avisa e nao acrescenta nada.
Nenhum corpo original e trocado: cada corpo ganha nome de arquivo (Y..B, Y..W) e numero livres. O .tp2 do Sentrizeal nao roda: ele troca os originais.
Sentrizeal: cada corpo desenha UM nivel de armadura; os outros tres sao copias do corpo do jogo. Quatro arquivos dele citam quadro que nao existe: valem os de consertados/.
Moinesse: os quatro niveis, com o andar inteiro no G1 (split_bams=0). Figura do inventario: a BAM do pacote, ou a PLT antiga convertida.

Para a EET: em gerar_aparencias.modelos(), antes do `novos = {`, a linha  pacotes_modelos.acrescentar(f, lista, inis, bams)
Uso: python3 pacotes_modelos.py JOGO      so confere: 16 corpos, numeros e nomes livres; saida 0 = tudo certo, 2 = falta a pasta
"""
import os
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

EET = Path(os.environ.get("EET_FERRAMENTAS") or Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")
if str(EET) not in sys.path:
    sys.path.append(str(EET))
import gerar_aparencias as g  # noqa: E402
import gerar_corpos as gc  # noqa: E402

PASTA = Path.home() / ".cache/entregas-pc-linux/pacotes-p104"
FIGURAS = Path.home() / "Jogos/_corpos-pacotes"  # as PLT convertidas; tambem fora do git
NUMERO, BAM, INI = 0x6180, 1000, 0x802
# (nome novo, nome na janela, raca, sexo 0 homem 1 mulher, corpo do jogo que empresta a ficha, corpo no pacote, nivel que muda ou 0 = os quatro)
CORPOS = [
    ("Y01B", "Elfa patrulheira, de capa e capuz", 1, 1, 0x6111, "CEFB", 2),
    ("Y02B", "Elfo patrulheiro, de capa e capuz", 1, 0, 0x6101, "CEMB", 2),
    ("Y03B", "Gladiadora humana", 0, 1, 0x6110, "CHFB", 2),
    ("Y04B", "Gladiador humano", 0, 0, 0x6100, "CHMB", 2),
    ("Y05B", "Mercenária humana", 0, 1, 0x6110, "CHFB", 3),
    ("Y06B", "Mercenário humano", 0, 0, 0x6100, "CHMB", 3),
    ("Y07W", "Maga elfa, arquimaga", 1, 1, 0x6211, "CEFW", 4),
    ("Y08W", "Mago elfo, arquimago", 1, 0, 0x6201, "CEMW", 4),
    ("Y09W", "Maga elfa de Moinesse", 1, 1, 0x6211, "elff_mage1/0a0e", 0),
    ("Y10W", "Maga humana de Moinesse", 0, 1, 0x6210, "hf_mage/0a0s", 0),
    ("Y11B", "Guerreira humana de cabelo longo", 0, 1, 0x6110, "hf_fighter/0a0r", 0),
    ("Y12B", "Clériga ou druida humana de saia aberta", 0, 1, 0x6010, "hf_cleric_druid4/0a0q", 0),
    ("Y13B", "Ladra humana de cabelo solto", 0, 1, 0x6310, "hf_thief/0a0t", 0),
    ("Y14B", "Bárbaro humano de Moinesse", 0, 0, 0x6100, "hm_barbarian/0a0a", 0),
    ("Y15B", "Ninja humano (arma de uma mão)", 0, 0, 0x6300, "hm_ninja/0a0b", 0),
    ("Y16B", "Vampiro humano", 0, 0, 0x6100, "hm_vampire/0a0c", 0),
]
# coluna da PLT -> faixa de cor do motor (0 metal, 1 menor, 2 maior, 3 pele, 4 couro, 5 armadura, 6 cabelo)
ESCURA = 128
FAIXA = {0: 3, 1: 6, 2: 0, 3: 5, 4: 2, 5: 1, 6: 4}


def plt_para_bam(b, molde):
    """a figura antiga do inventario (PLT, 128 x 160, de baixo para cima) como BAM de cor falsa; molde = uma figura do jogo, de onde vem a paleta"""
    if b[:4] != b"PLT ":
        raise ValueError("nao e PLT")
    w, h = struct.unpack_from("<II", b, 16)
    a = np.frombuffer(b, np.uint8, count=2 * w * h, offset=24).reshape(h, w, 2)[::-1]
    m, tom = np.zeros((h, w), np.uint8), a[..., 0].astype(int)
    vale = (a[..., 1] < 7) & (tom < 255)
    lo, hi = np.percentile(tom[vale], [5, 95])
    if hi < ESCURA:  # tudo no escuro (o ninja: 24 a 99 de 255): em 12 degraus o relevo sumia, e a figura virava silhueta (26/12)
        tom = np.clip(40 + (tom - lo) * 150 / max(1, hi - lo), 0, 254).astype(int)
    for col, faixa in FAIXA.items():
        aqui = (a[..., 1] == col) & vale
        m[aqui] = 4 + 12 * faixa + (255 - tom[aqui]) * 12 // 256
    quadros = []
    for y in (0, h // 2):  # como as do jogo: metade de cima e metade de baixo, cada uma com o canto dela contado do canto da metade (centro no meio saia deslocado: visto em 26/12)
        meia = m[y:y + h // 2]
        ys, xs = np.nonzero(meia)
        x0, y0 = xs.min(), ys.min()
        quadros.append((meia[y0:ys.max() + 1, x0:xs.max() + 1], -int(x0), -int(y0)))
    return gc.grava_bam(quadros, [[0, 0, 1, 1]], gc.le_quadros(molde)[2])


def paleta(b):
    """(o BAM aberto, onde comeca a paleta)"""
    b = zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b
    return b, struct.unpack_from("<I", b, 16)[0]


def cor_falsa(b, molde):
    """o BAM com as cores nos numeros que o motor pinta (os do molde); sem diferenca, devolve o mesmo. Dois casos no Moinesse (27/12):
    poucos tons tortos (o 83 no G1 da maga elfa 3 e 4): troca so a paleta;
    paleta renumerada por inteiro (a funda do vampiro, SS): a cor esta certa e o numero nao, e o motor a pintaria embaralhada: cada ponto vai ao numero da mesma cor"""
    (a, o), (m, q) = paleta(b), paleta(molde)
    certa = m[q + 16:q + 352]
    tortos = sum(a[o + 16 + k:o + 19 + k] != certa[k:k + 3] for k in range(0, 336, 4))
    if not tortos:
        return b
    if tortos <= 3:
        a = a[:o + 16] + certa + a[o + 352:]
        return b"BAMCV1  " + struct.pack("<I", len(a)) + zlib.compress(a, 9)
    quadros, ciclos, *_ = gc.le_quadros(b)
    dele, do_jogo = (np.frombuffer(x, np.uint8, 1024, y).reshape(256, 4)[:, :3].astype(int) for x, y in ((a, o), (m, q)))
    para = np.arange(256, dtype=np.uint8)  # 0 a 3 (fundo e sombra) ficam
    para[4:] = 4 + ((dele[4:, None] - do_jogo[None, 4:]) ** 2).sum(2).argmin(1)
    return gc.grava_bam([(para[f], cx, cy) for f, cx, cy in quadros], ciclos, m[q:q + 1024])


def pintada(b):
    """a figura tem fundo pintado? (a cor mais comum do primeiro quadro e uma das que o motor pinta, de 4 em diante)"""
    return any(np.bincount(m.ravel()).argmax() > 3 for m, _, _ in gc.le_quadros(b)[0][:1])


def do_pacote(chave, nivel):
    """{resto do nome, com o nivel na frente: caminho}, sem as figuras"""
    if nivel:
        raiz = [p for p in (PASTA / "Sentrizeal_AA_Pack/files").rglob("*") if p.suffix.lower() == ".bam"]
        achados = sorted((p for p in raiz if p.stem.upper().startswith(f"{chave}{nivel}")), key=lambda p: p.stem.upper() == p.stem)
        bons = {p.stem.upper()[4:]: p for p in (PASTA / "consertados").iterdir() if p.stem.upper().startswith(f"{chave}{nivel}")}
        return {p.stem.upper()[4:]: p for p in achados} | bons
    pasta, nome = chave.split("/")
    return {p.stem.upper()[4:]: p for p in (PASTA / "moinesse" / pasta).iterdir() if p.suffix.lower() == ".bam" and p.stem.lower().startswith(nome) and "inv" not in p.stem.lower()}


def acrescentar(f, lista, inis, bams):
    """poe os 16 corpos no fim da lista de gerar_aparencias.modelos(); devolve quantos entraram"""
    if not PASTA.is_dir():
        print(f"P104: falta {PASTA}; a janela fica sem os corpos do Sentrizeal e do Moinesse", file=sys.stderr)
        return 0
    todos = f.nomes()
    for i, (novo, nome, raca, sexo, base, chave, nivel) in enumerate(CORPOS):
        num, ini = NUMERO + i, f.ini(base)
        corpo, figura = g.valor(ini, "resref"), g.valor(ini, "resref_paperdoll")
        deles, molde = {}, f.pega(f"{corpo}1G1")
        if nivel:  # os outros niveis sao do jogo; o 4 do guerreiro e outro corpo (a placa)
            for n in "1234":
                de = corpo[:3] + (g.valor(ini, "resref_armor_specific") if n == "4" else corpo[3]) + n
                deles.update({n + x[5:]: ("k", x) for x in todos if x.startswith(de) and not x.endswith("INV")})
        for resto, p in do_pacote(chave, nivel).items():
            if (certo := cor_falsa(b := p.read_bytes(), molde)) is not b:
                FIGURAS.mkdir(parents=True, exist_ok=True)
                p = FIGURAS / f"{novo}{resto}.BAM"
                p.write_bytes(certo)
            f.corpos[novo + resto] = p
            deles[resto] = ("k", novo + resto)
        bams.update({novo + r: o for r, o in deles.items()})
        for n in "1234" if nivel else ():  # a letra do nome da figura segue a da armadura: sem copia com o nome novo ela some do inventario (visto em 26/12)
            bams[f"{novo}{n}INV"] = ("k", f"{figura}{n}INV")
        for n in "1234" if not nivel else ():
            pasta, curto = chave.split("/")
            bam, plt = (PASTA / "moinesse" / pasta / f"{curto}{n}inv.{x}" for x in ("bam", "plt"))
            if not bam.is_file() or pintada(bam.read_bytes()):
                FIGURAS.mkdir(parents=True, exist_ok=True)
                bam = FIGURAS / f"{novo}{n}INV.BAM"
                bam.write_bytes(plt_para_bam(plt.read_bytes(), f.pega(f"{figura}1INV")))
            f.corpos[f"{novo}{n}INV"], bams[f"{novo}{n}INV"] = bam, ("k", f"{novo}{n}INV")
        inis[num] = g.troca(ini, resref=novo, resref_paperdoll=novo, resref_armor_base=novo[3], resref_armor_specific=novo[3], split_bams=int(bool(nivel)))
        mostra = nivel or 1
        lista.append(dict(id=num, nome=nome, raca=raca, sexo=sexo + 1, figura=bams[f"{novo}{mostra}INV"], corpo=("k", f"{novo}{mostra}G1")))
    return len(CORPOS)


def main():
    f = g.Fonte(sys.argv[1])
    lista, inis, bams, falhas = [], {}, {}, []
    livres = f.nomes()
    if not acrescentar(f, lista, inis, bams):
        return 2
    falhas += [f"0x{n:04X} ja tem dono" for n in inis if (f"{n:04X}", INI) in f.k.r or f"{n:04X}.INI" in f.k.ov]
    falhas += [f"{n} ja existe no jogo" for n in bams if n in livres]
    for novo, nome, *_ in CORPOS:
        por = {n: sum(b.startswith(novo + n) for b in bams) for n in "1234"}
        print(novo, nome, por)
        falhas += [f"{novo}: nivel {n} sem corpo" for n in "1234" if f"{novo}{n}G1" not in bams or f"{novo}{n}INV" not in bams or por[n] < 15]
    print(*falhas or ["16 corpos, tudo livre"], sep="\n")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
