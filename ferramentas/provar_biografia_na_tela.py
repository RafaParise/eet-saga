#!/usr/bin/env python3
"""provar_biografia_na_tela.py - P384, CLICANDO, numa COPIA: menu > campanha > Criar equipe > os seis do Rafael importados um a um > Jogar > salvar. Cada um fica com a biografia do .bio dele?

Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_biografia_na_tela.py COPIA DESTINO [--campanhas bg1,bp1,iwd1] [--misto] [--sem] [--so-comparar]     ~4 min, ate 3 partidas juntas
--misto = dois dos seis dele e quatro exportados por quem joga (characters do perfil, cada um com o seu .bio): estes nao tem o 2690, dependem da biblioteca
--sem = sem a biblioteca (biografia.so): serve para ver se o defeito aparece por este caminho. Saida 0 = todos certos; 1 = alguem com texto errado; 2 = sem prova
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biografia  # noqa: E402
import biografias_do_save as b  # noqa: E402
import equipe_padrao as q  # noqa: E402
import foto_jogo as f  # noqa: E402
from prova_rapida import jogar  # noqa: E402
from provar_equipe import LUGAR  # noqa: E402

CAMPANHAS = {"bg1": 4, "bp1": 6, "iwd1": 6}  # quantos Escape para passar a abertura


def do_fim(n):
    """importa o N-esimo de baixo para cima: a lista poe os seis no alto, depois os prontos do jogo, e os exportados no fim. Rolada ate o fim, a ultima linha acaba em 616 (area 145 a 657 de 768, em 720)"""
    return f"desce:640,400 espera:1 clique:640,{595 - round(42.2 * (n - 1))} espera:0.8 clique:CHARACTER_SELECT/IMPORT_BUTTON"


def passos(campanha, misto=False):
    quem = [f"equipe:{i}" for i in range(1, 7)] if not misto else ["equipe:1", *map(do_fim, range(4, 0, -1)), "equipe:2"]
    um = lambda i: (f"clique:IMPORTPARTY/OnCreateDeleteButtonClick#{i} espera:2 clique:CHARGEN/IMPORT_BUTTON espera:1.5 clique:640,435 espera:2 {quem[i - 1]} {f.APARENCIA} "  # noqa: E731
                    f"clique:CHARGEN_NAME/DONE_BUTTON espera:1.5 clique:CHARGEN/chargenAcceptOrExport espera:2.5")
    vai = "" if campanha == "bg1" else f.campanha(campanha)
    return (f"{f.MENU} {vai} clique:390,315 espera:4 clique:390,315 espera:5 clique:CHARGEN/CREATE_PARTY_BUTTON espera:6 {' '.join(map(um, range(1, 7)))} foto:equipe "
            f"clique:IMPORTPARTY/PLAY_IMPORT_BUTTON espera:3 foto:jogar clique:CHARGEN_DIFFICULTY/VENTURE_FORTH {'espera:5 tecla:Escape ' * CAMPANHAS[campanha]} espera:8 foto:jogo "
            f"{'tecla:1 espera:1 tecla:Return espera:1 ' * 20 + 'espera:6 foto:conversa ' if campanha == 'iwd1' else ''}tecla:q espera:3 grava:4 foto:salvo saves:save,1").split()  # o Hrothgar fala logo ao comecar (1 = a resposta, Enter = o botao Continuar); na arena ja ha luta, e a tecla de salvar nao vale: vai pelo console


def certos(copia):
    """{nome: biografia}, dos seis .chr com .bio ao lado"""
    out = {}
    for x in (copia / "characters").iterdir():
        if x.suffix.lower() == ".chr" and x.stem in LUGAR:
            out[x.read_bytes()[8:0x28].split(b"\0")[0].decode("utf-8")] = q.texto_bio(x.with_suffix(".bio").read_bytes()).decode()
    return out


def exportados(copia, pasta):
    """quatro personagens de quem joga, em pasta/characters, feitos das fichas da copia sem a marca dos seis; devolve {nome: biografia}"""
    d, out = pasta / "characters", {}
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for i, n in enumerate(("OGBERSER", "OFSORCER", "OEPRIEST", "ODSHADOW"), 1):
        b_ = next(x for x in (copia / "characters").iterdir() if x.name.lower() == f"{n}.chr".lower()).read_bytes()
        nome = f"Teste {i}"
        c = bytearray(b_[:8] + nome.encode().ljust(32, b"\0") + b_[0x28:].replace(b"UVBIO\0", b"UVNAO\0"))
        struct.pack_into("<I", c, struct.unpack_from("<I", c, 0x28)[0] + b.BIO, 0xF0000D + i)  # a exportada leva o numero do lugar que a pessoa tinha
        (d / f"UVT{i}.chr").write_bytes(c)
        out[nome] = f"BIOGRAFIA {i} de quem joga"
        (d / f"UVT{i}.bio").write_text(out[nome])
    return out


def limpo(t):
    return " ".join((t or "").split())


def julgar(certo, gente, tlk):
    """[erro]; gente = [(nome, numero, texto ou None)] do save"""
    tem = {n: limpo(tlk(r) if t is None else t) for n, r, t in gente}
    dono = {limpo(t): n for n, t in certo.items()}
    return [f"{n}: " + ("NAO ESTA NA EQUIPE" if n not in tem else f"tem a de {dono[tem[n]]}" if tem[n] in dono else f"tem {tem[n][:60]!r}") for n, t in certo.items() if tem.get(n) != limpo(t)]


def veredito(ruins):
    """0 certo; 1 alguem com texto errado; 2 so faltou gente: a equipe nao se formou (clique perdido), e isso nao prova nada"""
    return 0 if not ruins else 2 if all(r.endswith("NAO ESTA NA EQUIPE") for r in ruins) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--campanhas", default=",".join(CAMPANHAS))
    ap.add_argument("--misto", action="store_true")
    ap.add_argument("--sem", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    quais = a.campanhas.split(",")
    if set(quais) - set(CAMPANHAS):
        ap.error("campanhas: " + " ".join(CAMPANHAS))
    certo, perfil = certos(a.copia), a.destino / "perfil"
    if a.misto:
        dois = {n: t for n, t in certo.items() if n in ("Rafael Parise", "Elowen Aster")}
        certo = dois | exportados(a.copia, perfil)
    if not a.so_comparar:
        env = {k: v for k, v in os.environ.items() if k != "UVABRIU_SO"} | ({} if a.sem else {"UVABRIU_SO": f"{os.environ.get('UVABRIU_SO', '')} {biografia.compilar()}".strip()})
        with ThreadPoolExecutor(3) as fila:
            list(fila.map(lambda k: jogar([sys.executable, f.__file__, str(a.copia), str(a.destino / k), *passos(k, a.misto), *(["--perfil", str(perfil)] if a.misto else []), "--console", "C:Eval('SaveGame(1)')"], env=env, prazo=560), quais))
    falas = q.ler_tlk(a.copia / "lang/pt_BR/dialog.tlk")[1]
    tlk = lambda r: falas[r][1].decode("utf-8", "replace") if 0 <= r < len(falas) else ""  # noqa: E731
    fins = []
    for k in quais:
        saves = [x.parent for x in (a.destino / k / "save").rglob("*") if x.name.lower() == "baldur.gam"]
        if not saves:
            print(f"{k}: SEM PROVA, nao salvou (veja {a.destino / k})")
            fins.append(2)
            continue
        ruins = julgar(certo, b.ler(max(saves, key=lambda x: x.stat().st_mtime)), tlk)
        fins.append(veredito(ruins))
        print(f"{k}: {('certo, os seis com a sua', 'ERRADO', 'SEM PROVA, a equipe nao se formou inteira')[fins[-1]]}", *ruins, sep="\n   ")
    return 1 if 1 in fins else max(fins)


if __name__ == "__main__":
    sys.exit(main())
