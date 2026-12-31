#!/usr/bin/env python3
"""brilho_das_magias.py - P343, componente 2320: em cada magia com brilho de escola, o elemento dela por cima ao conjurar (docs/ANIMACOES-DAS-MAGIAS.md).

montar JOGO PASTA   gera os desenhos (.bam), os projeteis (.pro) e brilho.tph com as magias que o jogo tem AGORA; nao mexe no jogo
montar JOGO PASTA --faltam   so as magias que ainda nao tem o brilho por cima (as do 2745, que nascem depois do 2320; componente 2748)
conferir JOGO       cada magia: o brilho da escola no lugar, um so efeito 140 na conjuracao, o par certo, a duracao igual a da escola, habilidades com os indices inteiros
"""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brilho_elemental as b  # noqa: E402
import elemento_da_magia as m  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

SIGLA = {"evocação": "ev", "necromancia": "ne", "alteração": "al", "encantamento": "en", "abjuração": "ab", "ilusão": "il", "invocação": "in", "adivinhação": "ad"}


def tabela(l):
    """{magia: nome do projetil}"""
    r = m.Leitura(l)
    linhas = m.juntar([(n, *r.escolher(n)) for n in m.todas(l)])
    return {n: f"uvcg{SIGLA[m.BRILHO[brilho]]}{b.LETRAS[el]}" for n, el, _, brilho, _ in linhas}


def projetil(d, nome):
    """o .pro do brilho da escola com o nosso desenho"""
    d = bytearray(d)
    d[0x104:0x10C] = nome.encode().ljust(8, b"\0")
    return bytes(d)


def tph(tab, pasta="brilho"):
    """poucas acoes: o WeiDU le a override inteira a cada uma, e um ADD_PROJECTILE por par levava dez minutos (29/12)"""
    pares = sorted(set(tab.values()))
    if not pares:
        return "// gerado por ferramentas/brilho_das_magias.py montar: nenhuma magia sem o brilho\n"
    lista = lambda xs: "\n  ".join(xs)  # noqa: E731
    return f"""// gerado por ferramentas/brilho_das_magias.py montar: nao editar
INCLUDE ~univo_eet/lib/brilho_da_magia.tph~
COPY
  {lista(f"~univo_eet/{pasta}/{p}.{x}~ ~override~" for p in pares for x in ("bam", "pro"))}
ACTION_DEFINE_ARRAY uv_pares BEGIN
  {lista(pares)}
END
LAF uv_registra_brilhos INT_VAR uv_qpares = {len(pares)} RET_ARRAY uv_num_do_par END
ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_par_da_magia BEGIN
  {lista(f"~{n.upper()}~ => {p}" for n, p in sorted(tab.items()))}
END
COPY_EXISTING
  {lista(f"~{n}.spl~ ~override~" for n in sorted(tab))}
  LPF uv_brilho_da_magia END
"""


def sem_brilho(l, tab):
    """as magias da tabela sem nenhum efeito 140 na conjuracao"""
    return {n: p for n, p in tab.items() if problemas(l.ler(n, "spl"), p, {})[0].startswith("0 brilhos")}


def montar(jogo, pasta, faltam=False):
    from multiprocessing import Pool
    l, pasta = Leitor(jogo), Path(pasta)
    tab = tabela(l)
    if not tab:
        print("nenhuma magia com brilho de escola")
        return 1
    pasta.mkdir(parents=True, exist_ok=True)
    if faltam and not (tab := sem_brilho(l, tab)):
        (pasta / "brilho.tph").write_text(tph(tab), encoding="utf-8")
        print("nenhuma magia sem o brilho")
        return 0
    pares = sorted(set(tab.values()))
    brilhos = {e: b.abrir(l.ler(b.ESCOLAS[e], "bam")) for e in {p[4:6] for p in pares}}
    with Pool(min(len(pares), max(1, (b.os.cpu_count() or 2) // 2))) as p:
        p.map(b.um, [(pasta, brilhos[x[4:6]], x[4:6], x[6:8]) for x in pares], chunksize=1)
    for x in pares:
        (pasta / f"{x}.pro").write_bytes(projetil(l.ler(b.ESCOLAS[x[4:6]], "pro"), x))
        (pasta / f"{x}.png").unlink()  # a folha e so para olhar
    (pasta / "brilho.tph").write_text(tph(tab, pasta.name), encoding="utf-8")
    print(len(tab), "magias,", len(pares), "desenhos")
    return 0


def problemas(d, certo, projeteis):
    """o que ha de errado numa magia; projeteis = {numero no projectl.ids: nome}"""
    o, n, f, ini, q = struct.unpack_from("<IHIHH", d, 0x64)
    ef = [d[f + 48 * i:f + 48 * i + 48] for i in range(q)]
    nossos = [e for e in ef if struct.unpack_from("<H", e)[0] == 140]
    ruim = []
    if ini or len(nossos) != 1:
        return [f"{len(nossos)} brilhos por cima, conjuracao comeca em {ini}"]
    op, alvo, _, num, cor, modo, _, dura = struct.unpack_from("<HBBIIBBI", nossos[0])
    if projeteis.get(num) != certo:
        ruim.append(f"projetil {num} e {projeteis.get(num)}, devia ser {certo}")
    tempo = max([struct.unpack_from("<H", d, o + 40 * h + 0x12)[0] for h in range(n)], default=0)
    if (alvo, cor, modo, dura) != (1, 0, 10, tempo * 10 + 4):
        ruim.append(f"alvo {alvo}, cor {cor}, modo {modo}, dura {dura} para tempo {tempo}")
    fim = (len(d) - f) // 48
    ultimo = q
    for h in range(n):
        k, i = struct.unpack_from("<HH", d, o + 40 * h + 0x1E)
        if k and (i != ultimo or i + k > fim):
            ruim.append(f"habilidade {h} aponta para {i}, devia ser {ultimo}")
        ultimo = i + k if k else ultimo
    return ruim


def ids(l):
    return {int(a, 0): x.lower() for a, x in re.findall(r"(?m)^\s*(0x[0-9A-Fa-f]+|\d+)\s+(\S+)", l.ler("projectl", "ids").decode("latin-1"))}


def conferir(jogo, antes=None):
    l = Leitor(jogo)
    tab, num, ruim = tabela(l), ids(l), []
    for n, p in tab.items():
        ruim += [f"{n}.spl: {x}" for x in problemas(l.ler(n, "spl"), p, num)]
    for p in sorted(set(tab.values())):
        pro = l.ler(p, "pro")
        if pro != projetil(l.ler(b.ESCOLAS[p[4:6]], "pro"), p):
            ruim.append(f"{p}.pro: falta ou difere do da escola")
        d = l.ler(p, "bam")
        if not d or [len(c) for c in b.abrir(d)[1]] != [len(c) for c in b.abrir(l.ler(b.ESCOLAS[p[4:6]], "bam"))[1]]:
            ruim.append(f"{p}.bam: falta ou tem outros ciclos")
    print(*ruim[:40], sep="\n", end="\n" if ruim else "")
    print(f"{len(tab)} magias, {len(set(tab.values()))} pares, {len(ruim)} problema(s)")
    return int(bool(ruim))


if __name__ == "__main__":
    if sys.argv[1:2] == ["montar"] and (len(sys.argv) == 4 or len(sys.argv) == 5 and sys.argv[4] == "--faltam"):
        sys.exit(montar(Path(sys.argv[2]), sys.argv[3], len(sys.argv) == 5))
    if len(sys.argv) == 3 and sys.argv[1] == "conferir":
        sys.exit(conferir(Path(sys.argv[2])))
    sys.exit(__doc__)
