#!/usr/bin/env python3
"""conversas_do_familiar.py - toda resposta das conversas UVFD01 a UVFD24 (componente 770) leva à própria conversa? (P34; univo-core, 26/12/2026; só lê)

O WeiDU recompila a conversa com o nome antigo, e o 770 troca o destino de cada resposta. Resposta que ainda aponta para a conversa do protagonista (FAMIL3...) abre a página errada:
"entre na mochila" vira "NO VALID REPLIES OR LINKS" e o familiar fica no chão.
Uso: python3 conversas_do_familiar.py JOGO     saída 0 = todas certas; 1 = lista as erradas; 2 = o jogo não tem o 770
"""
import struct
import sys
from pathlib import Path


def destinos(d):
    """[nome da conversa de destino] das respostas que continuam (bit 3 = termina)"""
    n, o = struct.unpack_from("<II", d, 0x10)
    return [d[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin1").upper() for z in range(o, o + 32 * n, 32) if not struct.unpack_from("<I", d, z)[0] & 8]


def main(jogo):
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    import lojas_itens
    ler, ruim, lidas = lojas_itens.Leitor(Path(jogo)).ler, 0, 0
    for i in range(1, 25):
        d = ler(f"uvfd{i:02d}", "dlg")
        if not d:
            continue
        lidas += 1
        fora = sorted(set(destinos(d)) - {f"UVFD{i:02d}"})
        if fora:
            ruim += 1
            print(f"UVFD{i:02d}: {sum(x in fora for x in destinos(d))} de {len(destinos(d))} respostas vão para {', '.join(fora)}")
    print(f"{lidas} conversas, {ruim} com resposta que sai dela")
    return 2 if lidas < 24 else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]) if len(sys.argv) == 2 else print(__doc__) or 2)
