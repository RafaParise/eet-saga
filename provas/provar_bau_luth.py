#!/usr/bin/env python3
"""provar_bau_luth.py - numa COPIA: o bau que Luth guarda aceita e devolve tudo igual? (P282; pc-linux, 27/12/2026)

O heroi recebe 40 flechas, uma varinha com 3 cargas, 5 pocoes, um amuleto nao identificado, uma bolsa de gemas e uma de municao, as duas com coisas dentro.
Abre o UVBAU1 por StartStore, deposita pela tela o que ela deixar, salva, abre outra vez, tira tudo e salva. Compara nome, quantidade, cargas e marcas de cada item, e o conteudo das bolsas.
Uso: ~/.cache/eet-vaga.sh python3 provar_bau_luth.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = tudo entrou e saiu igual; 1 = algo nao entrou, mudou ou sumiu; 2 = sem prova
"""
import argparse
import collections
import re
import shutil
import struct
import sys
from pathlib import Path

import guarda_data as md
import provar_ida_ao_vale as t
import roteiro_consertado as rc
import provar_compra as co  # noqa: E402
import provar_passagem as pas  # noqa: E402

sys.path.insert(0, str(Path(__file__).with_name("univo_vidente")))
import instalar  # noqa: E402
sys.path.append(str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"))
import saves_rapidos  # noqa: E402

E, v = t.r.eval_, t.v
LIB = Path(__file__).with_name("univo_vidente") / "lib"
DADOS = [("AROW02", 40), ("WAND02", 3), ("POTN08", 5), ("BAG02", 0), ("BAG03", 0)]
SEM_NOME = "AMUL14"  # nasce nao identificado
DENTRO = {"BAG02.STO": [("MISC18", 3), ("MISC21", 1)], "BAG03.STO": [("AROW03", 20), ("BULL02", 7)]}
NOSSOS = {n for n, _ in DADOS} | {SEM_NOME}
LUA = r"""
function uvPoe()
  if not store or not store.groupItems then uvLog('BAU NAO ABRIU') return end
  uvLog('bau aberto, bolsa ' .. tostring(storeScreen:IsContainer()) .. ', tem ' .. #store.storeItems)
  for i, x in ipairs(store.groupItems) do
    uvLog('grupo ' .. i .. ' ' .. tostring(x.label) .. ' vale ' .. tostring(x.valid) .. ' bolsa ' .. tostring(x.item.isBag) .. ' n ' .. tostring(x.item.count) .. ' ' .. tostring(x.numInStock))
    if x.valid ~= 0 then
      storeScreen:SelectGroupItem(i - 1, true)
      local n = math.max(x.item.count or 0, x.numInStock or 0)
      if n > 1 then storeScreen:SetGroupItemCount(i - 1, n) end
    end
  end
end
function uvTira()
  if not store or not store.storeItems then uvLog('BAU NAO ABRIU') return end
  uvLog('bau reaberto, tem ' .. #store.storeItems)
  for i, x in ipairs(store.storeItems) do
    storeScreen:SelectStoreItem(i - 1, true)
    if x.maxCount > 1 then storeScreen:SetStoreItemCount(i - 1, x.maxCount) end
  end
end
"""


def fases():
    da = " ".join(E(f'GiveItemCreate("{n}",Player1,{q},0,0)') for n, q in DADOS) + " " + E(f'ActionOverride(Player1,CreateItem("{SEM_NOME}",0,0,0))')
    abre, salva = E('ActionOverride(Player1,StartStore("UVBAU1",Player1))'), E("SaveGame(1)")
    return [(3000, da), (5000, "uvLog('antes.') " + salva), (6000, "uvLog('abre') " + abre), (4000, "uvPoe()"), (3000, "uvLog('deposita') storeScreen:OnSellItemButtonClick()"), (3000, "uvLog('fecha1.')"),
            (9000, "uvLog('guardou.') " + salva), (6000, "uvLog('reabre') " + abre), (4000, "uvTira()"), (3000, "uvLog('retira') storeScreen:OnBuyItemButtonClick()"), (3000, "uvLog('fecha2.')"),
            (9000, "uvLog('tirou.') " + salva), (5000, "uvLog('fim')")]


def lua():
    return t.r.MOTOR + LUA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n"


PASSOS = (f"log:UVREF.antes[.] espera:4 saves:antes,0 log:UVREF.deposita espera:1 foto:deposito log:UVREF.fecha1[.] clique:{co.PRONTO} log:UVREF.guardou[.] espera:4 saves:guardou,0 "
          f"log:UVREF.retira espera:1 foto:retirada log:UVREF.fecha2[.] clique:{co.PRONTO} log:UVREF.tirou[.] espera:4 saves:tirou,0 log:UVREF.fim foto:fim")


def linha(b, o):
    """(nome, tres quantidades, marcas) de um item, na ficha ou na loja: o comeco dos dois registros e igual"""
    q1, q2, q3, m = struct.unpack_from("<HHHI", b, o + 10)
    return b[o:o + 8].split(b"\0")[0].decode("latin1").upper(), q1, q2, q3, m


def do_heroi(gam):
    o, _n = struct.unpack_from("<II", gam, 0x20)
    i = next(o + 352 * k for k in range(_n) if struct.unpack_from("<H", gam, o + 352 * k + 2)[0] == 0)
    co_, ct = struct.unpack_from("<II", gam, i + 4)
    f = gam[co_:co_ + ct]
    a, n = struct.unpack_from("<II", f, 0x2BC)
    return collections.Counter(linha(f, a + 20 * k) for k in range(n))


def da_loja(b):
    """a loja guarda a pilha no estoque (40 flechas = 1 na quantidade e 40 no estoque): devolve como o item na mochila"""
    a, n = struct.unpack_from("<II", b, 0x34)
    c = collections.Counter()
    for k in range(n):
        x, estoque = linha(b, a + 28 * k), struct.unpack_from("<I", b, a + 28 * k + 20)[0]
        c[(x[0], estoque, *x[2:]) if estoque > 1 else x] += 1
    return c


def no_bau(k, bau):
    """item sem carga entra com 0 e a loja escreve 1; o resto tem de ser igual"""
    return any((z[0], max(z[1], 1), *z[2:]) == (k[0], max(k[1], 1), *k[2:]) for z in bau)


def ultimo(pasta):
    """o save mais novo, pela funcao comum da EET: nem o relogio (empata e recua 1 ponto) nem o numero (o motor gira em 4 nomes e o 5o save cai por cima do 1o; 01/01/2027, `cais-andar` lido sempre no `-4`)"""
    return saves_rapidos.mais_novo(p for p in Path(pasta).glob("000000001-*") if p.is_dir())


def ler(save):
    s = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())
    return {"heroi": do_heroi(v.gam_de(save).read_bytes()), "bau": da_loja(s["UVBAU1.STO"]) if "UVBAU1.STO" in s else collections.Counter(),
            "bolsas": {n: pas.itens_sto(s[n]) if n in s else None for n in DENTRO}}


def julgar(x):
    """x = {parada: ler(save)}"""
    if falta := [n for n in ("antes", "guardou", "tirou") if n not in x]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    nosso = lambda c: collections.Counter({k: q for k, q in c.items() if k[0] in NOSSOS})  # noqa: E731
    a, g, d = (x[n] for n in ("antes", "guardou", "tirou"))
    quem = nosso(a["heroi"])
    if {k[0] for k in quem} != NOSSOS:
        return [f"SEM PROVA: o heroi nao recebeu {sorted(NOSSOS - {k[0] for k in quem})}"]
    # a tela nao oferece bolsa neste tipo de loja (medido em 27/12, DESENHO.md): ela fica com o heroi, inteira; quem a recolhe e a conversa do Luth (provar_luth_1281, provar_cais)
    ruim = [f"nao entrou no bau: {k[0]}" for k in sorted(quem) if k[0] + ".STO" not in DENTRO and k[0] in {z[0] for z in g["heroi"]}]
    ruim += [f"mudou dentro do bau: {k} virou {[z for z in g['bau'] if z[0] == k[0]]}" for k in sorted(quem) if k[0] not in {z[0] for z in g["heroi"]} and not no_bau(k, g["bau"])]
    ruim += [f"saiu diferente: {k} virou {[z for z in d['heroi'] if z[0] == k[0]]}" for k in sorted(quem) if k not in d["heroi"]]
    ruim += [f"a bolsa {n} tinha {dict(b or {})} e tem {dict(x[p]['bolsas'][n] or {})} ({p})" for n, b in a["bolsas"].items() for p in ("guardou", "tirou") if x[p]["bolsas"][n] != b]
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so em copia _prova-*")
        ov = a.copia / "override"
        menu, alvo = ov / "ui.menu", ov / t.r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(t.BASE, base)
        l = t.Leitor(a.copia)
        sav = pas.arquivo(base, "baldur.sav")
        for n, itens in DENTRO.items():
            sav.write_bytes(pas.por_no_sav(sav.read_bytes(), n, pas.encher(l.ler(n[:-4].lower(), "sto"), itens)))
        tph = a.destino / "bau.tph"
        tph.write_text("OUTER_SPRINT uv_bau_nome ~Baú do Luth~\n" + (LIB / "bau.tph").read_text(encoding="utf-8"), encoding="utf-8")
        novos = {} if instalar.ja_tem(a.copia) else {n: b for n, (b, _t) in rc.consertar(a.copia, tph, (), outros=("uvbau1.sto", "uvbau2.sto"), juntos=("bag04.sto",)).items()}
        original = md.le(menu)
        try:
            for n, b in novos.items():
                (ov / n).write_bytes(b)
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(t.r.gancho(original.decode("utf-8"), co.GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", base, "uvN=1", (v.ABRE + PASSOS).split(), ["--sem-depuracao"])
        finally:
            md.devolve(menu, original)
            alvo.unlink(missing_ok=True)
            for n in novos:
                (ov / n).unlink(missing_ok=True)
    registro = a.destino / "partida/jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: nao ha registro da partida em {registro}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ((?:grupo|bau|BAU|ERRO).*)", log), sep="\n")
    x = {n: ler(s) for n in ("antes", "guardou", "tirou") if (s := ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: heroi {sorted(k for k in z['heroi'] if k[0] in NOSSOS)} | bau {sorted(z['bau'])} | bolsas { {k: dict(b or {}) for k, b in z['bolsas'].items()} }")
    ruim = julgar(x)
    print(*ruim or ["tudo entrou e saiu igual, bolsas com o conteudo"], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
