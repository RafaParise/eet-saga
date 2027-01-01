#!/usr/bin/env python3
"""medir_estados.py - P391, em partida: que estados da SPLSTATE.IDS o proprio motor poe com cada efeito, e se a marca "ja vi que e imune" chega a quem e imune.

Uso: python3 ferramentas/medir_estados.py COPIA DESTINO      ~1 min; so le a copia, e os feiticos de medir saem no fim
Escreve DESTINO/estados.json: {"motor": {efeito: [estados]}, "marca": {feitico: [estados]}}. Saida 0 = mediu; 1 = quem o 2790 consertou nao pos o estado; 2 = sem prova.
O estado se le por dentro: um feitico pergunta pelos 256 (326 com a linha SPLSTATE=n) e cada sim grava uma variavel global. O controle positivo e o 328.
Cada caso numa criatura so dele: no heroi, sozinho na equipe, o sono encerra a partida (31/12).
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import estados_certos as ec  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
# nome: (efeito, p1, p2); os de prender pedem "quem": 1, 3 = GENERAL HUMANOID
EFEITOS = {"nada": (142, 0, 0), "controle": (328, 0, 200), "berserk": (3, 0, 0), "medo": (24, 0, 0), "veneno": (25, 1, 2), "silencio": (38, 0, 0), "sono": (39, 0, 0), "atordoar": (45, 1, 3), "cegueira": (74, 0, 0), "doenca": (78, 0, 0),
           "surdez": (80, 0, 0), "preso109": (109, 1, 3), "confusao": (128, 0, 0), "santuario": (153, 0, 0), "enredar": (154, 0, 0), "teia": (157, 0, 0), "graxa": (158, 0, 0), "preso175": (175, 1, 3), "preso185": (185, 1, 3), "gas": (66, 128, 1), "berserk1": (3, 0, 1), "sono1": (39, 0, 1), "cinismo": (330, 0, 0)}
# STATS.IDS: a pergunta que o roteiro passa a fazer (CheckStatGT). Aparecem na lista com o numero 300 + estatistica
ESTATISTICAS = {58: "stat HELD", 62: "stat ENTANGLE", 63: "stat SANCTUARY", 66: "stat GREASE", 67: "stat WEB"}
# feitico, estado de imunidade: lancados em quem tem a imunidade
MARCAS = {"spwi104": "CHARM_IMMUNITY", "spwi205": "PANIC_IMMUNITY", "spwi306": "HOLD_IMMUNITY", "spwi312": "SLOW_IMMUNITY", "spwi612": "SILENCE_IMMUNITY", "spwi522": None, "spwi701": None, "spwi902": None}
DURA, ESPERA = 4, 3500
# P391, componente 2790: quem voltou a por o seu estado (docs/estados-fontes.json), um de cada familia
POSTOS = {"sppr313": ["DO_NOT_CURE_BLINDNESS"], "spin788": ["DO_NOT_TARGET_SPELLS"], "potn08": ["POTION_OF_HEALING"], "potn52": ["POTION_OF_HEALING"], "dw#ptn08": ["POTION_OF_HEALING"], "spcl238": ["FLAMING_FISTS"],
          "spin646": ["DEAD_MAGIC_AREA"], "bdgasfor": ["GASEOUS_FORM"], "#reciteb": ["DETRIMENTAL_RECITATION"], "spwi213": ["NAUSEA"], "spin957": ["NAUSEA"], "spcl101": ["BARD_SONG"], "uvqcl1": ["BLADE_SONG"]}
CASOS = [*EFEITOS, *MARCAS, *POSTOS]
NEUTRO = 128


def ef(op, p1=0, p2=0, tempo=1, dur=0, rec="", esp=0, alvo=2):
    return struct.pack("<HBBiiBBIBB8siiIiI", op, alvo, 0, p1, p2, tempo, 0, dur, 100, 0, rec.upper().encode().ljust(8, b"\0"), 0, 0, 0, 0, esp)


def feiticos(num, linha, nova):
    """{nome.spl: bytes}: a sonda, um por efeito e um por marca"""
    um = lambda *es: cl.cabeca([(1, b"".join(es))], alvo=5, alcance=1)  # noqa: E731
    out = {f"uvz{n:03d}.spl": um(ef(265, 1, 1, rec=f"UVZ{n}")) for n in [*range(256), *(300 + s for s in ESTATISTICAS)]}
    out["uvzsonda.spl"] = um(*(ef(326, n, linha, rec=f"uvz{n:03d}") for n in range(256)), *(ef(326, 0, nova + i, rec=f"uvz{300 + s:03d}") for i, s in enumerate(ESTATISTICAS)))
    for i, (op, p1, p2) in enumerate(EFEITOS.values()):
        out[f"uvze{i:02d}.spl"] = um(ef(op, p1, p2, 0, DURA, esp=int(op == 328)), ef(146, 1, 1, 4, 2, "uvzsonda"))
    for i, x in enumerate(MARCAS.values()):  # a imunidade antes, a pergunta depois
        out[f"uvzm{i:02d}.spl"] = um(*([ef(328, 0, num[x], 0, DURA, esp=1)] if x else []), ef(146, 1, 1, 4, 2 if x else 5, "uvzsonda"))
    return out


def cobaias(molde):
    out = {}
    for i in range(len(CASOS)):
        b = bytearray(q.bicho(molde, f"uvzc{i:02d}", {0x270: NEUTRO, 0x271: 1, 0x234: 1, 0x273: 2}))
        struct.pack_into("<HH", b, 0x24, 3000, 3000)
        b[0x54:0x59] = bytes([40] * 5)  # nunca passa na salvaguarda
        out[f"uvzc{i:02d}.cre"] = bytes(b)
    return out


def sem_a_prisao(d):
    """o Aprisionamento sem o 211: preso, o alvo sai do mapa e a sonda nao o alcanca"""
    b, (fo,) = bytearray(d), struct.unpack_from("<I", d, 0x6A)
    for z in range(fo, len(b) - 47, 48):
        if struct.unpack_from("<H", b, z)[0] == 211:
            struct.pack_into("<H", b, z, 142)
    return bytes(b)


EM_SI = ("spwi522", "spwi701", "spwi902", "spcl238", "bdgasfor", "spcl101", "uvqcl1")  # quem age em si mesmo: lancado pela propria cobaia, porque pelo console o "em si" pode ser o heroi


def fases(casos):
    le = lambda n: f"local t = '' for i = 0, 367 do if uvLe('UVZ' .. i) == 1 then t = t .. ' ' .. i uvA('SetGlobal(\"UVZ' .. i .. '\",\"GLOBAL\",0)') end end uvLog('estados {n}' .. t .. '.')"  # noqa: E731
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end")]
    for n in casos:
        i = CASOS.index(n)
        eu = lambda acao, i=i: E(f'ActionOverride("uvzc{i:02d}",{acao})')  # noqa: E731
        aplica = lambda r, i=i: E(f'ApplySpellRES("{r}","uvzc{i:02d}")')  # noqa: E731
        out.append((1000, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("uvzc{i:02d}",Player1,[60.40]))')))
        if n in POSTOS:
            usa = [(300, eu(f'CreateItem("{n}",1,0,0)')), (2500, eu(f'UseItem("{n}",Myself)'))] if n[:4] in ("potn", "dw#p") else [(2500, eu(f'ReallyForceSpellRES("{n}",Myself)'))] if n in EM_SI else [(1500, aplica(n))]
            out += [*usa, (1500, aplica("uvzsonda")), (500, le(n)), (300, eu("DestroySelf()"))]
            continue
        out += [(ESPERA, aplica(f"uvze{i:02d}"))] if n in EFEITOS else [(300, aplica(f"uvzm{i - len(EFEITOS):02d}")), (6000, E(f'ActionOverride("uvzc{i:02d}",ReallyForceSpellRES("{n}",Myself))')) if n in EM_SI else (ESPERA, aplica(n))]
        out += [(500, le(n)), (300, E(f'ActionOverride("uvzc{i:02d}",DestroySelf())'))]
    return [*out, (400, "uvLog('fim')")]


def ler(linhas):
    return {m[1]: [int(x) for x in m[2].split()] for x in linhas if (m := re.search(r"estados (\S+)((?: \d+)*)\.", x))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", nargs="*", default=CASOS, help="so estes casos, mais o nada e o controle")
    a = ap.parse_args(argv)
    casos = [x for x in CASOS if x in ("nada", "controle", *a.so)]
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    b = type("B", (), {"l": Leitor(a.copia)})
    num = ec.nomes(b)
    nome = {v: k for k, v in num.items()} | {300 + s: n for s, n in ESTATISTICAS.items()}
    tab = b.l.ler("splprot", "2da").decode("latin1").rstrip()
    nova = len(ec.linhas(b))
    tab += "".join(f"\n{nova + i}_UVMEDIR {s} 1 4" for i, s in enumerate(ESTATISTICAS)) + "\n"  # estatistica >= 1
    shutil.rmtree(a.destino, ignore_errors=True)
    base = a.destino / "base"
    shutil.copytree(q.p.BASE, base)
    gam = q.v.gam_de(base)
    gam.write_bytes(q.mm.forte(gam.read_bytes()))
    postos = {a.copia / "override" / n: d for n, d in feiticos(num, min(ec.linhas_do_estado(ec.linhas(b))), nova).items()} | {a.copia / "override/splprot.2da": tab.encode("latin1")}
    postos |= {a.copia / "override" / n: d for n, d in cobaias(q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")).items()}
    postos[a.copia / "override/spin788.spl"] = sem_a_prisao(b.l.ler("spin788", "spl"))
    partes = {"p1": casos[::2], "p2": casos[1::2]}
    saiu = q.p.rodar(a.copia, a.destino, {k: fases(x) for k, x in partes.items()}, {k: " ".join(f"log:UVREF.estados.{n}" for n in x) + " log:UVREF.fim" for k, x in partes.items()}, base=base, juntos=2, postos=postos)
    v = {k: x for y in saiu.values() for k, x in ler(y).items()}
    sempre = set(v.get("nada", ()))
    d = {k: [nome.get(x, str(x)) for x in xs if x not in sempre] for k, xs in v.items()}
    out = {"motor": {k: d.get(k) for k in EFEITOS if k in casos}, "marca": {k: d.get(k) for k in MARCAS if k in casos}, "posto": {k: d.get(k) for k in POSTOS if k in casos}, "ja tinha": [nome.get(x, str(x)) for x in sempre]}
    (a.destino / "estados.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for parte in ("motor", "marca", "posto"):
        for k, x in out[parte].items():
            print(f"{parte} {k}: {'SEM PROVA' if x is None else ' '.join(x) or 'nenhum'}")
    print("ja tinha:", *out["ja tinha"])
    faltou = [k for k, xs in out["posto"].items() if xs is not None and not set(POSTOS[k]) <= set(xs)]
    if faltou:
        print("SEM O ESTADO:", *faltou)
        return 1
    return 0 if None not in out["posto"].values() and out["motor"]["controle"] == [nome.get(200, "200")] and None not in out["motor"].values() else 2


if __name__ == "__main__":
    sys.exit(main())
