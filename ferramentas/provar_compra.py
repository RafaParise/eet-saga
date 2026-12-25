#!/usr/bin/env python3
"""provar_compra.py - P28 e P54, numa COPIA com os componentes 720 e 790: compra de verdade nas lojas, pela tela da loja.

Da ouro ao grupo, salva, abre cada loja de COMPRAS, marca os itens na lista, aperta Comprar, fecha e salva de novo. Confere no save: os itens
estao com a equipe e o ouro baixou. Itens escolhidos: magia que so um jogo tinha, bolsa copiada (uvb...) e os unicos do Black Pits (720).
Uso: python3 ferramentas/provar_compra.py COPIA DESTINO --base SAVE_DO_EET [--equipe SAVE, ignorada] [--soltos] [--so-comparar]   (~1,5 min)
Saida 0 = tudo comprado; 1 = faltou item ou o ouro nao baixou; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, ler_itm, ler_sto  # noqa: E402

LOJAS = {"highhedg": ["clck30"], "ribald": ["blun23"], "kuork1": [], "25spell": [], "50nym2": ["z0ring86", "z0wand40"]}  # os fixos; o resto a prova escolhe: ver escolher()
SOLTOS = {"ulgoth": ["sw2h08_"], "bdwaizah": ["bddagg02", "bdbook09"], "ribald3": ["sw1hwk", "ohbrew03"], "sarbar01": ["ohdsw03", "uvplanos"]}  # o 870 (--soltos): partida propria, senao a mochila enche
TAVERNAS, ABA = {"ulgoth", "sarbar01"}, "STORE_CHOOSER/setStoreMainPanel#2"  # abrem nos quartos ou nas bebidas: clicar na aba de compra
PRONTO = "STORE_CHOOSER/DONE_BUTTON"  # botao que fecha a loja: fechar pelo Lua, de dentro do desenho da tela, trava o jogo
GANCHOS = {**r.GANCHOS, "name 'STORE_BUYSELL'": "uvTick()"}
LUA = r"""
function uvMarca(nome)
  if not store or not store.storeItems then uvLog('LOJA NAO ABRIU') return end
  for i, x in ipairs(store.storeItems) do
    if string.find(tostring(x.label), nome, 1, true) then
      if x.highlight ~= 1 then storeScreen:SelectStoreItem(i - 1, true) end
      uvLog('marcou ' .. i .. ' ' .. nome)
      return
    end
  end
  uvLog('NAO ACHOU ' .. nome .. ' em ' .. #store.storeItems)
end
"""


def escolher(l, soltos=False):
    """{loja: [(arquivo, nome)]}: os fixos, a ultima magia posta pelo 790 e a primeira bolsa copiada de cada loja"""
    def nome(i):
        x = ler_itm(l.ler(i, "itm"))
        return l.txt(x["ident"]) or l.txt(x["geral"])
    out = {}
    if soltos:
        return {loja: [(i, nome(i)) for i in itens] for loja, itens in SOLTOS.items()}
    for loja, fixos in LOJAS.items():
        itens = [i for i, _q, _f in ler_sto(l.ler(loja, "sto"))[2]]
        nomes = [nome(i) for i in itens]
        magias = [i for i in itens if ler_itm(l.ler(i, "itm"))["cat"] == 11 and sum(nome(i) in n for n in nomes) == 1]
        out[loja] = [(i, nome(i)) for i in fixos + magias[-1:] + [i for i in itens if i.startswith("uvb")][:1]]
    return out


def fases(compras, carta=True):
    salva = r.eval_("SaveGame(1)")
    out = [(1500, "C:CreateCreature('ribald') " + r.eval_("GiveGoldForce(400000)")), (6000, salva)]
    for loja, itens in compras.items():
        out += [(14000 if loja in TAVERNAS else 3500, r.eval_(f'ActionOverride("ribald",StartStore("{loja}",Player1))')), (1500, " ".join(f"uvMarca([[{n}]])" for _i, n in itens)),
                (1500, "uvLog('custo ' .. tostring(storeScreen:GetStoreCost()))"),
                (1500, "if store.storeItems then storeScreen:OnBuyItemButtonClick() end"),
                (9000, "uvLog('pronto')")]
    # carta lacrada do Icewind Dale 2 (800): usar cria a aberta e a lacrada fica
    if carta:
        out += [(1500, "C:CreateItem('z1gengle')"), (5000, r.eval_('ActionOverride(Player1,UseItem("z1gengle",Player1))'))]
    return out + [(6000, salva), (1000, "uvLog('fim')")]


def bolsa_e_ouro(save):
    """(ouro, {arquivos com a equipe})"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    tem = set()
    for i in range(n):
        co, ct = struct.unpack_from("<II", g, o + 352 * i + 4)
        c = g[co:co + ct]
        io, q = struct.unpack_from("<II", c, 0x2BC)
        tem |= {af.res(c[io + 20 * k:io + 20 * k + 8]).lower() for k in range(q)}
    return struct.unpack_from("<I", g, 0x18)[0], tem


def comparar(antes, depois, compras, carta=True):
    """linhas de falha"""
    ruim = [f"{loja}: {i} ({n}) nao veio" for loja, itens in compras.items() for i, n in itens if i in antes[1] or i not in depois[1]]
    ruim += [f"carta de Garradun: falta {i}" for i in ("z1gengle", "z1gengol") if carta and i not in depois[1]]
    if depois[0] >= antes[0]:
        ruim.append(f"o ouro nao baixou: {antes[0]} > {depois[0]}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--soltos", action="store_true", help="so os itens do componente 870")
    a = ap.parse_args(argv)
    compras = escolher(Leitor(a.copia), a.soltos)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original, fs = menu.read_bytes(), fases(compras, not a.soltos)
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
        roteiro = v.ABRE + "log:UVREF.fase.2[.] log:UVREF.fase.2[.] saves:antes,1 "
        for k, loja in enumerate(compras):
            roteiro += (f"log:UVREF.fase.{3 + 5 * k}[.] espera:5 clique:{ABA} " if loja in TAVERNAS else "") + f"log:UVREF.fase.{4 + 5 * k}[.] foto:{loja} log:UVREF.fase.{7 + 5 * k}[.] log:UVREF.fase.{7 + 5 * k}[.] foto:{loja}-comprou clique:{PRONTO} "
        roteiro += f"log:UVREF.fase.{len(fs) - 1}[.] " * 2 + "espera:3 saves:depois,2 foto:fim"
        try:
            alvo.write_text(r.MOTOR + LUA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fs) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            menu.write_bytes(original)
            alvo.unlink(missing_ok=True)
    antes, depois = (v.ultimo(a.destino / "partida" / q) for q in ("antes", "depois"))
    if not antes or not depois:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    x, y = bolsa_e_ouro(antes), bolsa_e_ouro(depois)
    ruim = comparar(x, y, compras, not a.soltos)
    print(f"ouro {x[0]} > {y[0]};", "; ".join(f"{loja}: " + ", ".join(n for _i, n in it) for loja, it in compras.items()))
    print("\n".join(ruim) or "tudo comprado pela tela da loja")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
