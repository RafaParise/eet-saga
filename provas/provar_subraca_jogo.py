#!/usr/bin/env python3
"""provar_subraca_jogo.py - P84: a sub-raca na ficha e o recrutavel como no jogo comprado, vistos EM JOGO (pc-linux, 25/12/2026).

  antes   na copia SEM o univo_subracas: os quatro entram e salva. E o controle: a ficha NAO mostra a sub-raca e o desconto de XP existe
  volta   na copia COM o mod, abrindo o save do `antes`: quem ja estava recrutado perde o desconto e o bonus, e fica so com o icone
  nova    na copia COM o mod, recrutados ali na hora
O desconto (efeito 104) e sobre o TOTAL que a ficha mostra e que faz subir de nivel; o XP gravado no save nao muda. Por isso compara a ficha com o save.
No fim o protagonista, humano sem sub-raca, recebe SR_DROW e tem de passar a ter o desconto e o nome na ficha.
Uso: python3 provar_subraca_jogo.py SEM_O_MOD COM_O_MOD DESTINO [--casos antes,volta,nova] [--so-comparar]
Saida 0 = tudo certo; 1 = algo diferente; 2 = falta prova. ~1 min por partida; com a maquina livre, volta e nova vao juntas.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
import prova_rapida as p  # noqa: E402
import provar_volta as v  # noqa: E402

E = p.r.eval_
#        nome no jogo: (ficha, magia do Subrace, poder que ela dava, parte do XP com o desconto, nome da sub-raca na ficha)
GENTE = {"VICONIA": ("VICONI6", "SR_VCBA", "SRFFIRE", 90, "Drow"), "BAELOTH": ("BAELOT7", "SR_VCBA", "SRFFIRE", 90, "Drow"),
         "HAERDALIS": ("HAER10", "SR_HAER", "SRBLIND", 95, "Tiefling"), "BDCAELAR": ("BDCAELAR", "SR_CAEL", "SRSNSCOH", 95, "Aasimar")}
FICHA = ("e:SelectEngine(characterScreen)", "Infinity_OnPortraitLClick({i})",
         "uvLog('ficha {i} ' .. string.gsub(zzSubraceString(characters[currentID]), '\\n', ' ') .. ' // ' .. string.gsub(characters[currentID].classlevel.first.details, '\\n', ' '))")


def ficha(i):
    return [(800, FICHA[0]), (1000, FICHA[1].format(i=i)), (1600, FICHA[2].format(i=i)), (500, "e:SelectEngine(worldScreen)")]


def fases(caso):
    salva = (2500, E("SaveGame(1)"))
    out = [(1500, "uvLog('comeca')")]
    if caso != "volta":
        for nome, (cre, *_) in GENTE.items():
            out += [(900, f"C:CreateCreature('{cre}')"), (900, E(f'ActionOverride("{nome}",JoinParty())'))]
    out += [(7000, "game:SelectAll()"), (900, E('ActionOverride(Player1,AddXPObject(Myself,1000))')), salva, (800, "uvLog('salvo entrou.')")]
    for i in range(len(GENTE) + 1):
        out += ficha(i)
    out += [(2500, E('ActionOverride(Player1,ApplySpellRES("SR_DROW",Myself))')), salva, (800, "uvLog('salvo drow.')")]
    return out + ficha(0) + [(500, "uvLog('fim')")]


def passos():
    f = lambda i, n: f"log:UVREF.ficha.{i} foto:{n} "  # noqa: E731
    return ("log:UVREF.salvo.entrou[.] saves:entrou,0 " + "".join(f(i, f"ficha{i}") for i in range(len(GENTE) + 1))
            + "log:UVREF.salvo.drow[.] saves:drow,0 " + f(0, "drow") + "log:UVREF.fim")


def equipe(save):
    """{nome: ficha} da equipe; o protagonista entra como EU"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for z in range(o, o + 352 * n, 352):
        c, t = struct.unpack_from("<II", g, z + 4)
        vaga, = struct.unpack_from("<H", g, z + 2)
        if vaga < 6:
            f = g[c:c + t]
            out["EU" if vaga == 0 else v.c.txt(f[0x280:0x2A0]).upper()] = f
    return out


def momentos(pasta):
    """as equipes de todos os saves da partida, na ordem do relogio do jogo"""
    out = {}
    for s in Path(pasta).glob("*/000000001-*"):
        out[struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0]] = s
    return [(s, equipe(s)) for _, s in sorted(out.items())]


def efeitos(f):
    """[(opcode, parametro 1, recurso, magia de onde veio)] guardados na ficha"""
    t = lambda b: b.split(b"\0")[0].decode("latin1").upper()  # noqa: E731
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(struct.unpack_from("<I", f, z + 8)[0], struct.unpack_from("<i", f, z + 0x14)[0], t(f[z + 0x28:z + 0x30]), t(f[z + 0x8C:z + 0x94])) for z in range(o, o + 264 * n, 264)]


def por_dia(f, magia):
    o, n = struct.unpack_from("<II", f, 0x2B0)
    return sum(f[z:z + 8].split(b"\0")[0].decode("latin1").upper() == magia for z in range(o, o + 12 * n, 12))


def parte_do_xp(f, texto):
    """quantos % do XP gravado a ficha mostra; None = a ficha nao foi lida"""
    m, tem = re.search(r"Experi\S+: (\d+)", texto), struct.unpack_from("<I", f, 0x18)[0]
    return round(100 * int(m[1]) / tem) if m and tem else None


def conferir(caso, pasta, fichas):
    """[(o que, certo?, texto)]; fichas = {vaga: [texto da ficha, na ordem em que foi lido]}"""
    ms, out = momentos(pasta), []
    ms = ms[-2:] if caso == "volta" and len(ms) == 3 else ms  # o save de onde a partida abriu tambem e copiado
    if len(ms) != 2:
        return [(caso, None, f"{len(ms)} saves de 2")]
    (_, entrou), (_, fim) = ms
    com = caso != "antes"
    for i, (nome, (_, magia, poder, parte, titulo)) in enumerate(GENTE.items(), 1):
        if nome not in entrou:
            out.append((nome, None, f"nao entrou na equipe: {sorted(entrou)}"))
            continue
        f = entrou[nome]
        dele = [e for e in efeitos(f) if e[3] == magia]
        txt = (fichas.get(i) or ["nao li"])[0]
        quanto = parte_do_xp(f, txt)
        out.append((nome + " efeitos do Subrace", (not dele) == com, f"{len(dele)}: {[(e[0], e[1]) for e in dele]}"))
        usos, quer = por_dia(f, poder), int(titulo == "Drow") if com else 3 if titulo == "Drow" else 1  # drow: 1 por dia, pelo livro da 2a edicao
        out.append((nome + " poder do Subrace", usos == quer, f"{poder} {usos} por dia, certo {quer}"))
        out.append((nome + " XP", None if quanto is None else quanto == (100 if com else parte), f"a ficha mostra {quanto}% do gravado"))
        icones = sum(e[0] == 142 and e[3].startswith(("SR_", "UVS_")) for e in efeitos(f))
        out.append((nome + " icone", icones == 1, f"{icones}"))
        raca = txt.split(" // ")[0]  # Tiefling e Aasimar sao tambem o nome da raca: a ficha nao repete
        out.append((nome + " ficha", None if txt == "nao li" else raca == titulo if titulo in ("Tiefling", "Aasimar") else (f"( {titulo} )" in raca) == com, raca))
    eu = [*fichas.get(0, []), "nao li", "nao li"]
    for que, f, txt, sub, parte in (("sem sub-raca", entrou["EU"], eu[0], False, 100), ("drow (criado por ele)", fim["EU"], eu[1], com, 90)):
        quanto = parte_do_xp(f, txt)
        out.append((f"protagonista {que} XP", None if quanto is None else quanto == parte, f"a ficha mostra {quanto}% do gravado"))
        out.append((f"protagonista {que} ficha", None if txt == "nao li" else ("( Drow" in txt) == sub, txt))
    return out


def partidas():
    return int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sem", type=Path)
    ap.add_argument("com", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="antes,volta,nova")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    ruim = falta = 0
    quais = o.casos.split(",")
    velho = o.destino / "save-antes"  # guardado a parte: assim a `volta` nao espera a `antes`
    for copia, lote in () if o.so_comparar else ((o.sem, [c for c in quais if c == "antes"]), (o.com, [c for c in quais if c != "antes"])):
        if not lote:
            continue
        juntos = max(1, min(len(lote), 2 - partidas()))
        base = {c: next(velho.glob("000000001-*")) if c == "volta" else p.BASE for c in lote}
        for caso, xs in p.rodar(copia, o.destino, {c: fases(c) for c in lote}, {c: passos() for c in lote}, base=base, juntos=juntos).items():
            print(*(f"{caso} {x}" for x in xs if x.startswith("nao")), sep="\n", end="")
        if lote == ["antes"]:
            shutil.rmtree(velho, ignore_errors=True)
            shutil.copytree(o.destino / "antes/entrou", velho)
    for caso in quais:
        pasta = o.destino / caso
        fichas = {}
        for i, t in re.findall(r"UVREF ficha (\d) (.*)", (pasta / "jogo.log").read_text(errors="replace")):
            fichas.setdefault(int(i), []).append(t)
        for que, certo, texto in conferir(caso, pasta, fichas):
            print(f"{'SEM PROVA' if certo is None else 'ok' if certo else 'ERRO':9} {caso} {que}: {texto}")
            falta += certo is None
            ruim += certo is False
    print(f"{ruim} erradas, {falta} sem prova")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
