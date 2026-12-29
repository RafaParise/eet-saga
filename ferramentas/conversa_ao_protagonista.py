#!/usr/bin/env python3
"""conversa_ao_protagonista.py - P302: quem puxa conversa com a equipe vai ate o protagonista, e nao ate o primeiro que encontrar.

Cada bloco de roteiro que comeca conversa com "qualquer um" ([PC], o mais proximo, quem foi visto) ganha, logo ACIMA dele, uma copia com duas condicoes a mais (o protagonista
esta nesta area e em pe) e com Player1 no lugar do alvo. O bloco original fica inteiro embaixo: morto, preso, petrificado ou em outra area, vale o de sempre. Nenhuma fala muda.
Bloco que nao pergunta se alguem da equipe esta a vista (Dialog([PC]) so valia com alguem ali) ganha essa pergunta na copia: sem ela a pessoa atravessava o mapa atras do
protagonista e, com a conversa pendente, o jogo recusava gravar (achado do nucleo, em partida, 29/12: 380 blocos). Em roteiro de area ou de outra pessoa, quem olha e quem vai falar.
Ficam de fora, com o motivo na lista: bloco de cena (o motor roda todos, e a copia repetiria a cena) e quem procura uma raca, classe ou pessoa certa (o Rafael quer a conversa certa com a pessoa certa).
Uso: python3 conversa_ao_protagonista.py montar JOGO DESTINO    grava em DESTINO os .bcs mudados (o JOGO so e lido) e imprime a conta
     python3 conversa_ao_protagonista.py conferir JOGO          0 = nenhum bloco sem a copia; 1 = lista os que faltam
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quem_recebe_conversa as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

NADA = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
P1 = '0 0 0 0 0 0 0 21 0 0 0 0 ""OB\n'
INVALIDO = 0x80101FEF - (1 << 32)  # CD_STATE_NOTVALID, com sinal, como o motor grava
NA_AREA = f'TR\n16587 0 0 0 0 "" "" OB\n{P1}TR\n'                  # InMyArea(Player1)
DE_PE = f'TR\n16439 {INVALIDO} 1 0 0 "" "" OB\n{P1}TR\n'           # !StateCheck(Player1,CD_STATE_NOTVALID)
CENA = "AC\n127OB\n"  # CutSceneId: o motor roda TODOS os blocos da cena sem olhar as condicoes (StartCutScene), e a copia repetiria a cena (29/12: 113 roteiros)
MARCA = NA_AREA + DE_PE + "CO\n"
ANDA = q.FALA | {22, 180, 208, 84}  # as de conversa e as que levam ate a mesma pessoa: MoveToObject, Follow, NoInterrupt, FaceObject
OBJ = re.compile(r"OB\n([^\"]*)\"([^\"]*)\"OB\n")
CERTA = re.compile(r'TR\n(?:16412|16500|16408) -?\d+ 0 .*?OB\n2 ((?:-?\d+ ){6})', re.S)  # See, Detect ou Range de um [PC.ALGO]


VISTA = re.compile(r"TR\n(?:16412|16500|16408) -?\d+ 0 [^\n]*OB\n((?:-?\d+ )+)")  # See, Detect ou Range, sem !
VE = 'TR\n16412 0 0 0 0 "" "" OB\n2 0 0 0 0 0 0 0 0 0 0 0 ""OB\nTR\n'  # See([PC])


def quem_fala(resposta):
    """o objeto de quem vai puxar a primeira conversa, se a ordem e dada a outro (ActionOverride); '' = o dono do roteiro"""
    for m in q.AC.finditer(resposta):
        if int(m[1]) in q.FALA:
            o = OBJ.search(m[0])
            return "" if not o or o[0] == "OB\n" + NADA else o[0][3:]
    return ""


def a_vista(condicoes, resposta):
    """a pergunta que falta ao bloco: alguem da equipe esta a vista de quem fala?"""
    for m in VISTA.finditer(condicoes):
        o = [int(x) for x in m[1].split()]
        if o[0] in (2, 3, 4, 30) or 21 in o[7:12]:
            return ""
    fala = quem_fala(resposta)
    return (f'TR\n16608 0 0 0 0 "" "" OB\n{fala}TR\n' if fala else "") + VE


def alvo_solto(numeros, nome):
    """so o alvo sem raca, classe nem nada: [PC], [ANYONE bom], o mais proximo ou quem foi visto"""
    return q.alvo(numeros, nome) == "qualquer" and not any(numeros[1:7])


def acoes(resposta):
    """resposta com Player1 no lugar do alvo solto; None se nenhuma conversa mudou"""
    mudou = False

    def troca(m):
        nonlocal mudou
        n = int(m[1])
        if n not in ANDA:
            return m[0]
        o = list(OBJ.finditer(m[0]))
        if len(o) < 2 or not alvo_solto([int(x) for x in re.sub(r"\[[^\]]*\]", "", o[1][1]).split()], o[1][2]):
            return m[0]
        mudou = mudou or n in q.FALA
        return m[0][:o[1].start()] + "OB\n" + P1 + m[0][o[1].end():]
    r = q.AC.sub(troca, resposta)
    return r if mudou else None


def bloco(b):
    """a copia do bloco que vai ao protagonista, ou None"""
    i = b.find("CO\nRS\n")
    if i < 0 or CENA in b:
        return None
    r = acoes(b[i + 3:])
    if r is None or any(m[1].split() != ["0"] * 6 for m in CERTA.finditer(b[:i])):
        return None
    return b[:i] + MARCA[:-3] + a_vista(b[:i], r) + "CO\n" + r


def roteiro(d):
    """(roteiro novo, copias postas). Rodar de novo nao muda nada: o bloco que ja tem a copia em cima fica como esta"""
    i, f = d.find("CR\nCO\n"), d.rfind("CR\n") + 3  # fora dos blocos: o SC do comeco e o do fim
    if i < 0:
        return d, 0
    out, n, antes = [d[:i]], 0, None
    for b in re.split(r"(?<=CR\n)(?=CR\nCO\n)", d[i:f]):
        c = bloco(b)
        if c and c != antes:
            out.append(c); n += 1
        out.append(b); antes = b
    return "".join(out) + d[f:], n


def levantar(l):
    r = {}
    for nome in l.nomes("bcs"):
        d = (l.ler(nome, "bcs") or b"").decode("latin-1").replace("\r\n", "\n")
        if any(x[2] == "qualquer" for x in q.conversas(d)):
            novo, n = roteiro(d)
            r[nome] = (novo, n)
    return r


def main(argv):
    if len(argv) < 2 or argv[0] not in ("montar", "conferir"):
        print(__doc__); return 2
    r = levantar(Leitor(Path(argv[1])))
    muda = {k: v for k, v in r.items() if v[1]}
    if argv[0] == "montar":
        dest = Path(argv[2]); dest.mkdir(parents=True, exist_ok=True)
        for k, (novo, _) in muda.items():
            (dest / f"{k.lower()}.bcs").write_bytes(novo.encode("latin-1"))
    print(f"{len(r)} roteiros falam com qualquer um; {len(muda)} ganham a copia ({sum(v[1] for v in muda.values())} blocos); sem mudar: {' '.join(sorted(k for k, v in r.items() if not v[1]))[:1500]}")
    return 0 if argv[0] == "montar" else int(bool(muda))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
