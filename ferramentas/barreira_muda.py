#!/usr/bin/env python3
"""barreira_muda.py JOGO - nenhum feitico sem nome barrado pelo efeito 324. Conserto: componente 2250, que troca o 324 pelo 318.

O 318 e o 324 sao a mesma funcao no motor (CGameEffectImmunitySpellIWD::ApplyEffect); o 324 so liga, alem da barreira, o aviso "Imune aos efeitos de NOME".
Para achar o nome, CGameEffect::CheckAdd le o do feitico; sem ele, o do arquivo com as 7 primeiras letras; sem ele, trata o feitico como arma na mao de quem o lancou.
Se quem lancou nao e criatura (aura do 272, armadilha, o proprio jogo), nao ha mao: o jogo cai (29/12/2026, UVTD06V, tres quedas; no despejo, a fonte e CGameAIGame).
Sem nome o aviso nunca aparece: trocar 324 por 318 so tira a queda. Dar nome vazio nao serve: escreve "Imune aos efeitos de" a cada volta da aura (telemetria, em partida).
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
    sem = lambda b: len(b) < 0x72 or b[8:12] == b"\xff" * 4  # noqa: E731
    return len(ler(nome)) >= 0x72 and sem(ler(nome)) and sem(ler(nome[:7]))


def barrados(b):
    """[(posicao, feitico)] dos efeitos 324 deste arquivo"""
    if len(b) < 0x72:
        return []
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    return [(o, b[o + 20:o + 28].split(b"\0")[0].decode("latin-1").lower()) for o in range(oe, len(b) - 47, 48) if b[o:o + 2] == b"\x44\x01"]


def achar(jogo):
    """[(arquivo, posicao, feitico mudo que ele barra com o 324)], quantos 324 ha"""
    l, memo, ruim, vistos = Leitor(jogo), {}, [], 0

    def ler(n):
        if n not in memo:
            memo[n] = l.ler(n, "spl") or b""
        return memo[n]
    for tipo in ("spl", "itm"):
        for n in sorted(l.nomes(tipo)):
            for o, r in barrados(ler(n) if tipo == "spl" else l.ler(n, tipo) or b""):
                vistos += 1
                if mudo(r, ler):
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
    print(*dict.fromkeys(f"{n}: barra {r}, que nao tem nome, com o efeito 324" for n, _, r in ruim), sep="\n", end="\n" if ruim else "")
    print(f"{vistos} efeitos 324 lidos: " + (f"{len(ruim)} contra feitico sem nome" if ruim else "certo"))
    return 1 if ruim or not vistos else 0


if __name__ == "__main__":
    sys.exit(montar(Path(sys.argv[2]), sys.argv[3]) if sys.argv[1] == "montar" else main(Path(sys.argv[1])))
