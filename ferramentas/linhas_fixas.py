#!/usr/bin/env python3
"""linhas_fixas.py - splprot.2da: o motor acha a pergunta pela POSICAO da linha, e a dificuldade e as classes do livro escrevem o numero a mao.

30/12/2026: refeita a aparencia, a linha 210 (do corpo que fica) saiu do meio e voltou no fim. Tudo de 211 a 243 andou uma casa: "nivel > 9" virou "nivel <= 9", e o companheiro de nivel 1
ganhou os poderes do nivel 21. Nenhuma conferencia via. Agora a vaga fica reservada: antes do primeiro numero escrito a mao a tabela e completada ate ele; se ja passou dele, o WeiDU recusa.
31/12/2026: gerar o 2190 com a aparencia por baixo fazia a vaga virar catraca: cada volta somava umas 10 linhas, ate passar das 256 e a leva 18c parar no 2280. Vaga demais agora reprova.
Uso: linhas_fixas.py conferir COPIA            saida 1 = ha linha fora do numero que o nome dela diz, tabela acima de 256 linhas ou vaga demais
     linhas_fixas.py reservar COPIA [--aplicar]  poe a reserva nos pacotes que ja estao na copia (antes de tirar algo do meio da pilha); repetir nao muda nada
"""
import re
import sys
from pathlib import Path

MARCA = "// reserva das linhas fixas do splprot.2da"
TETO, VAGAS = 256, 1
FIXA = re.compile(r"^APPEND ~splprot\.2da~ ~(\d+)_", re.M | re.I)


def reserva(n):
    return (f"{MARCA}: o motor le pela posicao (linhas_fixas.py)\n"
            "COPY_EXISTING ~splprot.2da~ ~override~\n"
            "  COUNT_2DA_ROWS 4 uv_lin\n"
            f"  PATCH_IF uv_lin > {n} BEGIN PATCH_FAIL ~splprot.2da: a linha {n} ja tem dono (%uv_lin% linhas)~ END\n"
            f"  FOR (uv_i = uv_lin; uv_i < {n}; ++uv_i) BEGIN\n"
            "    INSERT_2DA_ROW uv_i 4 ~%uv_i%_UV_VAGA 0 0 0~\n"
            "  END\n"
            "BUT_ONLY\n")


def com_reserva(texto):
    """o .tph com a reserva antes da primeira linha fixa; igual se nao tem linha fixa ou se ja tem a reserva"""
    m = FIXA.search(texto)
    return texto if not m or MARCA in texto else texto[:m.start()] + reserva(int(m[1])) + texto[m.start():]


def fora_do_lugar(texto):
    """[(posicao, nome)] das linhas cujo nome comeca com um numero que nao e a posicao"""
    linhas = [x.split() for x in texto.splitlines()[3:] if x.split()]
    return [(i, x[0]) for i, x in enumerate(linhas) if (m := re.match(r"(\d+)_", x[0])) and int(m[1]) != i]


def inchada(texto):
    """[motivo] da tabela que passou do teto ou guarda vaga demais (a normal tem uma, a 210, do corpo que fica)"""
    nomes = [x.split()[0] for x in texto.splitlines()[3:] if x.split()]
    vagas = sum(n.endswith("_UV_VAGA") for n in nomes)
    return [f"{len(nomes)} linhas, o teto e {TETO}"] * (len(nomes) > TETO) + [f"{vagas} vagas, o normal e ate {VAGAS}: a aparencia estava por baixo quando o 2190 foi gerado"] * (vagas > VAGAS)


def pacotes(copia):
    for f in sorted(p for d in copia.glob("univo_*") if d.is_dir() for p in d.rglob("*.tp[ha]")):
        t = f.read_bytes().decode("latin1")
        if FIXA.search(t):
            yield f, t


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) < 2 or a[0] not in ("conferir", "reservar"):
        print(__doc__)
        return 2
    copia = Path(a[1])
    if a[0] == "conferir":
        f = next((x for x in (copia / "override").iterdir() if x.name.lower() == "splprot.2da"), None)
        if not f:
            print("sem splprot.2da")
            return 2
        ruins, cheia = fora_do_lugar(f.read_text("latin1")), inchada(f.read_text("latin1"))
        print(*(f"splprot.2da: {x}" for x in cheia), sep="\n", end="\n" if cheia else "")
        print(f"{len(ruins)} linha(s) fora do numero" + "".join(f"\n  posicao {i}: {n}" for i, n in ruins[:5]) if ruins else "splprot.2da: toda linha no numero dela")
        return int(bool(ruins or cheia))
    if not copia.resolve().name.startswith("_prova"):
        print("so numa copia _prova*")
        return 2
    for f, t in pacotes(copia):
        novo = com_reserva(t)
        print(f"{f.relative_to(copia)}: " + ("ja tem" if novo == t else "reserva posta" if "--aplicar" in a else "falta a reserva"))
        if novo != t and "--aplicar" in a:
            f.write_bytes(novo.encode("latin1"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
