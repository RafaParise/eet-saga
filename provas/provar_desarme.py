#!/usr/bin/env python3
"""provar_desarme.py - o motor deixa quem não é ladrão desarmar armadilha? em partida, numa CÓPIA (P275; univo-core, 26/12/2026)

Lido no executável (CGameSprite::RemoveTraps): não há conferência de classe; vale a perícia Achar Armadilhas (já com os bônus) mais 1d10 contra a dificuldade de desarmar, e 100 é
impossível. Aqui, na Torre de Durlag (BG0514), com o clérigo da equipe:
  (1) sem perícia, um baú: continua armado, e ninguém ganha experiência;
  (2) por roteiro, sem ninguém da equipe (o próprio objeto se desarma): uma do chão, um baú e uma porta, sem experiência;
  (3) com a perícia dada por uma magia de prova: uma do chão, um baú e uma porta, com experiência;
  (4) as mesmas três de novo: nada muda, a experiência vem uma vez só; e o ladrão da equipe, como controle, desarma o baú do (1), com a experiência dele.
Uso: python3 provar_desarme.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]     ~3 min
Saída 0 = os quatro; 1 = algum não; 2 = sem prova
"""
import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

AREA, QUEM, LADRAO, DOM = "BG0514", "UVT2", "UVT1", "UVDESAR"
SEM = {"Container 10": (3292, 315)}
ROTEIRO = ("webtrap2", "Crate01", "Trap03")
COM = {"webtrap1": (2008, 1251), "Chest02": (3016, 719), "Door008": (2413, 2404)}
PARADAS = ("antes", "sem", "com", "repete")
# (início da tabela, quantos, tamanho, marca de armada): chão, baú, porta
TABELAS = ((0x5C, 0x5A, "H", 0xC4, 0x6C), (0x70, 0x74, "H", 0xC0, 0x30), (0xA8, 0xA4, "I", 0xC8, 0x70))


def magia():
    """SPL sem nome nem figura: +100 em Achar Armadilhas (opcode 91) por 10 minutos em quem lança"""
    s = bytearray(0x72 + 0x28 + 0x30)
    s[0:8] = b"SPL V1  "
    struct.pack_into("<II", s, 8, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<HI", s, 0x1C, 4, 0)
    struct.pack_into("<I", s, 0x34, 1)
    struct.pack_into("<II", s, 0x50, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IHI", s, 0x64, 0x72, 1, 0x9A)
    h = 0x72
    s[h], s[h + 2], s[h + 0xC] = 1, 4, 5
    struct.pack_into("<HHH", s, h + 0xE, 1, 1, 0)
    struct.pack_into("<HH", s, h + 0x1E, 1, 0)
    struct.pack_into("<HBBiiBBI", s, 0x9A, 91, 1, 0, 100, 0, 0, 0, 600)
    s[0x9A + 0x12] = 100
    return bytes(s)


def fases():
    ev = r.eval_

    def vai(x, y, quem):
        return (2500, True, ev(f'ActionOverride("{quem}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{quem}",JumpToPoint([{x}.{y}]))') + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)"))

    def desarma(alvo, quem):
        return (6000, True, ev(f'ActionOverride("{quem}",RemoveTraps("{alvo}"))'))

    def todas(alvos, quem=QUEM):
        return [x for alvo, onde in alvos.items() for x in (vai(*onde, quem), desarma(alvo, quem))]
    salva = (6000, True, ev("SaveGame(1)"))
    # o console só existe depois da 1ª ordem; e RemoveTraps com alvo que não está na área DERRUBA o jogo (CGameSprite::RemoveTraps lê o alvo vazio; queda de 26/12, 17h58)
    return [(12000, True, ev(f'SetGlobal("{DOM}","GLOBAL",1)') + f" game:SelectAll() uvC:MoveToArea('{AREA}')"), salva,  # 1 2
            *todas(SEM), (4000, True, " ".join(ev(f'ActionOverride("{q}",RemoveTraps("{q}"))') for q in ROTEIRO)), salva,  # 3 a 6
            (3000, True, ev(f'ActionOverride("{QUEM}",ApplySpellRES("{DOM}",Myself))')), *todas(COM), salva,  # 7 a 14
            *todas(COM), *todas(SEM, LADRAO), salva, (1000, False, "uvLog('fim')")]  # 15 a 24


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(i, como="log"):
        return f"{como}:UVREF.fase.{i}[.] "
    return (v.ABRE + fase(2, "pula") + "saves:antes,1 " + fase(6) + "foto:sem saves:sem,2 " + fase(10) + fase(14) + "foto:com saves:com,3 " + fase(18) + fase(23) + "foto:repete saves:repete,4").split()


def ler(save):
    """{xp: {vaga: experiência}, armada: {nome: 0 ou 1}} do save"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    xp = {}
    for q in range(o, o + 352 * n, 352):
        xp[struct.unpack_from("<H", g, q + 2)[0]] = struct.unpack_from("<I", g, struct.unpack_from("<I", g, q + 4)[0] + 0x18)[0]
    b = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes()
    k, armada = 8, {}
    while k < len(b):
        t, = struct.unpack_from("<I", b, k)
        nome = b[k + 4:k + 4 + t].split(b"\0")[0].decode("latin-1").upper()
        _, c = struct.unpack_from("<II", b, k + 4 + t)
        k += 12 + t
        if nome == AREA + ".ARE":
            a = zlib.decompress(b[k:k + c])
            for ot, nt, f, tam, marca in TABELAS:
                comeco, quantos = struct.unpack_from("<I", a, ot)[0], struct.unpack_from("<" + f, a, nt)[0]
                for e in range(comeco, comeco + tam * quantos, tam):
                    armada.setdefault(a[e:e + 32].split(b"\0")[0].decode("latin-1"), struct.unpack_from("<H", a, e + marca)[0])
        k += c
    return {"xp": xp, "armada": armada}


def comparar(s):
    ruim = []
    a, sem, com, rep = (s[x] for x in PARADAS)
    todas = [*SEM, *ROTEIRO, *COM]
    if any(a["armada"].get(q) != 1 for q in todas):
        return [f"SEM PROVA: deviam começar armadas: { {q: a['armada'].get(q) for q in todas} }"]
    for q in SEM:
        if not sem["armada"][q]:
            ruim.append(f"{q}: desarmada sem perícia nenhuma")
    for q in ROTEIRO:
        if sem["armada"][q]:
            ruim.append(f"{q}: o roteiro não a desligou")
    if sem["xp"] != a["xp"]:
        ruim.append(f"experiência sem desarmar: {a['xp']} -> {sem['xp']}")
    for q in COM:
        if com["armada"][q]:
            ruim.append(f"{q}: com a perícia, o clérigo não a desarmou")
    if sum(com["xp"].values()) <= sum(sem["xp"].values()):
        ruim.append("desarmar não deu experiência")
    ganho, controle = ({q: y["xp"][q] - x["xp"][q] for q in x["xp"]} for x, y in ((sem, com), (com, rep)))
    if rep["armada"]["Container 10"]:
        ruim.append("controle: nem o ladrão desarmou o baú")
    elif max(controle.values()) * 2 > max(ganho.values()):  # um baú do ladrão contra os três do clérigo: se os três pagassem de novo, seria mais
        ruim.append(f"a experiência veio de novo: {ganho} e depois {controle}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        spl = a.copia / "override" / f"{DOM}.SPL"
        if spl.exists() or not a.copia.resolve().name.startswith("_prova"):
            print("SEM PROVA: só numa cópia _prova-*, e sem outra prova destas em curso")
            return 2
        try:
            spl.write_bytes(magia())
            p.jogar(a, lua(), passos(), 5)
        finally:
            spl.unlink(missing_ok=True)
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        s[nome] = ler(x)
        print(nome, "xp", s[nome]["xp"], {q: s[nome]["armada"].get(q) for q in (*SEM, *ROTEIRO, *COM)})
    ruim = comparar(s)
    print(*ruim or ["o motor deixa o clérigo desarmar chão, baú e porta com a perícia, dá experiência uma vez só, e o roteiro desliga as três sem dar nada"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
