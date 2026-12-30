#!/usr/bin/env python3
"""gerar_registro_primeiro.py - escreve o registro_primeiro.d: a fala que poe registro no diario sai primeiro, uma vez; depois o sorteio volta a ser o de antes (P306; parise-linux, 30/12/2026)

So as conversas da classe 'registro' do falas_sorteadas.py que alguem usa. Nenhuma fala nova, nenhuma tirada, nenhum texto mudado:
  1. RandomNum(N,k) da fala com registro vira OR(2) RandomNum(N,k) / Global("UVR<soma>","GLOBAL",0); toda resposta dela liga a variavel; e ela so se repete quando cada outra
     fala com registro da conversa ja saiu ou nao pode sair agora (um OR por outra);
  2. ela passa na frente das outras sorteadas da conversa, e continua atras de toda abertura que ja vinha antes do primeiro sorteio (missao, briga).
A soma e a do TEXTO dos registros: duas conversas que dao a mesma linha dividem a variavel, e a segunda nao a poe na frente (P307).
O .d leva numero de estado: gerar de novo a cada leva, sobre a copia onde ele vai entrar.
Uso: python3 gerar_registro_primeiro.py COPIA [--saida ARQ.d]          escreve o .d, compila numa pasta a parte (a copia nao muda) e confere o resultado
Saida 0 = compilou e a conferencia passou; 1 = a conferencia reprovou; 2 = nao compilou ou nao e uma pasta do jogo
"""
import argparse
import re
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

import falas_sorteadas as f

UM = re.compile(r"[ \t]*RandomNum\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", re.I)


def variavel(textos):
    return f"UVR{zlib.crc32(chr(10).join(sorted(textos)).encode('utf-8')):08X}"


def ler(d):
    """{estados: [(texto, 1a resposta, quantas, gatilho)], gatilhos, respostas (bytes sem os numeros de acao), acoes por resposta}"""
    ne, oe, nr, orr, oce, nce, ocr, ncr, oa, na = struct.unpack_from("<10I", d, 8)

    def textos(o, n):
        return [d[p:p + q].decode("latin-1") for p, q in (struct.unpack_from("<II", d, o + 8 * i) for i in range(n))]
    ce, cr, ac = textos(oce, nce), textos(ocr, ncr), textos(oa, na)
    rs = []
    for i in range(nr):
        b, t, j, c, a, dlg, s = struct.unpack_from("<Iiiii8sI", d, orr + 32 * i)
        rs.append({"bandeira": b & ~4, "texto": t if b & 1 else None, "diario": j if b & 0x10 else None, "quando": cr[c] if b & 2 else None, "faz": ac[a] if b & 4 else "", "vai": None if b & 8 else (dlg.split(b"\0")[0].lower(), s)})
    return {"estados": [struct.unpack_from("<iIIi", d, oe + 16 * i) for i in range(ne)], "gatilhos": ce, "respostas": rs}


def ordem(c):
    """os estados com gatilho, na ordem em que o motor os testa"""
    return sorted((i for i, e in enumerate(c["estados"]) if 0 <= e[3] < len(c["gatilhos"])), key=lambda i: c["estados"][i][3])


def planejar(sorteios, lidas, txt):
    """{conversa: {"marca": {estado: variavel}, "ordem": [estados]}}"""
    out = {}
    for s in sorteios:
        for x in s["falas"]:
            if s["classe"] == "registro" and x["diario"] and s.get("criaturas"):
                out.setdefault(s["conversa"], {"marca": {}})["marca"][x["estado"]] = variavel({f.igual(txt(j)) for j in x["diario"]})
    for n, p in out.items():
        velha = ordem(lidas[n])
        gat = lambda i: lidas[n]["gatilhos"][lidas[n]["estados"][i][3]]  # noqa: E731, B023
        corte = next(k for k, i in enumerate(velha) if f.partes(gat(i))[0])
        p["ordem"] = velha[:corte] + [i for i in velha[corte:] if i in p["marca"]] + [i for i in velha[corte:] if i not in p["marca"]]
    return out


def linhas_de(gatilho):
    """as linhas do gatilho, sem comentario nem vazia, como estao escritas"""
    return [x for x in (re.sub(r"//.*", "", y).strip() for y in gatilho.splitlines()) if x]


def nega(linha):
    if re.match(r"OR\s*\(", linha, re.I):
        raise ValueError(f"condicao com OR nao se nega linha a linha: {linha}")
    return linha[1:].strip() if linha.startswith("!") else "!" + linha


def gatilho_novo(velho, var, outras=()):
    """outras = [(variavel, gatilho de hoje)] das outras falas com registro da conversa"""
    novo, n = UM.subn(lambda m: f'  OR(2)\n    RandomNum({m[1]},{m[2]})\n    Global("{var}","GLOBAL",0)', velho)
    if n != 1:
        raise ValueError(f"esperava um RandomNum no gatilho, achei {n}")
    novo = novo.replace("\r", "").rstrip()
    chave = lambda x: "".join(x.split()).lower()  # noqa: E731
    minhas = {chave(x) for x in linhas_de(velho)}
    postas = set()
    for v, g in outras:  # a mesma linha do diario pode sair por duas falas, cada uma com a condicao dela: as duas contam
        if v != var:
            impede = [nega(x) for x in linhas_de(g) if not UM.fullmatch(x) and chave(x) not in minhas]
            if (v, tuple(map(chave, impede))) in postas:
                continue
            postas.add((v, tuple(map(chave, impede))))
            novo += f'\n  OR({2 + len(impede)})\n    Global("{var}","GLOBAL",0)\n    Global("{v}","GLOBAL",1)' + "".join(f"\n    {x}" for x in impede)
    return novo


def escrever(plano, lidas):
    linhas = ["// gerado por gerar_registro_primeiro.py; NAO editar a mao: o numero dos estados e o da copia em que foi gerado"]
    for n, p in sorted(plano.items()):
        linhas.append(f"\n// {n}")
        c = lidas[n]
        falas = [(v, c["gatilhos"][c["estados"][e][3]]) for e, v in sorted(p["marca"].items())]
        for e, var in sorted(p["marca"].items()):
            linhas += [f"REPLACE_STATE_TRIGGER ~{n}~ {e} ~\n{gatilho_novo(c['gatilhos'][c['estados'][e][3]], var, falas)}\n~", f'ADD_TRANS_ACTION ~{n}~ BEGIN {e} END BEGIN END ~SetGlobal("{var}","GLOBAL",1)~']
        linhas += [f"SET_WEIGHT ~{n}~ {e} #{10 * k}" for k, e in enumerate(p["ordem"])]
    return "\n".join(linhas) + "\n"


def compilar(copia, d):
    """({nome: bytes}, saida do WeiDU)"""
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        (Path(pasta) / "registro_primeiro.d").write_text(d, encoding="utf-8")
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--use-lang", "pt_BR", "--out", pasta, f"{pasta}/registro_primeiro.d"], cwd=copia, capture_output=True, text=True, timeout=110)
        return {p.stem.lower(): p.read_bytes() for p in Path(pasta).iterdir() if p.suffix.lower() == ".dlg"}, s.stdout[-900:]


def vale(gatilho, sai, valem, ditas):
    """o gatilho e verdadeiro? sai = o numero sorteado; valem = as condicoes da historia que sao verdadeiras (as outras sao falsas); ditas = variaveis UVR em 1"""
    def linha(x):
        x = "".join(x.split()).lower()
        nao, x = x.startswith("!"), x.lstrip("!")
        if m := re.fullmatch(r"randomnum\(\d+,(\d+)\)", x):
            v = int(m[1]) == sai
        elif m := re.fullmatch(r'global\("(uvr[0-9a-f]{8})","global",([01])\)', x):
            v = (m[1].upper() in ditas) == (m[2] == "1")
        else:
            v = x in valem
        return v != nao
    fila, tudo = linhas_de(gatilho), True
    while fila:
        x = fila.pop(0)
        if m := re.fullmatch(r"OR\s*\(\s*(\d+)\s*\)", x, re.I):
            n = int(m[1])
            tudo &= any([linha(y) for y in fila[:n]])
            fila = fila[n:]
        else:
            tudo &= linha(x)
    return tudo


def abre(c, sai, valem, ditas):
    """a abertura que o motor escolhe. So as sorteadas: as outras dependem da historia e continuam na frente ou atras como estavam"""
    return next((i for i in ordem(c) if f.partes(g := c["gatilhos"][c["estados"][i][3]])[0] and vale(g, sai, valem, ditas)), None)


def conferir(velha, nova, p):
    """[defeitos] de uma conversa: nada mudou fora do pedido; todo registro sai nas primeiras conversas, seja qual for o sorteio; depois o sorteio e o de antes"""
    ruim, marca = [], p["marca"]
    if [e[:3] for e in velha["estados"]] != [e[:3] for e in nova["estados"]]:
        ruim.append("mudou fala ou resposta de algum estado")
    for i, (a, b) in enumerate(zip(velha["respostas"], nova["respostas"])):
        dono = next((e for e in marca if velha["estados"][e][1] <= i < sum(velha["estados"][e][1:3])), None)
        faz = " ".join(b["faz"].split())
        quer = " ".join(a["faz"].split())
        if {k: v for k, v in a.items() if k != "faz"} != {k: v for k, v in b.items() if k != "faz"}:
            ruim.append(f"resposta {i} mudou")
        sobra = faz.replace(f'SetGlobal("{marca[dono]}","GLOBAL",1)', "", 1) if dono is not None else faz
        if "".join(sobra.split()) != "".join(quer.split()) or (dono is not None and sobra == faz):
            ruim.append(f"acao da resposta {i}")
    igual = lambda c, i: "".join(c["gatilhos"][c["estados"][i][3]].split()) if 0 <= c["estados"][i][3] < len(c["gatilhos"]) else None  # noqa: E731
    ruim += [f"gatilho do estado {i} mudou" for i in range(len(velha["estados"])) if i not in marca and igual(velha, i) != igual(nova, i)]
    if ordem(nova) != p["ordem"]:
        ruim.append(f"ordem das aberturas: {ordem(nova)} e nao {p['ordem']}")
    gat = lambda e: velha["gatilhos"][velha["estados"][e][3]]  # noqa: E731
    for n, resto in {(f.tamanho(f.partes(gat(e))[0])[0], f.partes(gat(e))[1]) for e in marca}:
        valem = {x for x in resto if not x.startswith("!")}
        devidas = {marca[e] for e in marca if any(vale(gat(e), k, valem, ()) for k in range(1, n + 1))}
        for sai in range(1, n + 1):
            ditas = set()
            for _ in devidas:
                e = abre(nova, sai, valem, ditas)
                ditas |= {marca[e]} if e in marca else set()
            if ditas != devidas:
                ruim.append(f"com {resto or 'nada mais'} e o sorteio parado em {sai}, sairam {len(ditas)} de {len(devidas)} registros")
            antes, depois = abre(velha, sai, valem, set()), abre(nova, sai, valem, devidas)
            if (antes is None) != (depois is None):
                ruim.append(f"com {resto or 'nada mais'} e o sorteio em {sai}: antes abria {antes}, agora {depois}")
    return ruim


def montar(copia):
    """(o texto do .d, plano, conversas lidas) para a copia"""
    import missoes as m
    conversas, txt, pessoas, _ = f.ler_jogo(copia)
    todos = f.sorteios(conversas, txt)
    for s in todos:
        s["criaturas"] = pessoas.get(s["conversa"], {}).get("criaturas", [])
    l = m.Leitor(copia)
    lidas = {n: ler(l.ler(n, "dlg")) for n in {s["conversa"] for s in todos if s["classe"] == "registro"}}
    plano = planejar(todos, lidas, txt)
    return escrever(plano, lidas), plano, lidas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--saida", type=Path)
    a = ap.parse_args(argv)
    if not (a.copia / "chitin.key").is_file():
        print("nao e uma pasta do jogo")
        return 2
    d, plano, lidas = montar(a.copia.resolve())
    novas, saida = compilar(a.copia.resolve(), d)
    if set(novas) != set(plano):
        print("nao compilou:", sorted(set(plano) - set(novas)), saida, sep="\n")
        return 2
    ruim = [f"{n}: {x}" for n, p in sorted(plano.items()) for x in conferir(lidas[n], ler(novas[n]), p)]
    if a.saida:
        a.saida.write_text(d, encoding="utf-8")
    print(f"{len(plano)} conversas, {sum(len(p['marca']) for p in plano.values())} falas com registro, {len({v for p in plano.values() for v in p['marca'].values()})} variaveis")
    print(*ruim or ["conferido: todo registro sai nas primeiras conversas, em qualquer sorteio; fala, resposta e texto iguais aos de antes"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
