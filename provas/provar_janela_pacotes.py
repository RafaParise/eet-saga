#!/usr/bin/env python3
"""provar_janela_pacotes.py - P104, numa COPIA: os 16 corpos na janela de aparencia, escolhidos por ela, e o escolhido gravado no save (pc-linux, 26/12/2026)

montar     gera a janela da EET com os 16 a mais, numa pasta SO MINHA (JANELA): a ~/Jogos/_mod-univo_aparencia e da EET. ~1 min, so le o jogo
jogar      poe no override da copia, so durante a partida, o que mudou; abre a janela no jogo, fotografa cada um dos 16, aceita o ultimo e grava. O override volta como estava.
Uso: python3 provar_janela_pacotes.py montar COPIA | ~/.cache/eet-vaga.sh python3 provar_janela_pacotes.py jogar COPIA DESTINO [--instalado] [--so-comparar]
Saida 0 = os 16 na lista, com figura, e o corpo escolhido no save; 1 = nao; 2 = falta prova. OLHAR janela.png.
"""
import re
import struct
import sys
from pathlib import Path

from PIL import Image

import pacotes_modelos as pm

g = pm.g
JANELA = Path.home() / "Jogos/_corpos-pacotes/janela/univo_aparencia"
QUAL = 13  # o que fica escolhido no fim: o barbaro


def montar(jogo):
    velho, g.MOD = g.modelos, JANELA

    def modelos(f):
        r = velho(f)
        pm.acrescentar(f, *r)
        return r
    g.modelos = modelos
    lista, inis, bams = g.montar(jogo)
    print(len(lista), "modelos,", len(inis), "fichas,", len(bams), "animacoes")


def muda(copia):
    """{arquivo do override: bytes} do que esta diferente da copia"""
    le = g.K(copia)
    le.pega("ANIMATE", 0x3F0)
    out = {}
    for pasta in sorted((JANELA / "dados").iterdir()):
        for p in pasta.iterdir() if pasta.name.startswith(("bam", "solto")) else ():
            n = p.name.upper()
            if n.startswith(("UVF", "UVAM", "M_UVAPAD", "Y")) or n[:4] in {f"{x:04X}" for x in range(pm.NUMERO, pm.NUMERO + 16)}:
                b = p.read_bytes()
                if n not in le.ov or le.ov[n].read_bytes() != b:
                    out[n] = b
    return out


def fases(quantos):
    prim = quantos - 15
    out = [(1500, "uvLog('comeca')"), (2500, "Infinity_PushMenu('CHARACTER_COLOR',0,0)"), (1000, "uvTodas = true uvAparFiltra() uvLog('lista ' .. #uvModelos .. ' ' .. #uvVistos)")]
    for i in [*range(16), QUAL]:
        out += [(900, f"for l, m in ipairs(uvVistos) do if m == {prim + i} then uvLinha = l uvAparModelo(l) end end"), (900, f"uvLog('m{i:02d}. ' .. uvModelos[{prim + i}].id .. ' ' .. uvAparNome())")]
    return out + [(1500, "uvAparPronto() Infinity_PopMenu('CHARACTER_COLOR')"), (8000, "uvLog('pronto')"), (4000, pm_salva()), (500, "uvLog('gravou.')"), (5000, "uvLog('fim')")]


def pm_salva():
    import provar_saidas as q
    return q.E("SaveGame(1)")


def passos():
    return "log:UVREF.comeca " + " ".join(f"log:UVREF.m{i:02d}[.] foto:m{i:02d}" for i in range(16)) + " log:UVREF.pronto foto:jogo log:UVREF.gravou[.] saves:fim,0 log:UVREF.fim"


def corpo(pasta):
    """a animacao do protagonista no save; None = nao ha"""
    s = max((x for x in pasta.rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime, default=None)
    if not s:
        return None
    b = s.read_bytes()
    c, = struct.unpack_from("<I", b, struct.unpack_from("<I", b, 0x20)[0] + 4)
    return struct.unpack_from("<I", b, c + 0x28)[0]


def julgar(lua, animacao):
    """(saida, linhas): lua = o M_UVAPAD.LUA montado; animacao = corpo() no fim"""
    meus = [(int(i), figs, n) for i, figs, n in re.findall(r"id = (\d+),.*?figs = \{ (.*?) \}, nome = '(.*?)'", lua) if pm.NUMERO <= int(i) < pm.NUMERO + 16]
    linhas = [f"{len(meus)} de 16 na lista"] + [f"{n}: sem figura" for _, figs, n in meus if "0" in figs.split(", ")]
    if animacao is None:
        return 2, [*linhas, "falta o save"]
    linhas.append(f"no save: 0x{animacao:04X}")
    return int(len(linhas) != 2 or len(meus) != 16 or animacao != pm.NUMERO + QUAL), linhas


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("montar", "jogar"):
        sys.exit(__doc__)
    copia = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "montar":
        return montar(copia)
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_saidas as q
    destino, lua = Path(sys.argv[3]), (JANELA / "dados/solto/M_UVAPAD.LUA").read_text(encoding="utf-8")
    if "--instalado" in sys.argv:
        lua = next(x for x in (copia / "override").iterdir() if x.name.upper() == "M_UVAPAD.LUA").read_text(encoding="utf-8")
    if "--so-comparar" not in sys.argv:
        novos = {} if "--instalado" in sys.argv else muda(copia)  # ja instalados pelo modelos_por_cima.py: mede o que esta no jogo
        antes = {n: next((p for p in (copia / "override").iterdir() if p.name.upper() == n), None) for n in novos if (copia / "override" / n).exists() or n.startswith(("M_", "UVAM"))}
        velho = {p: p.read_bytes() for p in antes.values() if p}
        try:
            for n, b in novos.items():
                (antes.get(n) or copia / "override" / n).write_bytes(b)
            for z in q.p.rodar(copia, destino, {"janela": fases(len(re.findall(r"\{ id = ", lua)))}, {"janela": passos()}, base={"janela": q.p.BASE}, juntos=1, extra=q.TELA).values():
                print(*(y[:200] for y in z if "ERRO" in y or y.startswith(("nao", "lista", "m0", "m1"))), sep="\n")
        finally:
            for n in novos:
                if not antes.get(n):
                    (copia / "override" / n).unlink(missing_ok=True)
            for p, b in velho.items():
                p.write_bytes(b)
        fs = [destino / "janela" / f"m{i:02d}.png" for i in range(16)]
        if all(f.exists() for f in fs):
            im = Image.new("RGB", (4 * 640, 4 * 360))
            for i, f in enumerate(fs):
                im.paste(Image.open(f).convert("RGB").resize((640, 360)), (640 * (i % 4), 360 * (i // 4)))
            im.save(destino / "janela.png")
    saida, linhas = julgar(lua, corpo(destino / "janela" / "fim"))
    print(*linhas, {0: "certo", 1: "ERRADO", 2: "SEM PROVA"}[saida], sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
