#!/usr/bin/env python3
"""ca_como_o_texto.py - P340 e P138, componente 2300: a Classe de Armadura de cada item e a que o texto promete (so le).

O levantamento e o conferir_ca_texto.py da parise-linux (univo-core/entregas-eet). Aqui ficam os casos lidos um a um que nao sao defeito; caso novo, ou um destes com outro numero, reprova.
Uso: python3 ferramentas/ca_como_o_texto.py JOGO     saida 0 = tudo igual; 1 = ha diferenca; 2 = falta dado
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

LEVANTA = Path.home() / "Projetos/univo-core/entregas-eet/conferir_ca_texto.py"  # programa a parte: a pasta dele tem outro armas_de_longe.py

# (caso, nome) -> o que o efeito da
CERTOS = {
    ("NUMERO", "Trajes da Agonia"): {"ca": 0, "base": 7},  # o texto ja desconta 2 do Simbolo de Dor
    ("CALADO", "Luvas Maravilhosas"): {"ca": 1, "base": 10},  # o texto diz "CA: bonus +1"
    ("CALADO", "Capa de Proteção Melhorada"): {"ca": 2, "base": 10},  # idem, "CA: bonus +2"
    ("CALADO", "Gancho de Sulo"): {"ca": 0, "base": 10, "dist": 3},  # o texto diz "Resistencia a Projeteis: +3"
    ("CALADO", "Justiça Sombria"): {"ca": 10, "base": 10},  # arma dos chefes do Black Pits 2, assim no original
    ("CALADO", "Varscona"): {"ca": 10, "base": 10},  # idem (killsw01)
}


def reprovados(fora):
    return [x for x in fora if CERTOS.get((x["caso"], x["nome"])) != x["da"]]


def main(jogo):
    with tempfile.TemporaryDirectory() as t:
        j = Path(t) / "fora.json"
        r = subprocess.run([sys.executable, str(LEVANTA), jogo, "--json", str(j)], capture_output=True, text=True)
        if r.returncode not in (0, 1) or not j.exists():
            print(f"SEM PROVA: {r.stderr.strip()[-600:]}")
            return 2
        ruins = reprovados(json.loads(j.read_text()))
    print(f"{len(ruins)} reprovado(s)" + "".join(f"\n  {x['caso']} {x['arq']} {x['nome']}: texto {x['texto']!r}, da {x['da']}" for x in ruins))
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
