#!/usr/bin/env python3
"""provar_arca.py - P52, numa COPIA com o componente 910: a Arca da Colecao cheia abre na tela, mostra tudo e continua inteira no save.

Poe no save-base uma arca com um exemplar de QUANTOS objetos diferentes do jogo (armas, livros, papeis, inuteis), da DUAS arcas,
abre pela tela, conta o que aparece, salva e compara o conteudo. Confere tambem que a arca esta a venda numa loja de cada jogo.
Uso: python3 ferramentas/provar_arca.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min)
Saida 0 = tudo inteiro; 1 = sumiu algo; 2 = a partida nao acabou.
"""
import argparse
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_compra as co  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, ler_itm, ler_sto  # noqa: E402

QUANTOS = 400
LOJAS = {"BP": "bpding01", "BG1": "highhedg", "SoD": "bdwaizah", "BG2": "ribald", "ToB": "25spell", "IWD1": "kusmith", "IWD2": "50nym2"}


def escolhidos(l, quantos=QUANTOS):
    """arquivos variados: um de cada tipo por vez, com nome e que podem cair no chao"""
    tipos = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72 or not d[0x18] & 4 or len(n) > 8:
            continue
        i = ler_itm(d)
        if i["cat"] != 36 and (l.txt(i["ident"]) or l.txt(i["geral"])):
            tipos.setdefault(i["cat"], []).append(n)
    out = []
    while len(out) < quantos and any(tipos.values()):
        for t in sorted(tipos):
            if tipos[t] and len(out) < quantos:
                out.append(tipos[t].pop(0))
    return out


def fases():
    ev = r.eval_
    return [(2500, "C:CreateCreature('ribald') " + " ".join(ev('ActionOverride(Player1,CreateItem("UVARCA",0,0,0))') for _ in (1, 2))),
            (6000, ev('ActionOverride("ribald",StartStore("uvarca",Player1))')),
            (2500, "uvLog('arca tem ' .. tostring(store and store.storeItems and #store.storeItems))"),
            (9000, "uvLog('pronto')"), (6000, ev("SaveGame(1)")), (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n"


def conteudo(save):
    s = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())
    return pas.itens_sto(s["UVARCA.STO"]) if "UVARCA.STO" in s else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    l, base = Leitor(a.copia), a.destino / "base"
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, base)
        sav = pas.arquivo(base, "baldur.sav")
        sav.write_bytes(pas.por_no_sav(sav.read_bytes(), "UVARCA.STO", pas.encher(l.ler("uvarca", "sto"), [(n.upper(), 1) for n in escolhidos(l)])))
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro = (v.ABRE + f"log:UVREF.arca.tem espera:2 foto:arca log:UVREF.pronto clique:{co.PRONTO} log:UVREF.fim saves:depois,0 foto:fim").split()
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), co.GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", base, "uvN=1", roteiro)
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    s = v.ultimo(a.destino / "partida" / "depois")
    if not s:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    antes, depois = conteudo(base), conteudo(s)
    m = re.search(r"UVREF arca tem (\d+)", (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace"))
    ruim = [f"{j}: {loja} nao vende a arca" for j, loja in LOJAS.items() if "uvarca" not in [i for i, _q, _f in ler_sto(l.ler(loja, "sto"))[2]]]
    if (tipo := l.ler("uvarca", "sto")[8]) != 5:
        ruim.append(f"a arca saiu do tipo {tipo}, e bolsa e 5")
    if not m or int(m[1]) != QUANTOS:
        ruim.append(f"a tela mostrou {m and m[1]} de {QUANTOS}")
    if antes != depois:
        ruim.append(f"o conteudo mudou: sumiu {dict(antes - (depois or type(antes)()))}")
    if pas.ler(s)["itens"].get("UVARCA", 0) != 2:
        ruim.append("a equipe nao ficou com as duas arcas")
    print(*ruim or [f"a arca abriu com {QUANTOS} objetos, o save guarda todos, e ela esta a venda nos {len(LOJAS)} jogos"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
