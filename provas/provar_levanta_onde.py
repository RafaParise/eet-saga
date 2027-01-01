#!/usr/bin/env python3
"""provar_levanta_onde.py - "Levantar os Mortos" levanta os quatro da equipe neste save? Numa CÓPIA (P283; univo-core, 01/01/2027)

Os quatro (Player2 a Player5) morrem como na provar_ressuscita_pacotes.py e cada um recebe a magia forçada pelo Player1. Serve para trocar UMA coisa por vez: o save, a biblioteca dos convidados, ou a área em que morrem (--area leva os cinco para lá antes), as variáveis globais (--globais-de) ou os convidados (--sem-convidados).
Uso: ~/.cache/eet-vaga.sh python3 provar_levanta_onde.py COPIA SAVE DESTINO [--convidados] [--area ID1006,500,400] [--magia SPPR712] [--so-comparar]      ~2 min
Saída 0 = os quatro voltam; 1 = algum não volta (a linha diz a raça de cada um); 2 = sem prova
"""
import argparse
import contextlib
import itertools
import os
import re
import shutil
import struct
import sys
from pathlib import Path

import provar_morto_na_viagem as m

ida = m.ida
VAGAS = (2, 3, 4, 5)


def lua(magia, area=None, globais=(), bodil=False, matar=True):
    ev = ida.r.eval_
    fs = [(1500, " ".join(ev(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in lote)) for lote in itertools.batched(globais, 12)]
    if bodil:
        fs += [(8000, ev('ActionOverride(Player2,SetGlobal("UVSEIS","LOCALS",6))'))]
    if area:
        nome, x, y = area.split(",")
        fs += [(9000, " ".join(ev(f'ActionOverride(Player{v},LeaveAreaLUA("{nome}","",[{x}.{y}],0))') for v in (1, *VAGAS)))]
    if matar:
        fs += [(6000, " ".join(ev(f"ActionOverride(Player{v},Kill(Myself))") for v in VAGAS))]
    fs += [(4000, ev("SaveGame(1)")), (500, "uvLog('morreu.')")]
    fs += [(9000, ev(f'ActionOverride(Player1,ReallyForceSpellRES("{magia}",Player{v}))')) for v in VAGAS]
    fs += [(4000, ev("SaveGame(1)")), (500, "uvLog('voltou.')"), (1000, "uvLog('fim')")]
    return ida.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {ida.p.PRONTO}{z} end}},\n" for ms, z in fs) + "}\n"


def passos(fotos=0):
    """fotos = quantas tirar enquanto a magia sai, uma a cada 3 s: o texto de combate (quem bateu em quem) só existe na tela"""
    meio = "".join(f"espera:3 foto:meio-{k:02} " for k in range(1, fotos + 1))
    return (ida.v.ABRE + f"log:UVREF.morreu[.] espera:1 saves:morreu,1 {meio}log:UVREF.voltou[.] foto:voltou espera:1 saves:voltou,2 log:UVREF.fim").split()


def equipe(save):
    """{vaga: (nome, raça, morto?)}"""
    g = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        b = g[co:co + ct]
        out[struct.unpack_from("<H", g, q + 2)[0] + 1] = (ida.c.txt(b[0x280:0x2A0]), b[0x272], bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800))
    return out


def specific(save, vaga):
    """o SPECIFIC da ficha de PlayerN: 236 é a marca da Bodil (2740)"""
    g = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    for q in range(o, o + 352 * n, 352):
        if struct.unpack_from("<H", g, q + 2)[0] + 1 == vaga:
            return g[struct.unpack_from("<I", g, q + 4)[0] + 0x274]


def globais(save):
    b = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", b, 0x38)
    return {ida.c.txt(b[q:q + 32]): struct.unpack_from("<i", b, q + 0x28)[0] for q in range(o, o + 84 * n, 84)}


def na_campanha(save, destino, campanha):
    """cópia do save com outra campanha no cabeçalho: é ela que escolhe o roteiro do mundo (CAMPAIGN.2da). Na saga, a do Dragonspear é C#STSD (bdbaldur.bcs); a base-sod da nossa pasta dizia BG1 e corria o baldur.bcs (01/01/2027)"""
    novo = destino.with_name(destino.name + "-campanha") / save.name
    shutil.rmtree(novo, ignore_errors=True)
    shutil.copytree(save, novo)
    arq = ida.v.gam_de(novo)
    b = bytearray(arq.read_bytes())
    b[0x94:0x9C] = campanha.encode().ljust(8, b"\0")
    arq.write_bytes(b)
    return novo


def campanha_de(save):
    return ida.c.txt(ida.v.gam_de(save).read_bytes()[0x94:0x9C]).upper()


def sem_convidados(save, destino):
    """cópia do save com os convidados (lista de familiares) virados gente comum, fora da equipe"""
    novo = destino.with_name(destino.name + "-base") / save.name  # fora do destino: a partida o apaga ao começar
    shutil.copytree(save, novo, dirs_exist_ok=True)
    arq = ida.v.gam_de(novo)
    b = bytearray(arq.read_bytes())
    o, n = struct.unpack_from("<II", b, 0x30)
    for q in range(o, o + 352 * n, 352):
        co, = struct.unpack_from("<I", b, q + 4)
        if co and b[co + 0x270] == ida.FAMILIAR:
            b[co + 0x270] = 128
    arq.write_bytes(b)
    return novo


def blocos(b):
    """os blocos IF de um roteiro compilado, na ordem do weidu (o 1 é o primeiro)"""
    x = re.findall(rb"(?ms)^CR\nCO\n.*?^CO\nRS\n.*?^RS\nCR\n", b)
    if b"".join([b"SC\n", *x, b"SC\n"]) != b:
        raise ValueError("roteiro que não sei separar em blocos")
    return x


def sem_bloco(b, n):
    x = blocos(b)
    return b"".join([b"SC\n", *x[:n - 1], *x[n:], b"SC\n"])


def com_guarda(b, n):
    """o bloco n só corre com os seis de pé: seis !StateCheck(PlayerN,STATE_REALLY_DEAD) no começo das condições"""
    x = blocos(b)
    molde = re.search(rb"(?m)^TR\n\d+ (\d+) 1 0 0 \"\" \"\" OB\n0 0 0 0 0 0 0 21 0 0 0 0 \"\"OB\nTR\n", next(y for y in x if b"ChultRobe" in y and b" 21 0 0 0 0 " in y))
    if not molde or int(molde[1]) != 0xFC0:
        raise ValueError("não achei o !StateCheck(Player1,STATE_REALLY_DEAD) para copiar")
    guarda = b"".join(molde[0].replace(b" 21 0 0 0 0 ", b" %d 0 0 0 0 " % k) for k in range(21, 27))
    x[n - 1] = x[n - 1].replace(b"CR\nCO\n", b"CR\nCO\n" + guarda, 1)
    return b"".join([b"SC\n", *x, b"SC\n"])


@contextlib.contextmanager
def roteiro_trocado(copia, muda, nome="baldur.bcs"):
    """o roteiro `nome` da cópia mudado só durante a partida; a guarda ao lado devolve o original até depois de uma queda"""
    arq = next(f for f in (copia / "override").iterdir() if f.name.lower() == nome)
    guardado = copia / f"uv-{nome[:-4]}-original.bcs"
    if (copia / "override" / ida.r.LUA).exists():
        raise SystemExit("outra prova está usando esta cópia")
    if guardado.exists():
        os.replace(guardado, arq)
    if not muda:
        yield
        return
    novo = muda(arq.read_bytes())
    shutil.copy2(arq, guardado)
    try:
        tmp = arq.with_name("uv-baldur.tmp")
        tmp.write_bytes(novo)
        os.replace(tmp, arq)
        yield
    finally:
        os.replace(guardado, arq)


def area_do_primeiro(save):
    """onde está o Player1, que não morre (a do cabeçalho do save é a da região: ID0000 com a equipe na ID1006)"""
    g = ida.v.gam_de(save).read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    return ida.c.txt(g[o + 0x18:o + 0x20]).upper()


def julgar(morreu, voltou):
    """(saída, linhas)"""
    vivos = [v for v in VAGAS if v not in morreu or not morreu[v][2]]
    if vivos or set(VAGAS) - set(voltou):
        return 2, [f"SEM PROVA: não morreram, ou faltam no save, as vagas {vivos or sorted(set(VAGAS) - set(voltou))}"]
    linhas = [f"vaga {v}: {morreu[v][0]}, raça {morreu[v][1]}: {'continua morto' if voltou[v][2] else 'voltou'}" for v in VAGAS]
    return int(any(voltou[v][2] for v in VAGAS)), linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("save", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--convidados", action="store_true")
    ap.add_argument("--magia", default="SPPR504")
    ap.add_argument("--area")
    ap.add_argument("--globais-de", type=Path, help="põe na partida as variáveis globais deste save que forem diferentes")
    ap.add_argument("--so", default="", help="com --globais-de: só as que casam com esta expressão regular")
    ap.add_argument("--menos", default="$^", help="com --globais-de: tira as que casam")
    ap.add_argument("--sem-convidados", action="store_true")
    ap.add_argument("--sem-bloco", type=int, help="tira este bloco do BALDUR.bcs durante a partida")
    ap.add_argument("--com-guarda", type=int, help="este bloco do BALDUR.bcs só corre sem morto na equipe")
    ap.add_argument("--roteiro", type=Path, help="este baldur.bcs, baldur25.bcs ou bdbaldur.bcs (vale o nome do arquivo) no lugar do da cópia durante a partida (o que um componente instalou)")
    ap.add_argument("--bodil", action="store_true", help="a vaga 2 recebe a marca da Bodil (UVSEIS 6), e a saída diz o SPECIFIC dela no fim: 236 = o Desafio da Tribo a poupa")
    ap.add_argument("--ja-mortos", action="store_true", help="a equipe é a do próprio SAVE, já morta: ninguém é morto de novo (save antigo aberto depois do conserto)")
    ap.add_argument("--fotos", type=int, default=0, help="fotos no meio da cena, uma a cada 3 s (12 cobrem as quatro magias)")
    ap.add_argument("--campanha", default="", help="a campanha gravada no save, que escolhe o roteiro do mundo: C#STSD = bdbaldur.bcs (Dragonspear), TOB = baldur25.bcs")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.copia.name.startswith("_prova"):
        sys.exit("só em cópia _prova-*")
    if not a.so_comparar:
        os.environ.pop("UVABRIU_SO", None)
        if a.convidados:
            os.environ["UVABRIU_SO"] = str(m.convidados.compilar())
        base, quer = a.save, ()
        if a.globais_de:
            hoje = globais(a.save)
            quer = [(k, v) for k, v in globais(a.globais_de).items() if hoje.get(k) != v and "TIMER" not in k and re.search(a.so, k) and not re.search(a.menos, k)]
            print(len(quer), "variáveis globais trocadas:", *(k for k, _ in quer[:60]))
        if a.sem_convidados:
            base = sem_convidados(a.save, a.destino)
        if a.campanha:
            base = na_campanha(base, a.destino, a.campanha)
        muda = (lambda b: sem_bloco(b, a.sem_bloco)) if a.sem_bloco else (lambda b: com_guarda(b, a.com_guarda)) if a.com_guarda else (lambda b: a.roteiro.read_bytes()) if a.roteiro else None
        try:
            with roteiro_trocado(a.copia, muda, a.roteiro.name.lower() if a.roteiro else "baldur.bcs"):
                ida.p.jogar(argparse.Namespace(copia=a.copia, destino=a.destino, base=base, equipe=a.save if a.ja_mortos else ida.equipe()), lua(a.magia, a.area, quer, a.bodil, not a.ja_mortos), passos(a.fotos), 4)
        except SystemExit as e:  # cópia ocupada sai com 1, que aqui quer dizer "não voltou" (01/01/2027)
            print("SEM PROVA: a partida não aconteceu:", e)
            return 2
    s = [ida.v.ultimo(a.destino / "partida" / x) for x in ("morreu", "voltou")]
    if not all(s):
        print("SEM PROVA: falta save")
        return 2
    saida, linhas = julgar(*map(equipe, s))
    onde = {area_do_primeiro(x) for x in s}
    print("área:", *sorted(onde), "campanha:", *sorted({campanha_de(x) for x in s}))
    if a.campanha and {campanha_de(x) for x in s} != {a.campanha.upper()}:
        print("SEM PROVA: a partida não ficou na campanha pedida")
        return 2
    if a.area and onde != {a.area.split(",")[0].upper()}:
        print("SEM PROVA: a viagem não aconteceu")
        return 2
    print(*linhas, sep="\n")
    if a.bodil:
        e = specific(s[1], 2)
        print(f"vaga 2 com a marca da Bodil: SPECIFIC {e}" + ("" if e == 236 else ", PERDIDO"))
        saida = saida or int(e != 236)
    return saida


if __name__ == "__main__":
    sys.exit(main())
