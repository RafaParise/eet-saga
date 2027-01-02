#!/usr/bin/env python3
"""provar_bebida_histachii.py - P82, em partida, numa COPIA: a mesa de raizes do laboratorio (IW6102, Icewind Dale 2) faz a bebida, ou a missao do Nheero para?

Relato publico (IWD2_EET, PR 33, 27/09/2026, nao testado em jogo pelo autor; entrada-duet/FONTES-MODS-VERSAO-DE-HOJE.md): o roteiro 61PBREWT, preso ao recipiente RootTable, "so rodaria com a armadilha".
Duvida nossa: os recipientes dos jogos comprados com os mesmos campos (altar do AR3001, altares do ID9801) dependem do roteiro correr sozinho.
  A equipe fica ao lado dele e da mesa, como o jogador (no caso sinal, ao lado da alavanca).
  controle   missao em 5 e a mesa sem a raiz modificada: a missao fica em 5
  mesa       o caminho do jogador: tira a raiz comum e poe a modificada (5 > 6); o ALQUIMISTA vai sozinho ate a alavanca, fecha, conta 5 rodadas e ela reabre com a bebida fraca (6 > 7); troca a raiz pela comum (7 > 8)
  sinal      so diz algo se a mesa parar: sem o alquimista, o sinal que ele daria. Anda = quem nao chega a alavanca e ele; para = a mesa ou a alavanca
A cada leitura um roteiro espiao (so nesta prova) anota a alavanca, a obra, o BrewTime, a bebida na mesa, se o alquimista esta em cena, em que passo, e se a alavanca recebeu o sinal dele.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_bebida_histachii.py COPIA DESTINO --base SAVE [--so-comparar]     (2 a 5 min cada caso)
Saida 0 = a missao anda sozinha; 1 = parou; 2 = sem prova.
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as ep  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as gi  # noqa: E402
import provar_magias_novas as pn  # noqa: E402

E, AREA, MISSAO = pn.E, "IW6102", "61NheeroMissionQuest"
VAI = f"if not uvC then uvC = C or CLUAConsole:new() end uvC:MoveToArea('{AREA}')"
# a mesa nasce com a raiz comum (z6genmr), e o 1o bloco do 61PBREWT pede que ela NAO esteja la: por a modificada sem tirar a comum nunca anda (02/01/2027: a 1 da zero foi so isso)
# ate 02/01/2027 o passo da bebida abria a alavanca e punha BrewTime 1 na mao, e brigava com o alquimista, que no mesmo momento a fechava (61ALCHEM > 61PWRLEV): numa partida deu 7, na outra ficou no 6
RAIZ = ("raiz", ['ActionOverride("RootTable",DestroyItem("z6genmr"))', 'ActionOverride("RootTable",CreateItem("z6genmm",1,0,0))'], 6)
TROCA = ("troca", ['ActionOverride("RootTable",DestroyItem("z6genmm"))', 'ActionOverride("RootTable",CreateItem("z6genmr",1,0,0))'], 8)
PASSOS = [RAIZ, ("bebida", [], 7), TROCA]
SINAL = [RAIZ, ("bebida", ['ActionOverride(Player1,SendTrigger("AR6102_TLever2",0))'], 7), TROCA]
# a conversa dele ja aconteceu e ele aceitou: sem isto ele abre outra ao ver a equipe, e o relogio dos roteiros para
CONVERSADO = 'SetGlobal("61Alchemist_Intimidated","GLOBAL",1)'
SEM_ELE = 'ActionOverride("Alchemist",DestroySelf())'

# o jogador esta ao lado da mesa quando troca a raiz. Ate 02/01/2027 a equipe ficava na entrada do mapa: o roteiro do alquimista nunca correu, e a alavanca nao recebeu nem o sinal dado na mao
JUNTO_DELE, NA_ALAVANCA = (1900, 2640), (700, 2460)


def perto(onde):
    x, y = onde
    return " ".join([E(f"ActionOverride(Player{i},JumpToPoint([{x}.{y}]))") for i in range(1, 7)] + [E(f"MoveViewPoint([{x}.{y}],INSTANT)")])


# o roteiro de um recipiente corre devagar: cada passo e lido cinco vezes, de 6 em 6 s, e vale a ultima. A bebida pede a caminhada do alquimista, 5 rodadas (30 s) e duas voltas do roteiro.
LEITURAS = 5
DA_BEBIDA = 20
# o passo acaba na leitura em que a missao chega onde devia; as demais so servem a quem parou (antes, toda partida boa esperava o prazo inteiro)
AJUDA = f"""
function uvPasso(nome, alvo, vezes)
  uvEspia(nome)
  uvVez = (uvVez or 0) + 1
  if uvLe('{MISSAO}') ~= alvo and uvVez < vezes then uvN = uvN - 1 else uvVez = 0 end
end
"""

# variavel de area e estado de porta nao chegam ao Lua: o roteiro da propria alavanca, que corre sozinho, os copia para variaveis globais. Num roteiro posto no Player1 (RACE e OVERRIDE) nada correu (02/01/2027)
# 0 em alav, brew, ativo ou sinal = o espiao nao correu. sinal: 1 a alavanca corre, 2 recebeu o sinal. alq, no roteiro dele, porque so ele se ve: 0 nunca correu, 1 a caminho ... 6 terminou
VE = {"61pwrlev": {"UVSINAL": [("Trigger(0)", 2), ('Global("UVSINAL","GLOBAL",0)', 1)],
                   "UVALAV": [('OpenState("AR6102_Lever2",FALSE)', 1), ('OpenState("AR6102_Lever2",TRUE)', 2)],  # 1 fechada, 2 aberta
                   "UVOBRA": [(f'Global("WorkRoomActive","{AREA}",{n})', n) for n in (0, 1)],
                   "UVBREW": [(f'Global("BrewTime","{AREA}",{n})', n + 2) for n in (-1, 0, 1)],  # 1 parado (-1), 2 gasto (0), 3 bebida na hora (1)
                   "UVPOCAO": [('!Contains("z6potnsb","RootTable")', 0), ('Contains("z6potnsb","RootTable")', 1)],
                   "UVATIVO": [('!IsActive("Alchemist")', 1), ('IsActive("Alchemist")', 2)]},  # 1 escondido, 2 em cena
      "61alchem": {"UVALQ": [(f'Global("ML_0","LOCALS",{n})', n + 1) for n in range(6)]}}
TODAS = [v for x in VE.values() for v in x]


ESPIA = f"function uvEspia(nome) uvLog(nome .. ' ' .. uvLe('{MISSAO}')) uvLog('espiao" + "".join(f" {v[2:].lower()} ' .. uvLe('{v}') .. '" for v in TODAS) + ".') uvLog('relogio ' .. uvLe('UVQGIRO')) end\n"


def blocos(ve):
    return "".join(f'IF\n  {gatilho}\n  !Global("{var}","GLOBAL",{n})\nTHEN\n  RESPONSE #100\n    SetGlobal("{var}","GLOBAL",{n})\n    Continue()\nEND\n\n'
                   for var, casos in ve.items() for gatilho, n in casos)


def na_frente(roteiro, novos):
    """os blocos novos no comeco de um .bcs, sem tocar nos dele"""
    if not roteiro.startswith(b"SC\n"):
        raise ValueError("isto nao e um roteiro compilado")
    return b"SC\n" + novos + roteiro[3:]


def consertado(bcs):
    """o roteiro da alavanca como o alavanca_histachii.tph o deixa: o mesmo arquivo da instalacao, com o WeiDU de verdade, numa miniatura"""
    from mini_weidu import instalar
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        instalar(Path(t) / "jogo", "alavanca_histachii.tph", tipos=("ids",), prontos={"61pwrlev.bcs": bcs})
        return (Path(t) / "jogo/override/61pwrlev.bcs").read_bytes()


def roteiros(copia, espiao=True, conserto=False):
    """{arquivo: bytes} que so esta prova usa. O conserto entra antes do espiao, que vai no comeco do roteiro"""
    out = {}
    for nome, ve in VE.items():
        arq = next(x for x in (copia / "override").iterdir() if x.name.lower() == f"{nome}.bcs")
        antes = b = arq.read_bytes()
        if conserto and nome == "61pwrlev":
            b = consertado(b)
        if espiao:
            b = na_frente(b, ep.compilar(copia, blocos(ve)))
        if b != antes:
            out[arq] = b
    return out


def fases(passos, sem_ele=False):
    """sem_ele: tira o alquimista e poe a equipe na alavanca. O heroi do save tem 12 de vida e o laboratorio o matava: fim de jogo, relogio parado (02/01/2027, visto na foto)"""
    out = [(1500, "uvLog('comeca')"), *gi.IMORTAL, (6000, VAI), (800, E(CONVERSADO)), (2500, perto(NA_ALAVANCA if sem_ele else JUNTO_DELE)),
           (800, E(f'SetGlobal("{MISSAO}","GLOBAL",5)')), (4000, "uvEspia('chegou')")] + [(500, E(SEM_ELE))] * sem_ele
    for nome, acoes, alvo in passos:
        out += [(500, E(a)) for a in acoes] + [(6000, f"uvPasso('{nome}', {alvo}, {DA_BEBIDA if nome == 'bebida' else LEITURAS})")]
    return out + [(6000, "uvEspia('depois')")] * LEITURAS + [(500, "uvLog('fim')")]


CASOS = {"controle": [], "mesa": PASSOS, "sinal": SINAL}


def parado(linhas):
    """as tres ultimas leituras com o mesmo relogio do mundo. Sem relogio (0 ou ausente) nao acusa"""
    r = [x.split()[1] for x in linhas if x.startswith("relogio ")][-3:]
    return len(r) == 3 and len(set(r)) == 1 and r[0] != "0"


def julgar(linhas, passos):
    v = {m[1]: int(m[2]) for x in linhas if (m := re.fullmatch(r"([\w-]+) (\d+)", x))}
    if "fim" not in linhas or v.get("chegou") != 5:
        return 2, f"SEM PROVA: {v}"
    if parado(linhas):
        return 2, "SEM PROVA: o relogio do jogo parou (heroi morto, conversa aberta ou pausa); nao diz nada da missao"
    for nome, _, certo in passos:
        if v.get(nome) != certo:
            return 1, f"PAROU em '{nome}': a missao esta em {v.get(nome)}, devia estar em {certo}"
    fim = passos[-1][2] if passos else 5
    return (0, f"missao em {fim}, como devia") if v.get("depois") == fim else (1, f"a missao acabou em {v.get('depois')}, devia ser {fim}")


def mudancas(linhas):
    """as leituras, sem as repetidas: onde a cadeia parou se ve na ultima"""
    out = []
    for x, y in zip(linhas, linhas[1:]):
        if y.startswith("espiao ") and (not out or out[-1] != f"{x}: {y[7:]}"):
            out.append(f"{x}: {y[7:]}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--sem-espiao", action="store_true", help="os roteiros do jogo intocados: o espiao mora no da alavanca, e a parada tem de acontecer tambem sem ele")
    ap.add_argument("--com-conserto", action="store_true", help="o alavanca_histachii.tph so nesta prova, para jogar antes e depois na mesma copia")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()

    if not a.so_comparar:  # duas partidas por vez; o log espera mais que a soma das fases (em 02/01/2027 a mesa acabou 6 s depois do prazo e ficou sem o "fim")
        p.rodar(copia, a.destino, {n: fases(x, n == "sinal") for n, x in CASOS.items()}, dict.fromkeys(CASOS, "log:UVREF.fim " * 9), base=a.base, juntos=2, prazo=600, extra=ESPIA + AJUDA,
                postos=lambda: roteiros(copia, not a.sem_espiao, a.com_conserto))

    def le(n, passos):
        log = a.destino / n / "jogo.log"
        linhas = [z.split("UVREF ", 1)[1].strip() for z in log.read_text(errors="replace").splitlines() if "UVREF " in z] if log.is_file() else []
        s, texto = julgar(linhas, passos)
        print(f"{n:9} {texto}")
        for x in mudancas(linhas) if s else []:
            print(f"          {x}")
        return s

    if le("controle", []):  # sem o controle em 0, o outro nao diz nada
        return 2
    s = le("mesa", PASSOS)
    if s:  # de quem e a parada; nao muda a saida
        le("sinal", SINAL)
    return s


if __name__ == "__main__":
    sys.exit(main())
