#!/usr/bin/env python3
"""provar_ca_do_norte.py - P340 (EET), componente 2300: a CA de deflexao dos itens do Icewind Dale 2 vista em partida, numa COPIA _prova-*. (parise-linux, 29/12/2026)

Um heroi por item (os 20 do Norte e as copias uvj*), todos iguais, e um sem item. Duas partidas: "antes" com os itens da copia e "depois" com os que o ca_do_norte.tph conserta. O proprio motor diz a CA de cada um (ARMORCLASS)
e o que ela muda contra pancada e projetil (ACCRUSHINGMOD, ACMISSILEMOD). Certo = antes a CA e a do heroi sem item; depois ela melhora o numero que o item tem, e o bonus so contra um golpe some.
Uso: ~/.cache/eet-vaga.sh python3 provar_ca_do_norte.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = certo; 1 = diferente; 2 = falta medida
"""
import argparse
import struct
import sys
from pathlib import Path

import medir_ataques_arco as m
import provar_poderes_lancados as t
import roteiro_consertado as rc
from armas_de_longe import Leitor
from armas_de_mao import ler_efeitos
from provar_chamados import fases as cena_de

TPH = Path(__file__).with_name("ca_do_norte.tph")
NORTE = ("z0amulgc z0bowc93 z0bracla z0bractb z0bwhx96 z0bwlx91 z0clckfc z0dagg95 z0flal88 z0mstr97 z0ringar z0slng93 z0staf83 z0staf84 z0staf87 z0swdc88 z0swdt99 z1robepr z5shldfo z6platdc").split()
# tipo do item -> lugar no corpo; o resto e arma na mao
LUGAR = {1: 6, 2: 1, 3: 7, 4: 8, 6: 3, 7: 0, 10: 4, 12: 2, 32: 17, 41: 2, 47: 2, 49: 2, 53: 2, 60: 1, 61: 1, 62: 1, 63: 1, 64: 1, 65: 1, 66: 1, 67: 1, 68: 1}
TIRO = {15: "AROW01", 27: "BOLT01", 18: "BULL01"}
STATS = {"A": ("ARMORCLASS", range(-12, 13)), "M": ("ACMISSILEMOD", range(-8, 9)), "C": ("ACCRUSHINGMOD", range(-8, 9))}
MEIO = -30  # o que se soma ao numero lido, para nunca ser 0 (0 = o roteiro nao leu)
NU = "sem item"


def ca(d):
    """[(quanto, tipo)] do efeito 0 de vestir"""
    o, i, n = struct.unpack_from("<IHH", d, 0x6A)
    return [(e["p1"], e["p2"]) for e in ler_efeitos(d, o + 0x30 * i, n) if e["op"] == 0]


def casos(l):
    """os do Norte e as copias do mundo com o mesmo nome"""
    nome = lambda d: struct.unpack_from("<i", d, 12)[0]  # noqa: E731
    certos = {nome(l.ler(n, "itm")) for n in NORTE}
    return [NU, *NORTE, *sorted(n for n in l.nomes("itm") if n.startswith("uvj") and len(d := l.ler(n, "itm")) > 0x71 and nome(d) in certos)]


def roteiro():
    return "".join(f"""IF
  !Global("UVN{g}XX","GLOBAL",{x - MEIO})
  CheckStat(Myself,{x},{stat})
THEN
  RESPONSE #100
    SetGlobal("UVN{g}XX","GLOBAL",{x - MEIO})
    Continue()
END
""" for g, (stat, valores) in STATS.items() for x in valores)


def fases(E, cria):
    n = len(cria)
    junto = lambda xs: [(100, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, n, 12)]  # noqa: E731
    le = lambda k: [(300, "".join(f"uvLog('le{g} {k} '" + "".join(f"..Infinity_GetScriptVarInt('UVN{g}{i:02}')..' '" for i in range(n)) + "..'.') ")) for g in STATS]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    return [*antes, *junto([f'ActionOverride("uvza{i:02}",SelectWeaponAbility(SLOT_WEAPON0,0))' for i in range(n)]), (12000, "uvLog('armados')"), *le(0), (6000, "uvLog('gente')"), *le(1), fim]


def leituras(linhas, n):
    """{letra: [valor de cada um; None = nao leu ou mudou de uma leitura para a outra]}"""
    out = {}
    for g in STATS:
        v = [x.split()[2:] for x in linhas if x.startswith(f"le{g} ")]
        v = [[int(float(y)) for y in x if y != "."] for x in v]
        if len(v) == 2 and all(len(x) == n for x in v):
            out[g] = [a + MEIO if a and a == b else None for a, b in zip(*v)]
    return out


def julgar(nomes, itens, antes, depois):
    """(linhas, faltas, erros); itens = {nome: (efeitos de CA da copia, consertados)}; antes e depois = {letra: [valores]}, com o heroi sem item no lugar 0"""
    out, falta, erro = [], 0, 0
    nu = {g: antes.get(g, [None])[0] for g in STATS}
    if None in nu.values() or nu != {g: depois.get(g, [None])[0] for g in STATS}:
        return ["SEM MEDIDA: o heroi sem item nao foi lido igual nas duas partidas"], 1, 0
    for i, n in enumerate(nomes[1:], 1):
        velho, novo = itens[n]
        a, z = ({g: x[g][i] for g in STATS} for x in (antes, depois))
        if None in (*a.values(), *z.values()):
            falta += 1
            out.append(f"SEM MEDIDA {n}: antes {a}, depois {z}")
            continue
        base = [q for q, tipo in novo if tipo == 16]
        geral = sum(q for q, tipo in novo if tipo == 0)
        quer = min(nu["A"], *base) - geral if base else nu["A"] - geral
        so_um = {g: sum(q for q, tipo in novo if tipo & bit) for g, bit in (("C", 1), ("M", 2))}  # o que continua valendo so contra um golpe
        era = min([nu["A"], *(q for q, tipo in velho if tipo == 16)]) - sum(q for q, tipo in velho if tipo == 0)
        bom = novo != velho and a["A"] == era and z["A"] == quer != era and all(abs(z[g] - nu[g]) == abs(so_um[g]) for g in "CM")
        erro += not bom
        out.append(f"{'certo     ' if bom else 'DIFERENTE '} {n}: CA {a['A']} -> {z['A']} (sem item {nu['A']}, certo {quer}); contra projetil {a['M'] - nu['M']:+} -> {z['M'] - nu['M']:+}, contra pancada {a['C'] - nu['C']:+} -> {z['C'] - nu['C']:+}; efeito {velho} -> {novo}")
    return out, falta, erro


def pessoas(d, l, nomes, bcs):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, n in enumerate(nomes):
        itens = []
        if n != NU:
            tipo, = struct.unpack_from("<H", l.ler(n, "itm"), 0x1C)
            itens = [(LUGAR.get(tipo, d.pt.ARMA1), n.upper())] + ([(13, TIRO[tipo])] if tipo in TIRO else [])
        # guerreiro nivel 13, Forca 18, Destreza 10
        f = bytearray(d.pt.bicho(molde, f"uvza{i:02}", [], ficha={**d.FICHA, 0x234: 13, 0x238: 18, 0x239: 0, 0x23C: 10, 0x272: 1, 0x273: 2}, itens=itens))
        f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
        b = bcs
        for g in STATS:
            b = b.replace(f"UVN{g}XX".encode(), f"UVN{g}{i:02}".encode())
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvna{i:02}.bcs": b}
        x, y = m.LUGARES[i % len(m.LUGARES)]
        cria.append((f"uvza{i:02}", (x, y + 40 * (i // len(m.LUGARES)))))
    return arq, cria


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    l, over = Leitor(a.copia), a.copia / "override"
    nomes = casos(l)
    itens = [f"{n}.itm" for n in nomes[1:]]
    velhos = {x: l.ler(x[:-4], "itm") for x in itens}
    # o rascunho do conserto instala em en_US; o texto do jogo e o pt_BR
    novos = consertados(a.copia, itens)
    a.destino.mkdir(parents=True, exist_ok=True)
    if not a.so_comparar:
        import provar_talentos_dados as d
        gente, cria = pessoas(d, d.mm.gm.Leitor(a.copia), nomes, d.compilar(a.copia, roteiro))
        for cena, poe in (("antes", {}), ("depois", novos)):
            base = a.destino / f"base-{cena}"
            t.por_base(d, base)
            arq = gente | poe
            existe = {z.name.lower(): z for z in over.iterdir()}
            guarda = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
            try:
                for n, z in arq.items():
                    existe.get(n, over / n).write_bytes(z)
                linhas = d.p.rodar(a.copia, a.destino, {cena: fases(d.E, cria)}, {cena: "log:UVREF.gente foto:gente log:UVREF.fim"}, base=base, juntos=1)[cena]
            finally:
                for z, b in guarda.items():
                    z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
            (a.destino / cena).mkdir(exist_ok=True)
            (a.destino / cena / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
    lidas = [leituras(p.read_text(encoding="utf-8").splitlines() if (p := a.destino / c / "linhas.txt").is_file() else [], len(nomes)) for c in ("antes", "depois")]
    linhas, falta, erro = julgar(nomes, {n: (ca(velhos[f"{n}.itm"]), ca(novos[f"{n}.itm"])) for n in nomes[1:]}, *lidas)
    print(*linhas, sep="\n")
    print(f"{len(nomes) - 1} itens: {falta} sem medida, {erro} diferentes")
    return 2 if falta else 1 if erro else 0


def consertados(copia, itens):
    """{arquivo: bytes} depois do .tph, num rascunho com a lingua pt_BR"""
    import tempfile
    import shutil
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as p:
        p = Path(p)
        (p / "override").mkdir()
        (p / "lang/en_US").mkdir(parents=True)
        shutil.copy(copia / "chitin.key", p)
        shutil.copy(copia / "lang/pt_BR/dialog.tlk", p / "lang/en_US")
        (p / "data").symlink_to((copia / "data").resolve())
        l = Leitor(copia)
        for n in itens:
            (p / "override" / n).write_bytes(l.ler(n[:-4], "itm"))
        return {n: x[0] for n, x in rc.consertar(p, TPH, (), outros=itens).items()}


if __name__ == "__main__":
    sys.exit(main())
