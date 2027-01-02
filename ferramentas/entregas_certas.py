#!/usr/bin/env python3
"""entregas_certas.py JOGO | montar COPIA PASTA - P319, P322 e P389, componente 2940: quem entra na equipe ja no nivel recebe os poderes do PROPRIO kit? (so le; 01/01/2027)

O pacote UVLV00 da a cada kit o que a tabela daria nivel a nivel, por uma cadeia de feiticos. O 2750 juntou tres elos de efeito igual que davam poderes de nome diferente: o monge recrutado
recebia o Salto nas sombras no lugar do Passo abundante. Aqui a cadeia se abre ate o poder final, no que as fichas mandam e no que o jogo tem, e as duas listas tem de ser iguais.
`montar` escreve PASTA/lista.tph e os elos que faltam, tirados da copia que o WeiDU guardou do 2750: gera-se na hora, da copia. Na montagem nova nao ha nada a por.
Saida 0 = certo; 1 = ha poder trocado, a mais ou a menos; 2 = o jogo nao tem o pacote.
"""
import collections
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

RAIZ_DA_CADEIA, ELO, DA = "uvlv00", "uvlv", 171


def efeitos(b):
    o = struct.unpack_from("<I", b, 0x6A)[0]
    return [(i, struct.unpack_from("<H", b, i)[0], b[i + 20:i + 28].split(b"\0")[0].decode("latin1").lower()) for i in range(o, len(b) - 47, 48)]


def finais(le, n=RAIZ_DA_CADEIA, caminho=(), visto=()):
    """{(condicoes do caminho, operacao, poder): vezes}: abre todo elo UVLV. le(nome) = bytes ou b''"""
    out = collections.Counter()
    for i, op, rec in efeitos(le(n)) if n not in visto else ():
        b = le(n)
        if rec.startswith(ELO) and rec != n and le(rec):
            passo = struct.unpack_from("<ii", b, i + 4) if op == 326 else ()
            out += finais(le, rec, caminho + (passo,) if passo else caminho, (*visto, n))
        elif rec and not rec.startswith(ELO):
            out[caminho + ((op, struct.unpack_from("<ii", b, i + 4) if op == 326 else ()),), rec] += 1
    return out


def quem(le, rec, troca, le_jogo):
    """o poder com nome vale pelo arquivo; a peca sem nome, numerada na montagem (uvmg031 numa, uvmg033 noutra), vale pelo que faz"""
    fica, b = troca.get(rec, rec), le(rec)
    j = le_jogo(fica)  # o nome so o jogo tem: a ficha em memoria ainda nao o gravou
    if len(b) < 0x72 or len(j) >= 0x72 and struct.unpack_from("<i", j, 8)[0] > 0:
        return fica
    return "sem nome: " + " ".join(sorted(f"{op}/{struct.unpack_from('<ii', b, i + 4)}" for i, op, _ in efeitos(b)))


def compara(le_ficha, le_jogo, troca):
    """(falta, sobra) de poderes entregues"""
    quer, tem = collections.Counter(), collections.Counter()
    for le, onde in ((le_ficha, quer), (le_jogo, tem)):
        for (c, rec), k in finais(le).items():
            onde[c, quem(le, rec, troca, le_jogo)] += k
    return quer - tem, tem - quer


def dados(b):
    """{deslocamento: poder} que um elo DA"""
    return {i: r for i, op, r in efeitos(b) if op == DA}


def consertos(antes, le, troca):
    """([elo a devolver], {arquivo de hoje: [(efeito, nome certo)]}). antes = {nome: bytes de antes do 2750}"""
    volta = set()
    for n, q in troca.items():
        if n.startswith(ELO) and n in antes and le(q):
            a, b = [troca.get(r, r) for r in dados(antes[n]).values()], [troca.get(r, r) for r in dados(le(q)).values()]
            if a != b:
                volta.add(n)
    muda = {}
    for n, b in antes.items():
        hoje = le(troca.get(n, n))
        if n.startswith(ELO) and len(hoje) == len(b):
            ps = [(i, r) for i, _, r in efeitos(b) if r in volta and hoje[i + 20:i + 28].split(b"\0")[0].decode("latin1").lower() == troca[r]]
            if ps:
                muda[troca.get(n, n)] = ps
    return sorted(volta), muda


def main(argv=None):
    import classes_do_livro as cl
    from enxuga import trocados
    from lojas_itens import Leitor
    from usos_uma_vez import sem_guarda
    a = argv if argv is not None else sys.argv[1:]
    montar = len(a) == 3 and a[0] == "montar"
    if len(a) != 1 and not montar:
        print(__doc__)
        return 2
    jogo = Path(a[1 if montar else 0]).resolve()
    l, troca = Leitor(jogo), trocados(jogo)
    l = l if montar else sem_guarda(l)  # o 2970 poe uma marca antes do poder
    le = lambda n: l.ler(n, "spl") or b""  # noqa: E731
    if not le(RAIZ_DA_CADEIA):
        print("este jogo nao tem o pacote de quem entra ja no nivel")
        return 2
    if montar:
        guardados = {p.stem.lower(): p.read_bytes() for p in (jogo / "univo_eet/backup/2750").glob("*") if p.suffix.lower() == ".spl"}
        volta, muda = consertos(guardados, le, troca)
        pasta = Path(a[2])
        shutil.rmtree(pasta, ignore_errors=True)
        pasta.mkdir(parents=True)
        t = "// gerado por ferramentas/entregas_certas.py montar: nao editar\n"
        for n in volta:
            b = bytearray(guardados[n])
            for i, r in dados(b).items():
                b[i + 20:i + 28] = troca.get(r, r).upper().encode("latin1").ljust(8, b"\0")
            (pasta / f"{n}.spl").write_bytes(b)
            t += f"COPY ~univo_eet/entregas_certas/{n}.spl~ ~override~\n"
        for n, ps in sorted(muda.items()):
            t += f"COPY_EXISTING ~{n}.spl~ ~override~\n" + "".join(f"  WRITE_ASCIIE {i + 20:#x} ~{r.upper()}~ #8\n" for i, r in ps) + "BUT_ONLY\n"
        (pasta / "lista.tph").write_text(t)
        print(f"{len(volta)} elo(s) de volta, {len(muda)} pacote(s) a acertar")
        return 0
    m = cl.montar(l)
    falta, sobra = compara(lambda n: m.spl[n][0] if n in m.spl else le(n), le, troca)
    for titulo, x in (("falta", falta), ("sobra", sobra)):
        print(*(f"{titulo}: {rec} ({l.txt(struct.unpack_from('<i', le(rec), 8)[0]) if le(rec) else 'nao existe'}) em {c}" for (c, rec) in sorted(x, key=str)[:20]), sep="\n", end="\n" if x else "")
    print(f"{sum(finais(le).values())} entregas a quem entra ja no nivel; {sum(falta.values())} falta(m), {sum(sobra.values())} sobra(m)")
    return int(bool(falta or sobra))


if __name__ == "__main__":
    sys.exit(main())
