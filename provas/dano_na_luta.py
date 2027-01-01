#!/usr/bin/env python3
"""Uma linha por luta do protagonista sozinho: como acabou, quanto causou e levou, e os golpes que a protecao do alvo anulou.

  python3 dano_na_luta.py PASTA_DE_LUTA...

Separa quem perde por forca (causou uma fracao da vida do chefe) de quem bate no vazio ("sem efeito"). O jogo escreve o dano causado de DUAS
formas, e contar uma so deu "zero de dano" falso contra o Balthazar (01/01/2027). "acertos" e "feridas" separam quem erra de quem acerta e nao passa da Pele de Pedra (o jogo nao escreve nada quando ela come o golpe; 01/01/2027, Ashatiel: o monge acertou 33 e feriu 4). Vida do chefe no Legado = vida da ficha x 3 + 80. So le.
Saida 2 = alguma pasta sem registro ou luta sem fim."""
import re
import sys
from pathlib import Path


def luta(linhas, quem="Abdel"):
    q = re.escape(quem)
    causou = re.compile(rf": {q} causou (\d+) de dano em |: Sofre (\d+) de dano \S+ de {q}(?: \(|$)")
    r = {"fim": None, "causou": 0, "levou": 0, "maior": 0, "ataques": 0, "sem_efeito": 0, "goles": 0, "acertos": 0, "feridas": 0}
    for l in linhas:
        if m := re.search(r"UVREF (VENCEU|DERROTA|TEMPO)", l):
            r["fim"] = m[1]
            break
        y = l.partition("DIARIO ")[2].rstrip()
        if m := causou.search(y):
            r["causou"] += int(m[1] or m[2])
            r["feridas"] += bool(m[1] or re.search(r" de dano (corte|perf|esmag|proj)", y))  # fogo e raio passam pela pele: nao sao golpe
        if not y.startswith(quem + ": "):
            continue
        fala = y[len(quem) + 2:]
        if m := re.match(r"Sofreu (\d+) de dano", fala):
            r["levou"] += int(m[1])
            r["maior"] = max(r["maior"], int(m[1]))
        r["ataques"] += bool(re.match(r"Roll:.*HitMod", fala))
        r["acertos"] += bool(re.match(r"Roll:.*DamageMod", fala))
        r["sem_efeito"] += fala == "Arma Sem Efeito"
        r["goles"] += fala == "*Bebe.*"
    return r


def main(pastas):
    falta = 0
    for p in map(Path, pastas):
        f = p / "jogo.log"
        r = luta(f.read_text(encoding="utf-8", errors="replace").splitlines()) if f.is_file() else None
        if not r or not r["fim"]:
            falta = 2
        print(f"{p.name}: " + (f"{r['fim'] or 'SEM FIM'}, causou {r['causou']}, levou {r['levou']} (maior golpe {r['maior']}), {r['ataques']} ataques, {r['acertos']} acertos, {r['feridas']} feridas, {r['sem_efeito']} sem efeito, {r['goles']} goles" if r else "sem jogo.log"))
    return falta


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
