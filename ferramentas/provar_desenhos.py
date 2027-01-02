#!/usr/bin/env python3
"""provar_desenhos.py - P344, em partida, numa COPIA com o 2340 instalado: cada desenho novo (em quem recebe e no projetil) em foto, com o de antes em cima e o de depois embaixo.

Escolhe uma magia por desenho e uma por projetil trocado; o "antes" vem da copia de seguranca do WeiDU. As magias da prova so levam os efeitos de desenho: ninguem morre nem muda de estado.
Quatro magias por lote: em cada coluna, um conjurador neutro lanca em um alvo ao lado, em cima a de antes, embaixo a de depois. Tres fotos por lote. Tudo sai da override no fim.
O que fica no chao (nuvem, teia, tempestade: de 27 s a meia hora) vai para o fim, uma por lote e com uma repeticao so, a de antes na esquerda em cima e a de depois na direita embaixo: antes disso tapava os lotes seguintes, e 20 das 33 linhas saiam ilegiveis com saida 0 (02/01/2027).
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_desenhos.py COPIA DESTINO [--parte 1/2]      ~2 min por parte
"""
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenhos_do_iwd as g  # noqa: E402
import lugar_aberto as la  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_resistencias as q  # noqa: E402
from enxuga import sairam  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
COLUNAS, LINHAS, LADO = (-390, -180, 30, 240), (-120, 120), 100
MOMENTOS = (0.25, 0.45, 0.6)  # espera antes de cada foto
MOMENTOS_CHAO = (0.6, 1.2, 1.5)  # a nuvem demora a abrir
VEZES = 0x216  # quantas vezes o projetil de area repete
LETRA = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf"  # a de fabrica do PIL nao tem acento


def so_desenho(d):
    """a magia com a ultima habilidade so, instantanea, sem salvaguarda e so com os efeitos de desenho curto"""
    cab, hs, _, efs = g.ler(d, 40)
    h, e = bytearray(hs[-1]), [bytearray(x) for x in efs[-1] if g.clarao(x)]
    h[0x0C], h[0x0E:0x10] = 1, struct.pack("<H", 40)
    struct.pack_into("<HH", h, 0x10, 1, 0)  # nivel 1, tempo 0
    for x in e:
        x[13], x[18:20] = 0, b"\x64\x00"
        x[36:44] = bytes(8)
    cab = bytearray(cab)
    cab[0x18:0x1C] = bytes(4)
    struct.pack_into("<I", cab, 0x34, 9)
    return g.escrever(cab, [bytes(h)], [], [[bytes(x) for x in e]])


def valendo(l, velhos, saiu):
    """velhos sem as magias que o 2750 e o 2870 juntaram com uma igual (02/01/2027: 31 na zero, e a prova caia ao abrir a primeira); a que sumiu sem eles para a prova"""
    fora = {n for n in velhos if not l.ler(n, "spl")}
    if perdidas := sorted(fora - saiu):
        sys.exit(f"magia do 2340 que sumiu do jogo sem componente que a tire: {' '.join(perdidas)}")
    return {n: d for n, d in velhos.items() if n not in fora}


def projetil(na, d):
    """o nome do projetil da ultima habilidade da magia"""
    hs = g.ler(d, 40)[1]
    return na.get(g.campo(hs[-1], "<H", 0x26) - 1, "") if hs else ""


def fica(pro):
    """o projetil de area que repete: continua no chao depois de chegar"""
    return len(pro) >= 0x300 and pro[VEZES] > 1


def uma_vez(pro):
    return pro[:VEZES] + b"\x01" + pro[VEZES + 1:]


def lotes(quantas, chao):
    """[[indice das magias]]: de quatro em quatro as que somem, e no fim, sozinha, cada uma que fica no chao"""
    soltas = [k for k in range(quantas) if k not in chao]
    return [soltas[i:i + 4] for i in range(0, len(soltas), 4)] + [[k] for k in sorted(chao)]


def lances(lote, chao):
    """[(coluna, linha, "a" ou "d", magia)]: quem lanca o que"""
    if lote[0] in chao:
        return [(0, 0, "a", lote[0]), (len(COLUNAS) - 1, 1, "d", lote[0])]
    return [(c, r, z, k) for c, k in enumerate(lote) for r, z in enumerate("ad")]


def escolher(l, velhos):
    """[(magia, rotulo)]: a primeira de cada desenho novo e de cada projetil novo"""
    na, vistos, out = g.numeros(l), set(), []
    for n in sorted(velhos, key=lambda n: (not g.LIVRO.fullmatch(n), n)):
        d = l.ler(n, "spl")
        (_, ha, _, ea), (_, hd, _, ed) = g.ler(velhos[n], 40), g.ler(d, 40)
        if not hd:
            continue
        novos = {g.recurso(e) for e in ed[-1] if g.clarao(e) and g.campo(e, "<H", 0) == 215} - {g.recurso(e) for e in ea[-1]}
        pro = na.get(g.campo(hd[-1], "<H", 0x26) - 1, "")
        if pro.startswith("uvpr"):
            novos.add(pro)
        if novos - vistos:
            vistos |= novos
            out.append((n, f"{n} {g.dm.titulo(l, n)[:22]}: {' '.join(sorted(novos))}"))
    return out


def main():
    copia, destino = Path(sys.argv[1]), Path(sys.argv[2])
    if not copia.name.startswith("_prova-"):
        sys.exit("so numa copia _prova-*")
    l = Leitor(copia)
    if not la.conferir(l):
        sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
    guarda = copia / "univo_eet/backup/2340"
    velhos = {x.stem.lower(): x.read_bytes() for x in guarda.iterdir() if x.suffix.lower() == ".spl"} if guarda.is_dir() else {}
    if not velhos:
        sys.exit("a copia nao tem o 2340 (ou o WeiDU nao guardou as magias)")
    velhos = valendo(l, velhos, {n.lower() for n in sairam(copia)})
    lista = escolher(l, velhos)
    print(len(lista), "magias para", len(velhos), "trocadas")
    if "--parte" in sys.argv:
        k, de = map(int, sys.argv[sys.argv.index("--parte") + 1].split("/"))
        lista = lista[k - 1::de]
    molde = q.mm.alvo(q.mm.gm.Leitor(copia), "a")
    novos, cria = {}, []
    for c, x in enumerate(COLUNAS):
        for r, y in enumerate(LINHAS):
            for quem, dx in (("c", 0), ("a", LADO)):
                nome = f"uvd{quem}{c}{r}"
                novos[f"{nome}.cre"] = q.bicho(molde, nome)
                cria.append(E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{nome}",Player1,[{x + dx}.{y}]))'))
    for k, (n, _) in enumerate(lista):
        novos[f"uvda{k:03}.spl"], novos[f"uvdd{k:03}.spl"] = so_desenho(velhos[n]), so_desenho(l.ler(n, "spl"))
    fases, passos = la.fases(" ".join(cria[:8])) + [(2500, " ".join(cria[8:]))], la.VAZIA + " log:UVREF.fase.5[.] espera:2 foto:gente"
    na, chao, postos = g.numeros(l), set(), {}
    for k, (n, _) in enumerate(lista):
        for d in (velhos[n], l.ler(n, "spl")):
            pro = projetil(na, d)
            if fica(b := (l.ler(pro, "pro") if pro else None) or b""):
                chao.add(k)
                postos[copia / "override" / f"{pro}.pro"] = uma_vez(b)
    todos = lotes(len(lista), chao)
    for i, lote in enumerate(todos):
        so = lote[0] in chao
        fases.append((9000 if so else 3300, " ".join(E(f'ActionOverride("uvdc{c}{r}",ForceSpellRES("uvd{z}{k:03}","uvda{c}{r}"))') for c, r, z, k in lances(lote, chao))))
        passos += f" log:UVREF.fase.{len(fases)}[.]" + "".join(f" espera:{t} foto:d{i:03}{z}" for t, z in zip(MOMENTOS_CHAO if so else MOMENTOS, "abc"))
    fases.append((500, ""))
    if sobra := [n for n in novos if (copia / "override" / n).exists()]:
        sys.exit(f"ja existem na copia: {sobra[:5]}")
    try:
        for n, d in novos.items():
            (copia / "override" / n).write_bytes(d)
        saida = p.rodar(copia, destino, {"desenhos": fases}, {"desenhos": passos.strip()}, postos=postos)
    finally:
        for n in novos:
            (copia / "override" / n).unlink(missing_ok=True)
    ruim = [x for a in saida["desenhos"] for x in a if "nao veio" in x or "rror" in x]
    print(*ruim, sep="\n")
    faltam, tiras, letra = [], [], ImageFont.truetype(LETRA, 9) if Path(LETRA).exists() else None
    for i, lote in enumerate(todos):
        for z in "abc":
            if not (f := next(iter(destino.rglob(f"d{i:03}{z}*.png")), None)):
                faltam.append(f"d{i:03}{z}")
                continue
            im = Image.open(f).convert("RGB")
            w, h = im.size
            im = im.crop((max(0, w // 2 - 560), max(0, h // 2 - 280), min(w, w // 2 + 560), min(h, h // 2 + 280))).resize((560, 280))
            t = ImageDraw.Draw(im)
            for c, k in enumerate(lote):
                t.text((4, 2 + 10 * c), lista[k][1] + (" (no chao: antes a esquerda em cima, depois a direita embaixo)" if k in chao else ""), fill=(255, 255, 0), font=letra)
            tiras.append((i, "abc".index(z), im))
    linhas = sorted({i for i, _, _ in tiras})
    for parte in range(0, len(linhas), 5):
        estas = linhas[parte:parte + 5]
        W = Image.new("RGB", (1680, 280 * len(estas)))
        for i, z, im in tiras:
            if i in estas:
                W.paste(im, (560 * z, 280 * estas.index(i)))
        W.save(destino / f"folha{parte // 5}.png")
    print("faltam fotos:", faltam)
    return int(bool(ruim or faltam))


if __name__ == "__main__":
    sys.exit(main())
