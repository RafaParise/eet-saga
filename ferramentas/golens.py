#!/usr/bin/env python3
"""golens.py JOGO [--gerar] - P376 (componente 2640): todo golem de todos os jogos no passo do Monstrous Manual, e carne, pedra, areia, cerebro e neve com cor de corpo propria.

Sem opcao CONFERE o jogo instalado: 0 golem fora do passo do seu tipo sem motivo escrito. Saida 0 = certo; 1 = lista o que falta. ~5 s. So le.
--gerar escreve mods/univo_eet/lib/golens_lista.tph e mods/univo_eet/golens/*.bmp a partir do JOGO (de antes ou de depois do 2640: a regra olha nome e classe, nunca o corpo novo).
Conta: homem 12 no livro = 9 no jogo; o motor so le numero inteiro (4,5 anda como 4, medido por provar_passo.py em 30/12/2026). Barro 5,25 -> 5; pedra e ferro 4,5 -> 4, para o barro
seguir mais rapido que eles, como no livro. Fonte: Monstrous Manual e apendices, https://www.completecompendium.com/appendix/PAGINA/
"""
import argparse
import colorsys
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from provar_passo import corpo, passo  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent / "mods/univo_eet"
BARRO, FERRO, MINI = 0x7F07, 0x7F04, 0x7F40
# tipo: (corpo, ini de onde nasce ou None = o proprio, nome no animate.ids, movimento do livro, passo, pagina do livro)
TIPOS = {
    "barro": (BARRO, None, "GOLEM_CLAY", 7, 5, "golem2"),
    "barro menor": (MINI, None, "GOLEM_MINI", 7, 5, "golem2"),
    "ferro": (FERRO, None, "GOLEM_IRON", 6, 4, "golem1"),
    "carne": (0x7F63, BARRO, "UV_GOLEM_FLESH", 8, 6, "golem2"),
    "pedra": (0x7F64, BARRO, "UV_GOLEM_STONE", 6, 4, "golem1"),
    "areia": (0x7F65, BARRO, "UV_GOLEM_SAND", 6, 4, "goleath3"),
    "cerebro": (0x7F66, BARRO, "UV_GOLEM_BRAIN", 6, 4, "golebrai"),
    "colossal": (0x7F67, BARRO, "UV_GOLEM_JUGGERNAUT", 7.5, 6, "golem6"),  # 3 a 12, conforme embala: a media
    "colossal de ferro": (0x7F68, FERRO, "UV_GOLEM_JUGGERNAUT_IRON", 7.5, 6, "golem6"),
    "neve": (0x7F69, BARRO, "UV_GOLEM_SNOW", 9, 7, "golevsng"),  # era o ogrillon (0x7001, [monster_old]), que ignora o move_scale: com 4, 7, 8 e 9 anda igual (medido em 31/12)
    "magia": (0x7F6A, 0x7312, "UV_GOLEM_MAGIC", 18, 13, "golemagi"),
    "ossos": (0xEB30, 0xEB20, "UV_GOLEM_BONE", 12, 9, "golem3"),
}
# paleta: (matiz, saturacao, brilho) de cada corpo que usa o desenho do barro
CORES = {"carne": (0.03, 0.30, 1.18), "pedra": (0.60, 0.07, 1.05), "areia": (0.12, 0.50, 1.25), "cerebro": (0.93, 0.32, 1.10), "colossal": (0.60, 0.07, 0.80), "neve": (0.58, 0.12, 3.2)}
CLASSE = {182: "ferro", 183: "carne", 184: "pedra", 185: "barro"}
GOLEM = 144
NOMES = [(r"golem de barro menor", "barro menor"), (r"golem de carne|bdgolemf", "carne"), (r"golem de barro", "barro"), (r"golem de pedra", "pedra"), (r"golem de (ferro|adamantita)|golem mental", "ferro"),
         (r"golem de areia", "areia"), (r"golem de cérebro", "cerebro"), (r"golem de ossos", "ossos"), (r"golem de neve", "neve"), (r"golem de magia", "magia")]
IWD_FERRO = 0xE250  # o 2650 (mesmo corpo) o troca pelo 0x7F04; ate la, ele mesmo anda a 4
DESENHO_DE_GOLEM = {BARRO, FERRO, MINI, IWD_FERRO} | {c for c, *_ in TIPOS.values()}
SEM_FICHA = {  # nome na tela -> por que o passo fica como esta
    r"golem de (gelo|cristal)|campeão golem de gelo": "gelo e cristal nao tem ficha no livro: ficam com o passo do corpo do Icewind Dale (9)",
    r"golem de água": "elemental da agua com nome de golem: o corpo e o passo sao do elemental",
}
DE_GENTE = "constructo com corpo de gente, de armadura ou de outra criatura (estatua, monge, peca de xadrez, horror): nao e golem do livro"


def ficha(l, nome):
    d = l.ler(nome, "cre")
    if d[:8] != b"CRE V1.0":
        return None
    return {"corpo": struct.unpack_from("<I", d, 0x28)[0], "raca": d[0x272], "classe": d[0x273], "nome": (l.txt(struct.unpack_from("<i", d, 8)[0]) or "").lower()}


def tipo(f, res=""):
    """(tipo ou None, motivo ou None); (None, None) = nao e assunto daqui"""
    nome = f["nome"] or res
    for padrao, motivo in SEM_FICHA.items():
        if re.match(padrao, nome):
            return None, motivo
    for padrao, t in NOMES:
        if re.match(padrao, nome):
            if t == "barro menor" and f["corpo"] != MINI:
                t = "barro"
            return t, None
    golem = f["corpo"] in DESENHO_DE_GOLEM - {TIPOS["ossos"][0], TIPOS["neve"][0], TIPOS["magia"][0]}
    if re.match("golem colossal", nome):
        return "colossal de ferro" if f["classe"] == 182 else "colossal", None
    if golem:
        return CLASSE.get(f["classe"]) or ("ferro" if f["corpo"] in (FERRO, IWD_FERRO) else "barro"), None
    if f["raca"] == GOLEM or f["classe"] in CLASSE or "golem" in nome:
        return None, DE_GENTE
    return None, None


def todos(l):
    """[(recurso, ficha, tipo, motivo)] do que e golem ou parece"""
    out = []
    for n in sorted(l.nomes("cre")):
        if f := ficha(l, n):
            t, m = tipo(f, n)
            if t or m:
                out.append((n, f, t, m))
    return out


def faltas(l, gente):
    ruins = []
    for t, (num, _, _, livro, p, _) in TIPOS.items():
        ini = corpo(l, num)
        if not ini:
            ruins.append(f"{t}: o corpo 0x{num:04x} nao existe")
        elif passo(ini) != p:
            ruins.append(f"{t}: o corpo 0x{num:04x} anda a {passo(ini):g}, e o livro ({livro:g}) da {p}")
        if t in CORES:
            ruins += [f"{t}: falta a paleta {x}" for x in paletas(t) if not l.ler(x, "bmp") or ini and x not in ini.lower()]
            if ini and f"new_palette={paletas(t)[0]}" not in ini.lower():  # sem ela o motor ignora palette1 e palette2 (visto em partida, 30/12)
                ruins.append(f"{t}: o corpo 0x{num:04x} nao tem new_palette, e sai com a cor do barro")
    for n, f, t, _ in gente:
        if t and f["corpo"] != TIPOS[t][0] and not (t == "ferro" and f["corpo"] == IWD_FERRO and passo(corpo(l, IWD_FERRO)) == TIPOS[t][4]):
            ruins.append(f"{n} ({f['nome'] or 'sem nome'}): e de {t} e usa o corpo 0x{f['corpo']:04x}")
    return ruins


def paletas(t):
    num = TIPOS[t][0]
    return [f"uv{num:04x}g{g}" for g in (1, 2)]


def paleta_do_bam(l, bam):
    b = l.ler(bam, "bam")
    b = zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b
    p, = struct.unpack_from("<I", b, 0x10)
    return [tuple(b[p + 4 * i + k] for k in (2, 1, 0)) for i in range(256)]


def tingir(pal, matiz, saturacao, brilho):
    """a mesma luz em outra cor; 0 e transparente, 1 e a sombra, 2 e de servico: esses nao mudam"""
    out = list(pal[:3])
    for r, g, b in pal[3:]:
        luz = (0.30 * r + 0.59 * g + 0.11 * b) / 255
        h, s, v = matiz, saturacao * (1 - 0.35 * luz), min(1.0, luz * brilho)
        out.append(tuple(round(255 * x) for x in colorsys.hsv_to_rgb(h, s, v)))
    return out


def bmp(pal):
    """BMP de 1 ponto e 8 bits: so a paleta importa, como o mfieg1b.bmp do jogo"""
    cab = struct.pack("<2sIHHI", b"BM", 1082, 0, 0, 1078) + struct.pack("<IiiHHIIiiII", 40, 1, 1, 1, 8, 0, 0, 2835, 2835, 0, 0)
    return cab + b"".join(bytes((b, g, r, 0)) for r, g, b in pal) + bytes(4)


def lista_tph(gente):
    por = {}
    for n, f, t, _ in gente:
        if t and not re.match(r"uv[xyz]\d", n) and f["corpo"] != TIPOS[t][0] and not (t == "ferro" and f["corpo"] == IWD_FERRO):  # copia de ficha (bandos, emboscadas, descanso): o .tph a acha pelo nome
            por.setdefault(t, []).append(n)
    txt = "// gerado por ferramentas/golens.py JOGO --gerar; nao editar a mao. ficha => o corpo do tipo dela\nACTION_DEFINE_ASSOCIATIVE_ARRAY uv_golem_ficha BEGIN\n"
    for t in TIPOS:
        for i in range(0, len(por.get(t, [])), 8):
            txt += "  " + " ".join(f"~{n}~ => 0x{TIPOS[t][0]:04x}" for n in por[t][i:i + 8]) + f"  // {t}\n"
    return txt + "END\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--gerar", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    gente = todos(l)
    if a.gerar:
        (RAIZ / "golens").mkdir(exist_ok=True)
        for t, cor in CORES.items():
            for x, bam in zip(paletas(t), ("mglcg1", "mglcg2")):
                (RAIZ / "golens" / f"{x}.bmp").write_bytes(bmp(tingir(paleta_do_bam(l, bam), *cor)))
        (RAIZ / "lib/golens_lista.tph").write_text(lista_tph(gente), encoding="utf-8")
    motivos = {}
    for n, _, _, m in gente:
        if m:
            motivos.setdefault(m, []).append(n)
    com = [x for x in gente if x[2]]
    print(f"{len(gente)} fichas: {len(com)} golens, " + ", ".join(f"{sum(x[2] == t for x in com)} de {t}" for t in TIPOS if any(x[2] == t for x in com)))
    for m, ns in motivos.items():
        print(f"fora com motivo, {len(ns)}: {m}: {' '.join(ns)}")
    if a.gerar:
        return 0
    ruins = faltas(l, gente)
    print(*ruins, sep="\n")
    print(f"{len(ruins)} falta(s)")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
