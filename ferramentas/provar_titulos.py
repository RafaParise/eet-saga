#!/usr/bin/env python3
"""provar_titulos.py - P385 a P388, numa COPIA com o 2690 e o titulos.tph: o titulo aparece na placa de cada um, e so na de quem e dono dele.

Quatro equipes: as seis fichas prontas; o save velho dele, com as biografias escritas na tela; companheiros com o protagonista chamado "Xan" (o impostor fica com a classe); companheiros da segunda leva. A ficha de cada um e aberta pela tela.
Uso: python3 provar_titulos.py COPIA DESTINO [--so-ler]     (~4 min; --so-ler rele as partidas ja jogadas; usar o eet-vaga.sh)
Saida 0 = 24 placas certas; 1 = alguma errada; 2 = a partida nao acabou. As fotos (f0 a f5 de cada pasta) tem de ser olhadas.
"""
import json
import re
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_itens_da_equipe as g  # noqa: E402
import prova_rapida as p  # noqa: E402
from provar_fossos import achar_save  # noqa: E402
import provar_monte as pm  # noqa: E402
import provar_monte_da_equipe as pe  # noqa: E402
import titulos as t  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

CASOS = {"impostor": ("xan6", "korgan8", "minsc6", "jaheir6", "montar6"), "segunda": ("sarevok", "viconi6", "imoen6", "mazzy8", "kagain6")}
VELHO = "velho"  # o save dele do fim dos Fossos: as biografias foram escritas na tela, antes do 2690


def equipes(copia, l, d):
    """{caso: ([(nome, CRE)], [titulo esperado, ou None = a classe])}"""
    rec, seis = d["recrutaveis"], {x["ficha"]: x["titulo"] for x in d["seis"]}
    fora = {"seis": ([pe.ficha(copia, n) for n in g.NUM], [seis[n] for n in g.NUM])}
    fora[VELHO] = (None, fora["seis"][1])
    for caso, quem in CASOS.items():
        cres = [l.ler(c, "cre") for c in quem]
        donos = [x[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower() for x in cres]
        dele = pe.ficha(copia, "OBBLADE")[1].replace(b"UVBIO\0", b"UVNAO\0")  # sem a marca: personagem criado qualquer
        fora[caso] = ([(b"Xan", dele)] + [(b"", x) for x in cres], [None] + [rec[q]["titulo"] for q in donos])
    return fora


def lidos(linhas):
    """[(titulo mostrado, classe)] por lugar"""
    return [tuple(x) for x in re.findall(r"\bplaca \d \[(.*?)\] \[(.*?)\]", "\n".join(linhas))]


def erros(caso, quer, tem):
    if len(tem) != len(quer):
        return [f"{caso}: {len(tem)} placas de {len(quer)}"]
    return [f"{caso}, lugar {i}: '{a}' em vez de '{q or c}'" for i, (q, (a, c)) in enumerate(zip(quer, tem)) if a != (q or c)]


def jogar(copia, destino, caso, gente, fases, passos):
    if gente is None:
        return p.rodar(copia, destino, {caso: fases}, {caso: passos}, base=achar_save(), juntos=1)
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        base = Path(pasta) / "000000007-Prova"
        base.mkdir()
        for f in p.BASE.iterdir():
            (base / f.name).write_bytes(pe.com_equipe(f.read_bytes(), gente) if f.name.lower() == "baldur.gam" else f.read_bytes())
        return p.rodar(copia, destino, {caso: fases}, {caso: passos}, base=base, juntos=1)


def main(argv=None):
    copia, destino = map(Path, (argv or sys.argv[1:])[:2])
    d, e = json.loads(t.DADOS.read_text(encoding="utf-8")), pm.E
    casos, ruim, falta = equipes(copia, Leitor(copia), d), [], False
    fases = [(3000, e("EndCutSceneMode()")), (8000, "uvLog('pronto')")]
    for i in range(6):
        fases += [(1500, f"uvLog('placa {i} ['..uvTitulo(characters[currentID])..'] ['..characters[currentID].class..']')"), (2500, f"uvLog('foi{i}')")]
    fases += [(500, "uvLog('fim')")]
    passos = "log:UVREF.pronto tecla:r espera:1.5 foto:f0 " + " ".join(f"log:UVREF.foi{i} clique:{792 + 55 * (i + 1)},555 espera:1 foto:f{i + 1}" for i in range(5)) + f" {p.FIM}"
    for caso, (gente, quer) in casos.items():
        if "--so-ler" in (argv or sys.argv):
            r = {caso: (destino / caso / "jogo.log").read_text(encoding="utf-8", errors="replace").splitlines()}
        else:
            r = jogar(copia, destino, caso, gente, fases, passos)
        tem = lidos(r[caso])
        falta |= not tem
        x = erros(caso, quer, tem)
        print(f"{caso}: {'; '.join(a for a, _ in tem)}", *x, sep="\n  ")
        ruim += x
    print(f"{len(ruim)} erro(s)")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
