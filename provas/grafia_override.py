#!/usr/bin/env python3
"""grafia_override.py JOGO [--aplicar | --desfazer] - P197: poe os arquivos do override na grafia que o motor do Linux pede. Sem opcao, so diz o que faria.

Por que: o motor (2.7.3.0) pede "NOME.ext": o nome como esta no chitin.key, ou em MAIUSCULA se so existe no override, e a extensao em minuscula. Se no disco a grafia e outra, o fopen falha
e ele varre a pasta inteira atras do arquivo (CFile::Open -> scandir): uns 12 ms com 51 mil arquivos, POR ARQUIVO. A bolsa com 300 itens perdia 1 s assim (25/12/2026, perf e gdb; 153 pedidos, 153 previstos).
So muda o NOME: conteudo, data e tamanho ficam. O WeiDU acha o arquivo em qualquer grafia (test_grafia_override.py instala, altera e desinstala por cima).
Rodar por ultimo, com a montagem pronta e o jogo fechado; mod instalado depois = rodar de novo. O registro para desfazer fica em JOGO/.grafia-override.json.
Tipo que o jogo abre por nome fixo (lua, menu, glsl, ttf, sql...) nao se toca. Saida 0 = nada a fazer ou feito; 1 = ha o que fazer (simulacao); 2 = nao deu.
"""
import json
import os
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

TIPOS = {1: "bmp", 4: "wav", 0x3E8: "bam", 0x3E9: "wed", 0x3EA: "chu", 0x3EB: "tis", 0x3EC: "mos", 0x3ED: "itm", 0x3EE: "spl", 0x3EF: "bcs", 0x3F0: "ids", 0x3F1: "cre", 0x3F2: "are", 0x3F3: "dlg",
         0x3F4: "2da", 0x3F5: "gam", 0x3F6: "sto", 0x3F7: "wmp", 0x3F8: "eff", 0x3FB: "vvc", 0x3FC: "vef", 0x3FD: "pro", 0x404: "pvrz", 0x802: "ini"}
REGISTRO = ".grafia-override.json"


def nomes_do_key(jogo):
    """{(nome em minuscula, extensao): nome como o chitin.key escreve}"""
    b = (Path(jogo) / "chitin.key").read_bytes()
    n, onde = struct.unpack_from("<I", b, 12)[0], struct.unpack_from("<I", b, 20)[0]
    out = {}
    for i in range(n):
        nome, tipo = struct.unpack_from("<8sH", b, onde + 14 * i)
        if tipo in TIPOS:
            nome = nome.split(b"\0")[0].decode("latin1")
            out[nome.lower(), TIPOS[tipo]] = nome
    return out


def pedido(arquivo, key):
    """o nome que o motor pede para este arquivo; None se nao e recurso do jogo"""
    nome, ponto, ext = arquivo.rpartition(".")
    ext = ext.lower()
    if not ponto or "." in nome or ext not in TIPOS.values() or not arquivo.isascii():
        return None
    return f"{key.get((nome.lower(), ext), nome.upper())}.{ext}"


def planejar(jogo):
    """([(de, para)], [colisoes])"""
    tem, key = os.listdir(Path(jogo) / "override"), nomes_do_key(jogo)
    plano = [(x, p) for x in sorted(tem) if (p := pedido(x, key)) and p != x]
    vezes, existe = Counter(p for _, p in plano), set(tem)
    return [(x, p) for x, p in plano if p not in existe and vezes[p] == 1], [x for x, p in plano if p in existe or vezes[p] > 1]


def aberto(jogo):
    for p in subprocess.run(["pgrep", "-x", "BaldursGateII"], capture_output=True, text=True).stdout.split():
        try:
            if Path(f"/proc/{p}/cwd").resolve() == Path(jogo).resolve():
                return True
        except OSError:
            pass
    return False


def gravar(reg, feitos):
    tmp = reg.with_suffix(".tmp")
    tmp.write_text(json.dumps(feitos, ensure_ascii=False))
    tmp.replace(reg)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    pastas = [a for a in args if not a.startswith("--")]
    opcoes = {a for a in args if a.startswith("--")}
    if len(pastas) != 1 or opcoes - {"--aplicar", "--desfazer"} or len(opcoes) > 1:
        print(__doc__)
        return 2
    jogo = Path(pastas[0])
    ov, reg = jogo / "override", jogo / REGISTRO
    if not ov.is_dir() or not (jogo / "chitin.key").is_file():
        print(f"{jogo} nao e um jogo (falta override ou chitin.key)")
        return 2
    if opcoes and aberto(jogo):
        print("ha uma partida aberta neste jogo; nada mudou")
        return 2
    feitos = json.loads(reg.read_text()) if reg.is_file() else {}  # {nome de agora: nome de antes}
    if "--desfazer" in opcoes:
        n = 0
        for agora, antes in feitos.items():
            if (ov / agora).exists() and not (ov / antes).exists():
                (ov / agora).rename(ov / antes)
                n += 1
        reg.unlink(missing_ok=True)
        print(f"{n} nome(s) devolvidos de {len(feitos)}")
        return 0
    plano, colide = planejar(jogo)
    print(f"{len(plano)} arquivo(s) fora da grafia que o motor pede", *(f"  {x} -> {p}" for x, p in plano[:5]), sep="\n")
    if colide:
        print(f"{len(colide)} com o nome certo ja ocupado, nao mexo: {' '.join(colide[:8])}")
    if "--aplicar" not in opcoes:
        return int(bool(plano))
    # o registro vai antes: parar no meio ainda deixa como voltar
    gravar(reg, feitos | {p: feitos.get(x, x) for x, p in plano})
    for x, p in plano:
        (ov / x).rename(ov / p)
    print(f"{len(plano)} renomeado(s); para voltar: --desfazer")
    return 2 if colide else 0


if __name__ == "__main__":
    sys.exit(main())
