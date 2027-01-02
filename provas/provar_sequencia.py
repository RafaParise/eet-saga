#!/usr/bin/env python3
"""provar_sequencia.py - P138, numa COPIA: sequenciadores, contingencias e parada do tempo, pela tela do jogo e com o save conferido (pc-linux, 25/12/2026).

  menor, medio, gatilho   Sequenciador Menor, Sequenciador de Feiticos e Gatilho: guarda 2, 3 e 3 Projeteis Magicos na tela, solta num inimigo e mede o dano
  contingencia, cadeia    guarda Pele Rochosa (e mais duas na cadeia) para quando for atingido; um ogro bate; as magias tem de estar em quem lancou, e a contingencia gasta
  tempo, sombra           Parar o Tempo e Passo da Sombra: enquanto dura, o ogro que vinha batendo nao tira vida de ninguem; depois volta a bater
  limitado, desejo, planos   Desejo Limitado, Desejo e Contatar Outros Planos: quem vem conversa, a conversa vai ate o fim pela ultima resposta, e ele vai embora
  almas, almas-norte   Devorador de Almas (SPWI628 e UVW628, os dois nomes que o jogador lanca) num ogro com 5 de vida: ele morre e a caveira vem para o nosso lado, com o prazo dos dados
Uso: python3 provar_sequencia.py COPIA DESTINO [--base SAVE] [--equipe SAVE] [--casos menor,tempo] [--so-comparar] [--juntos 1]
Saida 0 = tudo certo; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import collections
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_risco as r  # noqa: E402

mm, v, p, E, LANCA, ALVO = r.mm, r.v, r.p, r.E, r.LANCA, r.mm.ALVO
LIVRO = {1: [("SPWI112", 9), ("SPWI114", 2)], 2: [("SPWI212", 2)], 4: [("SPWI408", 2)]}
SEQ = {"menor": ("SPWI420", 2), "medio": ("SPWI710", 3), "gatilho": ("SPWI809", 3)}
CONT = {"contingencia": ("SPWI617", ["SPWI408"]), "cadeia": ("SPWI908", ["SPWI408", "SPWI212", "SPWI114"])}
TEMPO = {"tempo": "SPWI909", "sombra": "SPSD02"}
FALA = {"limitado": ("SPWI722", "ISH01"), "desejo": ("SPWI919", "ISH02"), "planos": ("IDWI517", "OPSPIR")}
ALMAS = {"almas": "SPWI628", "almas-norte": "UVW628"}
CASOS = [*SEQ, *CONT, *TEMPO, *FALA, *ALMAS]
AJUDA = r"""
function uvPoe(nivel, magia)
  setMageBookLevel(nivel, true)
  for _, s in pairs(bookSpells or {}) do
    if string.upper(tostring(s.resref)) == magia then mageScreen:SequenceSpell(s.resref, s.masterResref) uvLog('pos ' .. magia) return end
  end
  uvLog('NAO ACHOU ' .. magia .. ' entre ' .. tostring(#(bookSpells or {})))
end
function uvQuando(texto)
  for i, c in ipairs(contingencyConditions or {}) do
    local t = tostring(Infinity_FetchString(c.strref))
    uvLog('condicao ' .. i .. ' ' .. t)
    if currentContingencyCondition == 0 and string.find(string.lower(t), texto, 1, true) then currentContingencyCondition = i uvLog('escolheu a condicao ' .. i) end
  end
  for i, c in ipairs(contingencyTargets or {}) do uvLog('alvo ' .. i .. ' ' .. tostring(Infinity_FetchString(c.strref))) end
  currentContingencyTarget = 1
end
function uvFecha()
  uvLog('completa ' .. tostring(contingencyComplete()) .. ' com ' .. tostring(#(bottomSpells or {})))
  Infinity_PopMenu() mageScreen:DoneSequencingSpells() e:SelectEngine(worldScreen)
end
function uvConversa()
  local n = #(worldPlayerDialogChoices or {})
  if uvVista ~= n .. tostring(worldNPCDialogText) then
    uvVista = n .. tostring(worldNPCDialogText)
    uvLog('conversa ' .. n .. ' respostas: ' .. string.sub(string.gsub(tostring(worldNPCDialogText), '\n', ' '), 1, 160))
  end
  return uvFala()
end
function uvGuardadas()
  for _, k in ipairs({'sequencerSpells', 'contingencySpells'}) do for i, s in ipairs(characters[id][k] or {}) do uvD(k .. i, s) end end
end
"""


def com_livro(ficha, livro):
    """a ficha com estas magias de mago conhecidas e memorizadas: {nivel: [(magia, vezes)]}; tabelas novas no fim do arquivo"""
    b = bytearray(ficha)
    conhece, info, tem = b"", b"", b""
    n = 0
    for tipo, niveis in ((0, 7), (1, 9), (2, 1)):
        for nv in range(1, niveis + 1):
            aqui = livro.get(nv, []) if tipo == 1 else []
            k = sum(q for _, q in aqui)
            info += struct.pack("<HHHHII", nv - 1, k, k, tipo, n, k)
            n += k
            for spl, q in aqui:
                conhece += struct.pack("<8sHH", spl.encode(), nv - 1, 1)
                tem += struct.pack("<8sI", spl.encode(), 1) * q
    for campo, dados, cada in ((0x2A0, conhece, 12), (0x2A8, info, 16), (0x2B0, tem, 12)):
        struct.pack_into("<II", b, campo, len(b), len(dados) // cada)
        b += dados
    return bytes(b)


def memorizadas(f, spl):
    o, n = struct.unpack_from("<II", f, 0x2B0)
    return sum(r.TEXTO(f[z:z + 8]) == spl and struct.unpack_from("<I", f, z + 8)[0] & 1 for z in range(o, o + 12 * n, 12))


def nela(f, op=None, fonte=None):
    """efeitos gravados na ficha: [(op, p1, p2, recurso, fonte)]"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = [(struct.unpack_from("<I", f, z + 8)[0], *struct.unpack_from("<iI", f, z + 0x14), r.TEXTO(f[z + 0x28:z + 0x30]), r.TEXTO(f[z + 0x8C:z + 0x94])) for z in range(o, o + 264 * n, 264)]
    return [e for e in out if (op is None or e[0] == op) and (fonte is None or e[4] == fonte)]


SALVA = E("SaveGame(1)")
OGRO = E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{mm.PERTO}],0))')
EU = lambda s: E(f'ActionOverride("{LANCA}",ReallyForceSpellRES("{s}",Myself))')  # noqa: E731
BATE = lambda q: E(f'ActionOverride("uvalvoa",AttackReevaluate("{q}",3000))')  # noqa: E731
VAI = [(800, "uvLog('comeca')"), (900, "game:SelectAll() game:CenterOnGroupLeader() Infinity_OnPortraitLClick(1)")]


def fases(caso):
    if caso in SEQ:
        s, n = SEQ[caso]
        return VAI + [(900, OGRO), (2500, SALVA), (8500, EU(s)), *[(500, "uvPoe(1, 'SPWI112')")] * n, (900, "uvLog('tela')"), (1200, "uvFecha()"), (500, "uvGuardadas()"), (2500, SALVA),
                      (6000, E(f'ActionOverride("{LANCA}",SpellRES("{s}D","uvalvoa"))')), (900, "uvLog('solta')"), (3000, SALVA), (500, "uvLog('fim')")]
    if caso in CONT:
        s, quais = CONT[caso]
        nivel = {m: n for n, z in LIVRO.items() for m, _ in z}
        return VAI + [(900, OGRO), (2500, SALVA), (8500, EU(s)), (500, "uvQuando('golpe')"), *[(500, f"uvPoe({nivel[m]}, '{m}')") for m in quais], (900, "uvLog('tela')"), (1200, "uvFecha()"),
                      (500, "uvGuardadas()"), (2500, SALVA), (9000, BATE(LANCA)), (900, "uvLog('solta')"), (3000, SALVA), (500, "uvLog('fim')")]
    if caso in ALMAS:
        fraco = E('ApplyDamage("uvalvoa",395,CRUSHING)')
        return VAI + [(900, OGRO), (2500, fraco), (2500, SALVA), (6500, E(f'ActionOverride("{LANCA}",ReallyForceSpellRES("{ALMAS[caso]}","uvalvoa"))')), (900, "uvLog('tela')"), (900, "uvLog('solta')"),
                      (3000, SALVA), (500, "uvLog('fim')")]
    if caso in FALA:
        return VAI + [(2500, SALVA), (9000, EU(FALA[caso][0])), (12000, "uvLog('tela')"), (900, "uvLog('solta')"), (3000, SALVA), (500, "uvLog('fim')")]
    # o ogro bate; o tempo para; dois saves dentro da parada; o ogro volta
    return VAI + [(900, OGRO), (9000, BATE(ALVO)), (900, SALVA), (1500 + (5400 if caso == "tempo" else 600), EU(TEMPO[caso])), (900, "uvLog('tela')"), (3500, SALVA),
                  (900, "uvLog('solta')"), (900, SALVA), (24000 if caso == "tempo" else 12000, BATE(ALVO)), (3000, SALVA), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.tela foto:tela log:UVREF.solta foto:solta log:UVREF.fim saves:s0,0"


def lidos(pasta):
    """[(relogio, equipe por nome, ogro)] na ordem do numero do save"""
    out = {}
    for s in pasta.glob("s*/000000001-*"):
        gam = v.gam_de(s).read_bytes()
        out[s.stat().st_mtime_ns, s.name, s.parent.name] = (struct.unpack_from("<I", gam, 8)[0], {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(gam)}, next((f for c, f in r.vivos(s) if c == "VMALVA"), None))
    return [z for _, z in sorted(out.items(), key=lambda z: z[1][0])]


def vida(f):
    return struct.unpack_from("<H", f, 0x24)[0]


def conferir(destino, caso):
    registro = destino / caso / "jogo.log"
    if not registro.is_file():
        return "SEM PROVA", f"não há jogo.log em {registro.parent}"
    log = registro.read_text(errors="replace")
    diz = [z for z in re.findall(r"UVREF ((?:NAO ACHOU|completa|escolheu|ERRO).*)", log)]
    ss = lidos(destino / caso)
    quer = 4 if caso in TEMPO else 2 if caso in FALA or caso in ALMAS else 3
    if caso in FALA and len(ss) == quer:
        falas = re.findall(r"UVREF conversa (.*)", log)
        ainda = [c for c, _ in r.vivos(max((destino / caso).glob("s*/000000001-*"), key=lambda q: struct.unpack_from("<I", v.gam_de(q).read_bytes(), 8)[0])) if c == FALA[caso][1]]
        return ("ok" if falas and not ainda else "OLHAR"), f"{len(falas)} fala(s): {' | '.join(falas)[:500]}; ainda na area {ainda}; {diz}"
    if caso in ALMAS and len(ss) == 2:
        veio = [(f[0x270], r.some_em(f, ss[1][0])) for c, f in r.vivos(max((destino / caso).glob("s*/000000001-*"), key=lambda q: struct.unpack_from("<I", v.gam_de(q).read_bytes(), 8)[0])) if c == "D3SKLM"]
        certo = len(veio) == 1 and veio[0][0] < 200 and veio[0][1] and 980 <= veio[0][1] <= 1001
        return ("ok" if certo else "OLHAR"), f"o ogro tinha {ss[0][2] and vida(ss[0][2])} de vida, agora {ss[1][2] and vida(ss[1][2])}; veio (lado, prazo) {veio}; {diz}"
    if len(ss) != quer or any(z[2] is None for z in ss):
        return "SEM PROVA", f"{len(ss)} saves de {quer}, ogro em {sum(z[2] is not None for z in ss)}; {diz}"
    if caso in SEQ:
        s, n = SEQ[caso]
        a, b, c = (z[1][LANCA] for z in ss)
        gastou, perdeu = memorizadas(a, "SPWI112") - memorizadas(b, "SPWI112"), vida(ss[1][2]) - vida(ss[2][2])
        guardou, sobrou = [e[:4] for e in nela(b, 256)], [e[:4] for e in nela(c, 256)]
        certo = gastou == n and 10 * n <= perdeu <= 25 * n and not vida(ss[0][2]) - vida(ss[1][2]) and guardou and not sobrou
        return ("ok" if certo else "OLHAR"), f"gastou {gastou} do livro (certo {n}); o ogro perdeu {perdeu} (cabe {10 * n} a {25 * n}); guardado {guardou}, depois de soltar {sobrou}; {diz}"
    if caso in CONT:
        s, quais = CONT[caso]
        b, c = ss[1][1][LANCA], ss[2][1][LANCA]
        antes, depois = ({m: len(nela(f, fonte=m)) for m in quais} for f in (b, c))
        guardou, sobrou = [e[:4] for e in nela(b, fonte=s) if e[0] != 215], [e[:4] for e in nela(c, fonte=s) if e[0] != 215]
        gastou = {m: memorizadas(ss[0][1][LANCA], m) - memorizadas(b, m) for m in quais}
        certo = not any(antes.values()) and all(depois.values()) and set(gastou.values()) == {1} and not sobrou
        return ("ok" if certo else "OLHAR"), f"gastou {gastou}; efeitos antes {antes}, depois de apanhar {depois}; contingencia guardada {guardou}, depois {sobrou}; perdeu {vida(b) - vida(c)}; {diz}"
    h = [vida(z[1][ALVO]) for z in ss]
    certo = h[0] < mm.VIDA and h[1] == h[2] and h[3] < h[2]
    return ("ok" if certo else "OLHAR"), f"vida de quem apanha: batendo {h[0]}, tempo parado {h[1]} e {h[2]}, depois {h[3]}; relogio {[z[0] for z in ss]}; efeito 231 {[len(nela(z[1][LANCA], 231)) for z in ss]}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--juntos", type=int, default=1)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, quais = o.copia.resolve(), o.casos.split(",")
    if not o.so_comparar:
        o.equipe = o.equipe or r.equipe_padrao()
        reg, molde = next(z for z in v.criados(v.gam_de(o.equipe).read_bytes()) if z[1][0x273] == 2)
        pasta = o.destino / "base-seq"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(o.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(mm.forte(v.montar(gam.read_bytes(), [(reg, com_livro(mm.ficha(molde, 1, (mm.NIVEL, 0)), LIVRO)), (reg, mm.ficha(molde, 2, (mm.NIVEL, 0)))])))
        ogro = o.copia / "override/uvmalva.cre"
        try:
            ogro.write_bytes(mm.alvo(mm.gm.Leitor(o.copia), "a"))
            for n, z in p.rodar(o.copia, o.destino, {c: fases(c) for c in quais}, {c: PASSOS for c in quais}, base=pasta, juntos=o.juntos, extra=AJUDA, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvConversa()"}).items():
                print(*(f"{n}: {y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            ogro.unlink(missing_ok=True)
    conta = collections.Counter()
    for c in quais:
        estado, texto = conferir(o.destino, c)
        conta[estado] += 1
        print(f"{estado:9} {c}: {texto}")
    print(dict(conta))
    return 2 if conta["SEM PROVA"] else int(bool(conta["OLHAR"]))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
