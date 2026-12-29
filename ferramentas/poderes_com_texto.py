#!/usr/bin/env python3
"""poderes_com_texto.py - P316, componente 2230: todo poder que uma criatura lanca tem nome, texto e icone de feitico.

A leitura e as frases sao do nucleo (univo-core/entregas-eet/poderes_textos.py): cada numero do texto sai do efeito do proprio arquivo. Aqui so se escreve no jogo e se confere.
Uso: python3 ferramentas/poderes_com_texto.py montar JOGO PASTA     le o jogo como esta e grava PASTA/textos.json e PASTA/poderes.tph (~10 s; o instalar_na_prova.sh chama)
     python3 ferramentas/poderes_com_texto.py conferir JOGO         saida 0 = nenhum poder lancado por criatura sem nome, texto ou icone, e os do componente como ele os escreveu
"""
import json
import struct
import sys
from pathlib import Path

NUCLEO = Path.home() / "Projetos/univo-core/entregas-eet"
# poder que so passou a fazer algo com os nossos consertos (2260): a lista do nucleo o tinha como defeito e nao lhe deu nome (a 6c parou nisto, 29/12). Mesmo nome e icone da irma do Icewind Dale 1, IDIN996
NOSSOS = {"iwin996": {"nome": "Aura de Fogo", "icone": "=spwi304"}}
sys.path[:0] = [str(Path(__file__).resolve().parent), str(NUCLEO)]


def levantar(jogo):
    """{feitico: {classe, muda, nome, icone, texto}}, [erros]"""
    import poderes_textos as pt
    nomes = NOSSOS | json.loads(pt.NOMES.read_text(encoding="utf-8"))
    return pt.montar(pt.ler(Path(jogo)), pt.base(Path(jogo)), nomes)


def tph(textos):
    out = ["// gerado por ferramentas/poderes_com_texto.py montar: nao editar"]
    for n, x in sorted(textos.items()):
        muda = x.get("muda", [])
        if not muda:
            continue
        if "~" in x["nome"] + x.get("texto", ""):
            raise ValueError(f"{n}: til no texto")
        out.append(f"COPY_EXISTING ~{n}.spl~ ~override~")
        if "nome" in muda:
            out.append(f"  SAY NAME1 ~{x['nome']}~")
        if "texto" in muda:
            out.append(f"  SAY UNIDENTIFIED_DESC ~{x['texto']}~")
        if "icone" in muda:
            out.append(f"  WRITE_ASCIIE 0x3a ~{x['icone'].upper()}~ #8")
    return "\n".join(out) + "\n"


def montar(jogo, pasta):
    textos, erros = levantar(jogo)
    print(*erros, sep="\n", end="\n" if erros else "")
    n = sum(bool(x.get("muda")) for x in textos.values())
    print(f"{n} poderes a completar, {len(erros)} erro(s)")
    if erros:
        return 1
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "textos.json").write_text(json.dumps(textos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (pasta / "poderes.tph").write_text(tph(textos), encoding="utf-8")
    return 0


def diferencas(textos, ler, txt):
    """o que o jogo tem de diferente do que o componente escreveu; ler(nome) = bytes do .spl, txt(numero) = a fala"""
    ruim = []
    for n, x in sorted(textos.items()):
        muda, b = x.get("muda", []), ler(n) or b""
        if not muda:
            continue
        if len(b) < 0x72:
            ruim.append(f"{n}.spl: nao existe")
            continue
        tem = {"nome": txt(struct.unpack_from("<i", b, 8)[0]), "texto": txt(struct.unpack_from("<i", b, 0x50)[0]), "icone": b[0x3A:0x42].split(b"\0")[0].decode("latin-1").lower()}
        ruim += [f"{n}.spl: {q} e {str(tem[q])[:50]!r}, devia ser {x[q][:50]!r}" for q in muda if (tem[q] or "").strip().replace("\r", "") != x[q].strip()]
    return ruim


def conferir(jogo):
    from lojas_itens import Leitor
    l, feito = Leitor(jogo), Path(jogo) / "univo_eet/poderes/textos.json"
    ruim = diferencas(json.loads(feito.read_text(encoding="utf-8")), lambda n: l.ler(n, "spl"), l.txt) if feito.exists() else [f"falta {feito}: o 2230 nao entrou"]
    agora, erros = levantar(jogo)
    ruim += erros + [f"{n}.spl: poder de {', '.join(x['quem'])} ainda sem {', '.join(x['muda'])}" for n, x in agora.items() if x.get("muda")]
    print(*ruim[:60], sep="\n", end="\n" if ruim else "")
    print(f"{len(ruim)} problema(s)")
    return int(bool(ruim))


def main(a):
    if len(a) == 3 and a[0] == "montar":
        return montar(a[1], a[2])
    if len(a) == 2 and a[0] == "conferir":
        return conferir(a[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
