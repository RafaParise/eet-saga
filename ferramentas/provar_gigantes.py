#!/usr/bin/env python3
"""provar_gigantes.py - P122, numa COPIA com o componente 1200: cada item gigante em jogo ao lado de um comum do mesmo tipo, parado, em luta e no inventario.

Usa o provar_corpos.py (mesmas fotos e folhas); a folha e para olhar: tamanho, mao no cabo, haste sem buraco. A conta das penalidades e do bonecos_gigantes.py conferir.
Uso: python3 ferramentas/provar_gigantes.py COPIA DESTINO --base SAVE --equipe SAVE [--casos a,b] [--sem-inventario] [--so-folha] [--juntos 1]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_corpos as c  # noqa: E402

H, A, F = 0x6100, 0x6102, 0x6110  # humano, anao, humana: guerreiros de nivel 1
CASOS = {
    "a": [("machado de Joril", H, 1, ("J2HAXE",), None), ("alabarda comum", H, 1, ("HALB01",), None), ("alabarda gigante", H, 1, ("UHALB2C",), None), ("clava de ettin", A, 1, ("BDBONE02",), None), ("clava comum", A, 1, ("BLUN01",), None)],
    "b": [("Braco Forte", H, 1, ("BOW11", "AROW01"), None), ("arco comum", H, 1, ("BOW01", "AROW01"), None), ("arco imenso", H, 1, ("ULBOW1A", "AROW01"), None), ("escudo torre", F, 2, ("SW1H01", "USHLD3B"), None),
          ("escudo de corpo comum", F, 2, ("SW1H01", "SHLD06A"), None)],
    "c": [("lamina ossea", H, 1, ("SERRATE",), None), ("montante comum", H, 1, ("SW2H01",), None), ("montante gigante", H, 1, ("UTSWD2A",), None), ("martelo gigante", A, 1, ("U2HAM2A",), None), ("martelo comum", A, 1, ("HAMM01",), None)],
    "d": [("saqueador do gelo", F, 2, ("AX1H13",), None), ("machado comum", F, 2, ("AX1H01",), None), ("caneca de batalha", H, 1, ("SW1H01", "BDHELM05"), None), ("elmo comum", H, 1, ("SW1H01", "HELM01"), None),
          ("goblin com a clava de ettin", 0x61C2, 1, ("BDBONE02",), c.VERDE)],
    "e": [("gorro do gigante", H, 1, ("SW1H01", "Z1SHLDSG"), None), ("escudo D1 comum", H, 1, ("SW1H01", "BDSHLD01"), None), ("ogro com o montante gigante", 0x61C4, 1, ("UTSWD2A",), c.OGRO), ("ogro com o comum", 0x61C4, 1, ("SW2H01",), c.OGRO),
          ("kobold com o martelo gigante", 0x61C8, 1, ("U2HAM2A",), c.PELO)],
}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--juntos" in argv:
        i = argv.index("--juntos")
        c.JUNTOS = int(argv[i + 1])
        del argv[i:i + 2]
    c.CASOS, c.FORCA = CASOS, 19
    c.LUGAR.update({"USHL": "SLOT_SHIELD", "Z1SH": "SLOT_SHIELD", "BDSH": "SLOT_SHIELD", "BDHE": "SLOT_HELMET"})
    return c.main(argv if "--casos" in argv else [*argv, "--casos", ",".join(CASOS)])


if __name__ == "__main__":
    sys.exit(main())
