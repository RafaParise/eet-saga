#!/usr/bin/env python3
"""provar_leva18.py - as tres pecas de texto e de bando do parise-linux JUNTAS, na ordem da montagem da EET, numa miniatura (30/12/2026)

Ordem: 2590 (historia dos itens), 2620 (bandos), cada um na sua chamada do WeiDU; depois o corrigir_textos.py da EET com a lista dela mais a grafia_tlk.json no fim de "trocas".
No fim roda os cinco conferentes; antes de tudo, roda os mesmos na copia (so leem), para se ver quem ja reprovava. A copia so e lida; a miniatura mora em ~/.cache e sai no fim.
Uso: python3 provar_leva18.py COPIA [--fica]     --fica deixa a miniatura
Saida 0 = os cinco em 0 depois; 1 = algum reprovou; 2 = nao montou
"""
import argparse
import concurrent.futures
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LEEM = {".are", ".cre", ".spl", ".itm", ".sto", ".2da", ".ids", ".wmp", ".lua", ".menu", ".bcs"}
EET = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"


def roda(*c, cwd=AQUI):
    r = subprocess.run([str(x) for x in c], cwd=cwd, capture_output=True, text=True, errors="replace", timeout=1800, stdin=subprocess.DEVNULL)
    return r.returncode, (r.stdout + r.stderr).strip()


def miniatura(jogo, m):
    m.mkdir(parents=True)
    (m / "chitin.key").symlink_to((jogo / "chitin.key").resolve())
    for x in jogo.rglob("*.[bB][iI][fF]"):  # atalho por arquivo, em pasta de verdade: o leitor da EET nao entra em pasta que e atalho, e devolvia arquivo vazio
        d = m / x.relative_to(jogo)
        d.parent.mkdir(parents=True, exist_ok=True)
        d.symlink_to(x.resolve())
    shutil.copytree(jogo / "characters", m / "characters")
    (m / "override").mkdir()  # copia de verdade, nunca atalho: o WeiDU escreve por cima. So o que os conferentes leem: 67 mil arquivos levavam mais de um minuto
    lista = "".join(f"{x.name}\0" for x in (jogo / "override").iterdir() if x.suffix.lower() in LEEM)
    if subprocess.run(["xargs", "-0", "cp", "--reflink=auto", "-t", str(m / "override")], input=lista, text=True, cwd=jogo / "override").returncode:
        raise RuntimeError("nao copiei o override")
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk", "engine.lua", "weidu.conf"):
        (m / x).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(jogo / x, m / x)
    (m / "lang/en_US").mkdir()
    shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
    tp2 = m / "univo_eet/univo_eet.tp2"
    tp2.parent.mkdir()
    shutil.copyfile(AQUI / "bandos_equilibrados.tph", tp2.parent / "bandos_equilibrados.tph")
    tp2.write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\n"
                   "BEGIN ~itens do iwd2~ DESIGNATED 2590\nLOAD_TRA ~univo_eet/itens_iwd2/itens_iwd2.tra~\nINCLUDE ~univo_eet/itens_iwd2/itens_iwd2.tph~\n"
                   "BEGIN ~bandos~ DESIGNATED 2620\nINCLUDE ~univo_eet/bandos_equilibrados.tph~\n", encoding="utf-8")


def lista_somada(t):
    """uma copia das ferramentas da EET com as nossas trocas no fim das dela"""
    for x in ("ferramentas", "traducao"):
        shutil.copytree(EET / x, t / x, ignore=shutil.ignore_patterns("__pycache__", "llama", "*.gguf"))
    p = t / "traducao/correcoes_tlk.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    lista = json.loads((AQUI / "grafia_tlk.json").read_text(encoding="utf-8"))
    nossas, passam = lista["trocas"], set(lista["para_so_se_houver"])  # correcoes dela em texto que o 2590 reescreve inteiro: o trecho certo some junto
    if falta := passam - {x[0] for x in d["trocas"]}:
        print("ja sairam da lista da EET:", sorted(falta))
    d["so_se_houver"] += [x for x in d["trocas"] if x[0] in passam]
    d["trocas"] = [x for x in d["trocas"] if x[0] not in passam]
    dela = {x[0] for x in d["trocas"]}
    if rep := [x[0] for x in nossas if x[0] in dela]:
        print("ja estao na lista da EET:", rep)
    d["trocas"] += [x for x in nossas if x[0] not in dela]
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return t / "ferramentas/corrigir_textos.py"


def conferentes(m, corrigir):
    py = sys.executable
    c = {"2590 itens": ("gerar_itens_iwd2.py", m, "--instalado"), "2620 bandos": ("bandos_equilibrados.py", "conferir", m), "grafia": ("grafia_tlk.py", m, "--instalado"),
         "magias": ("descricoes_magias.py", m), "corrigir_textos": (corrigir, m, "--conferir")}
    with concurrent.futures.ThreadPoolExecutor(3) as f:  # so leem; tres por vez cabem na memoria
        return dict(zip(c, f.map(lambda x: roda(py, *x), c.values())))


def weidu(jogo, m, n):
    s = roda(jogo / "weidu", "univo_eet/univo_eet.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--force-install", n, cwd=m)[1]
    if "SUCCESSFULLY INSTALLED" not in s:  # ele devolve 0 ate em FATAL ERROR
        raise RuntimeError(s[-1500:])


def mostra(titulo, r):
    print(titulo, *(f"  {n}: saida {s}" + ("" if not s else " | " + " / ".join(x.splitlines()[-4:])[:700]) for n, (s, x) in r.items()), sep="\n", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--fica", action="store_true")
    a = ap.parse_args(argv)
    jogo, py = a.jogo.expanduser().resolve(), sys.executable
    t = Path(tempfile.mkdtemp(prefix="leva18-", dir=Path.home() / ".cache"))
    m = t / "mini"
    try:
        corrigir = lista_somada(t / "eet")
        with concurrent.futures.ThreadPoolExecutor(1) as f:  # o antes se le na propria copia, enquanto a miniatura nasce
            antes = f.submit(conferentes, jogo, corrigir)
            miniatura(jogo, m)
            mostra("ANTES (as nossas tem de reprovar)", antes.result())
        for n, c in (("2590", (py, "gerar_itens_iwd2.py", m, "--saida", m / "univo_eet/itens_iwd2")), ("2620", (py, "bandos_equilibrados.py", "montar", m, m / "univo_eet/bandos_equilibrados"))):
            s, x = roda(*c)
            print(n, x.splitlines()[-1], flush=True)
            if s:
                return 2
            weidu(jogo, m, n)
        s, x = roda(py, corrigir, m, "--aplicar")
        print("corrigir_textos", s, [y for y in x.splitlines() if "trechos a trocar" in y], flush=True)
        if s:
            return 2
        r = conferentes(m, corrigir)
        mostra("DEPOIS", r)
        return int(any(s for s, _ in r.values()))
    except RuntimeError as e:
        print("nao montou:", e)
        return 2
    finally:
        print("miniatura em", m) if a.fica else shutil.rmtree(t)


if __name__ == "__main__":
    sys.exit(main())
