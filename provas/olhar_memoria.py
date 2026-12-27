#!/usr/bin/env python3
"""olhar_memoria.py - numa partida aberta (so leitura de /proc/PID/mem): cada um da equipe e da lista de familiares, em que area esta, a acao de agora e a fila dele (P34, P82; pc-linux, 27/12/2026)
Serve para partida travada: diz quem parou e em que ordem. Uso: python3 olhar_memoria.py [PID | _prova-COPIA] [NOME]      so em copia _prova-*
Desloca pela tabela do BaldursGateII 2.6 de Linux (a mesma do convidados.c)."""
import re
import struct
import subprocess
import sys
from pathlib import Path


class Mem:
    def __init__(self, pid):
        self.f = open(f"/proc/{pid}/mem", "rb", 0)
        self.base = next(int(x.split("-")[0], 16) for x in open(f"/proc/{pid}/maps") if x.rstrip().endswith("BaldursGateII"))

    def ler(self, onde, n):
        try:
            self.f.seek(onde)
            return self.f.read(n)
        except (OSError, ValueError, OverflowError):
            return b""

    def _um(self, fmt, onde):
        b = self.ler(onde, struct.calcsize(fmt))
        return struct.unpack(fmt, b)[0] if len(b) == struct.calcsize(fmt) else 0

    def p(self, onde):
        return self._um("<Q", onde)

    def i(self, onde):
        return self._um("<i", onde)

    def h(self, onde):
        return self._um("<h", onde)

    def s(self, onde):
        """CString: ponteiro para o texto"""
        a = self.p(onde)
        return self.ler(a, 48).split(b"\0")[0].decode("latin1") if a > 0x10000 else ""


def acoes(copia):
    f = next(x for x in (Path(copia) / "override").iterdir() if x.name.lower() == "action.ids")
    out = {}
    for m in re.finditer(r"(?m)^(\d+)\s+(\w+)\(", f.read_text(errors="replace")):
        out.setdefault(int(m[1]), m[2])
    return out


def objeto(m, n):
    k = (n >> 16) & 0x7FFF
    o = m.base + 0xD4B840 + 16 * k
    return m.p(o + 8) if n != -1 and m.h(o) == n & 0xFFFF else 0


def area(m, s):
    a = m.p(s + 0x18)
    if not a:
        return "nenhuma"
    x = re.search(rb"(?i)(?<![A-Z0-9])((?:ID|IW|BG|AR|BD|OH)\d{4})\0", m.ler(a, 0x400))
    return x[1].decode() if x else hex(a)


def acao(m, a, nomes):
    n = m.h(a)
    t = " ".join(x for x in (m.s(a + 0x60), m.s(a + 0x68)) if x)
    return f"{nomes.get(n, n)}({t}{',' if t else ''}{m.i(a + 0x50)})"


def ver(pid, nomeado=""):
    m = Mem(pid)
    copia = Path(f"/proc/{pid}/cwd").resolve()
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    nomes = acoes(copia)
    j = m.p(m.p(m.base + 0xD235A0) + 0x10E0)
    print(copia.name, "| protagonista", hex(m.i(j + 0x6600) & 0xFFFFFFFF), "| modo", hex(m.i(j + 0x7978)), "| em pausa", m.ler(m.p(m.p(m.base + 0xD235A0) + 0x1160) + 0xBC, 1)[0:1].hex(), "| cena interrompivel", m.i(j + 0x7970))

    def linha(quem, n):
        s = objeto(m, n)
        if not s:
            return print(f"{quem}: sem objeto {hex(n & 0xFFFFFFFF)}")
        fila, no = [], m.p(s + 0x338)
        while no and len(fila) < 12:
            fila.append(acao(m, m.p(no + 0x10), nomes))
            no = m.p(no)
        print(f"{quem}: {m.s(s + 0x30) or '?'} em {area(m, s)} em {struct.unpack('<ii', m.ler(s + 0xc, 8) or bytes(8))}, vida {m.h(s + 0x57c)}, agora {acao(m, s + 0x3F8, nomes)}, fila {fila}")
    na_tela = m.p(j + 0x6598 + 8 * (m.ler(j + 0x6590, 1) or b"\0")[0])  # a area na tela e a fila do roteiro dela
    if na_tela:
        linha("lugar", m.i(na_tela + 0x4FC))
    for v in range(m.h(j + 0x6630)):
        linha(f"vaga {v}", m.i(j + 0x6618 + 4 * v))
    no, k = m.p(j + 0x6730), 0
    while no and k < 12:
        linha(f"familiar {k}", m.i(no + 0x10))
        no, k = m.p(no), k + 1
    if nomeado:  # qualquer pessoa, pelo nome no roteiro: quem saiu da equipe nao esta em nenhuma das duas listas
        for k in range(m.h(m.base + 0xDCB846) + 1):
            o = m.base + 0xD4B840 + 16 * k
            s = m.p(o + 8)
            if s and m.s(s + 0x30).upper() == nomeado.upper():
                linha(nomeado, k << 16 | m.h(o) & 0xFFFF)


if __name__ == "__main__":
    alvo = sys.argv[1] if len(sys.argv) > 1 else ""
    pids = [alvo] if alvo.isdigit() else [p for p in subprocess.run(["pgrep", "-x", "BaldursGateII"], capture_output=True, text=True).stdout.split() if alvo in str(Path(f"/proc/{p}/cwd").resolve())]
    for p in pids:
        ver(int(p), sys.argv[2] if len(sys.argv) > 2 else "")
