#!/usr/bin/env python3
"""provar_barreiras.py - P336, componente 2290, em partida: a Barreira Elemental e a Menor contra fogo e frio, comuns e magicos, sozinhas, com Resistir ao Fogo/Frio e com a gemea.

Cada bicho leva 100 de dano de um tipo, com 150 de 400 de vida; a perda e lida no save. A magia e a instalada, na forma do nivel 20 (o motor aplica a do nivel 1, que venceria no meio da prova).
Controles: sem magia nenhuma (perde 100) e a Barreira SEM o conserto ("velha": 84, 85 e a trava da gemea tirados do arquivo), que tem de deixar o fogo magico passar inteiro.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_barreiras.py COPIA DESTINO [--so-comparar]     ~2 min; COPIA ja com o 2290
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, NIVEL, RESISTIR = q.E, 20, "sppr210"
TIPOS = {"fogo": 1, "frio": 1, "fogo magico": 1, "frio magico": 1, "acido": 0, "eletricidade": 0}  # 1 = a Menor tambem protege
VALE = {**c.BARREIRAS, RESISTIR: 50}
VELHA = {"uvbvel1": "sppr223", "uvbvel2": "sppr749"}
JUNTAS = ((), ("sppr223",), ("spwi232",), ("sppr749",), ("spwi731",), (RESISTIR,), (RESISTIR, "sppr223"), ("spwi232", RESISTIR), (RESISTIR, "sppr749"),
          ("sppr223", "spwi232"), ("spwi232", "sppr223"), ("sppr749", "spwi731"), ("spwi731", "sppr749"), ("uvbvel1",), ("uvbvel2",))


def do_nivel(d, nivel=NIVEL):
    """a magia com a forma desse nivel no lugar da primeira"""
    b, o = bytearray(d), struct.unpack_from("<I", d, 0x64)[0]
    k = [struct.unpack_from("<H", d, o + 40 * h + 0x10)[0] for h in range(struct.unpack_from("<H", d, 0x68)[0])]
    h = max(i for i, n in enumerate(k) if n <= nivel)
    b[o:o + 40] = d[o + 40 * h:o + 40 * h + 40]
    struct.pack_into("<H", b, o + 0x10, 1)
    return bytes(b)


def sem_conserto(d, gemea):
    """84, 85 e o 321 da gemea viram o 321 de uma magia que nao existe: nao fazem nada"""
    b, (o, n, f) = bytearray(d), struct.unpack_from("<IHI", d, 0x64)
    for z in range(f, len(b), 48):
        if c.op(b[z:z + 2]) in (84, 85) or c.tiradas([bytes(b[z:z + 48])]) == [gemea]:
            struct.pack_into("<H", b, z, 321)
            b[z + 20:z + 28] = b"uvnada\0\0"
    return bytes(b)


def espera(tipo, juntas):
    """a resistencia pela regra: soma tudo; a gemea lancada depois tira a de antes; a velha nao cobre o magico"""
    vivas = [m for i, m in enumerate(juntas) if c.GEMEA.get(m) not in juntas[i + 1:]]
    tot = 0
    for m in vivas:
        nome = VELHA.get(m, m)
        cobre = TIPOS[tipo] or VALE[nome] == 75
        tot += VALE[nome] * (cobre and not (m in VELHA and "magico" in tipo))
    return min(q.TETO, tot)


def montar(l, molde):
    arq = {f"{m}.spl": do_nivel(l.ler(m, "spl")) for m in VALE}
    arq |= {f"{v}.spl": do_nivel(sem_conserto(l.ler(m, "spl"), c.GEMEA[m])) for v, m in VELHA.items()}
    gente = []
    for i, tipo in enumerate(TIPOS):
        arq[f"uvbdan{i}.spl"] = q.magia([(12, q.GOLPE, q.DANO[tipo][1] << 16, 1, 0, 0)])
        for j in JUNTAS:
            nome = f"uvb{len(gente):03}"
            arq[nome + ".cre"] = q.bicho(molde, nome)
            gente.append((nome, tipo, j, f"uvbdan{i}", espera(tipo, j)))
    return arq, gente


def fases(gente):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    out = [(800, "uvLog('comeca')")] + junto([E(f'ActionOverride(Player1,CreateCreature("{g[0]}",[{900 + 40 * (i % 14)}.{520 + 40 * (i // 14)}],0))') for i, g in enumerate(gente)], 250)
    out += [(2500, "uvLog('criados')")]
    for k in range(max(map(len, JUNTAS))):
        out += junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[2][k]}",Myself))') for g in gente if len(g[2]) > k], 250) + [(2500, f"uvLog('volta {k}')")]
    salva = (3000, E("SaveGame(1)"))
    out += [(500, "uvLog('protegidos')"), salva] + junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[3]}",Myself))') for g in gente], 150)
    return out + [(3500, "uvLog('lancado')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(g, antes, depois):
    nome, tipo, juntas, _, conta = g
    diz = f"{tipo} [{' + '.join(juntas) or 'nada'}]"
    if nome not in antes or nome not in depois:
        return None, f"{diz}: nao estava nos dois saves"
    if juntas and not q.protecao(depois[nome], juntas[-1].upper()):
        return None, f"{diz}: {juntas[-1]} nao entrou ou venceu"
    perda = struct.unpack_from("<h", antes[nome], 0x24)[0] - struct.unpack_from("<h", depois[nome], 0x24)[0]
    return perda == q.GOLPE - q.GOLPE * conta // 100, f"{diz}: perdeu {perda}; a regra ({conta}%) da {q.GOLPE - q.GOLPE * conta // 100}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    l = Leitor(a.copia)
    if fs := c.faltas(a.copia):
        print(f"a copia nao tem o 2290: {fs[0]}")
        return 2
    arq, gente = montar(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
    if not a.so_comparar:
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        ha = {x.name.lower(): x.name for x in over.iterdir()}  # SPPR223.SPL: gravar sppr223.spl ao lado deixa o jogo com o velho (29/12)
        arq = {ha.get(n, n): b for n, b in arq.items()}
        era = {n: (over / n).read_bytes() if n in ha.values() else None for n in arq}
        if ruim := [n for n, b in era.items() if b is not None and re.match("uvb", n)]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for y in q.p.rodar(a.copia, a.destino, {"bar": fases(gente)}, {"bar": "log:UVREF.protegidos foto:antes log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=base, juntos=1)["bar"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n, b in era.items():
                (over / n).unlink(missing_ok=True) if b is None else (over / n).write_bytes(b)
    ss = q.dos_saves(a.destino / "bar")
    if len(ss) != 2:
        print(f"SEM PROVA: {len(ss)} saves de 2")
        return 2
    fim = [julgar(g, *ss) for g in gente]
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
