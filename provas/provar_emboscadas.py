#!/usr/bin/env python3
"""provar_emboscadas.py - as emboscadas do BG1 com bando sorteado e do tamanho da equipe, numa CÓPIA (P239 e P240; univo-core, 26/12/2026)

Os roteiros de emboscadas_montar.py são compilados e postos só durante a prova. Uma equipe de seis guerreiros (sem item, que não morre) entra uma vez em cada área, com o relógio andando 3h40
entre elas (com 4 h na mesma área vem outro bando, como no original). O jogo não guarda no save uma área de emboscada: cada uma entra como clone (UVE0, UVE1...), com o mesmo roteiro e sem a marca de "não salvar". No save, quem nasceu em cada uma tem de ser exatamente um dos bandos que o gerador previu para aquela soma de níveis.
Uso: python3 provar_emboscadas.py COPIA DESTINO [--montado PASTA] [--casos 6n1,6n3] [--areas bg5600,bg5700] [--so-comparar]     ~2 min por caso
Saída 0 = toda área com um bando previsto; 1 = bando errado ou área vazia; 2 = sem prova
"""
import argparse
import collections
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import emboscadas_montar as em  # noqa: E402
import encontros_montar as m  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_bandos as pb  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_encontros as e  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402


def compilados(copia, pasta, areas):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        (Path(t) / "lang").symlink_to((copia / "lang").resolve())
        subprocess.run(["weidu", "--game", str(copia.resolve()), "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--out", t, *[str(pasta / f"{a}.baf") for a in areas]],
                       cwd=t, capture_output=True, stdin=subprocess.DEVNULL, timeout=110)
        r = {x.name.lower(): x.read_bytes() for x in Path(t).iterdir() if x.suffix.lower() == ".bcs"}
    if set(r) != {f"{a}.bcs" for a in areas}:
        raise SystemExit(f"não compilaram: {sorted({f'{a}.bcs' for a in areas} - set(r))}")
    return r


def clones(areas):
    """{área: nome do clone}"""
    return {a: f"uve{i}" for i, a in enumerate(areas)}


def clonar(l, areas):
    """{arquivo: bytes} dos clones: a área com outro nome, salvável, e os mapas que o motor procura pelo nome dela"""
    r = {}
    for a, c in clones(areas).items():
        d = bytearray(l.ler(a, "are"))
        d[0x14] &= 0xFE  # bit 0: não se salva aqui
        r[f"{c}.are"] = bytes(d)
        r |= {f"{c}{fim}.{ext}": x for ext, fim in (("bmp", "sr"), ("bmp", "lm"), ("bmp", "ht"), ("mos", "")) if (x := l.ler(a + fim, ext))}
    return r


def fases(areas):
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    for a in areas:
        fs += [(3000, e.E("AdvanceTime(1100)")), (11000, f"game:SelectAll() uvC:MoveToArea('{a.upper()}')"), (500, f"uvLog('visto {a.upper()}')")]
    return [(ms, pe.SOLTA + x) for ms, x in [*fs, (5000, e.E("SaveGame(1)")), (500, "uvLog('fim')")]]


def ler(save, areas):
    """{área: Counter de (experiência, vida máxima) de quem está nela}"""
    out, de = {}, {c: a for a, c in clones(areas).items()}
    for nome, a in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items():
        n = de.get(nome.lower().removesuffix(".are"))
        if n:
            o, q = struct.unpack_from("<IH", a, 0x54)
            cs = [struct.unpack_from("<II", a, z + 0x88) for z in range(o, o + 272 * q, 272)]
            out[n] = collections.Counter((struct.unpack_from("<I", a, co + 0x14)[0], struct.unpack_from("<H", a, co + 0x26)[0]) for co, ct in cs if ct)
    return out


def previstos(baf, ler_cre, soma):
    """[(ficha, ...)] que algum sorteio deste roteiro pode dar com esta soma de níveis"""
    k = max(i for i, s in enumerate(em.FORCAS, 1) if s <= max(2, soma))
    r = []
    for b in em.blocos(baf):
        if f'Global("UVFORCA","MYAREA",{k})\nTHEN' in b:
            r += [tuple(c for c, *_ in em.CRIA.findall(x)) for x in b.split("RESPONSE")[1:]]
    if faltam := {c for t in r for c in t if not ler_cre(c)}:
        raise SystemExit(f"fichas citadas que não existem: {sorted(faltam)}")
    return {t: collections.Counter((struct.unpack_from("<I", d, 0x14)[0], struct.unpack_from("<H", d, 0x26)[0]) for c in t if (d := ler_cre(c))) for t in r}


def ficou(save, areas):
    """áreas em que alguém da equipe ficou para trás (paralisado): elas seguem vivas e mandam outro bando a cada 4 h, como no original"""
    g, de = pas.arquivo(save, "baldur.gam").read_bytes(), {c: a for a, c in clones(areas).items()}
    o, n = struct.unpack_from("<II", g, 0x20)
    onde = [g[z + 0x18:z + 0x20].split(b"\0")[0].decode("latin1").lower() for z in range(o, o + 352 * n, 352)]
    return {de[x] for x in onde if x in de and x != onde[0]}


def soma_de(tem, op):
    """quantos bandos previstos somam exatamente quem está na área (0 = nenhuma soma fecha)"""
    falta = collections.Counter(x for x, _ in tem.elements())
    bandos = [collections.Counter(x for x, _ in c.elements()) for c in op.values()]

    def tenta(resto, desde, n):
        if not resto:
            return n
        for i in range(desde, len(bandos)):
            if bandos[i] and not bandos[i] - resto and (k := tenta(resto - bandos[i], i, n + 1)):
                return k
        return 0
    return tenta(falta, 0, 0)


def julgar(lido, espera, presos=()):
    """([linhas], [erros])"""
    linhas, ruim = [], []
    for a, op in espera.items():
        tem = lido.get(a, collections.Counter())
        bom = next((t for t, c in op.items() if sum(c.values()) == sum(tem.values()) and {x for x, _ in c.elements()} == {x for x, _ in tem.elements()}), None)
        linhas.append(f"{a}: {sum(tem.values())} inimigos, {sum(x * n for (x, _), n in tem.items())} xp" + (f" = {' '.join(f'{n}{c}' for c, n in collections.Counter(bom).items())}" if bom else ""))
        if not bom and a in presos and (k := soma_de(tem, op)):
            linhas[-1] += f" = {k} bandos: alguém ficou preso ali, e a área seguiu viva"
        elif not bom:
            ruim.append(f"{a}: {dict(tem) or 'ninguém'} não é nenhum dos {len(op)} bandos previstos")
    return linhas, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--montado", type=Path, help="sem ela, vale o que a cópia já tem instalado")
    ap.add_argument("--areas", default="bg5600,bg5601,bg5700,bg5701,bg5801,bg5900,bg5901,bg6000,bg6001,bg6100")
    ap.add_argument("--casos", default="6n1,6n3")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.copia.resolve().name.startswith("_prova"):
        print("só roda numa cópia chamada _prova-*")
        return 2
    areas, casos, over, saida = o.areas.lower().split(","), {n: e.ler_caso(n) for n in o.casos.split(",")}, o.copia / "override", 0
    if not o.so_comparar:
        novos = clonar(Leitor(o.copia), areas)
        if o.montado:
            novos |= compilados(o.copia, o.montado, areas) | {x.name.lower(): x.read_bytes() for x in o.montado.glob("*.cre")}
        bases = {n: o.destino / "bases" / n for n in casos}
        for n, (q, _, nv, _) in casos.items():
            e.partida(can.BASE, bases[n], q, nv)
        ja = {x.name.lower(): x for x in over.iterdir()}
        onde = {ja.get(n, over / n): b for n, b in novos.items()}
        antes = {x: x.read_bytes() for x in onde if x.exists()}
        try:
            for x, b in onde.items():
                x.write_bytes(b)
            r = p.rodar(o.copia, o.destino, {n: fases(clones(areas).values()) for n in casos}, {n: "".join(f"log:UVREF.visto.{x.upper()} " * 8 for x in clones(areas).values()) + "log:UVREF.fim saves:s,1 foto:fim" for n in casos},
                        base=bases, ganchos=p.CAPITULO, juntos=1, prazo=900)
        finally:
            for x in onde:
                x.write_bytes(antes[x]) if x in antes else x.unlink(missing_ok=True)
        for n in casos:
            print(n, *(x for x in r[n] if x.startswith(("ERRO", "fim", "nao veio"))))
    fonte = pb.Montado(o.montado, o.copia) if o.montado else Leitor(o.copia)
    textos = {a: (o.montado / f"{a}.baf").read_text(encoding="latin1") for a in areas} if o.montado else em.ler_baf(o.copia, areas)
    if faltam := [a for a in areas if "UVFORCA" not in textos.get(a, "")]:
        print("sem as emboscadas novas:", *faltam)
        return 2
    for n, (q, _, nv, _) in casos.items():
        s = pe.novo_em(o.destino / n / "s", None) if (o.destino / n / "s").is_dir() else None
        print(f"== {n}")
        if not s:
            print("SEM PROVA: a partida não salvou")
            saida = 2
            continue
        espera = {a: previstos(textos[a], lambda c: fonte.ler(c.lower(), "cre"), q * nv) for a in areas}
        lido = ler(s, areas)
        if fora := [a for a in areas if a not in lido]:
            print("SEM PROVA: não estão no save:", *fora)
            saida = max(saida, 2)
            espera = {a: x for a, x in espera.items() if a in lido}
        linhas, ruim = julgar(lido, espera, ficou(s, areas))
        print(*linhas, *(["ERRADO:", *ruim] if ruim else ["certo"]), sep="\n  ")
        saida = max(saida, int(bool(ruim)))
    return saida


if __name__ == "__main__":
    sys.exit(main())
