"""instalar.py - monta o univo_vidente num jogo minimo de rascunho; o jogo de verdade so e lido (pc-linux, 27/12/2026). Usado pelos testes e pelas provas"""
import shutil
import subprocess
from contextlib import contextmanager
from pathlib import Path

AQUI = Path(__file__).parent
TP2 = """BACKUP ~univo_vidente/backup{n}~
AUTHOR ~univo~
AUTO_EVAL_STRINGS
BEGIN ~vidente {n}~
OUTER_SPRINT uv_pasta ~univo_vidente~
OUTER_SPRINT uv_bau_nome ~Baú de Luth~
LOAD_TRA ~univo_vidente/tra/luth1281.tra~
INCLUDE ~univo_vidente/lib/passagem_so_com_a_equipe.tph~
INCLUDE ~univo_vidente/lib/cenas_sem_brecha.tph~
INCLUDE ~univo_vidente/lib/bau.tph~
INCLUDE ~univo_vidente/lib/luth1281.tph~
INCLUDE ~univo_vidente/lib/conduto.tph~
LOAD_TRA ~univo_vidente/tra/luth.tra~
INCLUDE ~univo_vidente/lib/velho.tph~
LOAD_TRA ~univo_vidente/tra/cais.tra~
INCLUDE ~univo_vidente/lib/cais.tph~
INCLUDE ~univo_vidente/lib/vitoria_no_hjollder.tph~
INCLUDE ~univo_vidente/lib/saida_de_easthaven.tph~
LOAD_TRA ~univo_vidente/tra/hjollder.tra~
INCLUDE ~univo_vidente/lib/hjollder.tph~
LOAD_TRA ~univo_vidente/tra/morte.tra~
INCLUDE ~univo_vidente/lib/morte.tph~
INCLUDE ~univo_vidente/lib/paginas.tph~
"""
FORA = ("passagem_so_com_a_equipe.tph", "cenas_sem_brecha.tph", "vitoria_no_hjollder.tph", "saida_de_easthaven.tph")  # moram na pasta de cima, com teste e prova proprios
ROTEIROS = ("bg1001", "ar0406", "id0000", "iw0000", "iw1000", "iw1100", "iw6300", "iwto1000", "iwtoeet", "idto1006", "idshcut1", "iwshcut1", "id2000", "fciwdelm", "idtoeet", "idlu2109", "id1105", "id9603", "id2109", "id1100", *(f"id10{n:02d}" for n in range(17)))



def ja_tem(jogo):
    """o univo_vidente ja esta instalado neste jogo (pelo WeiDU de verdade: luth_na_copia.py)"""
    log = Path(jogo) / "WeiDU.log"
    return log.is_file() and any(x.lower().startswith("~univo_vidente/") for x in log.read_text(encoding="utf-8", errors="replace").splitlines())


@contextmanager
def instalado(jogo, tmp, roteiros=ROTEIROS, outros=("worldmap.wmp", "dhjollde.dlg", "id1006.are", "iw1000.are", "pdialog.2da", "fciwdelm.cre", "hjollder.cre", "m_uvlivp.lua", "xplevel.2da", "scrl2l.itm"), vezes=1, mais=()):
    """da a pasta do jogo minimo com o mod instalado; as mudancas estao em override/ e lang/pt_BR/dialog.tlk"""
    jogo, t = Path(jogo), Path(tmp)
    if ja_tem(jogo):  # os .itm e .sto do rascunho sao atalhos: instalar de novo gravaria atraves deles, dentro do jogo (28/12)
        raise RuntimeError(f"{jogo} ja tem o univo_vidente: instalar por cima mudaria o jogo")
    for d in ("override", "lang/pt_BR", "lang/en_US"):  # sem a en_US o WeiDU nao reconhece o jogo
        (t / d).mkdir(parents=True)
    shutil.copy(jogo / "chitin.key", t)
    for d in ("pt_BR", "en_US"):
        shutil.copy(jogo / f"lang/{d}/dialog.tlk", t / f"lang/{d}")
    (t / "data").symlink_to((jogo / "data").resolve())
    quer = {f"{n}.bcs" for n in roteiros} | {"thalan.cre", "bag04.sto", *outros}
    lidos = {x.split()[1] for k in (1, 2) for x in (AQUI / f"lib/uvpagina{k}.2da").read_text().splitlines()[3:]}  # quem escreve no diario dos Vales
    for p in (jogo / "override").iterdir():
        if (p.suffix.lower() in (".itm", ".sto") or p.name.lower() in lidos) and p.name.lower() not in quer:
            (t / "override" / p.name.lower()).symlink_to(p.resolve())  # so lidos: as bolsas se acham pelo tipo
        elif p.suffix.lower() == ".ids" or p.name.lower() in quer:
            shutil.copy(p, t / "override" / p.name.lower())
    for p in mais:  # arquivo de outro jogo que este nao tem
        shutil.copy(p, t / "override" / Path(p).name.lower())
    shutil.copytree(AQUI, t / "univo_vidente", ignore=shutil.ignore_patterns("*.py", "__pycache__", ".*"))
    for n in FORA:
        shutil.copy(AQUI.parent / n, t / "univo_vidente/lib")
    for n in range(vezes):
        (t / f"v{n}.tp2").write_text(TP2.format(n=n), encoding="utf-8")
        r = weidu(t, f"v{n}.tp2", "--force-install", "0")
        if "SUCCESSFULLY INSTALLED" not in r or "INSTALLED WITH WARNINGS" in r:
            raise RuntimeError("\n".join(x for x in r.splitlines() if "WARN" in x or "ERROR" in x)[:1500] + "\n...\n" + r[-1500:])
    yield t


@contextmanager
def na_copia(copia, tmp, **k):
    """instala no rascunho e empresta o resultado a uma copia _prova-*: tudo o que mudou no override e a tabela de textos; ao sair, a copia volta ao que era"""
    copia = Path(copia)
    if not copia.resolve().name.startswith("_prova"):
        raise SystemExit("so em copia _prova-*")
    if ja_tem(copia):  # prova o que o WeiDU instalou, sem por nem tirar nada
        yield set()
        return
    ov = copia / "override"
    ha = {p.name.lower(): p for p in ov.iterdir()}
    with instalado(copia, tmp, **k) as t:
        novos = {ha.get(p.name.lower(), ov / p.name.lower()): p.read_bytes() for p in (t / "override").iterdir() if p.suffix.lower() != ".ids" and not p.is_symlink() and (p.name.lower() not in ha or ha[p.name.lower()].read_bytes() != p.read_bytes())}
        novos[copia / "lang/pt_BR/dialog.tlk"] = (t / "lang/pt_BR/dialog.tlk").read_bytes()
        antes = {p: p.read_bytes() if p.exists() else None for p in novos}
        try:
            for p, b in novos.items():
                p.write_bytes(b)
            yield {p.name.lower() for p in novos}
        finally:
            for p, b in antes.items():
                if b is None:
                    p.unlink(missing_ok=True)
                else:
                    p.write_bytes(b)


def weidu(t, *a):
    r = subprocess.run(["weidu", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view", *a], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    return r.stdout + r.stderr
