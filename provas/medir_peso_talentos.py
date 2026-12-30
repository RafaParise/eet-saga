#!/usr/bin/env python3
"""medir_peso_talentos.py - P89 e P90, numa COPIA com o componente 1360: quanto processador os blocos dos talentos e das pericias custam (univo-core, 26/12/2026)

Joga a mesma partida com e sem os blocos que citam variavel UVQ ou UVP nos roteiros das campanhas e le o tempo de processador do jogo por 30 s. Devolve os roteiros no fim.
Uso: python3 medir_peso_talentos.py COPIA DESTINO SAVE [VOLTAS]    ~1 min por partida, duas por volta
Saida 0 = mediu todas; 2 = falta medida.
"""
import os
import re
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

S, NOMES = 30, ("baldur", "baldur25", "bdbaldur")


def sem(b):
    """(roteiro sem os blocos dos talentos, quantos sairam, quantos havia)"""
    # cada bloco abre e fecha com CR; cortar so no fecho deixava um CR orfao por bloco tirado, e o motor parava de ler ali (26/12)
    assert b.startswith("SC\n") and b.rstrip().endswith("\nSC")
    corpo = b[3:b.rindex("SC")]
    blocos = re.findall(r"CR\n.*?\nCR\n", corpo, re.S)
    assert "".join(blocos) == corpo, "roteiro fora do molde"
    fica = [x for x in blocos if not re.search(r'"[^"\n]*UV(?:Q|PE?\d)', x)]
    return "SC\n" + "".join(fica) + b[b.rindex("SC"):], len(blocos) - len(fica), len(blocos)


def cpu(caminho):
    x = Path(caminho).read_text().rsplit(")", 1)[1].split()
    return (int(x[11]) + int(x[12])) / os.sysconf("SC_CLK_TCK")


def medir(copia, log, desde, out):
    fim = time.time() + 200
    while time.time() < fim:
        t = log.read_text(errors="replace") if log.exists() and log.stat().st_mtime > desde else ""
        if "UVREF comeca" in t:
            quem = [x for x in subprocess.run(["pgrep", "-x", "BaldursGateII"], capture_output=True, text=True).stdout.split() if copia.name in os.readlink(f"/proc/{x}/cwd")]
            if not quem:
                return
            tudo, um = f"/proc/{quem[0]}/stat", f"/proc/{quem[0]}/task/{quem[0]}/stat"
            a, b = cpu(tudo), cpu(um)
            time.sleep(S)
            out.update(tudo=round((cpu(tudo) - a) / S * 100, 1), principal=round((cpu(um) - b) / S * 100, 1))
            return
        time.sleep(.3)


def main(argv):
    import provar_talentos as pt  # noqa: PLC0415
    copia, destino, save, voltas = Path(argv[0]).resolve(), Path(argv[1]), Path(argv[2]), int(argv[3]) if len(argv) > 3 else 2
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    arq = {f: f.read_bytes() for f in (copia / "override").iterdir() if f.suffix.lower() == ".bcs" and f.stem.lower() in NOMES}
    print({f.stem: sem(b.decode("latin1"))[1:] for f, b in arq.items()}, flush=True)
    res = {"com": [], "sem": []}
    try:
        for q in [x for i in range(voltas) for x in (("com", "sem") if i % 2 == 0 else ("sem", "com"))]:
            for f, b in arq.items():
                f.write_bytes(b if q == "com" else sem(b.decode("latin1"))[0].encode("latin1"))
            out = {}
            th = threading.Thread(target=medir, args=(copia, destino / q / "lua/jogo.log", time.time(), out))
            th.start()
            pt.p.rodar(copia, destino / q, {"lua": [(4000, "uvLog('entrou')"), (S * 1000 + 4000, "uvLog('comeca')"), (400, "uvLog('fim')")]}, {"lua": "log:UVREF.fim"}, base=save, juntos=1)
            th.join()
            res[q].append(out)
            print(q, out, flush=True)
    finally:
        for f, b in arq.items():
            f.write_bytes(b)
    if not all(all(z) for z in res.values()):
        return 2
    for q, z in res.items():
        print(f"{q} os blocos: {statistics.mean(x['tudo'] for x in z):.1f}% de um nucleo, {statistics.mean(x['principal'] for x in z):.1f}% na linha principal")
    return 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main, sys.argv[1:]))
