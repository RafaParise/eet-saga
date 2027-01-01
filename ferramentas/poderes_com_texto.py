#!/usr/bin/env python3
"""poderes_com_texto.py - P316, componente 2230: todo poder que uma criatura lanca tem nome, texto e icone de feitico.

A leitura e as frases sao do nucleo (univo-core/entregas-eet/poderes_textos.py): cada numero do texto sai do efeito do proprio arquivo. Aqui so se escreve no jogo e se confere.
Uso: python3 ferramentas/poderes_com_texto.py montar JOGO PASTA     le o jogo como esta e grava PASTA/textos.json e PASTA/poderes.tph (~10 s; o instalar_na_prova.sh chama)
     python3 ferramentas/poderes_com_texto.py conferir JOGO         saida 0 = nenhum poder lancado por criatura sem nome, texto ou icone, e os do componente como ele os escreveu
"""
import json
import re
import struct
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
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


def depois(textos, tph, falas):
    """o que o 2500 (poderes_de_criaturas.tph) escreve por cima do 2230: a duracao nova no texto e o nome certo; falas(numero) = a linha do setup.tra"""
    r = {n: dict(x) for n, x in textos.items()}
    laco = []
    for l in tph.splitlines():
        if m := re.match(r"ACTION_FOR_EACH p IN (.+) BEGIN", l):
            laco = m[1].lower().split()
        elif l.startswith("END"):
            laco = []
        elif m := re.search(r"LAF uv_dura .*poder = (?:EVAL )?~?([^~ ]+)~?.*?velho = ~([^~]+)~ novo = ~([^~]+)~", l):
            for n in laco if "%p%" in m[1] else [m[1].lower()]:
                if n in r and "texto" in r[n]:
                    r[n]["texto"] = re.sub(re.escape(m[2]), m[3], r[n]["texto"], flags=re.I)
    for n, corpo in re.findall(r"COPY_EXISTING ~(\w+)\.spl~ ~override~\n((?:    SAY 0x(?:08|50) @\d+\n)+)", tph):
        for onde, k in re.findall(r"SAY 0x(08|50) @(\d+)", corpo):
            if n in r:
                r[n]["nome" if onde == "08" else "texto"] = falas(int(k))
    return r


def tra(numero):
    return re.search(rf"(?m)^@{numero}\s*=\s*~([^~]*)~", (MOD / "tra/pt_br/setup.tra").read_text(encoding="utf-8"))[1]


def sem_os_do_2800(textos, casos):
    """o 2800 reescreve a descricao destes feiticos; quem a confere e o consertos_textos.py (leitura textos-de-todos). Nome e icone continuam aqui"""
    dele = {n.lower() for c in casos if c["destino"] == "texto" for n in c["feiticos"]}
    return {n: {**x, "muda": [q for q in x.get("muda", []) if q != "texto"]} if n.lower() in dele else x for n, x in textos.items()}


def esperado(jogo, textos):
    log = (Path(jogo) / "WeiDU.log").read_text(encoding="utf-8", errors="replace")
    if "#2800 " in log:
        textos = sem_os_do_2800(textos, json.loads((Path(__file__).resolve().parents[1] / "docs/textos-de-todos.json").read_text("utf-8")))
    if "#2500 " not in log:
        return textos
    return depois(textos, (MOD / "lib/poderes_de_criaturas.tph").read_text(encoding="utf-8"), tra)


def conferir(jogo):
    from lojas_itens import Leitor
    l, feito = Leitor(jogo), Path(jogo) / "univo_eet/poderes/textos.json"
    from enxuga import trocados
    textos = {n: x for n, x in json.loads(feito.read_text(encoding="utf-8")).items() if n not in trocados(jogo)} if feito.exists() else {}  # o que saiu no 2750 responde pelo que ficou
    ruim = diferencas(esperado(jogo, textos), lambda n: l.ler(n, "spl"), l.txt) if feito.exists() else [f"falta {feito}: o 2230 nao entrou"]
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
