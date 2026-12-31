#!/usr/bin/env python3
"""musica_etiquetas.py [PASTA_DO_JOGO] [--aplicar | --desfazer]: os finais das musicas voltam a abrir no Linux.

A partitura (music/bp4.mus) escreve "@TAG ENDA1"; o motor de Linux poe a pasta em minuscula mas usa a etiqueta como esta, e pede
music/bp4/bp4ENDA1.acm. No disco o arquivo e bp4enda1.acm: "Failed to load file" no jogo.log (30/12/2026). O BG:EE original ja vem assim.
Conserto: a etiqueta em minuscula na partitura, SO quando o arquivo existe em minuscula e nao existe na grafia da etiqueta. O arquivo de
som nao se toca; no Windows nada muda. Etiqueta sem arquivo nenhum fica na lista de ausentes; "@TAG END" e a palavra de parar, nao arquivo.

Sem --aplicar so conta. Idempotente. --desfazer usa o registro music/.etiquetas.json. Saida 0 = certo; 2 = pasta errada ou registro que nao bate.
Do instalar_mods.py: musica_etiquetas(eet) devolve (quantas mudou, [(partitura, etiqueta) ausentes]).
"""
import json
import re
import sys
from pathlib import Path

REGISTRO = ".etiquetas.json"
TAG = re.compile(rb"@tag[ \t]+([^\s]+)", re.I)


def planejar(musica):
    """({partitura: [(posicao, etiqueta)]} a mudar, [(partitura, etiqueta)] sem arquivo). Le, nao grava."""
    mudar, ausentes, pastas = {}, [], {}
    for mus in sorted(p for p in musica.iterdir() if p.is_file() and p.suffix.lower() == ".mus"):
        dados = mus.read_bytes()
        nome = dados.split(b"\n", 1)[0].strip().decode("latin1").lower()  # a 1a linha diz a pasta e o comeco do nome dos sons
        if nome not in pastas:
            pasta = musica / nome
            pastas[nome] = {p.name for p in pasta.iterdir()} if nome and pasta.is_dir() else set()
        for m in TAG.finditer(dados):
            tag = m[1].decode("latin1")
            if tag.upper() == "END" or f"{nome}{tag}.acm" in pastas[nome]:
                continue
            if f"{nome}{tag.lower()}.acm" in pastas[nome]:
                mudar.setdefault(mus.name, []).append((m.start(1), tag))
            elif (mus.name, tag) not in ausentes:
                ausentes.append((mus.name, tag))
    return mudar, ausentes


def trocar(arq, trocas):
    """Grava trocas = [(posicao, de, para)] do mesmo tamanho; recusa se o que esta la nao e o "de"."""
    dados = bytearray(arq.read_bytes())
    for pos, de, para in trocas:
        de, para = de.encode("latin1"), para.encode("latin1")
        if len(de) != len(para) or dados[pos:pos + len(de)] != de:
            raise ValueError(f"{arq.name}: na posicao {pos} nao esta {de.decode('latin1')}")
        dados[pos:pos + len(de)] = para
    novo = arq.with_name(arq.name + ".novo")  # arquivo novo por cima: uma copia feita por link nao muda junto
    novo.write_bytes(dados)
    novo.chmod(arq.stat().st_mode & 0o777)
    novo.replace(arq)


def musica_etiquetas(eet):
    musica = Path(eet) / "music"
    if not musica.is_dir():
        return 0, []
    mudar, ausentes = planejar(musica)
    if mudar:
        reg = musica / REGISTRO
        feito = json.loads(reg.read_text()) if reg.is_file() else {}
        for nome, lista in mudar.items():
            feito[nome] = sorted({tuple(x) for x in feito.get(nome, [])} | set(lista))
        reg.write_text(json.dumps(feito))  # antes de mexer: se parar no meio, da para voltar
        for nome, lista in mudar.items():
            trocar(musica / nome, [(p, t, t.lower()) for p, t in lista])
    return sum(map(len, mudar.values())), ausentes


def desfazer(eet):
    musica = Path(eet) / "music"
    reg = musica / REGISTRO
    if not reg.is_file():
        return 0
    n = 0
    for nome, lista in json.loads(reg.read_text()).items():
        dados = (musica / nome).read_bytes()
        volta = [(p, t.lower(), t) for p, t in lista if dados[p:p + len(t)] != t.encode("latin1")]
        if volta:
            trocar(musica / nome, volta)
            n += len(volta)
    reg.unlink()
    return n


def main(argv):
    opcoes = {a for a in argv if a.startswith("--")}
    pastas = [a for a in argv if not a.startswith("--")]
    if opcoes - {"--aplicar", "--desfazer"} or len(opcoes) > 1 or len(pastas) != 1 or not (Path(pastas[0]) / "music").is_dir():
        print(__doc__)
        return 2
    eet = Path(pastas[0])
    try:
        if "--desfazer" in opcoes:
            print(f"{desfazer(eet)} etiqueta(s) de volta como eram")
            return 0
        mudar, ausentes = planejar(eet / "music")
        sons = {(m, t) for m, lista in mudar.items() for _, t in lista}
        if "--aplicar" in opcoes:
            musica_etiquetas(eet)
        print(f"{sum(map(len, mudar.values()))} etiqueta(s), {len(sons)} som(ns), {len(mudar)} musica(s): "
              + ("postas em minuscula" if "--aplicar" in opcoes else "nao abrem no Linux (simulacao; --aplicar conserta)"))
        for m, t in ausentes:
            print(f"ausente de verdade: {m} {t}")
    except (ValueError, OSError) as e:
        print(f"PAREI: {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
