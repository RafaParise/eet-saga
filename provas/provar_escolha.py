#!/usr/bin/env python3
"""provar_escolha.py - P89 e P90, numa COPIA: o talento e a pericia gravados na PESSOA sobrevivem a gravar, carregar, exportar e importar? (univo-core, 25/12/2026)

O protagonista recebe quatro marcas, por magia:
  UVE1  talento: efeito 187 permanente com o campo especial em 1 (o desenho escolhido), por um .eff chamado pela magia (177)
  UVE0  controle: o mesmo com o especial em 0 (grava a variavel e some da lista). Visto em 25/12: TAMBEM viaja na exportacao
  UVEP  pericia que muda: vale 3 e depois 5; a magia do 5 tira a do 3 (321) e leva um 187 comum, para agora, e um permanente, para a viagem
  UVEN  controle: nunca gravada
Um bloco posto no BALDUR.BCS da copia le as variaveis do Player1 (NextTriggerObject) e escreve o espelho em globais, como a janela vai ler.
  grava    poe as marcas, EXPORTA ANTES de gravar, grava, volta ao menu, comeca o BG1 com o exportado e grava de novo
  carrega  abre o save do caso anterior com o espelho zerado: o roteiro o refaz?
Uso: python3 provar_escolha.py COPIA DESTINO [--casos grava,carrega] [--so-comparar]      ~3 min
Saida 0 = como o desenho espera; 1 = o motor fez outra coisa; 2 = falta prova.
"""
import argparse
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import guarda_data as md
import provar_talentos as pt

p, v, mm, r, E, pr = pt.p, pt.v, pt.mm, pt.r, pt.E, pt.pr
f = p.f
VARS = {"UVE1": "UVMA", "UVE0": "UVMB", "UVEP": "UVMC", "UVEN": "UVMD"}  # variavel da pessoa: espelho
QUER = {"grava": {"UVMA": 1, "UVMB": 1, "UVMC": 5, "UVMD": 0}, "importa": {"UVMA": 1, "UVMB": 1, "UVMC": 5, "UVMD": 0}, "carrega": {"UVMA": 1, "UVMB": 1, "UVMC": 5, "UVMD": 0}}


def bloco(var, espelho, valor):
    return f"""IF
  NextTriggerObject(Player1)
  Global("{var}","LOCALS",{valor})
  !Global("{espelho}","GLOBAL",{valor})
THEN
  RESPONSE #100
    SetGlobal("{espelho}","GLOBAL",{valor})
    Continue()
END
"""


ROTEIRO = "".join(bloco(a, b, n) for a, b in VARS.items() for n in ((3, 5) if a == "UVEP" else (1,)))


def compilar(copia):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        (Path(pasta) / "uvesc.baf").write_text(ROTEIRO)
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--out", pasta, f"{pasta}/uvesc.baf"], cwd=copia, capture_output=True, text=True, timeout=50)
        feito = Path(pasta) / "uvesc.bcs"
        if not feito.is_file():
            sys.exit("o espelho nao compilou:\n" + s.stdout[-600:])
        return feito.read_bytes()


def na_frente(bcs, nosso):
    """os blocos nossos antes dos do jogo: 'SC' na primeira linha e na ultima"""
    miolo = nosso[nosso.index(b"\n") + 1:nosso.rstrip().rindex(b"SC")]
    i = bcs.index(b"\n") + 1
    return bcs[:i] + miolo + bcs[i:]


def magia(*efs):
    """efs: (op, p1, p2, modo, recurso, especial, variavel)"""
    corpo = b""
    for op, p1, p2, modo, rec, esp in efs:
        corpo += struct.pack("<HBBiiBBIBB8sIIiii", op, 2, 0, p1, p2, modo, 2, 0, 100, 0, rec.encode(), 0, 0, 0, 0, esp)
    b = bytearray(pr.magia([(142, 0, 31, 9, 0, 0)]))
    h, _, o = struct.unpack_from("<IHI", b, 0x64)
    struct.pack_into("<H", b, h + 0x1E, len(efs))
    return bytes(b[:o]) + corpo


def eff_var(nome, valor, especial):
    """um .eff com o 187. O nome da variavel mora num campo de 32 letras que so o .eff tem: no efeito curto, dentro da magia, ela sai SEM nome e nada fica (visto em jogo e lido no executavel)"""
    b = bytearray(pt.eff(187, valor, 0, 9 if especial else 1, 0, 2))
    struct.pack_into("<i", b, 0x48, especial)
    b[0xA8:0xC8] = nome.encode().ljust(32, b"\0")
    return bytes(b)


def chama(eff, fica):
    return 177, 0, 2, 9 if fica else 1, eff, 0


EFFS = {"uve1f.eff": eff_var("UVE1", 1, 1), "uve0a.eff": eff_var("UVE0", 1, 0), "uvep3a.eff": eff_var("UVEP", 3, 0), "uvep3f.eff": eff_var("UVEP", 3, 1),
        "uvep5a.eff": eff_var("UVEP", 5, 0), "uvep5f.eff": eff_var("UVEP", 5, 1)}
MAGIAS = {"uvescs1.spl": magia(chama("UVE1F", 1)), "uvescs0.spl": magia(chama("UVE0A", 0)), "uvescp3.spl": magia(chama("UVEP3A", 0), chama("UVEP3F", 1)),
          "uvescp5.spl": magia((321, 0, 0, 1, "UVESCP3", 0), chama("UVEP5A", 0), chama("UVEP5F", 1)), **EFFS}
PASSOS = {"grava": f"log:UVREF.postos espera:4 {f.FICHA} clique:CHARACTER/EXPORT_BUTTON espera:2 foto:exportar clique:CHARACTER_EXPORT/DONE_BUTTON espera:2 foto:exportou tecla:Escape espera:1.5 "
                   f"log:UVREF.salvo[.] saves:s0,0 {f.OPCOES} espera:2 clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 espera:5 {f.campanha('bg1')} {f.CRIAR} foto:lista heroi:1 {f.APARENCIA} "
                   f"{f.JOGAR} espera:12 foto:importado {f.FICHA} foto:ficha tecla:Escape espera:4 tecla:q espera:6 foto:gravou saves:s1,0",
          "carrega": "log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}


def fases(caso):
    cala = "uvEntra = function() return '' end"  # de volta ao menu, o gancho da prova apertaria Carregar sozinho
    if caso == "grava":
        # um ajudante aplica: na abertura o protagonista esta na cena e nao executa acao nenhuma (25/12: nada pegou)
        poe = [(600, E('ActionOverride(Player1,CreateCreature("uvescaj",[-1.-1],0))')), (2500, "uvLog('ajudante')")]
        poe += [(1200, E(f'ActionOverride("uvescaj",ApplySpellRES("{n}",Player1))')) for n in ("UVESCS1", "UVESCS0", "UVESCP3", "UVESCP5")]
        return [(1500, "uvLog('comeca')"), *poe, (3000, "uvLog('postos')"), (26000, E("SaveGame(1)")), (1500, "uvLog('salvo.')"), (300, cala)]
    zera = " ".join(E(f'SetGlobal("{m}","GLOBAL",0)') for m in VARS.values())
    return [(1500, zera), (6000, "uvLog('esperou')"), (300, E("SaveGame(1)")), (1500, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def globais(gam):
    o, n = struct.unpack_from("<II", gam, 0x38)
    return {v.c.txt(gam[z:z + 32]).upper(): struct.unpack_from("<i", gam, z + 0x28)[0] for z in range(o, o + 84 * n, 84)}


def do_heroi(gam):
    """(nome, [(modo, valor, especial, variavel)] dos efeitos 187 na ficha)"""
    o, = struct.unpack_from("<I", gam, 0x20)
    c, t = struct.unpack_from("<II", gam, o + 4)
    cre = gam[c:c + t]
    eo, en = struct.unpack_from("<II", cre, 0x2C4)
    es = [(struct.unpack_from("<I", cre, z + 0x1C)[0], struct.unpack_from("<i", cre, z + 0x14)[0], struct.unpack_from("<i", cre, z + 0x40)[0], v.c.txt(cre[z + 0x28:z + 0x30]) or v.c.txt(cre[z + 0xA0:z + 0xC0]))
          for z in range(eo, eo + 264 * en, 264) if struct.unpack_from("<I", cre, z + 8)[0] == 187]
    return v.c.txt(gam[o + 0xC0:o + 0xE0]), es


def ultimo(pasta, menos=()):
    gs = [x.read_bytes() for x in Path(pasta).glob("*/*") if x.name.lower() == "baldur.gam"]
    gs = [g for g in gs if g not in menos]
    return max(gs, key=lambda g: struct.unpack_from("<I", g, 8)[0]) if gs else None


def com_marca(pasta):
    """a pasta do save em que o heroi ja tem a escolha: a mais nova pode ser o "Prologue Start", de antes das marcas"""
    return next((x for x in sorted(Path(pasta).glob("0*")) for g in x.iterdir() if g.name.lower() == "baldur.gam" and any(e[3].upper() == "UVE1" for e in do_heroi(g.read_bytes())[1])), None)


def julgar(destino, casos):
    for caso, pasta in (("grava", "grava/s0"), ("importa", "grava/s1"), ("carrega", "carrega/s0")):
        if caso.replace("importa", "grava") not in casos:
            continue
        velhos = [x.read_bytes() for x in (destino / "grava/s0").glob("*/*") if x.name.lower() == "baldur.gam"] if caso == "importa" else []
        g = ultimo(destino / pasta, velhos)
        if g is None:
            yield None, f"{caso}: sem save"
            continue
        nome, es = do_heroi(g)
        gl = globais(g)
        for a, b in VARS.items():
            tem = gl.get(b, 0)
            yield tem == QUER[caso][b], f"{caso}: {a} lida pelo roteiro = {tem}, esperado {QUER[caso][b]}"
        print(f"  {caso}: {nome}, efeitos 187 na ficha (modo, valor, especial, variavel): {[e for e in es if e[3].upper().startswith('UVE')]}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="grava,carrega")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    casos = o.casos.split(",")
    if set(casos) - set(PASSOS):
        ap.error(f"caso que nao existe: {o.casos}. Existem: {','.join(PASSOS)}")
    if not o.so_comparar:
        o.destino.mkdir(parents=True, exist_ok=True)
        over = o.copia / "override"
        bcs = next(x for x in over.iterdir() if x.name.lower() == "baldur.bcs")
        original = md.le(bcs)
        if b"UVMA" in original:
            sys.exit(f"{bcs} ja tem o espelho de uma prova que morreu: devolver antes")
        guarda = o.destino / "BALDUR.BCS.original"
        guarda.write_bytes(original)
        nosso = compilar(o.copia)
        try:
            bcs.write_bytes(na_frente(original, nosso))
            arq = {**MAGIAS, "uvescaj.cre": pr.bicho(mm.alvo(mm.gm.Leitor(o.copia), "a"), "uvescaj")}
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for caso in casos:
                base = p.BASE if caso == "grava" else com_marca(o.destino / "grava/s0")
                if base is None:
                    print("carrega: falta o save do caso grava")
                    continue
                for y in p.rodar(o.copia, o.destino, {caso: fases(caso)}, {caso: PASSOS[caso]}, base=base, juntos=1)[caso]:
                    if y.startswith(("ERRO", "nao")):
                        print(f"{caso}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}", flush=True)
        finally:
            md.devolve(bcs, original)
            for n in (*MAGIAS, "uvescaj.cre"):
                (over / n).unlink(missing_ok=True)
    js = list(julgar(o.destino, casos))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
