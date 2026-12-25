#!/usr/bin/env python3
"""provar_vozes.py - as vozes de jogador TOCAM? Numa COPIA, grava o audio do jogo em arquivo e procura nele cada fala (P9 e P10).

O som sai pelo OpenAL Soft para um .wav (nada na caixa de som). Cinco personagens falam juntos: cada fala e posta na linha dela
(SetPlayerSound) com o strref que a CHARSND do jogo da, e o motor a toca (VerbalConstant). Depois a onda original e procurada na gravacao.
Controle: sons que NAO foram pedidos tem de ficar abaixo do corte. Fala abaixo de 0,35 s ou muda nao conta (nao ha onda que baste).
Uso: python3 ferramentas/provar_vozes.py COPIA DESTINO --base SAVE --equipe SAVE [--vozes I2FBARD,FFIGHT1] [--so-comparar]   (~3 min)
  sem --vozes: a I2FBARD e a I2MDROW inteiras, as falas a mais da FFIGHT1 e uma fala de cada outra voz do IWD1 e do IWD2
Saida 0 = 95% das falas achadas e nenhum controle; 1 = nao; 2 = a partida nao acabou.
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from vozes_jogador import leitor_tlk, ler_tabela  # noqa: E402

HZ, CORTE, JUNTOS = 8000, 1.5, 5


def onda(arq):
    x = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(arq), "-ac", "1", "-ar", str(HZ), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(x[:len(x) // 2 * 2], "<i2").astype(np.float32)


def nota(gravado, som):
    """encaixe do som dividido pelo encaixe dele mesmo de tras para a frente: mesmo timbre e duracao, e nunca tocado"""
    return encaixe(gravado, som) / encaixe(gravado, som[::-1].copy())


def encaixe(gravado, som):
    """quantos desvios o melhor encaixe fica acima do acaso; as duas ondas branqueadas, para o grave da musica nao mandar"""
    n = 1 << int(np.ceil(np.log2(len(gravado) + len(som))))
    G, S = np.fft.rfft(gravado, n), np.fft.rfft(som - som.mean(), n)
    faixa = np.fft.rfftfreq(n, 1 / HZ)
    peso = ((faixa > 200) & (faixa < 3600)) / (np.abs(S) + np.abs(S).mean() * 0.1)
    c = np.fft.irfft(G * np.conj(S) * peso, n)[:len(gravado)]
    return float(np.abs(c).max() / (c.std() + 1e-9))


def abrir(gravacao):
    global GRAVADO
    GRAVADO = onda(gravacao)


def medir(arq):
    """None = curto ou mudo demais para medir"""
    w = onda(arq)
    return None if len(w) < 0.35 * HZ or np.abs(w).max() < 300 else nota(GRAVADO, w)


def achar_som(jogo, nome):
    for d in ("override", "lang/en_US/sounds"):
        x = {q.name.lower(): q for q in (jogo / d).iterdir() if q.name.lower() == nome.lower() + ".wav"}
        if x:
            return next(iter(x.values()))
    return None


def escolher(tabela, fala, vozes):
    """[(coluna, linha, strref, som)] na ordem em que serao pedidas"""
    todas = {c: [(c, l, ref, fala(ref)[0]) for l, ref in t.items() if ref >= 0 and l != 74] for c, t in tabela.items()}
    if vozes:
        return [x for c in vozes for x in todas[c]]
    minhas = [c for c in todas if c[:2] in ("I2", "IW", "FF", "FM", "FT", "MF", "MM", "MT")]
    inteiras = [x for c in ("I2FBARD", "I2MDROW") if c in todas for x in todas[c]]
    extras = [x for x in todas.get("FFIGHT1", []) if x[3].upper().startswith("I2V")]
    return inteiras + extras + [max(todas[c], key=lambda x: len(fala(x[2])[1])) for c in minhas if c not in ("I2FBARD", "I2MDROW")]


def fases(pedidos, segundos):
    saida = [(1500, "uvLog('vozes')")]
    for i in range(0, len(pedidos), JUNTOS):
        lote = pedidos[i:i + JUNTOS]
        lua = " ".join(r.eval_(f"SetPlayerSound(Player{k + 1},{ref},{l})") for k, (_, l, ref, _) in enumerate(lote))
        saida.append((350, lua))
        lua = " ".join(r.eval_(f"VerbalConstant(Player{k + 1},{l})") for k, (_, l, _, _) in enumerate(lote))
        saida.append((int(1000 * max(segundos[x[3]] for x in lote)) + 700, lua))
    return saida + [(1000, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--vozes", type=lambda s: s.split(","))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    j, gravacao, lista = a.copia, a.destino.with_suffix(".wav"), a.destino.with_suffix(".json")
    if not a.so_comparar:
        tabela = ler_tabela(next(q for q in (j / "override").iterdir() if q.name.lower() == "charsnd.2da").read_text("latin1"))
        pedidos = escolher(tabela, leitor_tlk(j / "lang/pt_BR/dialog.tlk"), a.vozes)
        arquivos = {s: achar_som(j, s) for _, _, _, s in pedidos}
        sem = [s for s, q in arquivos.items() if q is None]
        if sem:
            print("sem arquivo de som:", *sem[:10])
            return 1
        pedidos.sort(key=lambda x: arquivos[x[3]].stat().st_size)  # curtas com curtas: a prova acaba antes
        segundos = {s: len(onda(q)) / HZ for s, q in arquivos.items()}
        lista.write_text(json.dumps([[c, l, s, str(arquivos[s])] for c, l, _, s in pedidos]))
        fs = fases(pedidos, segundos)
        texto = r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fs) + "}\n"
        roteiro = (v.ABRE + "".join(f"log:UVREF.fase.{i}[.] " * 2 for i in [*range(8, len(fs), 8), len(fs)]) + "foto:fim").split()
        partida = v.partida
        v.partida = lambda c, d, s, fn, rot, extras=(): partida(c, d, s, fn, rot, [*extras, "--audio", str(gravacao)])
        try:
            p.jogar(a, texto, roteiro, JUNTOS)
        finally:
            v.partida = partida
    log = a.destino / "partida" / "jogo.log"
    if not gravacao.is_file() or not log.is_file() or "UVREF fim" not in log.read_text(errors="replace"):
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    pedidos = json.loads(lista.read_text())
    tocados = {s.lower() for _, _, s, _ in pedidos}
    controle = [q for q in sorted((j / "lang/en_US/sounds").iterdir()) if q.stem.lower() not in tocados][::25]
    with ProcessPoolExecutor(6, initializer=abrir, initargs=(str(gravacao),)) as e:
        medidas = list(e.map(medir, [x[3] for x in pedidos] + [str(q) for q in controle]))
    notas = [(m, c, l, s) for m, (c, l, s, _) in zip(medidas, pedidos) if m]
    curtas = len(pedidos) - len(notas)
    falsas = [(m, q.name) for m, q in zip(medidas[len(pedidos):], controle) if m]
    fora = sorted(x for x in notas if x[0] < CORTE)
    print(f"{len(notas) - len(fora)} de {len(notas)} falas achadas no som do jogo ({curtas} curtas demais para medir); nota mediana {np.median([x[0] for x in notas]):.1f}")
    print(f"controle: {len(falsas)} sons nao pedidos, maior nota {max(falsas)[0]:.2f} (corte {CORTE})")
    for x in fora[:15]:
        print("nao achada: nota %.2f %s linha %d som %s" % x)
    return int(len(fora) > 0.05 * len(notas) or max(falsas)[0] >= CORTE)


if __name__ == "__main__":
    sys.exit(main())
