#!/usr/bin/env python3
"""editar_personagem.py - P47: edita um personagem num save do EET sem quebrar a ficha, sempre numa COPIA do save.

O EEKeeper quebra porque deixa trocar nivel, classe e efeitos na mao: o jogo tem outras tabelas que dependem deles. Aqui nao ha essas opcoes: da-se XP
e o proprio jogo sobe o nivel pela tela. Atributo e o BASE (o que itens e magias somam continua por cima). Tabela que cresce vai para o fim da ficha,
e a ficha para o fim do arquivo: nada que ja existia muda de lugar.
Uso: python3 ferramentas/editar_personagem.py SAVE                                   lista quem esta no save
     python3 ferramentas/editar_personagem.py SAVE --quem NOME [mudancas] [--jogo JOGO] [--aplicar DESTINO]
Mudancas: --atributo forca=18 (forca, forca100, inteligencia, sabedoria, destreza, constituicao, carisma; pode repetir) --xp N --vida N --ouro N
  --aprende SPWI304 --esquece SPWI304 --item POTN08[:5] (na mochila; pode repetir). Com --jogo confere se a magia e o item existem.
Sem --aplicar so mostra. Desfazer: apagar o DESTINO. Saida 0 = feito ou simulado; 2 = pedido errado.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402

ATRIBUTOS = {"forca": (0x238, 25), "forca100": (0x239, 100), "inteligencia": (0x23A, 25), "sabedoria": (0x23B, 25), "destreza": (0x23C, 25),
             "constituicao": (0x23D, 25), "carisma": (0x23E, 25)}
MOCHILA = range(21, 37)  # as 16 vagas de mochila na tabela de vagas da ficha
TIPOS = {"SPPR": 0, "SPWI": 1}


def gam_de(save):
    return next(f for f in Path(save).iterdir() if f.name.lower() == "baldur.gam")


def pessoas(g):
    """[(nome, posicao do registro no GAM, inicio da ficha, tamanho)] da equipe"""
    o, n = struct.unpack_from("<II", g, 0x20)
    out = []
    for p in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, p + 4)
        out.append((c.txt(g[p + 0xC0:p + 0xE0]) or c.txt(g[co + 0x280:co + 0x2A0]), p, co, ct))
    return out


def tabela(f, pos, tamanho, linhas):
    """a ficha com a tabela trocada por estas linhas, gravada no fim dela"""
    struct.pack_into("<II", f, pos, len(f), len(linhas))
    for x in linhas:
        assert len(x) == tamanho
        f += x
    return f


def linhas(f, pos, tamanho):
    o, n = struct.unpack_from("<II", f, pos)
    return [bytes(f[o + tamanho * i:o + tamanho * (i + 1)]) for i in range(n)]


def editar(ficha, atributos=(), xp=None, vida=None, aprende=(), esquece=(), itens=()):
    """a ficha editada (bytes). ValueError se o pedido nao cabe."""
    f = bytearray(ficha)
    for nome, valor in atributos:
        if nome not in ATRIBUTOS:
            raise ValueError(f"atributo {nome}: use {', '.join(ATRIBUTOS)}")
        pos, teto = ATRIBUTOS[nome]
        if not (0 if nome == "forca100" else 1) <= valor <= teto:
            raise ValueError(f"{nome} vai ate {teto}")
        f[pos] = valor
    if xp is not None:
        struct.pack_into("<I", f, 0x18, xp)
    if vida is not None:
        if not 1 <= vida <= 999:
            raise ValueError("vida de 1 a 999")
        struct.pack_into("<HH", f, 0x24, vida, vida)
    if aprende or esquece:
        sabe = linhas(f, 0x2A0, 12)
        fora = {x.upper() for x in esquece}
        if falta := fora - {c.txt(x[:8]).upper() for x in sabe}:
            raise ValueError(f"nao conhece: {', '.join(sorted(falta))}")
        sabe = [x for x in sabe if c.txt(x[:8]).upper() not in fora]
        for m in (x.upper() for x in aprende):
            if m[:4] not in TIPOS or not m[4:].isdigit():
                raise ValueError(f"{m}: so magia de mago (SPWI) ou de sacerdote (SPPR); poder de classe vem do nivel")
            if m not in {c.txt(x[:8]).upper() for x in sabe}:
                sabe.append(struct.pack("<8sHH", m.encode(), int(m[4]) - 1, TIPOS[m[:4]]))
        f = tabela(f, 0x2A0, 12, sabe)
    if itens:
        tem, vagas = linhas(f, 0x2BC, 20), struct.unpack_from("<I", f, 0x2B8)[0]
        livres = [v for v in MOCHILA if struct.unpack_from("<h", f, vagas + 2 * v)[0] < 0]
        if len(itens) > len(livres):
            raise ValueError(f"a mochila so tem {len(livres)} vaga(s)")
        for (nome, quantos), vaga in zip(itens, livres):
            struct.pack_into("<h", f, vagas + 2 * vaga, len(tem))
            tem.append(struct.pack("<8sH3HI", nome.upper().encode(), 0, quantos, 0, 0, 1))
        f = tabela(f, 0x2BC, 20, tem)
    return bytes(f)


def aplicar(gam, quem, ouro=None, **mudancas):
    """o GAM editado"""
    achados = [x for x in pessoas(gam) if x[0].lower() == quem.lower()]
    if len(achados) != 1:
        raise ValueError(f"'{quem}': {len(achados)} na equipe; ha {', '.join(x[0] for x in pessoas(gam))}")
    _, p, co, ct = achados[0]
    g = bytearray(gam)
    if ouro is not None:
        struct.pack_into("<I", g, 0x18, ouro)
    nova = editar(gam[co:co + ct], **mudancas)
    if len(nova) == ct:
        g[co:co + ct] = nova
    else:
        struct.pack_into("<II", g, p + 4, len(g), len(nova))
        g += nova
    return bytes(g)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("save", type=Path)
    ap.add_argument("--quem")
    ap.add_argument("--atributo", action="append", default=[], metavar="NOME=N")
    for n in ("xp", "vida", "ouro"):
        ap.add_argument("--" + n, type=int)
    for n in ("aprende", "esquece", "item"):
        ap.add_argument("--" + n, action="append", default=[])
    ap.add_argument("--jogo", type=Path)
    ap.add_argument("--aplicar", type=Path, metavar="DESTINO")
    a = ap.parse_args(argv)
    gam = gam_de(a.save).read_bytes()
    if not a.quem:
        for nome, _, co, ct in pessoas(gam):
            x = c.ler_cre(gam[co:co + ct])
            print(f"{nome}: XP {x['xp'] if 'xp' in x else struct.unpack_from('<I', gam, co + 0x18)[0]}, niveis {x['niveis']}, atributos {x['atributos']}")
        return 0
    try:
        atributos = [(k, int(v)) for k, v in (x.split("=") for x in a.atributo)]
        itens = [(x.split(":")[0], int((x.split(":") + ["1"])[1])) for x in a.item]
        if a.jogo:
            from lojas_itens import Leitor
            l = Leitor(a.jogo)
            falta = [x for x in a.aprende if x.lower() not in l.nomes("spl")] + [x for x, _ in itens if x.lower() not in l.nomes("itm")]
            if falta:
                raise ValueError(f"nao existe neste jogo: {', '.join(falta)}")
        novo = aplicar(gam, a.quem, a.ouro, atributos=atributos, xp=a.xp, vida=a.vida, aprende=a.aprende, esquece=a.esquece, itens=itens)
    except ValueError as e:
        print("pedido errado:", e)
        return 2
    antes, depois = (next(c.ler_cre(g[co:co + ct]) for n, _, co, ct in pessoas(g) if n.lower() == a.quem.lower()) for g in (gam, novo))
    print(*c.diferencas(antes, depois) or ["nada muda na ficha comparavel"], sep="\n")
    if a.aplicar:
        if a.aplicar.exists():
            print(f"{a.aplicar} ja existe: escolha outro destino")
            return 2
        shutil.copytree(a.save, a.aplicar)
        gam_de(a.aplicar).write_bytes(novo)
        print("gravado em", a.aplicar)
    else:
        print("simulacao: use --aplicar DESTINO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
