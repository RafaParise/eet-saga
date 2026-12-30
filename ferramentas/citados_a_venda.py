#!/usr/bin/env python3
"""citados_a_venda.py - P339: dos itens CITADOS (roteiro ou conversa procura o item pelo nome) e das VERSOES (o mesmo nome ja se vende com outros efeitos), a proposta de venda e quem os procura, em que jogo

O itens_a_venda.py (univo-core) tira esses dois da fila, e o propor_vendas.py so propoe para a fila: aqui a fila SAO eles, com as mesmas reguas. So le o jogo.
LER = um unico que se venderia num jogo em que uma conversa ou roteiro ainda o procura na equipe (PartyHasItem, TakePartyItem...): comprar poderia cumprir a missao. Os outros passam: a missao ja ficou para tras.
Uso: python3 ferramentas/citados_a_venda.py JOGO --json ARQ     (JOGO sem o mod do Luth; ~1 min) o ARQ leva nome de item comprado: fora do git
     python3 ferramentas/citados_a_venda.py --juntar ARQ          leva o ARQ para docs/venda-proposta.json (e o motivo de cada VERSAO para docs/venda-fora.json); saida 1 = falta decidir algum
Depois: vender_o_resto.py JOGO --gerar.
"""
import collections
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NORTE = Path.home() / "Projetos/univo-core/entregas-eet"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(NORTE)]
import itens_a_venda as iv  # noqa: E402
import propor_vendas as pv  # noqa: E402

DOCS = Path(__file__).resolve().parent.parent / "docs"
CLASSE = {"beetshld": "UNICO", "regisamu": "UNICO", "misc5x": "UNICO", "sw2h15": "UNICO", "bdarow03": "COMUM"}  # um so no mundo sem nome que o diga; e flecha, que se gasta
ENTRA = {"bdarow03"}  # VERSAO so no nome: a flecha e o pergaminho chamam-se Flecha de Fogo
GEMEO = {"ring08": "ohringwi", "shld07a": "shld07", "ubglove1": "brac17", "vexed2": "vexed3"}  # o mesmo objeto em dois arquivos (vexed2 vira o vexed3): vende-se um, e a trava vale para os dois
CAMPOS = ("nome", "arquivo", "outros", "tipo", "vende", "loja", "preco", "nota", "motivo", "classe", "cargas", "sai", "medido", "alcanca", "decisao")

# no topo do arquivo: cada processo do propor_vendas (spawn) reimporta este script e tem de ver a mesma fila
iv.FILA = ("CITADO", "VERSAO")
_julgar = iv.julgar


def julgar(itens, *a):
    """a decisao fica escrita no item, para se saber depois de qual dos dois grupos ele veio"""
    dec = _julgar(itens, *a)
    for i in itens:
        if i.startswith("uv2m"):  # a mesma arma empunhada com as duas maos: quem se vende e a outra
            itens[i]["preco"] = 0
            if dec[i][0] == "VERSAO":
                dec[i] = "INTERNO", "copia das duas maos"
    for i, (d, q) in dec.items():
        itens[i]["decisao"] = d, q
    return dec


iv.julgar = julgar


def citacoes(l, itens, jogos):
    """{item: [(funcao, extensao, nome do arquivo, [jogos])]}"""
    import itens_historia as ih
    gat, aco = (ih.numeros(l.ler(f, "ids").decode("latin1"), ih.EQUIPE | ih.CRIATURA) for f in ("trigger", "action"))
    out = collections.defaultdict(list)
    for ext, ler in (("bcs", lambda d: ih.citados_bcs(d, gat, aco)), ("dlg", lambda d: ih.citados_dlg(ih.textos_dlg(d)))):
        for n in l.nomes(ext):
            if n in iv.CONTAM:
                continue
            for f, x in ler(l.ler(n, ext)):
                if x in itens:
                    out[x].append((f, ext, n, sorted(jogos.get((ext, n), ()))))
    return out


def juntar(linhas, proposta, fora):
    """(proposta nova, fora novo, [o que falta decidir]). Repetir nao muda nada: o que veio daqui antes sai e entra de novo"""
    base = [x for x in proposta if "decisao" not in x]
    por_nome = {x["nome"].lower(): x["arquivo"] for x in base if x["arquivo"] not in fora}
    tem, fora, falta = {i for x in base for i in (x["arquivo"], *x["outros"])}, dict(fora), []
    for x in linhas:
        nomes = [x["arquivo"], *x["outros"]]
        if (g := next((y for y in base if y["arquivo"] == GEMEO.get(x["arquivo"])), None)) and g["arquivo"] not in fora:
            g["outros"] = sorted({*g["outros"], *nomes})
        elif x["decisao"] == "VERSAO" and x["arquivo"] not in ENTRA:
            for i in nomes:
                fora.setdefault(i, f"Já se vende outro com o mesmo nome ({x['porque'].split(',')[0]}): dois iguais no nome e diferentes no efeito confundiriam quem compra.")
        elif any(i in fora for i in nomes):
            for i in nomes:
                fora.setdefault(i, next(fora[k] for k in nomes if k in fora))
        elif x["classe"] == "DECIDIR":
            falta.append(f"{x['arquivo']} {x['nome']}: {x['motivo']}")
        elif (outro := por_nome.get(x["nome"].lower())) and x["arquivo"] not in tem:
            for i in nomes:
                fora.setdefault(i, f"Já se vende outro com o mesmo nome, e mais completo ({outro}): dois iguais no nome e diferentes no efeito confundiriam quem compra.")
        elif x["arquivo"] not in tem:
            base.append({**{k: x[k] for k in CAMPOS}, "classe": CLASSE.get(x["arquivo"], x["classe"])})
    return base, fora, falta


def main(a):
    if len(a) == 2 and a[0] == "--juntar":
        p, f = DOCS / "venda-proposta.json", DOCS / "venda-fora.json"
        base, fora, falta = juntar(*(json.loads(q.read_text(encoding="utf-8")) for q in (Path(a[1]), p, f)))
        p.write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding="utf-8")
        f.write_text(json.dumps(fora, ensure_ascii=False, indent=1), encoding="utf-8")
        print("\n".join(falta))
        print(sum("decisao" in x for x in base), "entram;", len(fora), "fora com motivo;", len(falta), "por decidir")
        return int(bool(falta))
    if not a or "--json" not in a or not (Path(a[0]) / "chitin.key").is_file():
        print(__doc__)
        return 2
    import itens_historia as ih
    import vender_o_resto as vr
    jogo = Path(a[0])
    with ThreadPoolExecutor(1) as ex:  # as reguas correm nos processos delas enquanto aqui se leem roteiros e conversas
        medida = ex.submit(pv.medir, jogo)
        l = vr.Leitor(jogo)
        g = vr.grafo(l)
        onde, vez = vr.saidas(l, g), collections.Counter()
        medida = medida.result()
    linhas, itens, jogos = pv.montar(*medida), medida[0], g[1]
    cita = citacoes(l, {i for x in linhas for i in (x["arquivo"], *x["outros"])}, jogos)
    for x in linhas:
        todos = (x["arquivo"], *x["outros"])
        x["decisao"], x["porque"] = itens[x["arquivo"]]["decisao"]
        x["onde"] = sorted(set().union(*(onde.get(i, set()) for i in todos)))
        x["jogo"], x["sto"] = vr.lugar(x, x["onde"], vez) if x["classe"] != "DECIDIR" else ("", "")
        x["cita"] = sorted({tuple(map(str, c)) for i in todos for c in cita.get(i, ())})
        x["ler"] = sorted({f"{f} {n}.{e}" for i in todos for f, e, n, js in cita.get(i, ()) if f in ih.EQUIPE and x["jogo"] in js})
    Path(a[a.index("--json") + 1]).write_text(json.dumps(linhas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(linhas), "nomes;", dict(collections.Counter(x["decisao"] for x in linhas)), dict(collections.Counter(x["classe"] for x in linhas)), "; por jogo", dict(collections.Counter(x["jogo"] for x in linhas)), "; ler um a um", sum(bool(x["ler"]) for x in linhas))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
