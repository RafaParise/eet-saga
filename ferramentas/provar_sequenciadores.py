#!/usr/bin/env python3
"""provar_sequenciadores.py - P180, numa COPIA: um mago DA EQUIPE monta e solta os seis feiticos que abrem a janela de montar (Sequenciador Menor, o de classe, Sequenciador, Gatilho, Contingencia e Cadeia)

A multidao do provar_estresse_feiticos.py nao pode lanca-los: quem nao e da equipe nao tem ficha na tela de magias. Aqui cada um abre a janela, recebe as magias pelo mesmo caminho do clique, e PRONTO.
O motor diz quantas ficaram guardadas (characters[id].sequencerSpells e contingencySpells); o sequenciador e solto num inimigo e tem de sair da lista; a contingencia tem de continuar na lista depois de gravar e recarregar.
Uso: python3 provar_sequenciadores.py COPIA DESTINO --equipe SAVE [--so-comparar]   (~3 min)
     python3 provar_sequenciadores.py COPIA --quem-mais    so le: criatura, roteiro ou conversa que mande alguem de FORA da equipe lancar um dos seis (saida 1 se houver)
     python3 provar_sequenciadores.py COPIA --linhas    so le: feitico que abre a janela sem linha em mageBookStrings, que FECHA o jogo ao usar, ou cujo par "D" solta o sequenciador de OUTRO feitico (o OHPMYS6 do Paladino de Mystra, ate 26/12)
Saida 0 = os seis montados, soltos e guardados; 1 = algum falhou; 2 = a partida nao acabou.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatilhos_chefes as gc  # noqa: E402
import historia_intacta as h  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, EU = pn.E, pn.LANCA
SEQ = {"OHPMYS6": 2, "SPWI420": 2, "SPWI710": 3, "SPWI809": 3}  # {feitico: quantas magias guarda}
CONT = {"SPWI617": 1, "SPWI908": 3}
FERE, PROTEGE = "SPWI112", "SPWI212"
LIVRO = {FERE: (1, 14), PROTEGE: (2, 6)}  # {magia: (nivel, quantas memorizadas)}
NUMERO = {"PR": 1000, "WI": 2000, "IN": 3000, "CL": 4000}
LUA = r"""
function uvJanela() return Infinity_IsMenuOnStack('MAGE_CHOOSE_CONTINGENCY') end
function uvEnche(q)
  if not uvJanela() or #sequencerSpells >= #bottomSpellsPlaceHolder then return end
  for n = 1, 9 do
    for _, m in pairs(characters[id].mageSpells[n] or {}) do
      if string.upper(m.resref) == q and m.castableCount > 0 then
        setMageBookLevel(n, true)
        if not mageScreen:SpellAllowedForContingency(m.level, m.resref) then uvLog('nao deixou ' .. q) return end
        mageScreen:SequenceSpell(m.resref, m.masterResref)
        return
      end
    end
  end
  uvLog('sem ' .. q .. ' no livro')
end
function uvPronto(s)
  if not uvJanela() then uvLog('montou ' .. s .. ' sem janela') return end
  currentContingencyCondition, currentContingencyTarget = 1, 1
  uvLog('montou ' .. s .. ' ' .. #sequencerSpells .. '/' .. #bottomSpellsPlaceHolder .. ' ' .. tostring(contingencyComplete()))
  Infinity_PopMenu() mageScreen:DoneSequencingSpells() e:SelectEngine(worldScreen)
end
function uvGuardadas(quando)
  local f, a, b = characters[id], {}, {}
  for _, m in pairs(f.sequencerSpells) do a[#a + 1] = tostring(m.resref) end
  for _, m in pairs(f.contingencySpells) do b[#b + 1] = tostring(m.resref) end
  uvLog('guarda ' .. quando .. ' seq ' .. #a .. ' cont ' .. #b .. ' ' .. table.concat(a, ',') .. ' ' .. table.concat(b, ','))
end
"""


def por_livro(b):
    """a ficha com as magias do LIVRO sabidas e memorizadas; as tabelas novas vao para o fim do arquivo"""
    b = bytearray(b)
    nv = {n: (r, q) for r, (n, q) in LIVRO.items()}
    sabe = b"".join(struct.pack("<8sHH", r.encode(), n - 1, 1) for r, (n, _) in LIVRO.items())
    vagas, reza, k = b"", b"", 0
    for tipo, niveis in ((0, 7), (1, 9), (2, 1)):
        for n in range(1, niveis + 1):
            r, q = nv.get(n, ("", 0)) if tipo == 1 else ("", 0)
            vagas += struct.pack("<HHHHII", n - 1, q, q, tipo, k, q)
            reza += struct.pack("<8sI", r.encode(), 1) * q
            k += q
    for campo, dados, tam in ((0x2A0, sabe, 12), (0x2A8, vagas, 16), (0x2B0, reza, 12)):
        struct.pack_into("<II", b, campo, len(b), len(dados) // tam)
        b += dados
    return bytes(b)


PASSOS = " ".join(f"{f'log:UVREF.montou.{s} ' * 2}foto:{s}" for s in {**SEQ, **CONT}) + " log:UVREF.fim log:UVREF.fim saves:s0,0"  # cada log: espera so 40 s


def fases():
    salva, olha = E("SaveGame(1)"), "e:SelectEngine(mageScreen) Infinity_OnPortraitLClick(1)"
    volta = "e:SelectEngine(worldScreen)"

    def monta(s, n, com):
        return [(9000, E(f'ActionOverride("{EU}",ForceSpellRES("{s}","{EU}"))')), *[(700, f"uvEnche('{com}')")] * n, (900, f"uvPronto('{s}')"), (3000, ""),
                (1500, olha), (700, f"uvGuardadas('{s}')"), (1500, volta)]
    fs = [(1500, "uvLog('comeca')"), (900, E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{pn.PERTO}],0))')), (3000, salva)]
    for s, n in SEQ.items():
        fs += monta(s, n, FERE) + [(7000, E(f'ActionOverride("{EU}",ForceSpellRES("{s}D","uvalvoa"))')), (1500, olha), (700, f"uvGuardadas('{s}-solto')"), (1500, volta)]
    fs += [(3000, salva)]
    for s, n in CONT.items():
        fs += monta(s, n, PROTEGE)
    fs += [(5000, salva), (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')), (12000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-3')"),
           (1500, olha), (700, "uvGuardadas('recarregou')"), (1500, volta), (3000, salva), (500, "uvLog('fim')")]
    return [(ms, ("" if "uvEnche" in x or "uvPronto" in x or "mageScreen" in x or "uvGuardadas" in x else pe.SOLTA) + x) for ms, x in fs]


def conferir(linhas):
    """[(estado, texto)] a partir das linhas UVREF"""
    montou = {m[1]: (m[2], m[3], m[4]) for x in linhas if (m := re.match(r"montou (\S+) (?:(\d+)/(\d+) (\w+)|sem janela)", x))}
    guarda = {m[1]: (int(m[2]), int(m[3])) for x in linhas if (m := re.match(r"guarda (\S+) seq (\d+) cont (\d+)", x))}
    out = [("ERRO", x) for x in linhas if x.startswith("ERRO")]
    for s, n in {**SEQ, **CONT}.items():
        if s not in montou:
            out.append(("SEM PROVA", f"{s}: a partida nao chegou la"))
        elif montou[s] != (str(n), str(n), "true"):
            out.append(("ERRO", f"{s}: a janela {'nao abriu' if montou[s][0] is None else 'ficou com %s de %s magias' % montou[s][:2]}, esperava {n}"))
        elif s in SEQ:
            tem, solto = guarda.get(s, (0, 0))[0], guarda.get(f"{s}-solto", (-1, 0))[0]
            out.append(("ok" if tem == 1 and solto == 0 else "ERRO", f"{s}: montado com {n} magias; guardado {tem}, depois de solto {solto}"))
        else:
            quer = list(CONT).index(s) + 1
            tem = guarda.get(s, (0, 0))[1]
            out.append(("ok" if tem == quer else "ERRO", f"{s}: montada com {n} magia(s); contingencias guardadas {tem}, esperava {quer}"))
    if "recarregou" in guarda:
        out.append(("ok" if guarda["recarregou"] == (0, len(CONT)) else "ERRO", f"depois de gravar e recarregar: {guarda['recarregou'][1]} contingencias, {guarda['recarregou'][0]} sequenciadores"))
    else:
        out.append(("SEM PROVA", "nao recarregou"))
    return out


def lanca_um_dos_seis(acao, magicas):
    """o feitico que a acao de roteiro manda lancar, se for um dos seis (por nome ou por numero do spell.ids)"""
    m = re.match(r"(\d+)OB", acao)
    if not m or int(m[1]) not in magicas:
        return None
    seis = {**SEQ, **CONT}
    if n := next((t.upper() for t in re.findall(r'"([^"]*)"', acao) if t.upper() in seis), None):
        return n
    num = re.split(r"OB ", acao)[-1].split('"')[0].split()[:1]
    return next((s for s in seis if (k := re.fullmatch(r"SP(PR|WI|IN|CL)(\d+)", s)) and num == [str(NUMERO[k[1]] + int(k[2]))]), None)


def quem_mais(copia):
    """([(onde, o que)] de quem manda lancar um dos seis; {fonte: quantas acoes de feitico foram lidas})"""
    l = Leitor(copia)
    magicas = {k for k, n in gc.ids(l, "action").items() if "spell" in n}
    out, lidas = [], {"roteiro": 0, "conversa": 0}
    for n in l.nomes("bcs"):
        for i, (_, resp) in enumerate(h.bcs(l.ler(n, "bcs"))):
            for a in (a for _, z in resp for a in z):
                m = re.match(r"\d+", a)
                lidas["roteiro"] += bool(m) and int(m[0]) in magicas
                if s := lanca_um_dos_seis(a, magicas):
                    out.append((f"{n}.bcs#{i}", s))
    nomes = {s: s for s in {**SEQ, **CONT}}
    for x in (l.over["spell.ids"].read_bytes() if "spell.ids" in l.over else l.jogo.conteudo("spell", 0x3F0)).decode("latin-1").splitlines():
        if (m := re.match(r"\s*(\d+)\s+(\w+)", x)) and (s := lanca_um_dos_seis(f'{min(magicas)}OB {m[1]} ""', magicas)):
            nomes[m[2].upper()] = s
    for n in l.nomes("dlg"):
        for x in re.findall(r"[^\r\n]*Spell\w*\([^\r\n]*", l.ler(n, "dlg").decode("latin-1")):
            lidas["conversa"] += 1
            if s := next((s for k, s in nomes.items() if re.search(rf"\b{k}\b", x, re.I)), None):
                if not re.search(r"ActionOverride\((?:LastTalkedToBy|Player\d)", x, re.I):  # quem conversa e da equipe: tem ficha na tela
                    out.append((f"{n}.dlg", s))
    return out, lidas


def sem_linha(l):
    """feitico que abre a janela de montar (efeito 234 ou 257) e nao tem linha em mageBookStrings: usar fecha o jogo"""
    abre = set()
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if len(d) >= 0x72:
            o = struct.unpack_from("<I", d, 0x6A)[0]
            if any(struct.unpack_from("<H", d, k)[0] in (234, 257) for k in range(o, len(d) - 47, 48)):
                abre.add(n.upper())
    t = l.over["bgee.lua"].read_text(encoding="utf-8", errors="replace")
    tabela = t[t.index("mageBookStrings"):]
    return sorted(abre), sorted(n for n in abre if not re.search(rf"\b{re.escape(n)}\s*=\s*(?:{{|mageBookStrings)", tabela))


def solta_outro(l):
    """{feitico: o que o par "D" dele solta e tira} quando nao e ele mesmo: o sequenciador fica montado para sempre"""
    nomes, out = {n.upper(): n for n in l.nomes("spl")}, {}
    for n, arq in nomes.items():
        d = l.ler(arq, "spl")
        if len(d) < 0x72 or not any(op == 257 for op, _ in efeitos(d)):
            continue
        par = l.ler(nomes[n + "D"], "spl") if n + "D" in nomes else b""
        faz = {op: r for op, r in efeitos(par) if op in (258, 172)}
        if faz != {258: n, 172: n + "D"}:
            out[n] = faz
    return out


def efeitos(d):
    """[(opcode, recurso)] do feitico"""
    if len(d) < 0x72:
        return []
    o = struct.unpack_from("<I", d, 0x6A)[0]
    return [(struct.unpack_from("<H", d, k)[0], d[k + 20:k + 28].split(b"\0")[0].decode("latin-1").upper()) for k in range(o, len(d) - 47, 48)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path, nargs="?")
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--quem-mais", action="store_true")
    ap.add_argument("--linhas", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if a.linhas:
        abre, falta = sem_linha(Leitor(a.copia))
        print(f"{len(abre)} feiticos abrem a janela de montar; sem linha em mageBookStrings: {falta or 'nenhum'}")
        outro = solta_outro(Leitor(a.copia))
        print(f"par que solta outro sequenciador: {outro or 'nenhum'}")
        return int(bool(falta or outro)) if abre else 2
    if a.quem_mais:
        achou, lidas = quem_mais(a.copia)
        print(*(f"{o}: {s}" for o, s in achou), f"{len(achou)} lugar(es) fora da equipe; acoes de feitico lidas: {lidas}", sep="\n")
        return int(bool(achou)) if lidas["roteiro"] > 100000 and lidas["conversa"] > 500 else 2  # leu pouco = leitor cego, nao jogo limpo
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(a.base, base)
        gam = v.gam_de(base)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, por_livro(pn.ficha(molde, 1, (20, 0))))])))
        posto = a.copia / "override/uvmalva.cre"
        try:
            posto.write_bytes(pn.alvo(Leitor(a.copia), "a"))
            p.rodar(a.copia, a.destino, {"seis": fases()}, {"seis": PASSOS}, base=base, extra=LUA, postos=p.quieto(a.copia))
        finally:
            posto.unlink(missing_ok=True)
    registro = a.destino / "seis/jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    texto = (a.destino / "seis/jogo.log").read_text(encoding="utf-8", errors="replace")
    linhas = [x or "ERRO " + y for x, y in re.findall(r"UVREF (.*)|(nao veio no log.*|.*(?:attempt to(?! index field '\?')|syntax error|bad argument).*)", texto)]
    r = conferir(linhas)
    for estado, x in r:
        print(f"{estado:9} {x}")
    es = {e for e, _ in r}
    return 1 if "ERRO" in es else 2 if "SEM PROVA" in es else 0


if __name__ == "__main__":
    sys.exit(main())
