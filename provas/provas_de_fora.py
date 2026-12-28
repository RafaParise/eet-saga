#!/usr/bin/env python3
"""provas_de_fora.py - as duas provas da telemetria que o provas_da_telemetria.py deixa de fora, num comando so: o diario cheio na tela (P232) e todos os feiticos ao mesmo tempo (P180) (27/12/2026)

O diario vai primeiro, porque a prova dos feiticos ARMA a copia. Ela joga as 4 partes em cada dificuldade, repete so os feiticos que faltaram ate cobrir a lista, manda a equipe andar, mata os inimigos para ver quem sai do Labirinto e desarma a copia.
Uso: python3 provas_de_fora.py estado COPIA                      o que passou, falhou e falta (so le)
     python3 provas_de_fora.py rodar COPIA [diario|feiticos]     o que falta (~1h30 com vaga livre; por systemd-run). COPIA nova = clone do jogo instalado; so nome _prova-*
     python3 provas_de_fora.py abriu COPIA REGEX                 que prova abriu um arquivo assim (ex.: '^(z0hamt|uvhamt)'): 0 = nenhuma, 1 = alguma, 2 = ha prova sem gravacao
Parte que ja foi ate o fim na mesma montagem nao repete. Resultado: ~/.cache/provas-da-telemetria/COPIA/fora/, ultima linha do que imprime = "saida N".
Saida 0 = tudo certo; 1 = alguma falhou; 2 = falta rodar ou ficou sem prova
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CASA = Path.home()
JOGO = CASA / "Jogos/EET-iwd/eet"
E = CASA / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
VAGA = CASA / ".cache/eet-vaga.sh"
SAIDA = CASA / ".cache/provas-da-telemetria"
BASE = CASA / ".cache/eet-prova-volta/base"
PARADAS = {"trono": "trono", "passagem": "saida"}  # passagem da saga: a ultima parada dela, cujo save vai para a tela
ABRIU = CASA / ".cache/eet-p168/abriu.so"  # anota os arquivos que o jogo abre; e o que deixa a prova valer numa montagem seguinte, por escopo
PARTES, RESTOS = 4, 4


def fim(texto):
    """o N da ultima linha `saida N as ...`, ou None"""
    m = re.findall(r"^saida (\d+)", texto, re.M)
    return int(m[-1]) if m else None


def problemas(texto):
    """o que uma partida dos feiticos reprovou, menos `nao sairam`: feitico que faltou numa parte e coberto pelo resto, e quem julga e a cobertura"""
    achou = re.search(r"^gente que a luta deixou na area:.*\n((?:.*\n?)*)", texto, re.M)
    if not achou:
        return None  # nao foi ate o fim
    return [x for x in achou[1].splitlines() if x and not x.startswith(("saida ", "tudo certo", "ordem de andar")) and not re.match(r"lado [AB]: \d+ feitico\(s\) nao sairam", x)]


def acabou(texto):
    return "sem vaga em 50 min" not in texto and (problemas(texto) is not None or ": 0 feiticos ainda por sair" in texto)


def julgar(d):
    """[(nome, 'certa'|'FALHOU'|'sem prova'|'falta', detalhe)]"""
    ler = lambda n: (d / f"{n}.txt").read_text(errors="replace") if (d / f"{n}.txt").exists() else None  # noqa: E731
    out = []
    for n in PARADAS:
        for q in ("saga", "foto"):
            t = ler(f"{q}-{n}")
            f = None if t is None else fim(t)
            out.append((f"{q}-{n}", "falta" if t is None else {0: "certa", 1: "FALHOU"}.get(f, "sem prova"), ""))
    for dif in ("normal", "pesadelo"):
        for k in range(1, PARTES + 1):
            t = ler(f"{dif}-{k}de{PARTES}")
            ruim = None if t is None else problemas(t)
            out.append((f"{dif}-{k}de{PARTES}", "falta" if t is None else "sem prova" if ruim is None else "FALHOU" if ruim else "certa", "; ".join(ruim or [])))
        for f in sorted(d.glob(f"{dif}-resto*.txt")):
            ruim = problemas(f.read_text(errors="replace"))
            if ruim:
                out.append((f.stem, "FALHOU", "; ".join(ruim)))
    paz = set(re.findall(r"^(\S+): em paz, a equipe inteira andou", ler("soltar") or "", re.M))
    for n in ("cobertura", "andar", "soltar"):
        t = ler(n)
        q = "falta" if t is None else {0: "certa", 1: "FALHOU"}.get(fim(t), "sem prova")
        parou = set(re.findall(r"^(\S+): (?:SEM PROVA|nao sairam)", t or "", re.M)) if n == "andar" else set()
        if parou and parou <= paz:  # com inimigo na boca do beco ou equipe encantada ninguem anda; sem eles andou
            q = "certa"
        out.append((n, q, f"em paz: {' '.join(sorted(parou))}" if parou and q == "certa" else ""))
    return out


def veredito(casos):
    qs = {q for _, q, _ in casos}
    return 1 if "FALHOU" in qs else 2 if qs & {"falta", "sem prova"} else 0


def chama(args, saida, vaga=True):
    """roda e guarda em SAIDA; sem vaga nao e defeito: tenta mais duas vezes"""
    amb, g = dict(os.environ), saida.parent / "abertos" / saida.stem
    if vaga:
        g.mkdir(parents=True, exist_ok=True)
        amb |= {"UVABRIU_SO": str(ABRIU), "UVABRIU": str(g)}
    for _ in range(3):
        with saida.open("w") as f:
            r = subprocess.run([*([str(VAGA)] if vaga else []), sys.executable, "-u", *map(str, args)], cwd=E, env=amb, stdout=f, stderr=subprocess.STDOUT)
            if not vaga:
                f.write(f"saida {r.returncode}\n")
        if "sem vaga em 50 min" not in saida.read_text(errors="replace"):
            break
    print(saida.stem, r.returncode, flush=True)
    return r.returncode


def abriu(d, rx):
    """({prova: [arquivos que casam]}, [prova que jogou sem gravacao])"""
    achou, sem = {}, []
    for t in sorted(d.glob("*.txt")):
        if not re.match(r"(saga|foto|normal|pesadelo|andar|soltar)", t.stem) or ": 0 feiticos ainda por sair" in t.read_text(errors="replace"):
            continue
        nomes = {Path(x).name for f in (d / "abertos" / t.stem).glob("*.txt") for x in f.read_text(errors="replace").splitlines() if x}
        if not nomes:
            sem.append(t.stem)
        elif c := sorted(n for n in nomes if re.search(rx, n, re.I)):
            achou[t.stem] = c
    return achou, sem


def diario(c, d):
    eq = sorted(q for q in (CASA / "Jogos/_saves-do-windows").rglob("000000007-(Rafael Parise)-Pr*") if "Morte De Gorion" in str(q))[0]
    for n, parada in PARADAS.items():
        s, f = d / f"saga-{n}.txt", d / f"foto-{n}.txt"
        if not s.exists() or fim(s.read_text(errors="replace")) != 0:
            chama([E / "provar_diario_saga.py", c, d / "saga", "--base", BASE, "--equipe", eq, "--so", n], s)
        if not f.exists() or fim(f.read_text(errors="replace")) != 0:
            chama([E / "foto_diario.py", c, d / f"foto-{n}", d / "saga" / n / "partida" / parada], f)


def feiticos(c, d):
    prova = E / "provar_estresse_feiticos.py"
    if not (c / "uv180-antes/lista.json").exists() and chama([prova, "armar", c], d / "armar.txt", vaga=False):
        raise SystemExit("nao armou a copia: ver armar.txt")

    def joga(nome, *args):
        t = d / f"{nome}.txt"
        if t.exists() and acabou(t.read_text(errors="replace")):
            return
        shutil.rmtree(d / nome, ignore_errors=True)
        with (d / f"vigia-{nome}.txt").open("w") as v:  # congelou sem cair: guarda a pilha
            vigia = subprocess.Popen([sys.executable, str(E / "vigiar_trava.py"), str(c), str(d / nome / "jogo.log"), str(d / f"pilha-{nome}.txt"), "--minutos", "180"], stdout=v, stderr=v)
            try:
                chama([prova, "provar", c, d, *args], t)
            finally:
                vigia.kill()
                vigia.wait()

    for dif in ("normal", "pesadelo"):
        x = ["--pesadelo"] if dif == "pesadelo" else []
        for k in range(1, PARTES + 1):
            joga(f"{dif}-{k}de{PARTES}", "--parte", f"{k}/{PARTES}", *x)
        for k in range(1, RESTOS + 1):
            nome = f"{dif}-resto{k if k > 1 else ''}"
            joga(nome, "--resto", *x)
            if ": 0 feiticos ainda por sair" in (d / f"{nome}.txt").read_text(errors="replace"):
                break
    chama([prova, "cobertura", c, d], d / "cobertura.txt", vaga=False)
    chama([prova, "andar", c, d], d / "andar.txt")
    chama([prova, "soltar", c, d], d / "soltar.txt")
    chama([prova, "desarmar", c], d / "desarmar.txt", vaga=False)


def preparar(c, d):
    """clona o jogo se a copia nao existe; resultado de outra montagem nao vale"""
    if not c.name.startswith("_prova-"):
        raise SystemExit("so numa copia chamada _prova-*")
    if not c.exists():
        nova = c.with_name(c.name + ".nova")
        subprocess.run(["cp", "-a", "--reflink=always", str(JOGO), str(nova)], check=True)
        nova.rename(c)
    agora, marca = (c / "WeiDU.log").read_bytes(), d / "WeiDU.log"
    if marca.exists() and marca.read_bytes() != agora:
        raise SystemExit(f"{d} e de outra montagem: apague ou use outra copia")
    d.mkdir(parents=True, exist_ok=True)
    marca.write_bytes(agora)


def main(a):
    if len(a) == 3 and a[0] == "abriu":
        achou, sem = abriu(SAIDA / Path(a[1]).name / "fora", a[2])
        print(*(f"abriu  {n}  {' '.join(c)}" for n, c in achou.items()), *(f"sem gravacao  {n}" for n in sem), sep="\n")
        s = 1 if achou else 2 if sem or not (SAIDA / Path(a[1]).name / "fora/abertos").exists() else 0
        print(f"saida {s}")
        return s
    if len(a) < 2 or a[0] not in ("estado", "rodar") or a[2:] not in ([], ["diario"], ["feiticos"]):
        print(__doc__)
        return 2
    c = Path(a[1]).expanduser().absolute()
    d = SAIDA / c.name / "fora"
    if a[0] == "rodar":
        preparar(c, d)
        for nome, f in (("diario", diario), ("feiticos", feiticos)):
            if a[2:] in ([], [nome]):
                f(c, d)
    casos = julgar(d)
    for n, q, det in casos:
        print(f"{q}  {n}  {det}".rstrip())
    s = veredito(casos)
    print(f"saida {s}")
    return s


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
