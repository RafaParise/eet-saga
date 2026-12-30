#!/usr/bin/env python3
"""provar_bolsa.py - P197, numa COPIA: quanto demora abrir cada tipo de bolsa e qual a maior travada com ela aberta e rolando, vazia e cheia, ANTES e DEPOIS do conserto.

A lista da janela chama ui2Loja a cada quadro, e ela monta com makeTable uma tabela do tamanho da bolsa, inserindo sempre no comeco: o custo cresce com o quadrado dos itens.
Conserto: quando a lista ja enche a tela, devolver a propria lista (e o que a interface original do jogo faz). Trocado em Lua no meio da partida: antes e depois saem da mesma maquina e da mesma hora.
Para cada bolsa: abre (relogio antes do pedido e no primeiro desenho), 5 s aberta com a roda do mouse descendo ate o fim, fecha. Mede quadros, o MAIOR intervalo entre dois e o tempo dentro da ui2Loja.
Certo (P197): cheia abre ate 0,3 s depois da vazia, e a maior travada fica ate 100 ms acima da vazia, com o conserto.
Os itens e lojas de prova (UVXB...) entram no override e saem no fim. Saida 0 = certo com o conserto; 1 = ainda trava; 2 = sem prova.
Uso: python3 provar_bolsa.py COPIA DESTINO --base SAVE [--itens 300] [--tipos geral,municao] [--so-comparar] [--md ARQ]
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import folga  # noqa: E402
import listar_bolsas as lb  # noqa: E402
import prova_rapida as p  # noqa: E402
from provar_reforma import eval_  # noqa: E402

TIPOS = {"geral": "BAG04", "municao": "BAG05", "pergaminhos": "BAG03", "pocoes": "BAG06", "joias": "BAG02", "varinhas": "RGWANDC1"}
ABRIR, TRAVAR = 300, 100  # ms acima da vazia
EXTRA = r"""
uvB = { nome = nil }
function uvQuadro()
  local t = Infinity_GetClockTicks()
  if uvB.nome then
    if not uvB.abriu then uvB.abriu, uvB.itens = t - uvB.pedido, #store.storeItems
    else local d = t - uvB.antes if d > 0 then uvB.quadros = uvB.quadros + 1 if d > uvB.maior then uvB.maior = d end end end
    uvB.antes = t
  end
  return uvTick()
end
function uvAbre(nome, res, novo)
  if e:GetActiveEngine() ~= inventoryScreen then uvLog('ERRO ' .. nome .. ': a bolsa anterior nao fechou') return end
  uvLojaVelha = uvLojaVelha or ui2Loja
  local usa = novo and function(t, n) if t and #t >= n then return t end return makeTable(n) end or uvLojaVelha
  ui2Loja = function(t, n) local a = Infinity_GetClockTicks() local r = usa(t, n) uvB.gasto = (uvB.gasto or 0) + Infinity_GetClockTicks() - a uvB.vezes = (uvB.vezes or 0) + 1 return r end
  uvB = { nome = nome, pedido = Infinity_GetClockTicks(), quadros = 0, maior = 0, gasto = 0, vezes = 0 }
  Infinity_OpenInventoryContainer(res)
  uvLog('pediu ' .. nome)
end
-- so mede: quem fecha e o clique no Pronto. Fechar daqui derruba o jogo (25/12, duas quedas), porque o relogio roda no meio do desenho da janela da loja
function uvFecha()
  uvLog(string.format('bolsa %s abriu %s itens %s quadros %d maior %d gasto %d vezes %d', uvB.nome, tostring(uvB.abriu), tostring(uvB.itens), uvB.quadros, uvB.maior, uvB.gasto, uvB.vezes))
  uvB = {}
end
"""
LINHA = re.compile(r"bolsa (\w+)-(vazia|cheia)-(antes|depois) abriu (\d+|nil) itens (\d+|nil) quadros (\d+) maior (\d+) gasto (\d+) vezes (\d+)")


def loja_com(modelo, itens):
    """o STO da bolsa modelo com estes itens dentro, um de cada"""
    b = bytearray(modelo)
    struct.pack_into("<II", b, 0x34, len(b), len(itens))
    return bytes(b) + b"".join(struct.pack("<8sHHHHIII", n.encode("latin1"), 0, 1, 0, 0, 1, 1, 0) for n in itens)


def escolher(por_categoria, guarda, n):
    """n itens de verdade que a bolsa aceita; faltando variedade, repete"""
    tem = [x for c in guarda for x in por_categoria.get(c, ())]
    assert tem, "nenhum item serve nesta bolsa"
    return [tem[i % len(tem)] for i in range(n)]


def arquivos(jogo, tipos, n):
    k, solto = lb.K(jogo), {x.name.upper(): x for x in (Path(jogo) / "override").iterdir()}

    def le(nome, tipo, ext):
        a = solto.get(f"{nome}.{ext}")
        return a.read_bytes() if a else k.ler(nome, tipo)
    cat = {}
    for nome, t in sorted(k.r):
        # so do arquivo do jogo e com nome comum: basta para encher
        if t == lb.ITM and re.fullmatch(r"[A-Z]+\d+", nome) and nome not in TIPOS.values():
            b = le(nome, t, "ITM")
            if len(b) >= 0x72 and struct.unpack_from("<I", b, 0xC)[0] < 0x7FFFFFFF and b[0x3A:0x3B] != b"\0":
                cat.setdefault(struct.unpack_from("<H", b, 0x1C)[0], []).append(nome)
    out = {}
    for i, tipo in enumerate(tipos):
        item, loja = le(TIPOS[tipo], lb.ITM, "ITM"), le(TIPOS[tipo], lb.STO, "STO")
        guarda = [c for c in lb.ler_loja(loja)["guarda"] if c != lb.BOLSA]
        for letra, dentro in (("V", []), ("C", escolher(cat, guarda, n))):
            out[f"UVXB{i}{letra}.itm"], out[f"UVXB{i}{letra}.sto"] = item, loja_com(loja, dentro)
    return out


INVERTIDA = False  # True = o conserto abre primeiro. Sem isto o 'depois' herda os itens que o 'antes' ja carregou (25/12: 976 ms contra 32, com so 47 ms na ui2Loja)


def casos(tipos):
    return [(f"{t}-{'cheia' if x == 'C' else 'vazia'}-{'depois' if novo else 'antes'}", f"UVXB{i}{x}", novo) for i, t in enumerate(tipos) for x in "VC" for novo in ((True, False) if INVERTIDA else (False, True))]


def fases(tipos):
    out = [(800, "uvLog('comeca')")]
    out += [(400, eval_(f'ActionOverride(Player1,GiveItemCreate("UVXB{i}{x}",Myself,1,0,0))')) for i in range(len(tipos)) for x in "VC"]
    out += [(2500, "e:SelectEngine(inventoryScreen)")]
    for nome, res, novo in casos(tipos):
        out += [(5000, f"uvAbre('{nome}', '{res}', {'true' if novo else 'false'})"), (3000, "uvFecha()")]
    return out + [(500, "uvLog('acabou')")]


def passos(tipos):
    return " ".join(f"log:UVREF.pediu.{nome} espera:1 desce:450,300 foto:{nome} log:UVREF.bolsa.{nome} clique:1024,475" for nome, _, _ in casos(tipos)) + " log:UVREF.acabou"


def ler(log):
    return {(t, c, q): dict(zip(("abriu", "itens", "quadros", "maior", "gasto", "vezes"), (None if x == "nil" else int(x) for x in r))) for t, c, q, *r in LINHA.findall(log)}


def julgar(m, tipos, n):
    """(defeitos, sem prova)"""
    ruim, sem = [], []
    for t in tipos:
        for c, q in ((c, q) for c in ("vazia", "cheia") for q in ("antes", "depois")):
            x = m.get((t, c, q))
            if not x or x["abriu"] is None or x["quadros"] < 10:
                sem.append(f"{t} {c} {q}: nao abriu ou nao desenhou")
            elif x["itens"] != (n if c == "cheia" else 0):
                sem.append(f"{t} {c} {q}: {x['itens']} itens na lista")
        if any(s.startswith(f"{t} ") for s in sem):
            continue
        v, c = m[t, "vazia", "depois"], m[t, "cheia", "depois"]
        if c["abriu"] - v["abriu"] > ABRIR:
            ruim.append(f"{t}: cheia abre {c['abriu'] - v['abriu']} ms depois da vazia")
        if c["maior"] - v["maior"] > TRAVAR:
            ruim.append(f"{t}: maior travada {c['maior']} ms, vazia {v['maior']}")
    return ruim, sem


def tabela(m):
    return ["| Bolsa | Itens | Conserto | Abriu (ms) | Quadros | Maior intervalo (ms) | Tempo em ui2Loja (ms) | Chamadas |", "|---|---|---|---|---|---|---|---|",
            *(f"| {t} | {x['itens']} | {q} | {x['abriu']} | {x['quadros']} | {x['maior']} | {x['gasto']} | {x['vezes']} |" for (t, _, q), x in m.items())]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--itens", type=int, default=300)
    ap.add_argument("--tipos", type=lambda s: s.split(","), default=list(TIPOS))
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--invertida", action="store_true", help="o conserto abre primeiro: separa o ganho dele do cache")
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    global INVERTIDA
    INVERTIDA = o.invertida
    # duas bolsas por partida: a rodada tem prazo de 400 s
    grupos = {f"b{i // 2}": o.tipos[i:i + 2] for i in range(0, len(o.tipos), 2)}
    if not o.so_comparar:
        if not o.copia.name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        for g, tipos in grupos.items():
            novos = {o.copia / "override" / n: x for n, x in arquivos(o.copia, tipos, o.itens).items()}
            assert not (ja := [a.name for a in novos if a.exists()]), f"ja existe no jogo: {ja}"
            try:
                for a, x in novos.items():
                    a.write_bytes(x)
                folga.rodar(p, o.copia, o.destino, {g: fases(tipos)}, {g: passos(tipos)}, base=o.base, ganchos={"name 'STORE_BUYSELL'": "uvQuadro()"}, extra=EXTRA)
            finally:
                for a in novos:
                    a.unlink(missing_ok=True)
    m = {}
    for g in grupos:
        log = o.destino / g / "jogo.log"
        m |= ler(log.read_text(errors="replace")) if log.is_file() else {}
    ruim, sem = julgar(m, o.tipos, o.itens)
    print("\n".join(tabela(m)))
    print(*(f"DEFEITO: {r}" for r in ruim), *(f"SEM PROVA: {s}" for s in sem), f"{len(ruim)} defeito(s) com o conserto", sep="\n")
    if o.md:
        o.md.write_text("# Bolsas: abrir e rolar (P197)\n\nGerado por `provar_bolsa.py`, em jogo.\n\n" + "\n".join(tabela(m)) + "\n", encoding="utf-8")
    return 1 if ruim else 2 if sem else 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
