#!/usr/bin/env python3
"""desarme.py - P275: compila a biblioteca do desarme (desarme/desarme.c) e monta a tabela das armadilhas que o componente 1800 instala.

Uso: python3 ferramentas/desarme.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/desarme.so; so recompila se o .c mudou)
     python3 ferramentas/desarme.py montar JOGO PASTA         a tabela e as duas magias (uvdesdar.spl da as tentativas, uvdesar.spl e a tentativa)
     python3 ferramentas/desarme.py tabela JOGO ARQUIVO       area, nome, m (mecanica) ou g (magica) e nivel de quem a lanca; so as que alguem pode desarmar
     python3 ferramentas/desarme.py conferir JOGO             saida 0 = a tabela instalada e a deste jogo e as falas existem; 1 = nao
A tabela muda se mudar a area ou o roteiro de uma armadilha: refazer a cada montagem.
"""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import armadilhas  # noqa: E402
import convidados  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

FONTE = Path(__file__).resolve().parent / "desarme" / "desarme.c"
SO = convidados.SO.with_name("desarme.so")
NOME = "uvarmad.txt"
TENTATIVAS, DURA = 5, 210  # numeros nossos: cinco por magia, pelo tempo em que a Achar Armadilhas do jogo fica revelando (35 vezes, de 6 em 6 segundos)
# o menor nivel de mago que lanca cada circulo (Player's Handbook, tabela 21); circulo 0 = efeito sem circulo
NIVEL = (1, 1, 3, 5, 7, 9, 12, 14, 16, 18)


def compilar(destino=SO):
    return convidados.compilar(destino, FONTE)


def nivel(l, magias):
    """o nivel de quem teria feito a armadilha: o da magia de maior circulo que ela lanca"""
    c = [struct.unpack_from("<I", d, 0x34)[0] for m in magias or () if len(d := l.ler(m, "spl")) > 0x38]
    return NIVEL[min(max(c, default=0), 9)]


def linhas(l, armas):
    """([linha], [nome repetido na mesma area com tipo diferente: fica fora, porque o motor nao diz qual e qual])"""
    por = collections.defaultdict(set)
    for x in armas:
        tipo = {"mecanica": "m", "magica": "g"}.get(x["classe"]) if x["desarmar"] < 100 else None
        por[x["area"].lower(), x["nome"].lower()].add((tipo, nivel(l, x["magias"]) if tipo == "g" else 1))
    boas, fora = [], []
    for (area, nome), v in sorted(por.items()):
        tipos = {t for t, _ in v}
        if tipos == {None}:
            continue
        if len(tipos) > 1 or not nome or "\t" in nome or len(nome) > 32:
            fora.append((area, nome))
            continue
        boas.append(f"{area}\t{nome}\t{tipos.pop()}\t{max(n for _, n in v)}")
    return boas, fora


def magia(efeitos, icone="", alvo=5, alcance=0, nivel_de=0):
    """SPL de uma habilidade so; efeitos = [(codigo, valor, modo, tempo, duracao, recurso)], sempre em quem lanca"""
    s = bytearray(0x72 + 0x28 + 0x30 * len(efeitos))
    s[0:8] = b"SPL V1  "
    struct.pack_into("<II", s, 8, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<H", s, 0x1C, 4)  # inata
    struct.pack_into("<I", s, 0x34, 1)
    s[0x3A:0x42] = icone.encode().ljust(8, b"\0")
    struct.pack_into("<II", s, 0x50, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IHI", s, 0x64, 0x72, 1, 0x9A)
    h = 0x72
    s[h], s[h + 2], s[h + 0xC] = 1, 4, alvo
    s[h + 4:h + 12] = icone.encode().ljust(8, b"\0")
    struct.pack_into("<HHH", s, h + 0xE, alcance, 1, 3 if alcance else 0)
    struct.pack_into("<HH", s, h + 0x1E, len(efeitos), 0)
    struct.pack_into("<H", s, h + 0x26, 1)
    for i, (op, valor, modo, tempo, dura, rec) in enumerate(efeitos):
        p = 0x9A + 0x30 * i
        struct.pack_into("<HBBiiBBIBB8s", s, p, op, 1, 0, valor, modo, tempo, 0, dura, 100, 0, rec.encode())
    return bytes(s)


def magias(icone):
    """{arquivo: bytes}. O 321 limpa a retirada marcada pela vez anterior; o 172 do fim tira o que sobrou quando a deteccao acaba"""
    tira = [(172, 0, 0, 1, 0, "UVDESAR")]
    dar = [(321, 0, 0, 1, 0, "UVDESDAR"), *tira, *[(171, 0, 0, 1, 0, "UVDESAR")] * TENTATIVAS, (172, 0, 0, 4, DURA, "UVDESAR")]
    return {"uvdesdar.spl": magia(dar), "uvdesar.spl": magia([(265, 0, 0, 1, 0, "UVDESARM")], icone, alvo=4, alcance=30)}


def main(a):
    if a[:1] == ["compilar"] and len(a) <= 2:
        so = compilar(*map(Path, a[1:]))
        print(so or "sem gcc")
        return int(so is None)
    if a[:1] in (["tabela"], ["montar"], ["conferir"]) and len(a) == (2 if a[0] == "conferir" else 3):
        l = Leitor(Path(a[1]))
        boas, fora = linhas(l, armadilhas.levantar(l))
        print(f"{len(boas)} armadilhas:", dict(collections.Counter(x.split("\t")[2] for x in boas)), "| nome repetido com tipo diferente, ficam fora:", fora)
        if a[0] != "conferir":
            alvo = Path(a[2]) / NOME if a[0] == "montar" else Path(a[2])
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text("\n".join(boas) + "\n", encoding="latin-1")
            for n, b in magias(res(l.ler("sppr205", "spl")[0x3A:0x42])).items() if a[0] == "montar" else ():
                (alvo.parent / n).write_bytes(b)
            return 0
        posto = l.over.get(NOME)
        # a frase que o 1800 poe no fim do texto: a magia e o pergaminho dela tem de dizer o mesmo (27/12/2026: o scrl1e ficou sem)
        fim = {n: l.txt(struct.unpack_from("<i", b, o)[0]).split("\n")[-1] for n, e, o in (("sppr205", "spl", 0x50), ("sppr205c", "itm", 0x54), ("spwi326", "spl", 0x50), ("scrl1e", "itm", 0x54)) if (b := l.ler(n, e))}
        t = posto.read_text(encoding="latin-1").splitlines() if posto else [""]
        falas = t[0].split("\t")
        ruim = [x for x, r in ((f"falta override/{NOME}", not posto), ("as armadilhas instaladas nao sao as deste jogo: refazer o 1800", t[1:] != boas),
                               ("o pergaminho nao diz o mesmo que a magia", fim.get("sppr205") != fim.get("sppr205c", fim.get("sppr205")) or fim.get("spwi326") != fim.get("scrl1e", fim.get("spwi326"))),
               ("falta uma das cinco falas", len(falas) != 6 or falas[0] != "falas" or not all(x.isdigit() and l.txt(int(x)) for x in falas[1:]))) if r]
        print(*(ruim or ["desarme: tabela e falas no lugar"]), sep="\n")
        return int(bool(ruim))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
