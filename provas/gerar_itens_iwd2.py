#!/usr/bin/env python3
"""gerar_itens_iwd2.py - P19 e P174 da EET, componente 2590: a historia dos itens do Icewind Dale 2 em portugues de gente (parise-linux, 30/12/2026)

O texto NAO mora no git (e do jogo comprado): vem de um trocas.json, [[numero, texto de antes, texto novo], ...], fora dele. Aqui so o programa.
Casa pela HISTORIA, nao pelo numero: as copias vendidas na saga ("Saiu do Norte em 13xx...") levam a mesma historia com outro numero, e esse numero muda a cada montagem.
De cada texto do jogo que comeca por uma historia da lista troca-se a historia e, no bloco de ESTATISTICAS, so as linhas corrigidas; o resto (numeros que outro componente mudou, a frase do Norte) fica letra por letra.
Gerar sempre sobre a copia que vai receber, na hora de instalar.
Uso: python3 gerar_itens_iwd2.py COPIA --saida PASTA [--trocas ARQ]     escreve itens_iwd2.tph e itens_iwd2.tra (a copia nao muda)
     python3 gerar_itens_iwd2.py COPIA --instalado [--trocas ARQ]       depois de instalar: sobrou historia velha? todas as novas estao la?
     python3 gerar_itens_iwd2.py COPIA --provar [--trocas ARQ]          instala, compara o jogo inteiro texto por texto, repete e desinstala numa miniatura (a copia nao muda)
Saida 0 = certo; 1 = a conferencia reprovou; 2 = falta dado, ou nada a trocar
"""
import argparse
import difflib
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

TROCAS = Path.home() / "Projetos-locais/textos-iwd2/trocas.json"
BLOCO = re.compile(r"\n\s*(?=ESTAT[ÍI]STICAS|Dano:|PACA0:|Classe de Armadura:|Peso:)")
IDIOMA = ("lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk")


def ler_tlk(p):
    b = Path(p).read_bytes()
    n, o = struct.unpack_from("<II", b, 10)
    e = [struct.unpack_from("<II", b, 18 + 26 * i + 18) for i in range(n)]
    return [b[o + a:o + a + c].decode("utf-8", "replace") for a, c in e]


def partir(x):
    """(historia, o resto a partir da quebra que abre o bloco)"""
    m = BLOCO.search(x)
    return (x[:m.start()].strip(), x[m.start():]) if m else (x.strip(), "")


def linhas_trocadas(a, d):
    """{linha de antes: linha nova} de um bloco para o outro; linha a mais vai junto da anterior. Compara sem os espacos das pontas"""
    a, d = limpas(a), limpas(d)
    out = {}
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, d, autojunk=False).get_opcodes():
        if op == "replace" and j - i == m - k:
            out.update(zip(a[i:j], d[k:m]))
        elif op == "insert" and k:
            out[a[i - 1]] = "\n".join([out.get(a[i - 1], a[i - 1]), *d[k:m]])
        elif op != "equal":
            raise ValueError(f"o bloco perdeu linha: {a[i:j]} -> {d[k:m]}")
    return out


def limpas(x):
    return [y.strip() for y in x.strip().split("\n")]


def regras(trocas):
    """{historia velha: (historia nova, [(linhas do bloco velho, {linha: linha})])}; ValueError se a regra nao devolve a propria lista"""
    r = {}
    for n, a, d in trocas:
        (ha, ba), (hd, bd) = partir(a), partir(d)
        if "~" in d or not ha or not hd:
            raise ValueError(f"{n}: til ou historia vazia")
        nova, blocos = r.setdefault(ha, (hd, []))
        if nova != hd:
            raise ValueError(f"{n}: a mesma historia com duas traducoes")
        blocos.append((limpas(ba), linhas_trocadas(ba, bd)))
    for n, a, d in trocas:
        if limpas(trocar(a, r)) != limpas(d):
            raise ValueError(f"{n}: a regra nao devolve o texto da lista")
    return r


def do_bloco(resto, blocos):
    """as trocas de linha do bloco mais parecido: dois itens com a mesma historia tem numeros diferentes, e a correcao de um nao vale para o outro"""
    x = limpas(resto)
    perto = lambda b: difflib.SequenceMatcher(None, b[0], x, autojunk=False).ratio()  # noqa: E731
    nota = max(map(perto, blocos))
    melhores = [b[1] for b in blocos if perto(b) == nota]
    return melhores[0] if all(m == melhores[0] for m in melhores) else {}


def trocar(x, r):
    """o texto novo, ou None se nao e desta lista"""
    h, resto = partir(x)
    if h not in r:
        return None
    nova, blocos = r[h]
    linhas = do_bloco(resto, blocos)

    def linha(y):
        s = y.strip()
        if s not in linhas:
            return y
        recuo = y[:len(y) - len(y.lstrip())]
        return "\n".join(recuo + z for z in linhas[s].split("\n")) + y[len(y.rstrip()):]
    return nova + "\n".join(map(linha, resto.split("\n")))


def planejar(textos, r):
    return {i: n for i, x in enumerate(textos) if (n := trocar(x, r)) is not None and n != x}


def escrever(pasta, plano):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "itens_iwd2.tra").write_text("".join(f"@{i} = ~{x}~\n" for i, x in sorted(plano.items())), encoding="utf-8", newline="\n")
    (pasta / "itens_iwd2.tph").write_text("// GERADO por gerar_itens_iwd2.py sobre esta copia; nao editar, nao levar ao git (texto do jogo)\n" + "".join(f"STRING_SET {i} @{i}\n" for i in sorted(plano)), encoding="utf-8", newline="\n")


def ausentes(textos, r):
    """historias da lista que o jogo nao tem, nem velhas nem novas: outro componente mexeu nelas, e a troca passaria calada"""
    tem = {partir(x)[0] for x in textos}
    return [h for h, (nova, _) in r.items() if h not in tem and nova not in tem]


def conferir_instalado(textos, r):
    """[defeitos]"""
    velhas = [i for i, x in enumerate(textos) if trocar(x, r) not in (None, x)]
    tem = {partir(x)[0] for x in textos}
    faltam = [n for n, _ in r.values() if n not in tem]
    return ([f"{len(velhas)} textos ainda com a historia velha: {velhas[:10]}"] if velhas else []) + ([f"{len(faltam)} historias novas que nao estao no jogo"] if faltam else [])


def provar(jogo, m, r):
    """[defeitos] da instalacao de verdade numa miniatura do jogo"""
    antes = [ler_tlk(jogo / x) for x in IDIOMA]
    plano = planejar(antes[0], r)
    (m / "override").mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (m / x).symlink_to((jogo / x).resolve())
    for x in ("dialog.tlk", *IDIOMA, "engine.lua", "weidu.conf"):
        (m / x).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(jogo / x, m / x)
    (m / "lang/en_US").mkdir()
    shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
    escrever(m / "itens/itens_iwd2", plano)
    (m / "itens/itens.tp2").write_text("BACKUP ~itens/backup~\nAUTHOR ~univo~\nBEGIN ~itens do iwd2~\nLOAD_TRA ~itens/itens_iwd2/itens_iwd2.tra~\nINCLUDE ~itens/itens_iwd2/itens_iwd2.tph~\n", encoding="utf-8")

    def weidu(modo):
        x = subprocess.run([str(jogo / "weidu"), "itens/itens.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=m, capture_output=True, text=True, errors="replace", timeout=600, stdin=subprocess.DEVNULL)
        if ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") not in x.stdout:  # ele devolve 0 ate em FATAL ERROR
            raise RuntimeError(x.stdout[-1500:])
    ruim = []
    for vez in ("instalar", "instalar de novo"):
        weidu("--force-install")
        for k, x in enumerate(IDIOMA):
            d = ler_tlk(m / x)
            quer = [plano.get(i, y) for i, y in enumerate(antes[k])]
            dif = [i for i, y in enumerate(quer) if i >= len(d) or d[i] != y]
            if dif or len(d) != len(quer):
                ruim.append(f"{vez}, {x}: {len(dif)} textos fora do esperado {dif[:8]}")
        ruim += conferir_instalado(ler_tlk(m / IDIOMA[0]), r)
    weidu("--force-uninstall")
    ruim += [f"desinstalar nao devolveu {x}" for k, x in enumerate(IDIOMA) if ler_tlk(m / x)[:len(antes[k])] != antes[k]]
    if list((m / "override").iterdir()):
        ruim.append("arquivo novo no override")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--trocas", type=Path, default=TROCAS)
    q = ap.add_mutually_exclusive_group(required=True)
    q.add_argument("--saida", type=Path)
    q.add_argument("--instalado", action="store_true")
    q.add_argument("--provar", action="store_true")
    o = ap.parse_args(argv)
    if not o.trocas.is_file() or not (o.jogo / IDIOMA[0]).is_file():
        print("falta o trocas.json ou o dialog.tlk em portugues", file=sys.stderr)
        return 2
    r = regras(json.loads(o.trocas.read_text(encoding="utf-8")))
    t, tf = (ler_tlk(o.jogo / x) for x in IDIOMA)
    if o.instalado:
        ruim = conferir_instalado(t, r) + conferir_instalado(tf, r)
        print(*(ruim or [f"CERTO: {len(r)} historias novas no jogo, nenhuma velha"]), sep="\n")
        return int(bool(ruim))
    plano = planejar(t, r)
    if not plano:
        print("nada a trocar: ja instalado, ou nao e uma copia com os itens do Icewind Dale 2", file=sys.stderr)
        return 2
    if planejar(tf, r) != plano:
        print("o dialogf.tlk pede outra lista: a copia tem fala feminina num destes textos", file=sys.stderr)
        return 1
    if fora := ausentes(t, r):
        print(f"{len(fora)} historias da lista nao estao no jogo, a primeira: {fora[0][:80]!r}", file=sys.stderr)
        return 1
    if o.provar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as d:
            ruim = provar(o.jogo, Path(d) / "mini", r)
        print(*(ruim or [f"CERTO: {len(plano)} textos trocados, os outros {len(t) - len(plano)} iguais, repetir nao muda, desinstalar devolve"]), sep="\n")
        return int(bool(ruim))
    escrever(o.saida, plano)
    print(f"{len(plano)} textos, {len(r)} historias, em {o.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
