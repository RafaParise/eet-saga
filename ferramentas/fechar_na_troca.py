#!/usr/bin/env python3
"""fechar_na_troca.py - depois da troca, fecha com prova os pedidos que so esperavam a versao final (28/12/2026).

  fechar_na_troca.py            simula: diz quais provas valem para a final (JOGO=PASTA mede outra, ex.: a candidata antes da troca); nao fecha nada
  fechar_na_troca.py --aplicar  chama `pedidos provar ID --cmd` em cada um que vale; so na final de verdade (recusa se JOGO estiver definido)
PEDIDOS diz a prova de cada criterio INTEIRO; pedido com parte do criterio sem prova nao entra aqui. Saida 0 = todos valem; 1 = algum nao.
"""
import subprocess
import sys
import os
from pathlib import Path

PROJETO = Path(__file__).resolve().parent.parent
TETO = "python3 ~/Projetos/univo-core/entregas-eet/conferir_teto_arremesso.py {FINAL}"
VARIANTES = "python3 ferramentas/arremesso_variantes.py {FINAL}"
PEDIDOS = {
    "P93": (["magias", "magias-novas"], ["python3 ferramentas/conferir_magias.py {FINAL}"]),
    "P109": (["inacabados", "inacabados-jogo", "historia"], ["test -s docs/ITENS-INACABADOS.md"]),
    "P145": (["corpos", "corpo-volta", "formas", "formas-morrer"], []),
    "P171": (["save-inicial"], []),
    "P163": (["nf:resistencias"], []),
    "P165": (["tel:telas-mundo", "tel:telas-menu"], []),
    "P166": (["recrutas-bg1"], ["test $(grep -c \": certo$\" ~/.cache/eet-placar-final-28/registro/recrutas-telemetria.log) = 5"]),  # as outras cinco partidas sao da telemetria, na _prova-final-p; o bg1 travou nela por erro do robo e foi repetido
    "P169": (["tel:gatilhos"], []),
    "P173": (["arsenal", "monte"], []),  # fotos olhadas em 28/12: arena do 1 e sala em que a equipe acorda no 2; a taverna do 2 so pelo arquivo
    "P184": (["missoes", "guia"], []),
    "P205": (["poderes", "kits-livro", "surtos", "escudo-caos", "poderes-classe"], []),  # Escudos do Caos medidos com surtos; o Dweomer (dweomer-nivel) sorteia, e a saida 2 dele e falta de sorteio
    "P224": (["alma"], ["test -s docs/VOLTA-DA-ALMA.md"]),
    "P229": (["familiar", "pdf:fora", "pdf:trono", "pdf:trono-mochila", "pdf:captura"], []),
    "P232": (["tel:diario", "viagem", "passagem", "fossos"], ["test $(tail -qn1 ~/.cache/provas-da-telemetria/_prova-final-p/fora/{saga,foto}-{trono,passagem}.txt | grep -c \"^saida 0 \") = 4"]),  # fotos da tela olhadas em 28/12; nos Black Pits a anotacao 30289 segue no save da chegada
    "P236": (["familiar", "pdf:fora"], []),
    "P270": (["pdf:evocados"], ["test -s docs/LIMITE-EVOCADOS.md"]),
    "P299": (["compra-arremesso1", "compra-arremesso2"], [VARIANTES]),
    "P300": (["itens-texto", "cor-figura", "luta-arremesso"], [VARIANTES, TETO]),
}


def comando(provas, extras):
    return " ".join(["python3 ferramentas/vale_na_final.py", *provas, *(f"--e '{e}'" for e in extras)])


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if a not in ([], ["--aplicar"]):
        print(__doc__)
        return 2
    if a and os.environ.get("JOGO"):
        print("RECUSADO: com JOGO definido so da para simular; pedido fecha na versao final")
        return 2
    ruim = 0
    for p, (provas, extras) in PEDIDOS.items():
        c = comando(provas, extras)
        r = subprocess.run(["pedidos", "provar", p, "--cmd", c] if a else ["bash", "-c", c], cwd=PROJETO, capture_output=True, text=True)
        print(f"{p}: {'vale' if not r.returncode else 'NAO vale'} | {' / '.join((r.stdout + r.stderr).strip().splitlines()[-2:])[:220]}")
        ruim |= bool(r.returncode)
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
