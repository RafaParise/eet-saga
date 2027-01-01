#!/usr/bin/env python3
"""provar_livros.py - P233, numa COPIA com os livros instalados: cada jogo entrega o diario dele, e o livro mostra as anotacoes certas

  python3 provar_livros.py COPIA DESTINO [--so-comparar] [--classica]     ~4 min

Entra numa area de cada um dos sete jogos, anota no diario tres missoes de cada jogo (mais uma nota do jogador e uma anotacao emendada por ele), grava, abre a mochila, clica em
"Abrir o diario" na descricao do livro de Shadows of Amn e passa os sete livros na tela, com foto de cada. O diario do jogo NAO e aberto antes: o livro tem de se virar sozinho.
O que cada livro mostrou se compara com o diario do save, pela tabela instalada.
--classica: a partida roda na interface de antes (a que o iwd2_ui guardou ao entrar: menu e artes), com a janela que o componente 1760 poe nela; a foto tem de ter fundo.
Saida 0 = certo; 1 = livro que faltou, veio repetido ou mostrou anotacao errada; 2 = sem prova.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diario_saga as d  # noqa: E402
import foto_jogo as f  # noqa: E402
import livros_da_saga as s  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_diario_iwd as di  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_talentos_menu as tm  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from matriz_mods import JOGOS, jogo_da_area  # noqa: E402

E = p.r.eval_
# uma de cada jogo, e a volta a um lugar calmo. A dos Black Pits e a OH9350: OH8000 e OH9310 abrem cena na chegada, e em cena o relogio da prova para (26/12: parou no lugar 3)
AREAS = ("BG4500", "OH9350", "BD1000", "AR0700", "AR5000", "IW1000", "ID1000", "BG4500")
NO_CLIQUE = 4  # o livro aberto pelo botao de verdade
GANCHOS = {**di.GANCHOS, "name 'UV_LIVRO'": "uvTick()", "name 'ITEM_DESCRIPTION'": "uvTick()"}
LUA = """
function uvMostra(onde)
  local por = {}
  for _, x in ipairs(uvLivroTodas()) do
    local j = x.jogo or 0
    por[j] = por[j] or {}
    table.insert(por[j], x.ref)
  end
  for j = 0, 7 do
    local t = por[j] or {}
    for i = 1, #t, 15 do uvLog(onde .. ' livro ' .. j .. ' refs ' .. table.concat(t, ',', i, math.min(i + 14, #t))) end
  end
end
function uvDescreve(n)
  for nome, e in pairs(characters[id].equipment) do
    if type(e) == 'table' and e.item and e.item.res and tostring(e.item.res):lower() == 'uvlivr' .. n then
      showItemDescriptionInventory(nome)
      uvLog('botao ' .. tostring(itemDescRightButtonEnabled()) .. ' [' .. tostring(itemDescRightButtonText()) .. ']')
      return
    end
  end
  uvLog('ERRO o livro ' .. n .. ' nao esta na mochila')
end
"""


def escolher(jogo, como, de):
    """{jogo: [tres anotacoes de missoes diferentes, de lugar provado]}"""
    out = {j: [] for j in JOGOS}
    vistas = set()
    for r in sorted(jogo):
        if como[r] == "lugar" and de.get(r) and de[r] not in vistas and len(out[jogo[r]]) < 3:
            vistas.add(de[r])
            out[jogo[r]].append(r)
    return out


def roteiro_do_mago(refs, paginas):
    """[[anotacoes]] na ordem da viagem: a saga, a partida, o Vale 1, a volta, a partida, o Vale 2, a volta (P290, P291); sem paginas registradas, so as anotacoes dos jogos"""
    por = {papel: sorted(j for j, (x, _) in paginas.items() if x == papel) for papel in ("abre", "fecha")}
    fora = [r for j in JOGOS if j not in ("IWD1", "IWD2") for r in refs[j]]
    if len(por["abre"]) < 2 or len(por["fecha"]) < 2:
        return [fora + refs["IWD1"] + refs["IWD2"]]
    fecha = {paginas[j][1]: j for j in por["fecha"]}
    return [fora, [por["abre"][0]], refs["IWD1"], [fecha["IWD1"]], [por["abre"][1]], refs["IWD2"], [fecha["IWD2"]]]


def fases(blocos):
    """[(ms, Lua)]"""
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    for k, a in enumerate(AREAS, 1):
        fs += [(12000, f"C:MoveToArea('{a}')"), (500, f"uvLog('lugar {k}')")]
    fs += [(1500, " ".join(E(f"AddJournalEntry({r},{'QUEST' if len(refs) > 1 else 'INFO'})") for r in refs[k:k + 12])) for refs in blocos for k in range(0, len(refs), 12)]
    fs += [(5000, E("SaveGame(1)")), (2500, "for n = 1, 7 do uvLog('ganhou ' .. n .. ' ' .. uvLe('UVLIVR' .. n)) end uvMostra('fechado')")]
    fs = [(ms, pe.SOLTA + x) for ms, x in fs]
    fs += [(9000, "uvLog('abra a mochila')"), (12000, f"uvDescreve({NO_CLIQUE})"), (500, "uvLog('aberto ' .. uvLivroAtual .. ' com ' .. uvLivroConta)")]
    for n in range(1, 8):
        fs += [(3500, f"uvLivroAtual = {n} uvLivroMonta({n}) uvLog('tela {n} com ' .. uvLivroConta .. ' [' .. uvLivroNomes[{n}] .. '] ' .. uvLivroResumo())")]
    return [*fs, (4000, "uvLog('fim')")]


def passos(botao="uvTintaUsa", janela="UV_LIVRO"):
    vai = "".join(f"log:UVREF.lugar.{k} " * 2 for k in range(1, len(AREAS) + 1))
    return (vai + f"log:UVREF.ganhou.7 saves:s,1 log:UVREF.abra {f.MOCHILA} espera:3 foto:mochila log:UVREF.botao espera:2 foto:descricao clique:ITEM_DESCRIPTION/" + botao + " espera:2 foto:clicado "
            + "".join(f"log:UVREF.tela.{n} espera:1 foto:livro{n} " for n in range(1, 8)) + "log:UVREF.fim clique:" + janela + "/DONE_BUTTON espera:1.5 foto:fechado")


def na_mochila(save):
    """{numero do livro: quantos o protagonista tem}"""
    b = can.equipe(save)[1]
    o, n = struct.unpack_from("<II", b, 0x2BC)
    out = dict.fromkeys(range(1, 8), 0)
    for i in range(n):
        if m := re.fullmatch(rb"uvlivr([1-7])", b[o + 20 * i:o + 20 * i + 8].split(b"\0")[0].lower()):
            out[int(m[1])] += 1
    return out


def julgar(linhas, diario, mochila, fx, paginas=None):
    """[defeito]; diario = {numero: ...} do save; fx = a tabela instalada; paginas = as do mago, que tem lugar proprio"""
    paginas = paginas or {}
    log = "\n".join(linhas)
    ruim = [x for x in linhas if x.startswith("ERRO")]
    for n, j in enumerate(JOGOS, 1):
        if f"ganhou {n} 1" not in linhas:
            ruim.append(f"{j}: nenhuma area entregou o livro")
        if mochila[n] != 1:
            ruim.append(f"{j}: {mochila[n]} livros na mochila")
    mostrou = {n: [int(r) for x in re.findall(rf"^fechado livro {n} refs (.*)$", log, re.M) for r in x.split(",")] for n in range(8)}
    todas = [r for v in mostrou.values() for r in v]
    if sorted(todas) != sorted(diario):
        ruim.append(f"o diario tem {len(diario)} anotacoes e os livros mostram {len(todas)}: faltam {sorted(set(diario) - set(todas))[:8]}, sobram {sorted(set(todas) - set(diario))[:8]}")
    if mostrou[0]:
        ruim.append(f"sem livro: {mostrou[0][:8]}")
    for n, j in enumerate(JOGOS, 1):
        if errada := [r for r in mostrou[n] if r < s.DO_JOGADOR and r not in paginas and s.pela_tabela(fx, r) != j]:
            ruim.append(f"{j}: anotacao de outro jogo {errada[:8]}")
        if not (x := re.search(rf"^tela {n} com (\d+) ", log, re.M)) or int(x[1]) != len(mostrou[n]) or not mostrou[n]:
            ruim.append(f"{j}: a tela mostrou {x[1] if x else 'nada'}, esperava {len(mostrou[n])} (e mais de zero)")
    for n, j in ((6, "IWD1"), (7, "IWD2")) if paginas else ():
        v = mostrou[n] or [0]
        if paginas.get(v[0], ("",))[0] != "abre":
            ruim.append(f"{j}: o livro nao abre com a pagina do mago, abre com {v[0]}")
        if paginas.get(v[-1]) != ("fecha", j):
            ruim.append(f"{j}: o livro nao fecha com a pagina do mago, fecha com {v[-1]}")
    if fora := [r for n in range(6) for r in mostrou[n] if r in paginas]:
        ruim.append(f"pagina do mago fora dos livros dos Vales: {fora}")
    if "botao true [Abrir o diário]" not in linhas:
        ruim.append("a descricao do livro nao tem o botao Abrir o diario")
    if f"aberto {NO_CLIQUE} com {len(mostrou[NO_CLIQUE])}" not in linhas:
        ruim.append("o clique no botao nao abriu o livro")
    return ruim


def classica(copia):
    """{arquivo: bytes}: a interface de antes do iwd2_ui, com a janela do livro posta pelo WeiDU"""
    guarda = copia / "iwd2_ui/backup/0"
    menu = (guarda / "ui.menu").read_text(encoding="utf-8", errors="surrogateescape")
    um, dois, fora = tm.no_weidu(copia, menu, "livros_saga.tph", {n: (tm.it.LIB / n).read_text(encoding="utf-8") for n in ("livros.menu", "livrosescuro.menu")})
    if um != dois or fora != menu.encode("utf-8", "surrogateescape"):
        sys.exit("ERRADO: reinstalar soma, ou desinstalar nao devolve o ui.menu")
    lua = next(x for x in (copia / "override").iterdir() if x.name.lower() == "m_uvlivr.lua")
    return {copia / "override" / x.name: x.read_bytes() for x in guarda.iterdir() if x.suffix.lower() in (".mos", ".bam", ".png")} | {copia / "override/ui.menu": um, lua: (tm.it.LIB / "livros.lua").read_bytes()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--classica", action="store_true")
    o = ap.parse_args(argv)
    l = Leitor(o.copia)
    fx = s.lida(l.over[s.TABELA].read_text(encoding="utf-8")) if s.TABELA in l.over else sys.exit("esta copia nao tem os livros instalados")
    paginas = s.paginas_lidas(l.over[s.PAGINAS].read_text(encoding="utf-8")) if s.PAGINAS in l.over else {}
    log = o.destino / "livros.txt"
    if not o.so_comparar:
        voto, de = s.provas(l)
        jogo, como, _ = s.classificar(voto, de)
        refs = escolher(jogo, como, de)
        print("anotacoes:", refs)
        base = o.destino / "partida"
        shutil.rmtree(base, ignore_errors=True)
        o.destino.mkdir(parents=True, exist_ok=True)
        d.marcar(can.BASE, base)
        r = p.rodar(o.copia, o.destino, {"livros": fases(roteiro_do_mago(refs, paginas))}, {"livros": passos(*(("itemDescRightButtonText", "UV_LIVRO_ESCURO") if o.classica else ()))}, base=base, ganchos={**GANCHOS, **({"name 'UV_LIVRO_ESCURO'": "uvTick()"} if o.classica else {})}, extra=LUA, juntos=1, prazo=600, postos=(lambda: classica(o.copia.resolve())) if o.classica else None)
        log.write_text("\n".join(r["livros"]), encoding="utf-8")
    linhas = log.read_text(encoding="utf-8").splitlines()
    save = pe.novo_em(o.destino / "livros/s", None) if (o.destino / "livros/s").is_dir() else None
    if not save or "fim" not in linhas:
        print("SEM PROVA: a partida nao chegou ao fim", *linhas[-6:], sep="\n  ")
        return 2
    ruim = julgar(linhas, d.ler(save)["diario"], na_mochila(save), fx, paginas)
    print(*(ruim or ["livros certos: os sete entregues e cada anotacao no livro do jogo dela"]), sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
