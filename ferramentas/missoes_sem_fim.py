#!/usr/bin/env python3
"""missoes_sem_fim.py - P82: a missao que o diario nunca fecha e assim no jogo comprado, ou foi a montagem que perdeu o fecho? So le.

O original sai dos .bif (sem a override): BG2 e ToB de dentro da propria COPIA, BG1 e SoD de ~/Jogos/EET/bgee (numero do texto + 200000, como o EET faz). Icewind Dale e missao de mod nao tem par aqui.
Fecho = resposta de conversa com a bandeira 0x100, SetQuestDone ou AddJournalEntry com QUEST_DONE, em conversa ou roteiro. Nao diz se a conversa se alcanca: isso e do referencias.py --missoes.
Uso: python3 ferramentas/missoes_sem_fim.py COPIA [--bg1 PASTA] [--aplicar]      ~30 s; --aplicar grava docs/missoes-sem-fim.json, que o areas_abertas.py poe no documento
Saida 0 = todo fecho do original esta na copia ou tem motivo em docs/missoes-sem-fim-motivos.json ("missao:entrada"); 1 = fecho perdido; 2 = o diario original nao foi achado
"""
import argparse
import collections
import concurrent.futures as cf
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import missoes as m  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from referencias import DIARIO, RE_JOR, acoes_bcs  # noqa: E402
from unicos_repetidos import textos_dlg  # noqa: E402

MOTIVOS = Path(__file__).resolve().parents[1] / "docs/missoes-sem-fim-motivos.json"
SAI = Path(__file__).resolve().parents[1] / "docs/missoes-sem-fim.json"
BG1, SOMA = Path.home() / "Jogos/EET/bgee", 200000


def lua(l):
    if "bgee.lua" in l.over:
        return l.over["bgee.lua"].read_text("utf-8", "replace")
    for n, t in l.jogo.recursos:
        if n.lower() == "bgee" and "createQuest" in (x := (l.jogo.conteudo("bgee", t) or b"").decode("utf-8", "replace")):
            return x
    return ""


def acoes_dlg(t):
    """[(entrada, fecha?)] das acoes da conversa: o AddJournalEntry tambem fecha, com QUEST_DONE ou 2"""
    return [(int(x[2]), DIARIO[x[1].lower()] or (x[3] or "").lower() in ("quest_done", "2")) for x in RE_JOR.finditer(t)]


def ler(pasta, original, soma):
    """{missao: {"nome", "e": {entrada: {fonte: fecha?}}}}, com os numeros ja somados"""
    l = Leitor(pasta)
    if original:
        l.over = {}
    fontes = collections.defaultdict(dict)
    for n in l.nomes("dlg"):
        d = l.ler(n, "dlg")
        for j, f in [*m.entradas_dlg(d).items(), *acoes_dlg(textos_dlg(d) if d[:8] == b"DLG V1.0" else "")]:
            fontes[j]["dlg:" + n] = fontes[j].get("dlg:" + n, False) or f
    for n in l.nomes("bcs"):
        for num, j, tipo, *_ in acoes_bcs(l.ler(n, "bcs").decode("latin-1")):
            if num in (173, 235) and j > 0:
                fontes[j]["bcs:" + n] = fontes[j].get("bcs:" + n, False) or num == 235 or tipo == 2
    return {q + soma: {"nome": l.txt(q), "e": {e + soma: fontes.get(e, {}) for e in es}} for q, es in m.diario(lua(l))[0].items()}


def fecha(missao):
    return any(f for d in missao["e"].values() for f in d.values())


def gemeas(saga):
    """{missao: a outra} das que nada fecha e dividem anotacao com uma missao que fecha e vem ANTES no diario: o jogo guarda uma dona por anotacao e a ultima ganha
    (initQuests do ui.menu), entao a anotacao some da missao certa e a gemea fica aberta para sempre (01/01/2027: o arestorationp em tres do Trono de Bhaal)"""
    dona, out = {}, {}
    for q, x in saga.items():
        for e in x["e"]:
            if e in dona and fecha(saga[dona[e]]) and not fecha(x):
                out[q] = dona[e]
            dona.setdefault(e, q)
    return out


def comparar(saga, orig):
    """({missao: 'igual ao original' | 'o original fecha' | 'de mod' | 'gemea de mod'} das que comecam e nada fecha; [(missao, entrada, quem fechava)] dos fechos perdidos)"""
    dupla = gemeas(saga)
    abertas = {q: ("gemea de mod" if q in dupla else "de mod") if q not in orig else "o original fecha" if fecha(orig[q]) else "igual ao original"
               for q, x in saga.items() if any(x["e"].values()) and not fecha(x)}
    perdidos = [(q, e, sorted(n for n, f in d.items() if f)) for q, x in sorted(orig.items()) for e, d in x["e"].items()
                if any(d.values()) and not any(saga.get(q, {"e": {}})["e"].get(e, {}).values())]
    return abertas, perdidos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--bg1", type=Path, default=BG1)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    with cf.ProcessPoolExecutor(3) as ex:
        saga, bg2, bg1 = ex.map(ler, (a.copia, a.copia, a.bg1), (False, True, True), (0, 0, SOMA))
    if not (saga and bg2 and bg1):
        print("diario nao achado:", len(saga), len(bg2), len(bg1))
        return 2
    abertas, perdidos = comparar(saga, {**bg1, **bg2})
    mot = json.loads(MOTIVOS.read_text("utf-8")) if MOTIVOS.exists() else {}
    ruins = [x for x in perdidos if f"{x[0]}:{x[1]}" not in mot]
    if a.aplicar:
        SAI.write_text(json.dumps({"copia": a.copia.name, "abertas": {saga[q]["nome"]: x for q, x in sorted(abertas.items())}, "perdidos": len(perdidos), "sem motivo": ruins}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print("missoes:", len(saga), "na copia;", len(bg2), "no BG2;", len(bg1), "no BG1; sem fecho nenhum:", dict(collections.Counter(abertas.values())))
    print("fechos do original que a copia perdeu:", len(perdidos), "; sem motivo:", len(ruins))
    for q, e, quem in ruins:
        print(f"  {q} {saga.get(q, {}).get('nome', 'missao fora do diario')[:60]}: entrada {e}, fechada por {' '.join(quem)}")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
