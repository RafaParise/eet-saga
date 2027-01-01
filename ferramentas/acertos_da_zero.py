#!/usr/bin/env python3
"""acertos_da_zero.py JOGO | montar COPIA PASTA - componente 2865 (01/01/2027): o que a montagem do zero mostrou errado e a leva 21 escondia. (so le o jogo)

1. Escultura de feitiço: a linha da dificuldade na splprot era um numero escrito a mao (225; na zero e 224), e a janela "O dobro da duração" oferecia magia que nao ganha
   nada com isso. O botao a mais sai e os seguintes voltam uma casa, arquivo por arquivo, como numa montagem certa. Entra antes do 2870, que junta feitico repetido.
2. Queimadura Solar e Fogo das Fadas das sub-racas: a descricao era um numero de texto fixo, que so valia com o mod Subrace por baixo.
3. Cadeia de Raios dos druidas (SPDR601: o Vingador do jogador e as fichas que o Stratagems sorteia): o dano passa a respeitar a resistencia a magia, como o da magia do mago (SPWI615).
   MUDA O ORIGINAL: nos tres jogos comprados ela ignora a resistencia. Fonte: Player's Handbook da 2a edicao, capitulo 9, Magic Resistance: vale contra magia dirigida a criatura, sem separar mago de druida.
`montar` escreve PASTA/lista.tph e os arquivos ja prontos. Jogo certo = lista vazia e nada muda. Saida 0 = certo; 1 = ha errado; 2 = nao deu para ler.
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import poderes_do_livro as pl  # noqa: E402

LETRAS = "abcdefghijklmnopqrstuvwxyz0123456789"
TITULO = {"srsnscoh": "Queimadura Solar", "srffire": "Fogo das Fadas"}


def casa(n):
    """a ordem do nome na janela: a..z, 0..9, aa, ab..."""
    s = n[6:]
    return LETRAS.index(s) if len(s) == 1 else 36 * (1 + LETRAS.index(s[0])) + LETRAS.index(s[1])


def na_casa(base, i):
    return base + (LETRAS[i] if i < 36 else LETRAS[i // 36 - 1] + LETRAS[i % 36])


def efeitos(b):
    return range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48) if len(b) >= 0x72 else ()


def nome(b, o):
    return bytes(b[o:o + 8]).split(b"\0")[0].decode("latin-1").lower()


def linhas(l, t):
    return [x.split()[1].lower() for x in (l.ler(t, "2da") or b"").decode("latin-1").splitlines()[3:] if len(x.split()) > 1]


def serve(l):
    """{estado da escultura: magias que tem o que mudar, nos sete circulos}"""
    out = {}
    for c in range(1, 8):
        for (_, f), estado in zip(pl.esculturas(c)(l), (pl.ESCULPE_DADO, pl.ESCULPE_TEMPO)):
            e = next(x for x in f(1)[0] if isinstance(x, pl.Escolha))
            out.setdefault(estado, set()).update(m.lstrip("@").lower() for m, _ in e.opcoes)
    return out


def a_mais(l, certas):
    """{janela: [botoes que oferecem magia sem o que mudar]}"""
    out = {}
    for t in sorted(x.lower() for x in l.nomes("2da") if re.fullmatch(r"uvmg0\d_[a-w]", x.lower())):
        for n in linhas(l, t):
            b = l.ler(n, "spl") or b""
            m = [(struct.unpack_from("<i", b, o + 8)[0], nome(b, o + 20)) for o in efeitos(b) if struct.unpack_from("<H", b, o)[0] == 328]
            if any(e in certas and x.startswith("spwi") and x not in certas[e] for e, x in m):
                out.setdefault(t, []).append(n)
    return out


def trocas(nomes, fora):
    """{nome de hoje: nome certo} dos que andam, e os nomes que ninguem mais usa. Cada um volta tantas casas quantos botoes sairam antes dele; buraco na fila (o 2750 tirou um repetido) continua buraco"""
    fora = sorted(map(casa, fora))
    ficam = {n: na_casa(n[:6], casa(n) - sum(f < casa(n) for f in fora)) for n in nomes if casa(n) not in fora}
    return {a: b for a, b in ficam.items() if a != b}, sorted(set(nomes) - set(ficam.values()))


def troca_texto(t, troca):
    return re.sub(r"(?i)(?<![A-Z0-9])((?:AP_|GA_)?)(UVMG0\d[A-Z0-9]{1,2})(?![A-Z0-9_])", lambda m: m[1] + troca.get(m[2].lower(), m[2]).upper(), t)


def troca_feitico(b, troca):
    b = bytearray(b)
    for o in efeitos(b):
        if (n := troca.get(nome(b, o + 20))):
            b[o + 20:o + 28] = n.upper().encode().ljust(8, b"\0")
    return bytes(b)


def janela(t, fora, troca):
    """a tabela sem os botoes a mais, com as linhas numeradas de novo"""
    ls = t.splitlines()
    corpo = [x.split() for x in ls[3:] if x.split()]
    corpo = [x for x in corpo if x[1].lower() not in fora]
    return "\r\n".join(ls[:3] + [" ".join([str(i), troca.get(x[1].lower(), x[1]).upper(), *x[2:]]) for i, x in enumerate(corpo)]) + "\r\n"


def arrumar(l, erradas):
    """({arquivo: conteudo novo}, [arquivos que saem])"""
    troca, sai, fora = {}, [], {n for ns in erradas.values() for n in ns}
    todos = [n.lower() for n in l.nomes("spl")]
    for base in sorted({t[:6] for t in erradas}):
        x, y = trocas([n for n in todos if re.fullmatch(base + r"[a-z0-9]{1,2}", n)], [n for n in fora if n.startswith(base)])
        troca |= x
        sai += y
    novos = {}
    for n in todos:
        if n in fora:
            continue
        b = l.ler(n, "spl")
        if (c := troca_feitico(b, troca)) != b or n in troca:
            novos[troca.get(n, n) + ".spl"] = c
    for n in (x.lower() for x in l.nomes("2da")):
        t = l.ler(n, "2da").decode("latin-1")
        c = janela(t, fora, troca) if n in erradas else troca_texto(t, troca)
        if c != t:
            novos[n + ".2da"] = c.encode("latin-1")
    return novos, [n + ".spl" for n in sai]


def de_hoje(jogo):
    """a funcao que leva o nome de antes do 2865 ao de hoje; sem ele, ou com a lista vazia, nada muda. Para quem guarda nome de antes (a lista do 2750, no classes_do_livro.py)"""
    log, feito = Path(jogo) / "WeiDU.log", Path(jogo) / "univo_eet/acertos_da_zero/andaram.json"
    fora = json.loads(feito.read_text()) if feito.exists() and " #2865 " in log.read_text(errors="replace") else []

    def novo(n):
        antes = sum(casa(f) < casa(n) for f in fora if f[:6] == n[:6]) if re.fullmatch(r"uvmg0\d[a-z0-9]{1,2}", n) else 0
        return na_casa(n[:6], casa(n) - antes) if antes else n
    return novo


def sem_descricao(l):
    """os dois feiticos de sub-raca cuja descricao nao e a deles"""
    return [n for n, t in TITULO.items() if (b := l.ler(n, "spl")) and t.lower() not in (l.txt(struct.unpack_from("<i", b, 0x50)[0]) or "").lower()[:40]]


def sem_resistencia(l):
    b = l.ler("spdr601", "spl") or b""
    return [o for o in efeitos(b) if struct.unpack_from("<H", b, o)[0] in (12, 324) and not b[o + 13] & 1]


def main(argv=None):
    from lojas_itens import Leitor
    a = argv if argv is not None else sys.argv[1:]
    montar = len(a) == 3 and a[0] == "montar"
    if len(a) != 1 and not montar:
        print(__doc__)
        return 2
    l = Leitor(Path(a[1 if montar else 0]))
    certas = serve(l)
    if not any(certas.values()):
        print("nenhuma magia de mago lida")
        return 2
    erradas, textos, raio = a_mais(l, certas), sem_descricao(l), sem_resistencia(l)
    if montar:
        pasta = Path(a[2])
        pasta.mkdir(parents=True, exist_ok=True)
        novos, sai = arrumar(l, erradas) if erradas else ({}, [])
        for n, b in novos.items():
            (pasta / n).write_bytes(b)
        (pasta / "andaram.json").write_text(json.dumps(sorted(n for ns in erradas.values() for n in ns)))
        linha = ["// gerado por ferramentas/acertos_da_zero.py montar: nao editar"] + [f"COPY ~univo_eet/acertos_da_zero/{n}~ ~override/{n}~" for n in sorted(novos)]
        linha += [f"DELETE ~override/{n}~" for n in sai] + [f"LAF uv_descricao_{n} END" for n in textos] + ["LAF uv_raio_do_druida END"] * bool(raio)
        (pasta / "lista.tph").write_text("\n".join(linha) + "\n")
        print(f"{len(novos)} arquivos da Escultura, {len(sai)} a menos; {len(textos)} descricao(oes); {len(raio)} efeitos da Cadeia de Raios")
        return 0
    print(*(f"{t}.2da: {n} oferece magia que nao muda" for t, ns in erradas.items() for n in ns), *(f"{n}.spl: a descricao e de outro" for n in textos),
          *(["spdr601.spl: o dano ignora a resistencia a magia"] if raio else []), f"{len(erradas) + len(textos) + bool(raio)} errado(s)", sep="\n")
    return int(bool(erradas or textos or raio))


if __name__ == "__main__":
    sys.exit(main())
