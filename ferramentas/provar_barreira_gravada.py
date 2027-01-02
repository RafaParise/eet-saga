#!/usr/bin/env python3
"""provar_barreira_gravada.py - em partida, numa COPIA: a barreira (318 e 324) gravada com tempo 1 continua barrando depois que a condicao dela deixa de valer? (02/01/2027)

A guerra (P303) mostrou quatro pessoas com o 318 da UVCL11M ("nivel <= 5", tempo 1) preso na ficha 9000 s depois, e ha centenas de magias nossas com a mesma forma: a condicao e o nivel, a classe, um estado.
Se o motor guarda a barreira sem refazer a pergunta, quem recebeu a magia no nivel 5 nunca mais a recebe no 6. Se refaz a pergunta a cada vez, e so sujeira na ficha.
Quatro magias de laboratorio, iguais em tudo menos na barreira: 318 e 324, tempo 0 (como o jogo original) e 1. Cada uma barra a si mesma se o alvo tem o estado UVESTADO e, se passa, deixa um icone preso: a conta dos
icones na ficha diz quantas vezes ela entrou. Cada uma e dada quatro vezes: sem o estado, sem o estado, COM ele, e sem ele outra vez.
  o certo: 1, 2, 2, 3.   1, 2, 2, 2 = a barreira ficou cega depois de valer uma vez; 1, 1, 1, 1 = cega desde a primeira vez, mesmo sem valer
As magias entram no override so durante a partida. Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_barreira_gravada.py COPIA DESTINO [--base SAVE] [--so-comparar]     (~2 min)
Saida 0 = a de tempo 1 conta como a de tempo 0; 1 = a de tempo 1 barra quem nao devia; 2 = sem prova (faltou save, ou a de tempo 0, que e o controle, nao deu 1, 2, 2, 3).
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_feiticos as ef  # noqa: E402
import provar_volta as v  # noqa: E402

E = p.r.eval_
UVESTADO, TEM_ESTADO, ICONE = 254, 110, 99  # 110 = linha SPLSTATE=n da SPLPROT
NOME = 14043  # uma linha qualquer do dialog.tlk: quando a 324 barra, o motor escreve o nome da magia, e sem nome (-1) o jogo caiu (02/01/2027)
BARREIRAS = {"UVTB180": (318, 0), "UVTB181": (318, 1), "UVTB240": (324, 0), "UVTB241": (324, 1)}
LIGA, DESLIGA = "UVTBLIG", "UVTBDES"
CERTO = (1, 2, 2, 3)
PASSOS = "".join(f"log:UVREF.gravou.{n}[.] " * 2 + f"saves:p{n},{n} " for n in range(1, 5)) + "log:UVREF.fim foto:fim"  # cada log espera 40 s


def efeito(op, p1=0, p2=0, tempo=0, rec="", esp=0):
    return struct.pack("<HBBiiBBIBB8siiiiI", op, 2, 0, p1, p2, tempo, 2, 0, 100, 0, rec.encode("latin-1"), 0, 0, 0, 0, esp)


def magia(*efeitos):
    """uma magia inata de uma forma so, sem desenho; o nome e obrigatorio"""
    b = bytearray(0x72 + 0x28)
    b[:8] = b"SPL V1  "
    struct.pack_into("<ii", b, 8, NOME, -1)
    struct.pack_into("<H", b, 0x1C, 4)
    struct.pack_into("<I", b, 0x34, 1)
    struct.pack_into("<ii", b, 0x50, -1, -1)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x28, 0, 0)
    struct.pack_into("<BBH", b, 0x72, 1, 0, 4)
    struct.pack_into("<BBHHH", b, 0x72 + 0x0C, 1, 0, 30, 1, 0)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efeitos), 0)
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    return bytes(b) + b"".join(efeitos)


def magias():
    """{nome: bytes}"""
    out = {n: magia(efeito(op, UVESTADO, TEM_ESTADO, t, n), efeito(142, 0, ICONE, 9)) for n, (op, t) in BARREIRAS.items()}
    return {**out, LIGA: magia(efeito(328, 0, UVESTADO, 9, "", 1)), DESLIGA: magia(efeito(321, 0, 0, 1, LIGA))}


def fases():
    da = lambda n: E(f'ApplySpellRES("{n}",Player1)')  # noqa: E731
    out = [(1000, "uvLog('comeca')")]
    for n, antes in enumerate((None, None, LIGA, DESLIGA), 1):
        out += [(2000, da(antes))] if antes else []
        out += [(700, da(m)) for m in BARREIRAS] + [(6000, E("SaveGame(1)")), (500, f"uvLog('gravou {n}.')")]
    return out + [(500, "uvLog('fim')")]


def contar(efeitos):
    """{magia: (vezes que entrou, barreiras presas na ficha)}, mais o estado ligado; efeitos = os de ef.ler_ficha"""
    conta = {n: (sum(e[0] == 142 and e[2] == ICONE and e[5] == n for e in efeitos), sum(e[0] == op and e[5] == n for e in efeitos)) for n, (op, _) in BARREIRAS.items()}
    return conta, any(e[0] == 328 and e[2] == UVESTADO for e in efeitos)


def julgar(saves):
    """(saida, [texto]); saves = os efeitos do protagonista em cada gravacao, None onde faltou"""
    if len(saves) != 4 or any(s is None for s in saves):
        return 2, ["SEM PROVA: faltou gravacao"]
    lidos = [contar(s) for s in saves]
    if [x[1] for x in lidos] != [False, False, True, False]:
        return 2, [f"SEM PROVA: o estado devia estar ligado so na 3a gravacao, e esteve {[x[1] for x in lidos]}"]
    vezes = {n: tuple(x[0][n][0] for x in lidos) for n in BARREIRAS}
    texto = [f"{op} tempo {t}: entrou {', '.join(map(str, vezes[n]))}; barreiras presas {', '.join(str(x[0][n][1]) for x in lidos)}" for n, (op, t) in BARREIRAS.items()]
    if torto := [n for n, (_, t) in BARREIRAS.items() if t == 0 and vezes[n] != CERTO]:
        return 2, [*texto, f"SEM PROVA: o controle (tempo 0) nao deu {CERTO}: {', '.join(torto)}"]
    cegas = [str(op) for n, (op, t) in BARREIRAS.items() if t == 1 and vezes[n] != CERTO]
    return (1, [*texto, f"com tempo 1 barra quem nao devia: {', '.join(cegas)}"]) if cegas else (0, [*texto, "com tempo 1 o motor refaz a pergunta: so sobra sujeira na ficha"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        copia = o.copia.resolve()
        p.rodar(copia, o.destino, {"barreira": fases()}, {"barreira": PASSOS}, base=o.base, postos={copia / "override" / f"{n.lower()}.spl": b for n, b in magias().items()}, prazo=360)
    achou = [v.ultimo(o.destino / "barreira" / f"p{n}") for n in range(1, 5)]
    saida, texto = julgar([ef.ler(s)["equipe"]["EU"]["efeitos"] if s else None for s in achou])
    print(*texto, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
