#!/usr/bin/env python3
"""provar_compra.py - P28 e P54, numa COPIA com os componentes 720 e 790: compra de verdade nas lojas, pela tela da loja.

Da ouro ao grupo, salva, abre cada loja de COMPRAS, marca os itens na lista, aperta Comprar, fecha e salva de novo. Confere no save: os itens
estao com a equipe e o ouro baixou. Itens escolhidos: magia que so um jogo tinha, bolsa copiada (uvb...) e os unicos do Black Pits (720).
Uso: python3 ferramentas/provar_compra.py COPIA DESTINO --base SAVE_DO_EET [--equipe SAVE, ignorada] [--soltos | --arremesso 1|2 | --malho | --resto] [--so-comparar]   (~1,5 min)
  --arremesso: P299, o componente 2000 (uvr*): uma loja de cada jogo, metade dos jogos por partida (a mochila enche); o estoque tem de seguir na loja depois da compra
  --malho: P312, o componente 2080 (uvmal*): em cada jogo, uma loja comum e o melhor malho que ela vende; o magico (um so) tem de sair da prateleira
  --resto: P339, o componente 2430 (docs/ITENS-A-VENDA.md): em cada jogo, uma loja comum, um unico e um comum da lista; o unico comprado sai da prateleira, o comum fica com um a menos,
           e um segundo unico, que a equipe ja tem, nao pode estar a venda
Saida 0 = tudo comprado; 1 = faltou item ou o ouro nao baixou; 2 = a partida nao acabou.
"""
import argparse
import collections
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import arremesso_variantes as av  # noqa: E402
import auditar_fichas as af  # noqa: E402
import provar_passagem as pas  # noqa: E402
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


def escolher_arremesso(vende, tipo, metade):
    """{loja: [arquivo]}: por jogo, a loja comum que mais vende uvr* sem fim e tres deles, os tipos menos comprados primeiro (tipo = a letra depois de uvr); vende = {jogo: {item: {loja: sem fim}}}"""
    vezes, out = collections.Counter(), {}
    jogos = [j for j in av.JOGOS if j in vende]
    for j in jogos:
        tem = collections.defaultdict(set)
        for i, lojas in vende[j].items():
            for loja, infinito in lojas.items():
                if i.startswith("uvr") and infinito and tipo(loja) == 0 and loja not in out:
                    tem[loja].add(i)
        if not tem:
            raise SystemExit(f"{j}: nenhuma loja comum vende uvr* sem fim")
        loja = min(tem, key=lambda x: (-len({i[3] for i in tem[x]}), -len(tem[x]), x))
        out[loja] = []
        for _ in range(3):
            livres = [i for i in tem[loja] if i[3] not in {k[3] for k in out[loja]} and not any(i in x for x in out.values())]  # repetido noutra loja esconderia a falha de uma
            if livres:
                i = min(livres, key=lambda k: (vezes["tipo", k[3]], -int(k[4]), vezes["elemento", k[5:]], k))
                out[loja].append(i)
                vezes.update([("tipo", i[3]), ("elemento", i[5:])])
    meio = (len(jogos) + 1) // 2
    return dict(list(out.items())[:meio] if metade == 1 else list(out.items())[meio:])


def escolher_malho(prat, de, tipo):
    """{loja: [arquivo]}: por jogo, a loja comum que vende o malho mais forte, e so ele; prat = {loja: [encantos]}, de = {loja: jogo}, os dois do boneco_martelo2m.lojas_do_malho"""
    out = {}
    for j in dict.fromkeys(de.values()):
        boas = [s for s in prat if de[s] == j and prat[s] and tipo(s) == 0]
        if not boas:
            raise SystemExit(f"{j}: nenhuma loja comum vende malho")
        s = min(boas, key=lambda x: (-max(prat[x]), x))
        out[s] = [f"uvmal{max(prat[s])}"]
    return out


def ler_resto(texto):
    """{jogo: [(loja, arquivo, nome, unico)]} de docs/ITENS-A-VENDA.md"""
    out, jogo = collections.defaultdict(list), None
    for x in texto.splitlines():
        if x.startswith("## "):
            jogo = x[3:].split(":")[0]
        c = [k.strip() for k in x.strip("|").split("|")]
        if jogo and x.startswith("| ") and len(c) == 7 and c[4].isdigit():
            out[jogo].append((c[0], c[3], c[2], c[5] == "único"))
    return dict(out)


def escolher_resto(lista, prateleira, tipo):
    """({loja: [(arquivo, nome)]}, {loja: arquivo que a equipe ja tem}, {(loja, arquivo) dos unicos}): por jogo, uma loja comum e nela um unico e um item comum, ou o que houver dos dois.
    A trava (a equipe ja tem um unico, a loja nao o vende) so se prova onde ha dois unicos: essa loja vem primeiro; depois a que tem os dois tipos; depois a de mais itens.
    Nome que aparece em mais de um item da prateleira nao serve: a prova marca pelo nome. prateleira = {loja: [(arquivo, nome)]}, o que a loja vende no jogo"""
    compra, ja, unico = {}, {}, set()
    for jogo, xs in lista.items():
        def serve(x):
            return sum(x[2] in n for _i, n in prateleira[x[0]]) == 1
        por = collections.defaultdict(lambda: ([], []))
        for x in xs:
            if x[0] in prateleira and tipo(x[0]) == 0 and x[0] not in compra and serve(x):
                por[x[0]][not x[3]].append(x)
        if not por:
            raise SystemExit(f"{jogo}: nenhuma loja comum vende item da lista")
        s = min(por, key=lambda k: (not (len(por[k][0]) > 1 and por[k][1]), not (por[k][0] and por[k][1]), -len(por[k][0] + por[k][1]), k))
        unicos, comuns = por[s]
        compra[s] = [(x[1], x[2]) for x in unicos[:1] + comuns[:1]]
        unico |= {(s, x[1]) for x in unicos[:1]}
        if len(unicos) > 1:
            ja[s] = unicos[-1][1]
    if not ja:
        raise SystemExit("nenhuma loja com dois unicos: a trava dos unicos ficaria sem prova")
    return compra, ja, unico


def prateleira_do_resto(sav, compras, ja, antes, unico):
    """linhas de falha do 2430 nas lojas guardadas no save; antes = {(loja, arquivo): quantos o jogo instalado vende}; unico = {(loja, arquivo)} dos que tem de sair da loja"""
    ruim = []
    for loja, itens in compras.items():
        b = sav.get(f"{loja}.sto".upper())
        if not b:
            ruim.append(f"{loja}: a loja nao esta no save")
            continue
        tem = estoque(b)
        for i, _n in itens:
            if (loja, i) in unico:
                ruim += [f"{loja}: o unico {i} segue a venda depois da compra"] if i in tem else []
            elif tem.get(i, 0) != antes[loja, i] - 1:
                ruim.append(f"{loja}: {i} tinha {antes[loja, i]} e ficou com {tem.get(i, 0)}")
        if ja.get(loja) in tem:
            ruim.append(f"{loja}: {ja[loja]} esta a venda e a equipe ja o tem")
    return ruim


def estoque(b):
    """{arquivo: quantos} de um .sto"""
    return {i: q for i, q, _f in ler_sto(b)[2]}


def sobrou(sav, compras):
    """linhas de falha do malho: o magico e um por loja, o comum nao acaba"""
    ruim = []
    for loja, itens in compras.items():
        b = sav.get(f"{loja}.sto".upper())
        if not b:
            ruim.append(f"{loja}: a loja nao esta no save")
            continue
        tem = {i.lower() for i, *_ in ler_sto(b)[2]}
        ruim += [f"{loja}: {i} {'acabou' if i == 'uvmal0' else 'segue a venda'} depois da compra" for i, _n in itens if (i in tem) != (i == "uvmal0")]
    return ruim


def acabou(sav, compras):
    """linhas de falha: item comprado que saiu da prateleira, ou deixou de ser sem fim, na loja guardada no save"""
    ruim = []
    for loja, itens in compras.items():
        b = sav.get(f"{loja}.sto".upper())
        tem = {i: infinito for i, _q, infinito in ler_sto(b)[2]} if b else None
        ruim += [f"{loja}: a loja nao esta no save"] if tem is None else [f"{loja}: {i} acabou depois da compra" for i, _n in itens if not tem.get(i)]
    return ruim


def fases(compras, carta=True, ja=()):
    salva = r.eval_("SaveGame(1)")
    out = [(1500, "C:CreateCreature('ribald') " + r.eval_("GiveGoldForce(400000)")), (6000, salva)]
    if ja:  # a trava dos unicos olha a mochila a cada 20 s de jogo; na loja o relogio para
        out[0] = (1500, out[0][1] + "".join(f" C:CreateItem('{i}')" for i in ja))
        out[1] = (30000, salva)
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
    """(ouro, {arquivo com a equipe: em quantos lugares}, {arquivo: soma das pilhas})"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    tem, pilha = collections.Counter(), collections.Counter()
    for i in range(n):
        co, ct = struct.unpack_from("<II", g, o + 352 * i + 4)
        c = g[co:co + ct]
        io, q = struct.unpack_from("<II", c, 0x2BC)
        tem.update(af.res(c[io + 20 * k:io + 20 * k + 8]).lower() for k in range(q))
        for k in range(q):
            pilha[af.res(c[io + 20 * k:io + 20 * k + 8]).lower()] += struct.unpack_from("<H", c, io + 20 * k + 10)[0]
    return struct.unpack_from("<I", g, 0x18)[0], tem, pilha


def comparar(antes, depois, compras, carta=True):
    """linhas de falha; o mesmo item em duas lojas tem de vir duas vezes"""
    vezes = collections.Counter(i for itens in compras.values() for i, _n in itens)
    ruim = [f"{i}: vieram {depois[1][i]} de {n}" for i, n in vezes.items() if n > 1 and i in depois[1] and depois[1][i] != n and not (len(depois) > 2 and depois[2][i] == n)]  # pergaminho igual vira pilha (29/12)
    ruim += [f"{loja}: {i} ({n}) nao veio" for loja, itens in compras.items() for i, n in itens if i in antes[1] or i not in depois[1]]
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
    ap.add_argument("--arremesso", type=int, choices=(1, 2), help="so os itens do componente 2000, 1a ou 2a metade dos jogos")
    ap.add_argument("--resto", action="store_true", help="so os itens do componente 2430")
    ap.add_argument("--malho", action="store_true", help="so o martelo de duas maos do componente 2080")
    a = ap.parse_args(argv)
    l, carta = Leitor(a.copia), not (a.soltos or a.arremesso or a.malho or a.resto)
    ja = {}
    if a.malho:
        import boneco_martelo2m as bm  # noqa: PLC0415
        prat, de = bm.lojas_do_malho(a.copia)
        compras = {loja: [(i, l.txt(ler_itm(l.ler(i, "itm"))["ident"])) for i in itens] for loja, itens in escolher_malho(prat, de, lambda s: ler_sto(l.ler(s, "sto"))[0]).items()}
    elif a.resto:
        lista = ler_resto((Path(__file__).resolve().parent.parent / "docs" / "ITENS-A-VENDA.md").read_text(encoding="utf-8"))
        lojas = {x[0]: ler_sto(l.ler(x[0], "sto")) for xs in lista.values() for x in xs}
        prat = {s: [(i, (lambda x: l.txt(x["ident"]) or l.txt(x["geral"]))(ler_itm(l.ler(i, "itm")))) for i, *_ in x[2]] for s, x in lojas.items()}
        compras, ja, unico = escolher_resto(lista, prat, lambda s: lojas[s][0])
        havia = {(s, i): n for s in compras for i, n in estoque(l.ler(s, "sto")).items()}
    elif a.arremesso:
        compras = {loja: [(i, l.txt(ler_itm(l.ler(i, "itm"))["ident"])) for i in itens]
                   for loja, itens in escolher_arremesso(av.levantar(l)[1], lambda s: ler_sto(l.ler(s, "sto"))[0], a.arremesso).items()}
    else:
        compras = escolher(l, a.soltos)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original, fs = lembra(menu), fases(compras, carta, ja.values())
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro = v.ABRE + "log:UVREF.fase.2[.] log:UVREF.fase.2[.] saves:antes,1 "
        for k, loja in enumerate(compras):
            roteiro += (f"log:UVREF.fase.{3 + 5 * k}[.] espera:5 clique:{ABA} " if loja in TAVERNAS else "") + f"log:UVREF.fase.{4 + 5 * k}[.] foto:{loja} log:UVREF.fase.{7 + 5 * k}[.] log:UVREF.fase.{7 + 5 * k}[.] foto:{loja}-comprou clique:{PRONTO} "
        roteiro += f"log:UVREF.fase.{len(fs) - 1}[.] " * 2 + "espera:3 saves:depois,2 foto:fim"
        try:
            alvo.write_text(r.MOTOR + LUA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fs) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    antes, depois = (v.ultimo(a.destino / "partida" / q) for q in ("antes", "depois"))
    if not antes or not depois:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    x, y = bolsa_e_ouro(antes), bolsa_e_ouro(depois)
    ruim = comparar(x, y, compras, carta)
    if a.arremesso or a.malho:
        ruim += (sobrou if a.malho else acabou)(pas.ler_sav(pas.arquivo(v.gam_de(depois).parent, "baldur.sav").read_bytes()), compras)
    if a.resto:
        ruim += prateleira_do_resto(pas.ler_sav(pas.arquivo(v.gam_de(depois).parent, "baldur.sav").read_bytes()), compras, ja, havia, unico)
        ruim += [f"{i}: a equipe devia ter um e tem {y[1][i]}" for i in ja.values() if y[1][i] != 1]
        print("ja com a equipe, fora da loja:", ", ".join(f"{s}: {i}" for s, i in ja.items()))
    print(f"ouro {x[0]} > {y[0]};", "; ".join(f"{loja}: " + ", ".join(n for _i, n in it) for loja, it in compras.items()))
    print("\n".join(ruim) or "tudo comprado pela tela da loja")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
