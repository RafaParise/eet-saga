#!/usr/bin/env python3
"""registro_primeiro.py - P306, componente 2520: num jogo com ele, a fala que poe registro no diario sai primeiro, em toda conversa sorteada do jogo que alguem usa (so le)

Quem escreve o .d e simula a conversa e o gerar_registro_primeiro.py (parise-linux). Aqui a conversa de antes vem da copia de seguranca do WeiDU (ou do .bif, se nenhum mod a tinha mudado), a de agora vem do jogo,
e as duas passam pela mesma conferencia: nada mudou fora do pedido, e todo registro sai nas primeiras conversas, seja qual for o sorteio.
Uso: python3 registro_primeiro.py JOGO     (~10 s)     saida 0 = certo; 1 = defeito ou conversa que ficou de fora
"""
import re
import sys
from pathlib import Path

ENTREGAS = Path.home() / "Projetos/univo-core/entregas-eet"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ENTREGAS)]
import gerar_registro_primeiro as g  # noqa: E402
import missoes  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COMPONENTE = "2520"
DEPOIS = "2530"
MARCA = re.compile(rb'"UVR[0-9A-F]{8}"')


def conferir(jogo, backup=None):
    """([defeitos], quantas conversas)"""
    jogo = Path(jogo)
    backup = backup or jogo / "univo_eet/backup" / COMPONENTE
    agora = Leitor(jogo)
    for p in (jogo / "univo_eet/backup" / DEPOIS).glob("*"):  # o 2530 troca o gatilho destas falas: a conferencia deste e do jogo como ele o deixou (a do 2530: gerar_fala_uma_vez.py JOGO --instalado)
        if p.suffix.lower() == ".dlg":
            agora.over[p.name.lower()] = p
    mexidas = {n for n in agora.nomes("dlg") if MARCA.search(agora.ler(n, "dlg"))}
    velhas = {p.name.lower(): p for p in backup.glob("*") if p.suffix.lower() == ".dlg"}

    class Antes(Leitor):
        def __init__(self, pasta):
            super().__init__(pasta)
            for n in mexidas:
                self.over.pop(f"{n}.dlg", None)
                if p := velhas.get(f"{n}.dlg"):
                    self.over[f"{n}.dlg"] = p
    guarda, missoes.Leitor = missoes.Leitor, Antes
    try:
        _, plano, lidas = g.montar(jogo)
    finally:
        missoes.Leitor = guarda
    ruim = [f"{n}: fala com registro ainda sorteada" for n in sorted(set(plano) - mexidas)] + [f"{n}: mudada sem estar no plano" for n in sorted(mexidas - set(plano))]
    for n in sorted(mexidas & set(plano)):
        ruim += [f"{n}: {x}" for x in g.conferir(lidas[n], g.ler(agora.ler(n, "dlg")), plano[n])]
    if "a viajem" in agora.txt(200358):
        ruim.append("texto 200358: a viajem")
    return ruim, len(plano)


def main(argv):
    if len(argv) != 1 or not (Path(argv[0]) / "chitin.key").is_file():
        print(__doc__)
        return 2
    ruim, n = conferir(argv[0])
    print(*ruim, f"{n} conversas, {len(ruim)} defeitos", sep="\n")
    return int(bool(ruim) or not n)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
