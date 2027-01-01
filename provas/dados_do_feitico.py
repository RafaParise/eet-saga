#!/usr/bin/env python3
"""dados_do_feitico.py: quantos dados de dano um feitico rolou em partida, e se a metade do salvamento valeu. So le jogo.log de prova (01/01/2027, pergunta da EET sobre o Abi-Dalzim).

  python3 dados_do_feitico.py LANCADOR FEITICO [--lado 8] PASTA_OU_LOG...

Junta, depois de cada "LANCADOR: FEITICO", o dano do LANCADOR em cada vitima, separado por equipe (o Legado dobra) ou invocado, e por ter passado no salvamento.
dados = media do dano inteiro / media do dado; quem passou conta em dobro, e a equipe no Legado pela metade.
Saida: 0 mediu, 2 o feitico nao aparece ou ninguem levou dano."""
import re
import sys
from pathlib import Path

EQUIPE = re.compile(r"(Clerigo|Guerreiro|Patrulheiro|Paladino|Mago \d|Druida|Ladrao|Bardo|Monge)$")


def ler(texto, quem, feitico, janela=150):
    """[(vitima, dano, passou no salvamento, da equipe)], um por vitima e lancamento."""
    saida, resta, passou = [], 0, set()
    for lin in texto.splitlines():
        m = re.search(r"UVREF DIARIO ([^:]+): (.*)", lin)
        if m and m[1] == quem and m[2].removeprefix("Lançando ").startswith(feitico):  # o registro escreve das duas formas; so a curta fez dizer "nao lancou" em 2 lutas em que lancou (01/01)
            resta, passou = janela, set()
        if resta <= 0:
            continue
        resta -= 1
        if not m:
            continue
        v, t = m[1], m[2]
        if t.startswith("Salvamento contra Feiti"):
            passou.add(v)
        d = re.match(rf"Sofr(?:eu|e) (\d+) de dano \S+ de {re.escape(quem)}\b", t) or re.match(rf"{re.escape(quem)} causou (\d+) de dano em ", t)
        if d:  # "Sofre N (M de dano resistido)" e a forma do normal; o dado rolou N + M
            resistiu = re.search(r"(\d+) de dano resistido", t)
            saida.append((v, int(d[1]) + (int(resistiu[1]) if resistiu else 0), v in passou, bool(EQUIPE.match(v))))
            passou.discard(v)
    return saida


def dados(golpes, lado, legado):
    """A media de dados rolados por golpe, desfeitos a metade e o dobro."""
    inteiro = [d * (2 if passou else 1) / (2 if equipe and legado else 1) for _, d, passou, equipe in golpes]
    return sum(inteiro) / len(inteiro) / ((lado + 1) / 2) if inteiro else None


def principal(args):
    lado = 8
    if "--lado" in args:
        i = args.index("--lado"); lado = int(args[i + 1]); del args[i:i + 2]
    if len(args) < 3:
        print(__doc__); return 2
    quem, feitico, achou = args[0], args[1], False
    for p in map(Path, args[2:]):
        for log in [p] if p.is_file() else sorted(p.glob("**/jogo.log")):
            t = log.read_text(errors="replace"); g = ler(t, quem, feitico)
            if not g:
                continue
            achou = True; legado = "legado 1" in t
            print(f"{log.parent.name}: {'Legado' if legado else 'normal'}, {dados(g, lado, legado):.1f} dados de {lado} por golpe")
            for nome, filtro in (("equipe", True), ("outros", False)):
                for salvo in (True, False):
                    x = [d for _, d, s, e in g if e == filtro and s == salvo]
                    if x:
                        print(f"   {nome}, {'passou' if salvo else 'falhou'}: {len(x)} golpe(s), {min(x)} a {max(x)}, media {sum(x) / len(x):.0f}")
    return 0 if achou else 2


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
