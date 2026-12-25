#!/usr/bin/env python3
"""golpes_variados.py - P118 da EET: cada arma de mão usa os três golpes que o motor sorteia? (só lê; --provar monta uma miniatura em /tmp)

O ataque do item traz três pesos (ITM, ataque +0x2C: alto, revés, estocada; somam 100). São só animação: não entram em dano, acerto nem velocidade.
Uma mão usa os desenhos A1/A3/A5, duas mãos A2/A4/A6, duas armas A7/A8/A9. Peso 0 = golpe que a arma nunca dá, mesmo que o desenho exista.
Uso: python3 golpes_variados.py JOGO [--ferramentas PASTA] [--originais PASTA...] [--criaturas] [--provar [--tph ARQ]]
  --originais  diz que golpe do jogo comprado sumiu ou mudou de peso
  --criaturas  lista quem usa corpo antigo (família WP*) com arma sem o desenho do golpe novo: nele a arma some naquele golpe
  --provar     instala golpes_variados.tph com o WeiDU de verdade numa miniatura temporária em /tmp (atalhos para chitin.key e data, cópia dos .itm da override),
               confere byte a byte, instala de novo, desinstala e apaga a miniatura
Saída 0 = toda arma de mão com os três golpes e com desenho nos corpos novos (com --provar: provado); 1 = falta; 2 = não deu para ler.
NÃO prova: o golpe visto em jogo. Fica fora a arma que não se larga (garra, punho, arma de monstro).
"""
import argparse
import collections
import json
import concurrent.futures
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

NOVO, TETO, PISO = 20, 60, 5  # os mesmos do golpes_variados.tph
MAO = {16: "adaga", 17: "maça", 19: "espada curta", 20: "espada", 21: "martelo", 22: "estrela da manhã", 23: "mangual", 25: "machado", 26: "cajado", 29: "lança",
       30: "alabarda", 44: "clava", 57: "espada grande", 69: "ninjato"}
NOME = "alto", "revés", "estocada"
UMA, DUAS = ("A1", "A3", "A5"), ("A2", "A4", "A6")


def variado(p):
    """os três pesos depois do remendo"""
    if sum(p) != 100:
        return tuple(p)
    z = p.count(0) if isinstance(p, list) else tuple(p).count(0)
    q = [NOVO if not x else max(PISO, x * (100 - NOVO * z) // 100) for x in p]
    m = q.index(max(q))
    a, b = (m + 1) % 3, (m + 2) % 3
    q[m] = 100 - q[a] - q[b]
    if q[m] > TETO:
        x, q[m] = q[m] - TETO, TETO
        q[a] += x // 2
        q[b] += x - x // 2
    return tuple(q)


def ataques(b):
    """[posição dos três pesos] dos ataques de corpo a corpo de uma arma de mão que se larga, tem ícone e boneco; [] para o resto"""
    if len(b) < 0x72 or b[:4] != b"ITM " or not b[0x18] & 4 or not b[0x3A] or b[0x22] in (0, 32) or struct.unpack_from("<H", b, 0x1C)[0] not in MAO:
        return []
    o, n = struct.unpack_from("<IH", b, 0x64)
    return [q + 0x2C for q in range(o, o + 56 * n, 56) if q + 56 <= len(b) and b[q] == 1]


def pesos(b, o):
    return struct.unpack_from("<3H", b, o)


def remendado(b):
    """o item como o remendo o deixa"""
    r = bytearray(b)
    for o in ataques(b):
        struct.pack_into("<3H", r, o, *variado(pesos(b, o)))
    return bytes(r)


def chave(b):
    return MAO[struct.unpack_from("<H", b, 0x1C)[0]] + (", duas mãos" if b[0x18] & 2 else "")


def medir(itens):
    """{tipo: Counter(pesos)}, {(letras, movimento) que o golpe novo pede} de {nome: bytes}"""
    tab, pede = collections.defaultdict(collections.Counter), set()
    for b in itens.values():
        for o in ataques(b):
            p = pesos(b, o)
            tab[chave(b)][p] += 1
            if sum(p) == 100:
                pede |= {(b[0x22:0x24].decode("latin1").strip("\0 ").upper(), m) for m, x in zip(DUAS if b[0x18] & 2 else UMA, p) if not x}
    return tab, pede


def tabela(tab):
    s = ["| Arma | Ataques | Sem um dos três golpes | Pesos hoje: alto/revés/estocada (quantos) | Depois |", "|---|---|---|---|---|"]
    for k, c in sorted(tab.items()):
        top = c.most_common(4)
        s.append(f"| {k} | {sum(c.values())} | {sum(n for p, n in c.items() if 0 in p)} | " + "; ".join("/".join(map(str, p)) + f" ({n})" for p, n in top)
                 + (f"; mais {len(c) - 4}" if len(c) > 4 else "") + " | " + "; ".join("/".join(map(str, variado(p))) for p, _ in top) + " |")
    return "\n".join(s)


def miniatura(jogo, tph, pasta):
    """uma cópia mínima do jogo em `pasta`: atalhos para o que só se lê, cópia dos itens da override"""
    (pasta / "override").mkdir(parents=True)
    (pasta / "golpes").mkdir()
    for x in ("chitin.key", "data"):
        (pasta / x).symlink_to((jogo / x).resolve())
    for x in ("dialog.tlk", "engine.lua", "weidu.conf"):
        if (jogo / x).is_file():
            shutil.copyfile(jogo / x, pasta / x)
    for lingua in ("pt_BR", "en_US"):  # com uma pasta de idioma só, o WeiDU não acha nem ela
        (pasta / "lang" / lingua).mkdir(parents=True)
        (pasta / "lang" / lingua / "dialog.tlk").symlink_to(pasta / "dialog.tlk")
    for p in (jogo / "override").iterdir():
        if p.suffix.lower() == ".itm":
            shutil.copyfile(p, pasta / "override" / p.name.upper())
    shutil.copyfile(tph, pasta / "golpes/golpes_variados.tph")
    (pasta / "golpes/golpes.tp2").write_text("BACKUP ~golpes/backup~\nAUTHOR ~univo~\nBEGIN ~golpes variados~\nINCLUDE ~golpes/golpes_variados.tph~\n", encoding="utf-8")


def provar(jogo, itens, tph, pasta, feito=remendado):
    """[erros] de duas provas ao mesmo tempo, cada uma na sua miniatura: instala, confere e desinstala; instala duas vezes e confere.
    feito(bytes) = o item como o remendo o deve deixar"""
    def weidu(onde, modo):
        r = subprocess.run([str(jogo / "weidu"), "golpes/golpes.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=onde, capture_output=True, text=True, errors="replace", timeout=600, stdin=subprocess.DEVNULL)
        if "SUCCESSFULLY " + ("REMOVED" if "un" in modo else "INSTALLED") not in r.stdout:  # ele devolve 0 até em FATAL ERROR
            raise RuntimeError(f"{modo}: " + r.stdout[-1200:] + r.stderr[-400:])

    def le(onde):
        return {p.stem.upper(): p.read_bytes() for p in (onde / "override").iterdir() if p.suffix.lower() == ".itm"}

    certo = {n: feito(b) for n, b in itens.items()}
    muda = {n for n, b in itens.items() if certo[n] != b}

    def confere(antes, depois, vez):
        novos = set(depois) - set(antes) - muda
        return [f"{vez}: gravou item que não devia: {sorted(novos)[:5]}"] * bool(novos) + [f"{vez}: {n} diferente do esperado" for n, b in itens.items() if depois.get(n, b) != certo[n]]

    def tira(onde):
        miniatura(jogo, tph, onde)
        antes = le(onde)
        weidu(onde, "--force-install")
        depois = le(onde)
        print(f"{len(itens)} itens lidos, {len(muda)} mudam, {len(depois) - len(antes)} saíram do BIF para a override")
        weidu(onde, "--force-uninstall")
        return confere(antes, depois, "instalar") + ["desinstalar não devolveu os itens de antes"] * (le(onde) != antes)

    def repete(onde):
        miniatura(jogo, tph, onde)
        antes = le(onde)
        weidu(onde, "--force-install")
        weidu(onde, "--force-install")
        return confere(antes, le(onde), "instalar de novo")

    def tenta(prova):
        try:
            return prova(pasta / prova.__name__)
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:
            return [f"{prova.__name__}: {e}"]

    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        return [e for es in ex.map(tenta, (tira, repete)) for e in es]


def criaturas(j, velhos, sem_desenho, itens):
    """[(criatura, corpo, item)] de quem tem corpo antigo e carrega arma cujo golpe novo não tem desenho nele"""
    CRE = 0x3F1
    ov = {n[:-4]: p for n, p in j.k.ov.items() if n.endswith(".CRE")}
    out = []
    for n in sorted({n for n, t in j.k.r if t == CRE} | set(ov)):
        if n in ov:
            b = ov[n].read_bytes()
        else:
            loc = j.k.r[n, CRE]
            arq, tab = j.tab.get(loc >> 20) or j._abre(loc >> 20)
            o, tam = tab[loc & 0x3FFF]
            arq.seek(o)
            b = arq.read(tam)
        if b[:8] != b"CRE V1.0" or (alt := velhos.get(struct.unpack_from("<I", b, 0x28)[0])) is None:
            continue
        oi, ni = struct.unpack_from("<II", b, 0x2BC)
        for q in range(oi, min(oi + 20 * ni, len(b) - 19), 20):
            r = b[q:q + 8].split(b"\0")[0].decode("latin1").upper()
            if r in itens and any((alt, l, m) in sem_desenho for l, m in medir({r: itens[r]})[1]):
                out.append((n, alt, r))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    ap.add_argument("--criaturas", action="store_true")
    ap.add_argument("--motivos", type=Path, default=Path(__file__).resolve().parents[1] / "docs/golpes-motivos.json", help="{item: por que fica sem um dos golpes}")
    ap.add_argument("--provar", action="store_true")
    ap.add_argument("--tph", type=Path, default=Path(__file__).resolve().parents[1] / "mods/univo_eet/lib/golpes_variados.tph")
    o = ap.parse_args(argv)
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(o.ferramentas), str(Path(__file__).resolve().parent), str(Path.home() / "Projetos/univo-unificado/entregas-eet")]
    try:
        from cobertura_bonecos import BAM, ITM, Jogo, ciclos, corpos
        j = Jogo(o.jogo, o.ferramentas)
        itens = {n: j.pega(n, ITM) for n in sorted(j.nomes(ITM))}
        cs, bams = corpos(j)[0], j.nomes(BAM)
    except (OSError, ImportError, ValueError, KeyError) as e:
        print(f"não deu para ler: {type(e).__name__} {e}", file=sys.stderr)
        return 2
    if o.provar:
        with tempfile.TemporaryDirectory(prefix="golpes-") as d:
            erros = provar(o.jogo, itens, o.tph, Path(d))
        print(f"{len(erros)} erros", *erros[:10], sep="\n")
        return int(bool(erros))
    tab, pede = medir(itens)
    motivos = json.loads(o.motivos.read_text(encoding="utf-8")) if o.motivos.is_file() else {}
    sem = {n for n, b in itens.items() if any(0 in pesos(b, q) for q in ataques(b))}
    falta = len(sem - set(motivos))
    print(tabela(tab), f"\n{sum(sum(c.values()) for c in tab.values())} ataques de mão; {falta} arma(s) sem um dos três golpes e sem motivo {sorted(sem - set(motivos))[:12]}; {len(sem & set(motivos))} com motivo.", sep="\n")
    novos = {c[2] for c in cs if c[1] == "novo"}
    # do elenco, um corpo por altura: a arma precisa de pelo menos tantos quadros quanto ele
    corpo = {c[2]: c[5][0] for c in reversed(cs) if c[1] == "novo"}
    ruins, antes = [], set()
    for alt in sorted(novos):
        for l, m in sorted(pede):
            n = alt + l + m
            if not any(alt + l + x in bams for x in (UMA if m in UMA else DUAS)):
                antes.add(l + (", uma mão" if m in UMA else ", duas mãos"))  # já não aparece hoje, com golpe novo ou sem ele
                continue
            if n not in bams:
                ruins.append(f"{n} falta")
                continue
            a, b = ciclos(j.pega(n, BAM)), ciclos(j.pega(corpo[alt] + m, BAM))
            if any(x[0] < y[0] for x, y in zip(a, b)) or len(a) < len(b) or any(not x[1] for x in a):
                ruins.append(f"{n} curto ou vazio")
    print(f"Desenho do golpe novo: {len(pede)} pares de boneco e golpe em {len(novos)} alturas de corpo novo, {len(ruins)} com problema {ruins[:12]}")
    if antes:
        print("Boneco que já hoje não tem desenho em golpe nenhum dessa mão (não é do remendo):", "; ".join(sorted(antes)))
    for p in o.originais:
        k, dif, some = Jogo(p, o.ferramentas), collections.Counter(), []
        nomes = k.nomes(ITM)
        for n, b in itens.items():
            if n in nomes and (x := ataques(b)) and (y := ataques(c := k.pega(n, ITM))):
                de, para = pesos(c, y[0]), pesos(b, x[0])
                dif[chave(b)] += de != para
                some += [n] * any(u and not v for u, v in zip(de, para))
        print(f"{p.name}: peso mudado em {dict(+dif)}; golpe que sumiu: {len(some)} {some[:8]}")
    if o.criaturas:
        velhos = {int(c[0], 16): c[2] for c in cs if c[1] == "velho" and re.fullmatch("[0-9A-F]{4}", c[0])}
        sem = {(alt, l, m) for alt in set(velhos.values()) for l, m in pede if alt + l + m not in bams}
        q = criaturas(j, velhos, sem, itens)
        print(f"Corpo antigo com arma sem o desenho do golpe novo: {len({x[0] for x in q})} criaturas:", ", ".join(f"{a} ({c} no {b})" for a, b, c in q))
    return int(bool(falta or ruins))


if __name__ == "__main__":
    sys.exit(main())
