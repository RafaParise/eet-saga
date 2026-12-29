#!/usr/bin/env python3
"""pericia_de_mask.py JOGO - P275: quem concede o desarme e a tabela aprovada, sem mais nem menos, e o sacerdote de Mask tem a pericia do livro (28/12/2026). So le.

  fontes  todo .spl, .itm, .cre e .eff do jogo que da a tentativa (UVDESDAR ou UVDESAR): so as da tabela de docs/ARMADILHAS-SEM-LADRAO.md
  kits    kit de sacerdote de deus cujo livro da pericia de ladrao: so o de Mask existe; aparecendo outro, reprova ate alguem ler o livro
  mask    +15% por nivel ate 95%, com a descricao dizendo o mesmo
Saida 0 = certo; 1 = diferente.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

FONTES = {"sppr205.spl", "ohoord2.spl", "wandtrp.itm", "uvdesdar.spl"}
# Faiths & Avatars e Demihuman Deities, pelo levantamento de entrada-duet/DUET-SACERDOTES-COM-PERICIA.md
DEUSES = re.compile(r"mask|vergadain|erevan|abbathor|vhaeraun|brandobaris|demarc|hurndar", re.I)
TETO, PASSO = 95, 15


def concede(pasta):
    return {f.name.lower() for f in pasta.iterdir() if f.suffix.lower() in (".spl", ".itm", ".cre", ".eff") and re.search(rb"UVDESDAR|UVDESAR\0", f.read_bytes().upper())}


def soma(tabela, valor, nivel):
    """pericia ganha ate o nivel; valor = {magia: pontos}"""
    linhas = [x.split() for x in tabela.splitlines()[3:]]
    return sum(valor.get(c[3:].lower(), 0) for x in linhas for c in x[1:nivel + 1] if c.upper().startswith("AP_"))


def pontos(spl):
    """soma do efeito 91 (achar armadilhas) somado e permanente em quem lanca"""
    e = struct.unpack_from("<I", spl, 0x6A)[0]
    ef = [struct.unpack_from("<HBBiiBB", spl, i) for i in range(e, len(spl) - 47, 48)]
    return sum(p1 for op, alvo, _, p1, p2, tempo, _ in ef if (op, alvo, p2, tempo) == (91, 1, 0, 9))


def main(jogo):
    l, ruim = Leitor(jogo), []
    f = concede(Path(jogo) / "override")
    ruim += [f"concede o desarme e nao esta na tabela aprovada: {sorted(f - FONTES)}"] if f - FONTES else []
    ruim += [f"devia conceder e nao concede: {sorted(FONTES - f)}"] if FONTES - f else []
    kits = [x.split() for x in l.ler("kitlist", "2da").decode("latin-1").splitlines()[3:] if x.split()]
    do_livro = {x[1].upper(): int(x[4]) for x in kits if len(x) > 4 and x[4].isdigit() and int(x[8]) == 3 and DEUSES.search(x[1] + " " + l.txt(int(x[2])))}
    ruim += [f"kits de deus com pericia de ladrao: {sorted(do_livro)}, esperava so o OHMASK"] if set(do_livro) != {"OHMASK"} else []
    if "OHMASK" in do_livro:
        tab = l.ler("ohmask", "2da").decode("latin-1")
        valor = {}
        for m in {c[3:].lower() for c in tab.split() if c.upper().startswith("AP_")}:
            b = l.ler(m, "spl")
            valor[m] = pontos(b) if b else 0
        ruim += [f"nivel {n}: {soma(tab, valor, n)}%, o livro da {min(TETO, PASSO * n)}%" for n in range(1, 51) if soma(tab, valor, n) != min(TETO, PASSO * n)]
        ruim += ["a descricao do kit nao diz a pericia"] if f"+{PASSO}% por nível em Encontrar Armadilhas" not in l.txt(do_livro["OHMASK"]) else []
    print(*ruim[:12] or ["so as fontes aprovadas concedem o desarme; o sacerdote de Mask tem +15% por nivel, ate 95%"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
