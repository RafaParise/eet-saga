#!/usr/bin/env python3
"""musica_voltas.py [PASTA_DO_JOGO] [--aplicar | --desfazer]: as musicas de batalha do Icewind Dale voltam a repetir.

Os mods do IWD trocaram o nome das musicas B1 a B6 para D1 a D6 e W1 a W6, mas a partitura ficou mandando voltar para o nome velho
("Loop B1 A2" na d1.mus), e a d4.mus comeca dizendo "B4". As pastas b1 a b6 nao existem (lido em 30/12/2026).
Conserto: a pasta que nao existe vira a da propria partitura, SO se o trecho pedido existe la. Pasta que existe nao se toca, e nada se inventa.

Separado do musica_etiquetas.py de proposito: este muda o que se ouve em qualquer sistema. Rodar ANTES dele (a d4 so acha os finais depois do cabecalho certo).
Sem --aplicar so conta. Idempotente. --desfazer usa music/.voltas.json. Saida 0 = certo; 2 = pasta errada ou registro que nao bate.
"""
import json
import re
import sys
from pathlib import Path

REGISTRO = ".voltas.json"
VOLTA = re.compile(r"^([ \t]*\S+[ \t]+)((?!@tag\b)\S+)([ \t]+)(\S+)(?=[ \t]*(?:@tag\b|\r?$))", re.I)


def consertar(texto, propria, existe):
    """(texto novo, [o que mudou]). propria: nome da partitura sem extensao; existe(pasta, trecho ou None)."""
    linhas, mudou = texto.split("\n"), []
    cab = linhas[0].strip()
    if cab and not existe(cab.lower(), None) and existe(propria, None):
        linhas[0] = linhas[0].replace(cab, propria.upper(), 1)
        mudou.append(f"cabecalho {cab} -> {propria.upper()}")
    for i, linha in enumerate(linhas[2:], 2):
        m = VOLTA.match(linha)
        if m and not m[4].startswith("@") and not existe(m[2].lower(), None) and existe(propria, m[4].lower()):
            linhas[i] = m[1] + propria.upper() + linha[m.end(2):]
            mudou.append(f"volta {m[2]} {m[4]} -> {propria.upper()} {m[4]}")
    return "\n".join(linhas), mudou


def planejar(musica):
    """{partitura: (texto velho, texto novo, [o que mudou])}. Le, nao grava."""
    def existe(pasta, trecho):
        d = musica / pasta
        return (d / f"{pasta}{trecho}.acm").is_file() if trecho else d.is_dir() and any(d.iterdir())
    saida = {}
    for mus in sorted(p for p in musica.iterdir() if p.is_file() and p.suffix.lower() == ".mus"):
        velho = mus.read_bytes().decode("latin1")
        novo, mudou = consertar(velho, mus.stem.lower(), existe)
        if mudou:
            saida[mus.name] = (velho, novo, mudou)
    return saida


def gravar(arq, texto):
    novo = arq.with_name(arq.name + ".novo")  # arquivo novo por cima: uma copia feita por link nao muda junto
    novo.write_bytes(texto.encode("latin1"))
    novo.chmod(arq.stat().st_mode & 0o777)
    novo.replace(arq)


def musica_voltas(eet):
    """aplica; devolve {partitura: [o que mudou]}"""
    musica = Path(eet) / "music"
    plano = planejar(musica) if musica.is_dir() else {}
    if plano:
        reg = musica / REGISTRO
        feito = json.loads(reg.read_text()) if reg.is_file() else {}
        feito.update({n: [velho, novo] for n, (velho, novo, _) in plano.items()})
        reg.write_text(json.dumps(feito))
        for n, (_, novo, _) in plano.items():
            gravar(musica / n, novo)
    return {n: x[2] for n, x in plano.items()}


def desfazer(eet):
    musica = Path(eet) / "music"
    reg = musica / REGISTRO
    feito = json.loads(reg.read_text()) if reg.is_file() else {}
    for n, (velho, novo) in feito.items():
        # o musica_etiquetas pode ter passado depois: so a caixa das letras pode ser outra
        if (musica / n).read_bytes().decode("latin1").lower() not in (novo.lower(), velho.lower()):
            raise ValueError(f"{n}: mudou depois do conserto; nao desfaco")
    for n, (velho, _) in feito.items():
        gravar(musica / n, velho)
    reg.unlink(missing_ok=True)
    return len(feito)


def main(argv):
    opcoes = {a for a in argv if a.startswith("--")}
    pastas = [a for a in argv if not a.startswith("--")]
    if opcoes - {"--aplicar", "--desfazer"} or len(opcoes) > 1 or len(pastas) != 1 or not (Path(pastas[0]) / "music").is_dir():
        print(__doc__)
        return 2
    eet = Path(pastas[0])
    try:
        if "--desfazer" in opcoes:
            print(f"{desfazer(eet)} partitura(s) de volta como eram")
            return 0
        feito = musica_voltas(eet) if "--aplicar" in opcoes else {n: x[2] for n, x in planejar(eet / "music").items()}
        print(f"{len(feito)} partitura(s) " + ("consertada(s)" if "--aplicar" in opcoes else "a consertar (simulacao)"))
        for n, m in feito.items():
            print(f"{n}: {'; '.join(m)}")
    except (ValueError, OSError) as e:
        print(f"PAREI: {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
