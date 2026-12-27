#!/usr/bin/env python3
"""provar_volta.py - reproduz o defeito P32 numa COPIA: personagem CRIADO que sai da equipe, salva, recarrega e volta com a ficha quebrada.

Poe os criados de um save do Rafael (so le) num save novo do EET e joga duas partidas em tela virtual (~2 min):
  1: salva a equipe inteira (antes); os criados saem; salva (fora); voltam SEM recarregar; salva (controle)
  2: abre o jogo de novo com o save (fora); eles voltam; salva (volta); saem e voltam; salva (volta2)
Compara cada ficha com a de "antes": vida, niveis, atributos, magias, especiais e efeitos. Saida 0 = iguais; 1 = quebrou; 2 = a partida nao acabou.

--recarrega: como no save em que quebrou (26771): saem 3, entram Xzar e Montaron, salva, recarrega pela tela Carregar sem fechar o jogo, os
recrutaveis saem, os criados voltam, salva. Duas partidas ao mesmo tempo; a 2a ainda viaja, descansa e volta antes de trocar a equipe.
--ciclos: os 5 saem e voltam 5 vezes seguidas, em duas partidas ao mesmo tempo (a vida maxima cai 1 ponto so em algumas voltas).

Uso: python3 ferramentas/provar_volta.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE_DO_RAFAEL [--recarrega | --ciclos] [--so-comparar]
"""
import argparse
import concurrent.futures
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import foto_jogo as f  # noqa: E402
from provar_lote import CHAMA  # noqa: E402

LUA = "M_UVVOLT.lua"  # ate 8 letras: com 9 o motor ignora o arquivo sem avisar
MARCA = "UVT"  # nome interno de prova (UVT0 a UVT4): no jogo todos os criados se chamam None e o console nao os distingue


def gam_de(pasta):
    return next(p for p in Path(pasta).iterdir() if p.name.lower() == "baldur.gam")


def criados(gam):
    """[(registro de 352 bytes, ficha)] dos personagens com nome proprio que estao na equipe, menos o protagonista"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = []
    for i in range(n):
        b = gam[o + 352 * i:o + 352 * (i + 1)]
        co, ct = struct.unpack_from("<II", b, 4)
        if struct.unpack_from("<H", b, 2)[0] and c.txt(b[0xC0:0xE0]):
            out.append((b, gam[co:co + ct]))
    return out


def montar(base, equipe, marca=True):
    """O save `base` com os criados de `equipe` ao lado do protagonista. A tabela da equipe e as fichas novas vao para o fim do arquivo."""
    g = bytearray(base)
    o, n = struct.unpack_from("<II", g, 0x20)
    eu = next(bytes(g[o + 352 * i:o + 352 * (i + 1)]) for i in range(n) if struct.unpack_from("<H", g, o + 352 * i + 2)[0] == 0)
    x, y = struct.unpack_from("<HH", eu, 0x20)
    registros = [eu]
    for i, (reg, ficha) in enumerate(equipe[:5]):
        reg, ficha = bytearray(reg), bytearray(ficha)
        if marca:  # sem marca fica o None dos criados: e por ele que a captura do BG2 sabe quem deixar passar
            ficha[0x280:0x2A0] = f"{MARCA}{i}".encode().ljust(32, b"\0")
        struct.pack_into("<HHII", reg, 0, 0, i + 1, len(g), len(ficha))
        reg[0x18:0x20] = eu[0x18:0x20]
        struct.pack_into("<HHHH", reg, 0x20, max(0, x + 30 * (i % 3 - 1)), y + 30 * (i // 3 + 1), x, y)
        g += ficha
        registros.append(bytes(reg))
    struct.pack_into("<II", g, 0x20, len(g), len(registros))
    return bytes(g + b"".join(registros))


def todos(acao):
    return " ".join(f"C:Eval('ActionOverride(\"{MARCA}{i}\",{acao})')" for i in range(5))


SALVA = "C:Eval('SaveGame(1)')"
FASES = [SALVA, todos("LeaveParty()"), SALVA, todos("JoinParty()"), SALVA]  # as duas partidas usam a mesma lista, com pontos de entrada diferentes
SEGUNDA = [todos("JoinParty()"), SALVA, todos("LeaveParty()"), todos("JoinParty()"), SALVA]


RECRUTAS = {"Xzar": "xzar6", "Montaron": "montar6"}  # sem a Imoen: a conversa de chegada dela segura a saida e a volta esbarra no limite de 6
SAEM = (2, 3, 4)  # no save quebrado sairam Astrid, Kaira e Boddil; Elowen e Valkyrja ficaram e nada tiveram


def cada(quem, acao):
    return " ".join(f"C:Eval('ActionOverride(\"{q}\",{acao})')" for q in quem)


FORA = [f"{MARCA}{i}" for i in SAEM]
SUJA = "C:Eval('SetGlobal(\"UVSUJO\",\"GLOBAL\",1)')"  # gravado DEPOIS de salvar: se aparece no save final, a recarga nao aconteceu
CERTO = "C:Eval('SetGlobal(\"UVIDA\",\"GLOBAL\",1)')"  # gravado ANTES de salvar com os recrutaveis: se falta no save final, recarregou o save errado
IDA = [SALVA, cada(FORA, "LeaveParty()"),
       " ".join(f"C:CreateCreature('{f}')" for f in RECRUTAS.values()) + " " + cada(RECRUTAS, "JoinParty()"), CERTO + " " + SALVA, SUJA]
VOLTA = [cada(RECRUTAS, "LeaveParty()"), cada(FORA, "JoinParty()"), SALVA]
RECARGA = IDA + VOLTA
VIAGEM = IDA + ["C:MoveToArea('BG2300')", "C:Eval('ActionOverride(Player1,RestParty())')", "C:MoveToArea('BG2600')"] + VOLTA  # no EET as areas do BG1 comecam por BG
CONVERSA = "tecla:2 espera:0.5 tecla:Return espera:0.8 "


def passos_recarga(viagem=False):
    def uv(n, folga=1):
        return CHAMA + f"log:eval:.SetGlobal.*UVLOTE.*,{n}. espera:{folga} "
    t = (ABRE + uv(1, 3) + "saves:antes,1 " + uv(2) + CONVERSA * 6 + "foto:sairam " + uv(3) + "foto:recrutas " + uv(4, 3) + "saves:fora,2 "
         + "chama:aberto " + "log:eval:.SetGlobal.*UVLOTE.*,5. "
         # o Escape cai na tela Opcoes; dali, Carregar jogo > confirmar > 1a linha da lista (o save rapido mais novo)
         "tecla:Escape espera:1.5 clique:ESC_MENU/LOAD_GAME_BUTTON espera:1.5 clique:637,390 espera:3 foto:lista clique:LOAD/LOAD_BUTTON espera:9 foto:recarregou ")
    n = 6
    if viagem:
        t += uv(6, 6) + "foto:longe " + uv(7, 8) + "tecla:Escape espera:1.5 clique:ESC_MENU/RETURN_GAME_BUTTON espera:1.5 foto:descansou " + uv(8, 6) + "foto:perto "
        n = 9
    return (t + uv(n) + CONVERSA * 8 + "foto:recrutas-fora " + uv(n + 1) + "espera:2 foto:voltaram " + uv(n + 2, 3) + "saves:volta,3 foto:fim").split()


CICLOS = 5
REPETE = [SALVA] + [todos("LeaveParty()"), todos("JoinParty()")] * CICLOS + [SALVA]


def passos_ciclos():
    """sair e voltar CICLOS vezes: nos saves dele a vida maxima cai 1 ponto em ALGUMAS voltas, entao uma volta so nao prova nada"""
    def uv(n, folga=1):
        return CHAMA + f"log:eval:.SetGlobal.*UVLOTE.*,{n}. espera:{folga} "
    t = ABRE + uv(1, 3) + "saves:antes,1 "
    for i in range(CICLOS):
        t += uv(2 + 2 * i) + CONVERSA.replace("0.8", "0.6") * 9 + f"foto:fora{i} " + uv(3 + 2 * i)
    return (t + uv(2 + 2 * CICLOS, 3) + "saves:volta,2 foto:fim").split()


def lua():
    t = ""
    for nome, fases in (("uvp", FASES), ("uvs", SEGUNDA), ("uvr", RECARGA), ("uvv", VIAGEM), ("uvc", REPETE)):
        t += f"{nome}f = 0\n{nome}t = {{\n" + "".join(f"  function() {x} C:Eval('SetGlobal(\"UVLOTE\",\"GLOBAL\",{i})') end,\n" for i, x in enumerate(fases, 1))
        t += f"}}\nfunction {nome}() {nome}f = {nome}f + 1; if {nome}t[{nome}f] then {nome}t[{nome}f]() end end\n"
    return t


ABRE = f.MENU + " " \
       "clique:390,315 espera:2 clique:886,318 espera:8 clique:LOAD/LOAD_BUTTON espera:12 foto:carregou "


def passos(salvos, saida):
    """salvos = {fase: nome da copia dos saves}; saida = fase em que eles saem: cada um se despede numa conversa, e a resposta 2 deixa ir"""
    t, vezes = ABRE, 0
    for n in range(1, 6):
        t += CHAMA + f"log:eval:.SetGlobal.*UVLOTE.*,{n}. espera:3 "
        if n == saida:
            t += "tecla:2 espera:0.5 tecla:Return espera:0.8 " * 8 + "foto:saiu "
        if n in salvos:
            vezes += 1
            t += f"saves:{salvos[n]},{vezes} "
    return (t + "foto:fim").split()


def partida(copia, pasta, save, funcao, roteiro, extras=()):
    shutil.rmtree(pasta, ignore_errors=True)
    novo = pasta / "perfil" / "save" / "000000007-Prova"
    novo.parent.mkdir(parents=True)
    shutil.copytree(save, novo)
    return f.main([str(copia), str(pasta), *roteiro, "--perfil", str(pasta / "perfil"), "--console", funcao, *extras])


def ultimo(pasta):
    """a pasta do save rapido mais avancado no relogio do jogo; no empate (jogo pausado) vence o numero maior do fim do nome (recado 0223)"""
    ps = [p for p in Path(pasta).glob("000000001-*")]
    return max(ps, key=lambda p: (struct.unpack_from("<I", gam_de(p).read_bytes(), 8)[0], int((re.search(r"-(\d+)$", p.name) or [0, 1])[1]))) if ps else None


def fichas(save):
    lidas = c.ler_gam(gam_de(save).read_bytes()) if save else []
    nomes = [n for n, _, _ in lidas]
    return {n if nomes.count(n) == 1 else f"{n} ({x['interno']})": (d, x) for n, d, x in lidas}  # fichas montadas repetem o nome


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--ciclos", action="store_true")
    ap.add_argument("--recarrega", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    p1, p2 = a.destino / "partida1", a.destino / "partida2"
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: escreve um arquivo no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(a.base, base)
        gam_de(base).write_bytes(montar(gam_de(base).read_bytes(), criados(gam_de(a.equipe).read_bytes())))
        alvo = a.copia / "override" / LUA
        alvo.write_text(lua(), encoding="utf-8")
        try:
            if a.ciclos:
                with concurrent.futures.ThreadPoolExecutor(2) as x:
                    list(x.map(lambda pasta: partida(a.copia, pasta, base, "uvc()", passos_ciclos()), (p1, p2)))
            elif a.recarrega:
                with concurrent.futures.ThreadPoolExecutor(2) as x:
                    list(x.map(lambda v: partida(a.copia, v[0], base, v[1], passos_recarga(v[2])), ((p1, "uvr()", False), (p2, "uvv()", True))))
            else:
                partida(a.copia, p1, base, "uvp()", passos({1: "antes", 3: "fora", 5: "controle"}, 2))
            if not (a.recarrega or a.ciclos) and ultimo(p1 / "fora"):
                partida(a.copia, p2, ultimo(p1 / "fora"), "uvs()", passos({2: "volta", 5: "volta2"}, 3))
        finally:
            alvo.unlink()
    antes, ruim = fichas(ultimo(p1 / "antes")), 0
    fases = (("fora", p1, False), ("controle", p1, True), ("volta", p2, True), ("volta2", p2, True))
    if a.recarrega:
        fases = (("fora", p1, False), ("volta", p1, True), ("volta", p2, True))
    if a.ciclos:
        fases = (("volta", p1, True), ("volta", p2, True))
    sempre = {n for i, n in enumerate(antes) if i == 0 or (a.recarrega and i - 1 not in SAEM)}  # quem nunca sai da equipe
    for rotulo, pasta, na_equipe in fases:
        pasta = pasta / rotulo
        depois = fichas(ultimo(pasta))
        if not antes or not depois:
            print(f"{rotulo}: SEM PROVA, a partida nao chegou ao fim")
            return 2
        marcas = gam_de(ultimo(pasta)).read_bytes().upper() if a.recarrega else b""
        if b"UVSUJO" in marcas or (a.recarrega and b"UVIDA" not in marcas):
            print(f"{pasta}: SEM PROVA, " + ("a recarga nao aconteceu" if b"UVSUJO" in marcas else "recarregou o save errado"))
            return 2
        print(f"## {pasta.parent.name} {rotulo}")
        for n, (_, x) in antes.items():
            dentro, y = depois.get(n, (None, None))
            if y is None:
                print(f"  {n}: SUMIU")
                ruim = 1
                continue
            novo = c.so_fonte_nova(x, y) and x["vida"] == y["vida"]
            dif = c.diferencas(x, y) + ([f"vida {x['vida']} -> {y['vida']}"] if x["vida"] != y["vida"] else [])
            if n not in sempre and dentro != na_equipe:
                dif.insert(0, "NAO SAIU: esta prova nao vale" if dentro else "NAO VOLTOU a equipe")
            ruim |= (bool(dif) and not novo) or (dentro != na_equipe and n not in sempre)
            print(f"  {n} ({'equipe' if dentro else 'fora'}):", "igual" if not dif else "so entrou o que a tabela de classe desta instalacao da:" if novo else "MUDOU:", *dif, sep="\n     " if dif else " ")
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
