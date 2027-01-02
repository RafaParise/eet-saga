#!/usr/bin/env python3
"""provar_besta_muller.py - P82, em partida, numa COPIA: a Besta de Bren Muller melhorada chega ao grupo? (Icewind Dale 1, Contato com Outro Plano)

Um segundo da equipe leva a besta (lxbowbm) na mochila. O espirito da magia (COPSPIR) nasce ao lado, no capitulo 2, e ouve a pergunta sobre Bren Muller. O certo: uma cdxbowbm com o Player1 e nenhuma lxbowbm na equipe.
Defeito de fabrica: a resposta faz TransformItem em quem fala, o espirito, e nada muda. Por isso, numa copia SEM o conserto esta prova tem de sair 1 e dizer que a antiga continua com quem a levava; e o controle dela.
Controle jogado em 02/01/2027 na _prova-leva21, sem o 2960: saida 1, a conversa inteira e a lxbowbm ainda com quem a levava.
A magia em si nao e lancada: a criatura e a mesma que ela chama. As seis respostas (uma por capitulo) sao iguais; quem confere as seis e o provar_2960.py.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_besta_muller.py COPIA DESTINO [--base SAVE] [--so-comparar]     (~2 min)
Saida 0 = a melhorada com o Player1; 1 = a conversa foi ate o fim e ela nao esta; 2 = sem prova (o portador nao entrou, faltou a besta na entrada, a pergunta nao apareceu ou a conversa parou no meio).
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_espada_myrloch as esp  # noqa: E402
import provar_uso_na_volta as uv  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, LEVA, ESPIRITO = p.r.eval_, "UVBESTA", "COPSpir"
ANTIGA, NOVA = "lxbowbm", "cdxbowbm"
PEDIDO = 283887  # a pergunta sobre Bren Muller, igual em todos os capitulos
DEPOIS = 5  # falas do espirito depois dela (estados 78 a 82); menos que isso, a conversa parou no meio
PEDIU = "pediu a besta"
FALA = esp.FALA.replace("uvLog('pediu a balada')", f"uvLog('{PEDIU}') uvFalas = 0")
PASSOS = "log:UVREF.gravou.1[.] " * 2 + "saves:p1,1 " + "log:UVREF.gravou.2[.] " * 3 + "saves:p2,2 log:UVREF.fim foto:fim"  # cada log espera 40 s


def fases(pedido):
    nele = lambda acao: E(f'ActionOverride("{LEVA}",{acao})')  # noqa: E731
    return [(1000, f"uvPede = [[{pedido}]] uvLog('comeca')"),
            (2500, f"C:CreateCreature('{LEVA}') " + nele("SetNumTimesTalkedTo(1)") + " " + nele("JoinParty()")),
            (700, nele(f'GiveItemCreate("{ANTIGA}",Myself,0,0,0)')),
            (700, E('SetGlobal("IWD_CHAPTER","GLOBAL",2)')),
            (6000, E("SaveGame(1)")), (500, "uvLog('gravou 1.')"),
            (2500, "C:CreateCreature('COPSPIR')"),
            (9000, E(f'ActionOverride("{ESPIRITO}",StartDialogNoSet(Player1))')),  # o roteiro dele ja abre a conversa; isto e para o caso de nao abrir, e sem ele por perto nao faz nada
            (6000, "uvLog('falas ' .. uvFalas)"),
            (6000, E("SaveGame(1)")), (500, "uvLog('gravou 2.')"), (500, "uvLog('fim')")]


def julgar(linhas, antes, depois):
    """(saida, [texto]). antes, depois = {quem da equipe: itens}, None sem save"""
    if "fim" not in linhas or antes is None or depois is None:
        return 2, ["SEM PROVA: a partida nao chegou ao fim, ou faltou um save"]
    if LEVA not in antes or LEVA not in depois:
        return 2, ["SEM PROVA: quem leva a besta nao esta na equipe"]
    if esp.onde(ANTIGA, antes) != [LEVA] or esp.onde(NOVA, antes):
        return 2, [f"SEM PROVA: na entrada, {ANTIGA} com {esp.onde(ANTIGA, antes) or 'ninguem'} e {NOVA} com {esp.onde(NOVA, antes) or 'ninguem'}"]
    if PEDIU not in linhas:
        return 2, ["SEM PROVA: a pergunta sobre Bren Muller nao apareceu"]
    falas = [int(x.split()[1]) for x in linhas if x.startswith("falas ")]
    if not falas or falas[-1] < DEPOIS:
        return 2, [f"SEM PROVA: a conversa parou no meio, {falas[-1:] or 'nenhuma'} de {DEPOIS} falas depois da pergunta"]
    nova, velha = esp.onde(NOVA, depois), esp.onde(ANTIGA, depois)
    if nova == ["Player1"] and not velha:
        return 0, [f"{NOVA} com o Player1, uma so, e a antiga saiu"]
    return 1, [f"{NOVA} com {', '.join(nova) or 'ninguem'}; {ANTIGA} com {', '.join(velha) or 'ninguem'}; o certo e uma {NOVA} com o Player1 e nenhuma {ANTIGA}"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        copia = o.copia.resolve()
        l = Leitor(copia)
        g = l.ler("garric", "cre")
        leva = uv.molde(g, LEVA, g[0x234], struct.unpack_from("<I", g, 0x18)[0])
        p.rodar(copia, o.destino, {"besta": fases(l.txt(PEDIDO))}, {"besta": PASSOS}, base=o.base, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=FALA,
                postos={copia / "override" / f"{LEVA.lower()}.cre": leva}, prazo=360)
    log = o.destino / "besta/jogo.log"
    linhas = [z.split("UVREF ", 1)[1].strip() for z in log.read_text(errors="replace").splitlines() if "UVREF " in z] if log.is_file() else []
    saves = [v.ultimo(o.destino / "besta" / x) for x in ("p1", "p2")]
    saida, texto = julgar(linhas, *(esp.equipe(s) if s else None for s in saves))
    print(*texto, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
