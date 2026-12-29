#!/usr/bin/env python3
"""barreira_muda.py JOGO - nenhum feitico sem nome, nem repetido por aura, barrado pelo efeito 324. Conserto: componente 2250, que troca o 324 pelo 318.

O 318 e o 324 sao a mesma funcao no motor (CGameEffectImmunitySpellIWD::ApplyEffect); o 324 so liga, alem da barreira, o aviso "Imune aos efeitos de NOME".
Para achar o nome, CGameEffect::CheckAdd le o do feitico; sem ele, o do arquivo com as 7 primeiras letras; sem ele, trata o feitico como arma na mao de quem o lancou.
Se quem lancou nao e criatura (aura do 272, armadilha, o proprio jogo), nao ha mao: o jogo cai (29/12/2026, UVTD06V, tres quedas; no despejo, a fonte e CGameAIGame).
Sem nome o aviso nunca aparece: trocar 324 por 318 so tira a queda. Dar nome vazio nao serve: escreve "Imune aos efeitos de" a cada volta da aura (telemetria, em partida).
O feitico COM nome que uma aura repete (efeito 272) escreve o aviso a cada volta, para cada criatura que ele deixa de fora: 316 deles nas classes (parise-linux, 29/12). Ali tambem entra o
318, como nas auras do jogo original (IDIN996X). No feitico lancado uma vez o aviso fica: ele diz ao jogador por que nao pegou.
Uso: python3 ferramentas/barreira_muda.py JOGO                      (~15 s, so le)   saida 0 = certo; 1 = ha feitico que pode derrubar o jogo
     python3 ferramentas/barreira_muda.py montar JOGO ARQUIVO.tph   a lista do que trocar, do jogo como esta agora (instalar_na_prova.sh chama; no WeiDU, ler os 24 mil arquivos levava mais de 6 min)
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402


def mudo(nome, ler):
    """o motor nao acha nome para este feitico: nem o dele, nem o do arquivo de 7 letras. ler(nome) = bytes do .spl, ou vazio"""
    sem = lambda b: len(b) < 0x72 or b[8:12] in (b"\xff" * 4, bytes(4))  # noqa: E731  (texto 0 = <NO TEXT>: OHNWAND1)
    return len(ler(nome)) >= 0x72 and sem(ler(nome)) and sem(ler(nome[:7]))


def barrados(b):
    """[(posicao, feitico)] dos efeitos 324 deste arquivo"""
    if len(b) < 0x72:
        return []
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    return [(o, b[o + 20:o + 28].split(b"\0")[0].decode("latin-1").lower()) for o in range(oe, len(b) - 47, 48) if b[o:o + 2] == b"\x44\x01"]


LANCAM, APLICAM = {146, 147, 148, 326, 402}, {177, 272, 283}  # na hora, a cada volta: feitico (.spl) e arquivo (.eff). O 232 e o 248 esperam outra coisa acontecer: ficam de fora


def repetidos(arquivos):
    """os feiticos que um 272 faz voltar, direto ou por outro feitico. arquivos = {(nome, tipo): [(efeito, o que ele cita)]}"""
    segue = lambda efs: {(r, "eff" if op in APLICAM else "spl") for op, r in efs if r and op in LANCAM | APLICAM}  # noqa: E731
    fila = {(r, "eff") for efs in arquivos.values() for op, r in efs if op == 272 and r}
    vistos = set()
    while fila:
        k = fila.pop()
        vistos.add(k)
        fila |= segue(arquivos.get(k, ())) - vistos
    return {n for n, t in vistos if t == "spl"}


def cita(b, tipo):
    """[(efeito, o que ele cita)] de um .spl, .itm ou .eff"""
    r = lambda x: x.split(b"\0")[0].decode("latin-1").lower()  # noqa: E731
    if tipo == "eff":
        return [(struct.unpack_from("<I", b, 0x10)[0], r(b[0x30:0x38]))] if len(b) >= 0x38 else []
    if len(b) < 0x72:
        return []
    return [(struct.unpack_from("<H", b, o)[0], r(b[o + 20:o + 28])) for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)]


def achar(jogo):
    """[(arquivo, posicao, feitico barrado com o 324 que devia ser com o 318)], quantos 324 ha"""
    l, memo, ruim, vistos = Leitor(jogo), {}, [], 0

    def ler(n):
        if n not in memo:
            memo[n] = l.ler(n, "spl") or b""
        return memo[n]
    volta = repetidos({(n.lower(), t): cita(ler(n) if t == "spl" else l.ler(n, t) or b"", t) for t in ("spl", "itm", "eff") for n in l.nomes(t)})
    for tipo in ("spl", "itm"):
        for n in sorted(l.nomes(tipo)):
            for o, r in barrados(ler(n) if tipo == "spl" else l.ler(n, tipo) or b""):
                vistos += 1
                if mudo(r, ler) or tipo == "spl" and n.lower() in volta:
                    ruim.append((f"{n}.{tipo}", o, r))
    return ruim, vistos


def tph(ruim):
    out, por = ["// gerado por ferramentas/barreira_muda.py montar: nao editar"], {}
    for arq, o, _ in ruim:
        por.setdefault(arq, []).append(o)
    for arq, onde in por.items():
        out.append(f"COPY_EXISTING ~{arq}~ ~override~")
        out += [f"  PATCH_IF SHORT_AT {o} = 324 BEGIN WRITE_SHORT {o} 318 END ELSE BEGIN PATCH_FAIL ~{arq}: mudou desde a leitura~ END" for o in onde]
    return "\n".join(out) + "\n"


def montar(jogo, saida):
    ruim, vistos = achar(jogo)
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    Path(saida).write_text(tph(ruim), encoding="ascii")
    print(f"{len(ruim)} de {vistos} efeitos 324 a trocar")
    return int(not vistos)


def main(jogo):
    ruim, vistos = achar(jogo)
    print(*dict.fromkeys(f"{n}: barra {r} com o efeito 324, e {r} nao tem nome ou {n} volta com uma aura" for n, _, r in ruim), sep="\n", end="\n" if ruim else "")
    print(f"{vistos} efeitos 324 lidos: " + (f"{len(ruim)} a trocar pelo 318" if ruim else "certo"))
    return 1 if ruim or not vistos else 0


if __name__ == "__main__":
    sys.exit(montar(Path(sys.argv[2]), sys.argv[3]) if sys.argv[1] == "montar" else main(Path(sys.argv[1])))
