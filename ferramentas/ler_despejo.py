#!/usr/bin/env python3
"""ler_despejo.py - quem estava nos registradores quando o jogo caiu: pessoa, conversa, lugar e se ainda tinha mapa.

Uso: python3 ferramentas/ler_despejo.py [PID]     (o numero no fim do nome da queda em memoria/crashes; sem ele, a ultima do coredumpctl)
So le: o despejo sai do systemd para uma pasta temporaria, e o gdb o abre sem rodar o jogo. Saida 0 = leu; 1 = nao ha despejo.
Ex. (P166, 25/12): "Anomen (1522, 1662) SEM MAPA, area de casa AR0406" = ja tinha ido embora quando o motor lhe deu a vaga na equipe.
"""
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

# posicoes na ficha viva (CGameSprite) deste executavel, medidas nos despejos de 25/12/2026
POSICAO, MAPA, NOME, CASA, CONVERSA = 0x0C, 0x18, 0x488, 0x3A08, 0x4C4C
TAMANHO = 0x5400
DENTRO = r"""
import gdb
inf = gdb.selected_inferior()
gdb.execute('bt 12')
vt = int(gdb.parse_and_eval('(long)&_ZTV11CGameSprite')) + 16
vistos = set()
f = gdb.newest_frame()
for n in range(6):
    if f is None: break
    for r in 'rdi rsi rbx rbp r12 r13 r14 r15 rax rcx rdx'.split():
        try:
            a = int(f.read_register(r)) & (2**64 - 1)
            if a in vistos: continue
            vistos.add(a)
            if int.from_bytes(bytes(inf.read_memory(a, 8)), 'little') == vt:
                print('PESSOA', n, r, bytes(inf.read_memory(a, %d)).hex())
        except (gdb.error, gdb.MemoryError): pass
    f = f.older()
""" % TAMANHO


def texto(b):
    return b.split(b"\0")[0].decode("latin-1")


def pessoa(d):
    """uma linha sobre a ficha viva"""
    x, y = struct.unpack_from("<ii", d, POSICAO)
    casa = texto(d[CASA:CASA + 8])
    return (f"{texto(d[NOME:NOME + 32]) or '(sem nome)'} ({x}, {y}) " + ("no mapa" if struct.unpack_from("<Q", d, MAPA)[0] else "SEM MAPA")
            + (f", area de casa {casa}" if re.fullmatch(r"\w{4,8}", casa) else "") + f", conversa {texto(d[CONVERSA:CONVERSA + 8])}")


def resumo(saida):
    """as linhas da pilha e uma por pessoa, sem repetir"""
    out = [re.sub(r"0x[0-9a-f]+ in ", "", x) for x in saida.splitlines() if re.match(r"#\d+ ", x)]
    for x in saida.splitlines():
        if m := re.match(r"PESSOA (\d+) (\w+) ([0-9a-f]+)$", x):
            out.append(f"quadro {m[1]}, {m[2]}: {pessoa(bytes.fromhex(m[3]))}")
    return list(dict.fromkeys(out))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    if not shutil.which("gdb"):
        sys.exit("falta o gdb")
    with tempfile.TemporaryDirectory(prefix="uvdespejo-", dir=Path.home() / ".cache") as t:
        core, script = Path(t) / "core", Path(t) / "ler.py"
        r = subprocess.run(["coredumpctl", "dump", *(argv[:1] or ["BaldursGateII"]), "-o", str(core)], capture_output=True, text=True)
        exe = re.search(r"Executable: (.+)", r.stderr + r.stdout)
        if r.returncode or not core.exists() or not exe:
            print("sem despejo para ler:", (r.stderr.strip().splitlines() or ["?"])[-1])
            return 1
        script.write_text(DENTRO, encoding="utf-8")
        z = subprocess.run(["gdb", "-batch", "-q", exe[1].strip(), str(core), "-x", str(script)], capture_output=True, text=True, errors="replace")
        print(*resumo(z.stdout), sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
