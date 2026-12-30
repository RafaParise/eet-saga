#!/usr/bin/env python3
"""medir_pulsos.py - P138 e P276, numa COPIA: um projetil de area que pulsa N vezes pulsa mesmo N vezes? O contador e um byte so; se o motor o ler com sinal, acima de 127 nao vale.

Poe na copia, so enquanto a partida dura, um projetil igual ao UWARD (Protecao Contra Mortos) para cada N, com pulsos seguidos, e uma magia que deixa um efeito de prazo longo em quem esta
na area. No save, quantos efeitos cada um da equipe tem dessa magia = quantos pulsos o alcancaram.
Uso: python3 medir_pulsos.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~5 min)
Saida 0 = cada N deu N pulsos; 1 = algum deu outro numero; 2 = sem prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_regras_vida as mv

des, p, r, v = mv.des, mv.p, mv.r, mv.v
PULSOS, INTERVALO = (10, 120, 250), 10  # 10 e o que o jogo usa hoje; intervalo em tiques (15 por segundo)
PRAZO = 6000


def nome(n):
    return f"UVPU{n}"


def projetil(uward, n):
    b = bytearray(uward)
    if b[:8] != b"PRO V1.0" or struct.unpack_from("<H", b, 8)[0] != 3:
        raise SystemExit("o UWARD nao e um projetil de area")
    struct.pack_into("<H", b, 0x210, INTERVALO)
    b[0x216] = n
    return bytes(b)


def magia(numero):
    """o projetil no arquivo da magia e o numero do projectl.ids mais 1"""
    b = bytearray(des.magia(0, 0, 0))
    struct.pack_into("<H", b, 0x72 + 0x26, numero + 1)
    b[0x9A + 2] = 2
    struct.pack_into("<I", b, 0x9A + 0xE, PRAZO)
    return bytes(b)


def livre(ids):
    """primeiro numero acima de todos os do projectl.ids"""
    return 1 + max(int(x.split()[0], 0) for x in ids.splitlines() if re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s", x))


def contar(cre):
    """{magia: quantos efeitos} de uma ficha CRE com efeitos V2"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    out = {}
    for q in range(o, o + 0x108 * n, 0x108):
        dono = cre[q + 0x8C:q + 0x94].split(b"\0")[0].decode("latin-1").upper()
        out[dono] = out.get(dono, 0) + 1
    return out


def ler(save):
    """{vaga: {magia: efeitos}}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    return {struct.unpack_from("<H", g, e + 2)[0]: contar(g[c:c + t]) for e in range(o, o + 352 * n, 352) for c, t in [struct.unpack_from("<II", g, e + 4)]}


def julgar(gente):
    """[(N, pulsos vistos, certo)]: vale o maior da equipe, porque quem sai da area conta menos"""
    out = []
    for n in PULSOS:
        visto = max((x.get(nome(n), 0) for x in gente.values()), default=0)
        out.append((n, visto, visto == n))
    return out


def fases():
    ev, segundos = r.eval_, max(PULSOS) * INTERVALO // 15 + 15
    fila = [x for n in PULSOS for x in (f'ForceSpellRES("{nome(n)}",Myself)', "Wait(2)")]
    acao = " ".join(ev(f"ActionOverride(Player1,{a})") for a in [*fila, f"Wait({segundos})", 'SetGlobal("uvkfim","GLOBAL",1)'])
    falta = "if uvLe('uvkfim') < 1 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "
    return [(3000, "if game:GetPartyAI() then game:ToggleAI() end"), (2000, acao), (2000, falta + "uvLog('pulsou tudo')"), (12000, ev("SaveGame(1)")), (1000, "uvLog('fim')")]


def lua():
    le = "function uvLe(n) return tonumber(Infinity_GetScriptVarInt(n)) or 0 end\n"
    return r.MOTOR + le + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def jogar(a):
    from lojas_itens import Leitor
    over = a.copia / "override"
    if not a.copia.resolve().name.startswith("_prova") or (over / r.LUA).exists():
        print("SEM PROVA: so numa copia _prova-*, e sem outra prova nela")
        return False
    l = Leitor(a.copia)
    ids, uward = l.ler("projectl", "ids"), l.ler("uward", "pro")
    arq = next((x for x in over.iterdir() if x.name.lower() == "projectl.ids"), None)
    antes, primeiro = arq and arq.read_bytes(), livre(ids.decode("latin-1"))
    alvo, pros = arq or over / "projectl.ids", {over / f"{nome(n)}.pro": projetil(uward, n) for n in PULSOS}
    spl = {nome(n): magia(primeiro + i) for i, n in enumerate(PULSOS)}
    try:
        for x, b in pros.items():
            x.write_bytes(b)
        alvo.write_bytes(ids.rstrip() + "".join(f"\r\n{primeiro + i} {nome(n)}" for i, n in enumerate(PULSOS)).encode() + b"\r\n")
        return mv.jogar(a, spl, lua(), (v.ABRE + "log:UVREF.fase.2[.] espera:60 foto:pulsando espera:110 log:UVREF.fase.4[.] saves:fim,1 foto:fim").split())
    finally:
        for x in pros:
            x.unlink(missing_ok=True)
        if antes is None:
            alvo.unlink(missing_ok=True)
        else:
            alvo.write_bytes(antes)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not jogar(a):
        return 2
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    save = v.ultimo(a.destino / "partida/fim")
    if not save:
        print("SEM PROVA: a partida nao chegou ao save")
        return 2
    gente = ler(save)
    print({k: {x: q for x, q in c.items() if x.startswith("UVPU")} for k, c in gente.items()})
    casos = julgar(gente)
    for n, visto, ok in casos:
        print("igual    " if ok else "DIFERENTE", f"| pede {n} pulsos | vistos {visto}")
    return 2 if not any(x for _, x, _ in casos) else int(not all(ok for *_, ok in casos))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
