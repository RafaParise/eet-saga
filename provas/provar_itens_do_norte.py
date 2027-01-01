#!/usr/bin/env python3
"""provar_itens_do_norte.py - P289, em partida, numa COPIA com o componente 1970: na volta de cada Icewind Dale, o que nao veio aparece a venda, uma vez so, e o que veio nao (univo-core, 27/12/2026)
A equipe recebe um item do Norte de cada viagem (o que VEIO), a volta e avisada pela variavel de verdade (UVVOLTOU1, UVVOLTOU2) e a conta e a do jogo (uma criatura, a cada 6 s: por isso as esperas). Depois ela passa por uma loja de cada jogo:
Ferraria (BG1), Waizahb (SoD), Ribald (BG2) e a taverna de Saradush (ToB), e COMPRA um item pela tela em cada uma, com foto antes e depois (28/12). As lojas sao lidas DENTRO do save (BALDUR.SAV), por codigo:
cada copia esperada uma vez, nem a mais nem repetida; o que veio e o comprado em nenhuma, nem nas lojas dos jogos anteriores (Duet, 30/12: a copia seguia la); encomenda em nenhuma.
Com --controle a copia do jogo NAO tem o componente: nada do Norte pode aparecer.
Uso: ~/.cache/eet-vaga.sh python3 provar_itens_do_norte.py COPIA DESTINO [--tph ARQ] [--controle] [--so-comparar]      ~6 min. OLHAR as fotos taerum, bdwaizah, ribald e sarbar01, e as -comprou.
Saida 0 = certo; 1 = diferente; 2 = sem prova
"""
import argparse
import collections
import re
import shutil
import signal
import sys
from pathlib import Path

import conferir_itens_do_norte as c  # poe o caminho da EET
import provar_ida_ao_vale as ida
import provar_compra as pc  # noqa: E402
import provar_liia as li  # noqa: E402
from lojas_itens import Leitor, ler_itm, ler_sto  # noqa: E402

r, v, E = pc.r, pc.v, pc.r.eval_
VISITA = [("BG1", "bg3301", "taerum"), ("SoD", "bd3000", "bdwaizah"), ("BG2", "ar0702", "ribald"), ("ToB", "ar5003", "sarbar01")]
VOLTA = {1: "BG1001", 2: "AR0406"}
# capitulo da saga em cada visita: bd3000 com menos de 10 (ou bd_plot < 300) toca a chegada a Dragonspear, e a cena esconde a barra onde o relogio das etapas roda (27/12, 15h55)
CAPITULO = {"bd3000": {"CHAPTER": 10, "BD_PLOT": 300, "BD_NPC_CAMP_CHAPTER": 4}, "ar0702": {"CHAPTER": 14}, "ar5003": {"CHAPTER": 20}}


def esperado(tph):
    """{loja: {copia}} dos AddStoreItem do .tph"""
    out = collections.defaultdict(set)
    for loja, copia in re.findall(r'AddStoreItem\("(\w+)","(uv\w\d{3})"', tph):
        out[loja].add(copia)
    return out


def nomes_da_loja(l, loja, copias):
    """nomes de tudo o que a prateleira pode mostrar: o que ja vende e as copias do Norte"""
    todos = [i for i, *_ in ler_sto(l.ler(loja, "sto"))[2]] + sorted(copias)
    return [l.txt(x["ident"]) or l.txt(x["geral"]) for x in (ler_itm(b) for b in (l.ler(i, "itm") for i in todos) if b)]


def escolher(tph, l):
    """(original que veio da 1a viagem, da 2a, {loja: original a comprar}): sem gemeo, sem repetir, e com nome que so aparece uma vez na loja (a tela marca pelo nome)"""
    de = c.copias(tph)
    lojas, conta = esperado(tph), {n: set(re.findall(rf'(?s)Global\("UVNORTE{n}","GLOBAL",5\)\n  !Global\("(\w+)"', tph)) for n in VOLTA}
    pode = lambda loja, n: [o for o, k in sorted(de.items()) if k in lojas[loja] and k.upper() in conta[n] and k.upper() not in conta[3 - n] and f'uv_ja_{o}"' not in tph]  # noqa: E731
    veio, compra = (pode("taerum", 1)[0], pode("ribald", 2)[0]), {}
    for k, (_jogo, _area, loja) in enumerate(VISITA):
        nomes = nomes_da_loja(l, loja, lojas[loja]) if l else []
        so_um = lambda o: not l or sum(l.txt(ler_itm(l.ler(de[o], "itm"))["ident"]) in n for n in nomes) == 1  # noqa: E731, B023
        # primeiro os de varias cargas: eram os que entravam com estoque 0 e sumiam da loja aberta (29/12/2026)
        cargas = lambda o: int(re.search(rf'AddStoreItem\("{loja}","{de[o]}",(\d+)', tph)[1])  # noqa: E731, B023
        antes = lambda o: any(de[o] in lojas[s] for *_, s in VISITA[:k])  # noqa: E731, B023
        # e, antes disso, os que uma loja ja visitada tambem vende: comprados aqui, tem de sair de la (01/01/2027)
        compra[loja] = next(o for o in sorted(pode(loja, 1 if k < 2 else 2), key=lambda o: (not antes(o), cargas(o) < 2)) if o not in veio and o not in compra.values() and so_um(o))
    return *veio, compra


def compra_da(loja, nome, taverna):
    """abre a loja, marca, compra e fecha (quem fecha e o clique do roteiro); a taverna abre nos quartos e pede o clique na aba, por isso espera mais"""
    return [(5000, "game:SelectAll() uvC:CreateCreature('ribald') " + E("GiveGoldForce(400000)")), (14000 if taverna else 4000, E(f'ActionOverride("ribald",StartStore("{loja}",Player1))')),
            (1500, f"uvMarca([[{nome}]], '{loja}')"), (1500, "if store and store.storeItems then storeScreen:OnBuyItemButtonClick() end"), (9000, f"uvLog('comprou.{loja}')"), (20000, "uvLog('espera.')")]


def fases(veio1, veio2, nomes, tavernas=("sarbar01",)):
    """nomes = {loja: nome do item a comprar}"""
    vai = lambda a: f"uvC:MoveToArea('{a.upper()}')"  # noqa: E731
    compra = lambda loja: compra_da(loja, nomes[loja], loja in tavernas)  # noqa: E731
    x = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (3000, f"uvC:CreateItem('{veio1}')"), (30000, E('SetGlobal("UVVOLTOU1","GLOBAL",1)') + " " + vai(VOLTA[1])),
         (30000, vai(VISITA[0][1])), *compra(VISITA[0][2]), (8000, E("SaveGame(1)") + " uvLog('salvou1.')"),
         (2000, f"uvC:CreateItem('{veio2}')"), (45000, E('SetGlobal("UVVOLTOU2","GLOBAL",1)') + " " + vai(VOLTA[2]))]
    for k, (_, area, loja) in enumerate(VISITA[1:], 2):
        x += [(1500, " ".join(E(f'SetGlobal("{g}","GLOBAL",{n})') for g, n in CAPITULO[area].items())), (40000, vai(area)), *compra(loja), (8000, E("SaveGame(1)") + f" uvLog('salvou{k}.')")]
    # cada "log:" do roteiro espera 45 s no maximo, e conversa de passante come tempo (Hurgan, 27/12, 12h36): nenhuma etapa passa de 15 s
    return [y for ms, f in x + [(1000, "uvLog('fim.')")] for y in [(min(ms, 15000), f)] + [(min(15000, ms - k), "uvLog('conta')") for k in range(15000, ms, 15000)]]


def roteiro_da(fs, tavernas=("sarbar01",)):
    t = v.ABRE
    for i, (_, x) in enumerate(fs, 1):
        t += f"log:UVREF.fase.{i}[.] "
        if (m := re.search(r'StartStore\("(\w+)"', x.replace("\\", ""))) and m[1] in tavernas:
            t += f"espera:5 clique:{pc.ABA} "
        elif m := re.search(r"uvMarca.*, '(\w+)'\)$", x):
            t += f"espera:1 foto:{m[1]} "
        elif m := re.search(r"comprou\.(\w+)", x):
            t += f"foto:{m[1]}-comprou clique:{pc.PRONTO} "
        elif m := re.search(r"salvou(\d)", x):
            t += f"espera:5 saves:salvou{m[1]},0 "
    return t


# ir a uma area de Siege of Dragonspear abre a tela "Capitulo 1", que cobre a barra onde o relogio das etapas roda: sem o clique a partida para ali (27/12, 15h46)
CAP = """
function uvCap()
  local t = Infinity_GetClockTicks()
  uvCapT = uvCapT or t
  if t - uvCapT < 3000 or not chapterScreen:IsDoneButtonClickable() then return '' end
  uvCapT = nil
  uvLog('capitulo')
  chapterScreen:OnDoneButtonClick()
  return ''
end
"""


def com_capitulo(menu):
    """o gancho vai no FIM do menu: ele fecha a si mesmo, e o resto nao pode se desenhar depois"""
    i = menu.index("name 'CHAPTER'")
    i += re.search(r"^}", menu[i:], re.M).start()
    return menu[:i] + '\tlabel\n\t{\n\t\tarea 0 0 1 1\n\t\ttext lua "uvCap()"\n\t\ttext style "label"\n\t}\n' + menu[i:]


def lojas_do_save(save):
    """{loja: Counter das copias} de um save; linha com estoque 0 nao esta a venda: o motor zera e so depois limpa a prateleira (01/01/2027)"""
    sav = next(p for p in Path(save).iterdir() if p.name.lower() == "baldur.sav").read_bytes()
    return {n[:-4]: collections.Counter(i.lower() for i, estoque, infinito in ler_sto(b)[2] if estoque or infinito) for n, b in li.areas(sav).items() if n.endswith(".sto") and b[:8] == b"STORV1.0"}


def comparar(tph, saves, veio, compra, encomendas, controle=False, base=None):
    """saves = {parada: ({loja: Counter}, itens com a equipe)}, na ordem das visitas; compra = {loja: original}. Cada loja desconta o que veio e tudo o que ja foi comprado ate ali
    base = {loja: itens que o .sto da copia ja vende}: a encomenda que outro componente pos la (2430, P339) esta certa; so a posta pelo Norte e defeito"""
    de, quer, ruim = c.copias(tph), esperado(tph), []
    fora = {de[o] for o in veio}
    for k, (jogo, _area, loja) in enumerate(VISITA, 1):
        lojas, equipe = saves[f"salvou{k}"]
        if not controle:
            fora.add(de[compra[loja]])
            ruim += [f"SEM PROVA: {jogo}, {loja}: {o} nao foi comprado" for o in [compra[loja]] if de[o] not in equipe]
            ruim += [f"{jogo}, {loja}: comprado e ainda a venda em {s}: {sorted(fora & set(lojas.get(s, ())))}" for *_, s in VISITA[:k - 1] if fora & set(lojas.get(s, ()))]
        norte = {i: q for i, q in lojas.get(loja, {}).items() if i in de.values()}
        certo = set() if controle else quer[loja] - fora
        if k == 1:  # a 2a viagem ainda nao aconteceu
            certo = {i for i in certo if re.search(rf'Global\("UVNORTE1","GLOBAL",5\)\n  !Global\("{i.upper()}"', tph)}
        ruim += [f"{jogo}, {loja}: faltam {len(certo - norte.keys())}: {sorted(certo - norte.keys())[:6]}"] if certo - norte.keys() else []
        ruim += [f"{jogo}, {loja}: a mais {sorted(norte.keys() - certo)[:8]}"] if norte.keys() - certo else []
        ruim += [f"{jogo}, {loja}: repetidos {[(i, q) for i, q in sorted(norte.items()) if q > 1][:8]}"] if any(q > 1 for q in norte.values()) else []
        ruim += [f"{jogo}, {s}: vende a encomenda {i}" for s, q in lojas.items() for i in q if i in encomendas and i not in (base or {}).get(s, ())]
    return ruim


def jogar(copia, destino, fs, tavernas=()):
    """a partida das etapas fs numa copia de prova; devolve a interface como estava"""
    if not copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    menu, alvo = copia / "override/ui.menu", copia / "override" / r.LUA
    if alvo.exists():
        sys.exit("outra prova esta usando esta copia")
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(ida.BASE, destino / "base")
    gam = v.gam_de(destino / "base")
    gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(ida.equipe()).read_bytes())[:5]))
    original = menu.read_bytes()
    from uma_saida import uma_saida  # da EET: o systemd manda dois SIGTERM, e o 2o cortava o finally
    signal.signal(signal.SIGTERM, uma_saida)
    roteiro = roteiro_da(fs, tavernas)
    mundo = lambda x: "" if "store" in x or "comprou" in x or "uvMarca" in x else ida.p.PRONTO  # noqa: E731
    try:
        alvo.write_text(r.MOTOR + pc.LUA + CAP + "uvP = {\n" + "".join(f"  {{{ms}, function() {mundo(x)}{x} end}},\n" for ms, x in fs) + "}\n", encoding="utf-8")
        menu.write_bytes(com_capitulo(r.gancho(original.decode("utf-8"), pc.GANCHOS)).encode("utf-8"))
        v.partida(copia, destino / "partida", destino / "base", "uvN=1", roteiro.split(), ["--sem-depuracao"])
    finally:
        menu.write_bytes(original)
        alvo.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--tph", type=Path, default=c.EET / "mods/univo_eet/lib/itens_do_norte.tph")
    ap.add_argument("--controle", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    tph, l = a.tph.read_text(encoding="utf-8"), Leitor(a.copia)
    veio1, veio2, compra = escolher(tph, l)
    nomes = {s: l.txt(ler_itm(l.ler(c.copias(tph)[o], "itm"))["ident"]) for s, o in compra.items()}
    tavernas = [s for s in compra if ler_sto(l.ler(s, "sto"))[0] == 2]
    fs = fases(veio1, veio2, nomes, tavernas)
    if not a.so_comparar:
        jogar(a.copia, a.destino, fs, tavernas)
    saves = {}
    for k in range(1, 5):
        s = v.ultimo(a.destino / "partida" / f"salvou{k}")
        if not s:
            print(f"SEM PROVA: a partida nao chegou a loja {k}")
            return 2
        saves[f"salvou{k}"] = lojas_do_save(s), pc.bolsa_e_ouro(s)[1]
    base = {s: {i.lower() for i, *_ in ler_sto(b)[2]} for s in {s for q, _ in saves.values() for s in q} if (b := l.ler(s, "sto"))}
    ruim = comparar(tph, saves, (veio1, veio2), compra, c.aprovado(c.DOC.read_text(encoding="utf-8"))[1], a.controle, base)
    print(f"veio {veio1} e {veio2}; comprados: " + "; ".join(f"{s}: {o} ({nomes[s]})" for s, o in compra.items()))
    print(*ruim or ["cada item uma vez em cada loja; o que veio e o comprado ate ali, em nenhuma"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
