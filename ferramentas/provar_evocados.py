#!/usr/bin/env python3
"""provar_evocados.py - P270, numa COPIA: o limite de criaturas evocadas do SUMMLIMT.2DA instalado vale em jogo?

  python3 provar_evocados.py COPIA DESTINO [--so-comparar]     ~2 min

Lido no executavel (26/12; CGameEffectSummon e CGameEffectRandomSummon ::ApplyEffect, CInfGame::GetNumSummoned e GetNumSummonedDiva): conta os aliados com genero SUMMONED ou
SUMMONED_DEMON e recusa quando a conta chega ao NORMAL da tabela. Deva e planetario contam a parte, no CELESTIAL, mas tambem sao recusados com o NORMAL cheio: por isso vem primeiro.
So vale quando quem evoca e da equipe, ou imagem dela: inimigo nao tem limite.
A prova: seis da equipe e oito inimigos brigando, ninguem morre; a equipe evoca dois celestiais e quatro comuns alem do limite, um por vez; depois um inimigo evoca oito comuns.
O save diz quantos ficaram. Os quadros se contam antes e depois, na mesma partida. "Congelou" = um quadro parado por mais de 2 s.
Saida 0 = a conta bateu; 1 = nao bateu; 2 = sem prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_encontros as e  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

AREA, MODELO, INIMIGOS, A_MAIS, DO_INIMIGO, PAROU = "UVEV01", "bg2900", 8, 4, 8, 2000
JANELA = """
uvJn, uvJt, uvJm, uvJu = 0, nil, 0, nil
local relogio = uvTick
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvJu then uvJn = uvJn + 1 if t - uvJu > uvJm then uvJm = t - uvJu end end
  uvJu = t
  return relogio()
end
function uvAbre() uvJn, uvJm, uvJt = 0, 0, Infinity_GetClockTicks() end
function uvFecha(nome) uvLog('janela ' .. nome .. ' quadros ' .. uvJn .. ' ms ' .. (Infinity_GetClockTicks() - uvJt) .. ' maior ' .. uvJm) end
"""


def limites(texto):
    """(NORMAL, CELESTIAL) do SUMMLIMT.2DA"""
    t = {x[0].upper(): int(x[1]) for x in map(str.split, texto.splitlines()[3:]) if len(x) == 2}
    return t["NORMAL"], t["CELESTIAL"]


def imortal(ficha, nome):
    """a mesma ficha com 500 de vida que nao passa de 1 para baixo, e nome de roteiro para achar no save"""
    f = bytearray(ficha)
    f[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    struct.pack_into("<HH", f, 0x24, 500, 500)
    ef = e.ef.permanente(e.ef.VIDA_MINIMA, 1, 0)
    f[0x33] = 1  # efeitos no formato de 264 bytes, o do EFF v2
    struct.pack_into("<II", f, 0x2C4, len(f), 1)
    return bytes(f) + ef


def arquivos(m, eu):
    """{nome: conteudo} do que a prova poe na copia"""
    a = bytearray(m.ler(MODELO, "are"))
    struct.pack_into("<H", a, 0x58, 0)  # sem moradores
    struct.pack_into("<I", a, 0x64, 0)  # sem pontos de surgimento
    a[0x94:0x9C] = bytes(8)  # sem roteiro
    magia, efeito = m.ler("sppr602", "spl"), bytearray(m.ler("spande01", "eff"))
    if magia.lower().count(b"spanim3\0") != 1 or struct.unpack_from("<I", efeito, 0x10)[0] != 67:
        sys.exit("a magia ou o efeito de molde mudou: conferir sppr602.spl e spande01.eff")
    onde = magia.lower().index(b"spanim3\0")
    hostil = bytearray(e.pessoa(eu, 5, "UVINI"))
    hostil[0x270], hostil[0x248:0x250] = 255, b"WTASIGHT"
    novos = {f"{AREA.lower()}.are": bytes(a), "uvskel.cre": imortal(m.ler("skelsu01", "cre"), "UVSKEL"), "devagood.cre": imortal(m.ler("devagood", "cre"), "UVDEVA")}
    for x, c in ((b"UVEVOC", b"UVSKEL\0\0"), (b"UVEVOD", b"DEVAGOOD")):  # o motor reconhece o celestial pelo nome do arquivo
        novos[x.decode().lower() + ".spl"] = magia[:onde] + x + b"\0\0" + magia[onde + 8:]
        novos[x.decode().lower() + ".eff"] = bytes(efeito[:0x30]) + c + bytes(efeito[0x38:])
    for i in range(INIMIGOS):
        h = bytearray(hostil)
        h[0x280:0x2A0] = f"UVINI{i}".encode().ljust(32, b"\0")
        novos[f"uvini{i}.cre"] = bytes(h)
    for ext, fim in (("bmp", "sr"), ("bmp", "lm"), ("bmp", "ht"), ("mos", "")):
        if arte := m.ler(MODELO + fim, ext):
            novos[f"{AREA.lower()}{fim}.{ext}"] = arte
    return novos


def fases(lim):
    evoca = lambda q, x="UVEVOC": p.r.eval_(f'ActionOverride({q},ApplySpellRES("{x}",{q}))')  # noqa: E731
    fs = [(3000, "uvA('ClearActions(Player1)')"), (9000, f"game:SelectAll() uvC:MoveToArea('{AREA}')")]
    fs += [(250, f"C:CreateCreature('UVINI{i}')") for i in range(INIMIGOS)]
    fs += [(4000, "uvLog('briga')"), (6000, "uvAbre()"), (500, "uvFecha('antes')")]
    fs += [(250, evoca("Player1", "UVEVOD"))] * (lim[1] + 1) + [(250, evoca("Player1"))] * (lim[0] + A_MAIS)
    fs += [(4000, "uvLog('evocou')"), (6000, "uvAbre()"), (500, "uvFecha('depois')")]
    fs += [(250, evoca('"UVINI0"'))] * DO_INIMIGO
    fs += [(4000, "uvLog('inimigo evocou')"), (5000, p.r.eval_("SaveGame(1)")), (500, "uvLog('fim')")]
    return [(ms, pe.SOLTA + x) for ms, x in fs]


def contar(save):
    """(comuns da equipe, celestiais da equipe, comuns do inimigo) no save"""
    a = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())[f"{AREA}.ARE"]
    o, n = struct.unpack_from("<IH", a, 0x54)
    quem = []
    for i in range(n):
        co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
        if ct:
            quem.append((e.res(a[co + 0x280:co + 0x2A0]).upper(), a[co + 0x270] < 200))
    return quem.count(("UVSKEL", True)), quem.count(("UVDEVA", True)), quem.count(("UVSKEL", False))


def janelas(log):
    """{nome: (quadros por segundo, maior intervalo em ms)}"""
    return {n: (round(int(q) * 1000 / int(ms), 1), int(x)) for n, q, ms, x in re.findall(r"UVREF janela (\w+) quadros (\d+) ms (\d+) maior (\d+)", log)}


def julgar(lim, conta, js):
    """(codigo, linha)"""
    if conta is None or set(js) != {"antes", "depois"}:
        return 2, "SEM PROVA"
    (qa, ma), (qd, md) = js["antes"], js["depois"]
    ruim = conta != (*lim, DO_INIMIGO)
    return int(ruim), (f"limite {lim[0]} e {lim[1]}: ficaram {conta[0]} comuns (de {lim[0] + A_MAIS} evocados) e {conta[1]} celestial (de {lim[1] + 1}) da equipe, e {conta[2]} do inimigo (de {DO_INIMIGO})\n"
                       f"quadros por segundo {qa} -> {qd}, maior parada {ma} -> {md} ms{' | CONGELOU' if md > PAROU else ''}\n{'ERRADO' if ruim else 'certo'}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    m, over, nome = Leitor(o.copia), o.copia / "override", "limite"
    lim = limites(m.ler("summlimt", "2da").decode("latin1"))
    if not o.so_comparar:
        base = o.destino / "partida" / nome
        e.partida(can.BASE, base, 6, 5)
        ja = {x.name.lower(): x for x in over.iterdir()}
        onde = {ja.get(n, over / n): c for n, c in arquivos(m, can.equipe(can.BASE)[1]).items()}
        antes = {x: x.read_bytes() for x in onde if x.exists()}
        try:
            for x, c in onde.items():
                p.troca(x, c)
            r = p.rodar(o.copia, o.destino, {nome: fases(lim)}, {nome: "log:UVREF.briga foto:briga log:UVREF.evocou " + "log:UVREF.janela.depois " * 2 + "foto:evocados log:UVREF.fim saves:s,1 foto:fim"},
                        base=base, ganchos=p.CAPITULO, extra=JANELA, juntos=1, prazo=600)
        finally:
            for x in onde:
                p.troca(x, antes[x]) if x in antes else x.unlink(missing_ok=True)
        print(*(x for x in r[nome] if re.match("ERRO|fim|nao veio|estava em pausa", x)), sep="\n")
    arq = o.destino / nome / "jogo.log"
    s = pe.novo_em(o.destino / nome / "s", None) if (o.destino / nome / "s").is_dir() else None
    cod, linha = julgar(lim, contar(s) if s else None, janelas(arq.read_text(errors="replace")) if arq.is_file() else {})
    print(linha)
    return cod


if __name__ == "__main__":
    sys.exit(main())
