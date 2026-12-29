#!/usr/bin/env python3
"""provar_cores.py - P183, em partida, numa COPIA com o 2240: a resposta boa sai verde, a ma vermelha e a que nao muda nada azul, uma conversa por jogo; desligada na opcao, todas voltam a cor de sempre

A conversa e a instalada: a prova so a abre direto na fala certa e tira a condicao das respostas, para todas aparecerem. Quem responde e ninguem: a tela fica parada para a foto.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_cores.py COPIA DESTINO [--so-comparar]     ~3 min
Saida 0 = em cada foto as cores que a lista manda, e so elas; 1 = cor faltando ou sobrando; 2 = sem prova. Fotos em DESTINO/partida
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import cores_da_fala as cf  # noqa: E402
import moradores_do_vale as mv  # noqa: E402
import provar_virtude as pv  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

t, E, ce = pv.t, pv.E, pv.ce
FALAS = {"uvcbg1": ("charle", 21), "uvciw1": ("damelia", 0), "uvciw2": ("30enneli", 28), "uvcsod": ("bdangry", 2), "uvcbg2": ("daslave1", 5), "uvctob": ("hgkar01", 9)}
RGB = {1: (128, 255, 128), 0: (152, 220, 255), -1: (255, 46, 105), None: (255, 62, 47)}  # como a tela mostra: o motor clareia o codigo de cor (medido em 29/12)
CAIXA = (280, 380, 1010, 720)  # onde a conversa mora na tela de 1280x720
MINIMO = 25


def pontos(foto):
    """{peso: quantos pontos da tela tem a cor dele}"""
    from PIL import Image
    im = Image.open(foto).convert("RGB").crop(CAIXA)
    out = dict.fromkeys(RGB, 0)
    for n, p in im.getcolors(1 << 24):
        k = min(RGB, key=lambda k: sum((a - b) ** 2 for a, b in zip(RGB[k], p)))
        out[k] += n if sum((a - b) ** 2 for a, b in zip(RGB[k], p)) <= 900 else 0
    return out


def julgar(quer, fotos):
    """quer: {ficha: pesos}; fotos: {nome: pontos}; a ultima foto e com a opcao desligada"""
    out = []
    for n, pesos in quer.items():
        p = fotos.get(n)
        tem = {k for k, v in (p or {}).items() if v >= MINIMO}
        out.append((n, bool(p) and tem == set(pesos), p))
    p = fotos.get("desligada")
    out.append(("desligada", bool(p) and {k for k, v in p.items() if v >= MINIMO} == {None}, p))
    return int(not all(x[1] for x in out)), [f"{'certo ' if ok else 'ERRADO'} {n}: {v}" for n, ok, v in out]


def fases():
    um = E("ActionOverride(Player1,ClearActions(Myself))")
    out = [(5000, E('SetGlobal("UVCENA","GLOBAL",1)') + " function uvFala() return '' end")]
    casos = [(n, 1) for n in FALAS] + [("uvcbg2", 0)]
    for n, liga in casos:
        nome = n if liga else "desligada"
        out += [(1500, f"Infinity_SetINIValue('Univo Fala', 'Cores da Fala', {liga}) uvCorFala = nil " + um + " " + E(f'ActionOverride(Player1,CreateCreatureObject("{n}",Myself,0,0,0))')),
                (2500, E(f'ActionOverride("{n}",StartDialogNoSet(Player1))')), (500, f"uvLog('fala {nome}')"), (5000, ""),
                (1500, "if #worldPlayerDialogChoices > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[#worldPlayerDialogChoices].marker) end"), (500, E(f'ActionOverride("{n}",DestroySelf())'))]
    return out + [(1000, "uvLog('fim')")]


def lua():
    corpo = pv.lua()
    pronto = "\n".join(f"  {{{ms}, function() {x} end}}," for ms, x in fases())
    return corpo[:corpo.index("uvP = {\n")] + "uvP = {\n" + pronto + "\n}\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.copia)
    if not l.ler("m_uvcor", "lua"):
        print("SEM PROVA: a copia nao tem o 2240")
        return 2
    g = cf.grafo({n: l.ler(n, "dlg") for n in l.nomes("dlg")})
    q = cf.esperado(g)[0]
    quer = {n: [v for k, v in q.items() if k[:2] == f] for n, f in FALAS.items()}
    if not a.so_comparar:
        base = l.ler(mv.lista()[0], "cre")
        novos = {f"{n}.dlg": pv.so_esta(l.ler(d, "dlg"), f, None) for n, (d, f) in FALAS.items()} | {f"{n}.cre": pv.ficha(base, n, n, pv.GUERREIRO) for n in FALAS}
        if ja := [n for n in novos if (a.copia / "override" / n).exists()]:
            sys.exit(f"outra prova esta usando esta copia: {ja}")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        a.equipe = t.equipe()
        with tempfile.TemporaryDirectory() as tmp:
            a.base = Path(tmp) / "base"
            shutil.copytree(t.BASE, a.base)
            passos = t.v.ABRE + " ".join(f"log:UVREF.fala.{n} espera:2 foto:{n}" for n in (*FALAS, "desligada")) + " log:UVREF.fim"
            try:
                for n, d in novos.items():
                    (a.copia / "override" / n).write_bytes(d)
                t.p.jogar(a, lua(), passos.split(), 1)
            finally:
                for n in novos:
                    (a.copia / "override" / n).unlink(missing_ok=True)
    log = a.destino / "partida/jogo.log"
    if not log.is_file() or not re.search(r"UVREF fim\b", log.read_text(encoding="utf-8", errors="replace")):
        print("SEM PROVA: a partida parou antes do fim")
        return 2
    s, diz = julgar(quer, {f.stem: pontos(f) for f in (a.destino / "partida").glob("*.png")})
    print("\n".join(diz))
    return s


if __name__ == "__main__":
    sys.exit(main())
