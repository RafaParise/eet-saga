#!/usr/bin/env python3
"""provar_cenas_presas.py - P178, numa COPIA: as duas cenas do BG2 que se quebravam, com o roteiro velho e com o consertado (univo-core, 26/12/2026)

  ettin   Floresta Selvagem (OH6000) sem o ettin de ilusao, como quando ele e dissipado antes da cena
  vivo    a mesma cena com o ettin: tem de seguir igual, e acabar
  neera   Distrito da Ponte (AR0500): a equipe a vista so de Lanneth, que morre de longe; depois anda ate Mereth. O velho nao prende: a conversa para no meio e a Neera nunca entra na historia
  ponte   o mesmo caminho sem ninguem morrer: a cena tem de ir ao fim com os dois
Na cena a barra do jogo some e o relogio da prova para com ela: se a cena nunca acaba, o "fim" nunca sai no registro.
Uso: python3 provar_cenas_presas.py COPIA DESTINO [--casos ettin,vivo,neera,ponte] [--lados velho,novo] [--so-comparar]     ~2 min por partida (4 min na que prende)
Saida 0 = o velho quebra e o consertado nao; 1 = diferente disso; 2 = falta prova. As fotos ficam no DESTINO.
"""
import argparse
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_boo  # noqa: E402
import provar_reforma as r  # noqa: E402
import saves_rapidos  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = r.eval_
NOVOS = ("ohngncap.bcs", "ohnmeret.bcs", "ohnlanne.bcs", "uvneerac.bcs", "ohnlanne.cre", "ohnwarwi.cre", "ohnellis.cre")
LONGE = "[4326.247]"  # aonde a propria cena leva Lanneth ao sair: a 415 de onde ela espera e a 530 de Mereth


def consertados(copia, quais=NOVOS, tph="consertos_sem_versao.tph"):
    """{arquivo: bytes} que o consertos_sem_versao.tph escreve, instalado num jogo minimo a parte (o override da copia nao e tocado)"""
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        t = Path(t)
        (t / "override").mkdir()
        (t / "lang/en_US").mkdir(parents=True)
        (t / "m").mkdir()
        shutil.copy(copia / "chitin.key", t)
        shutil.copy(copia / "lang/en_US/dialog.tlk", t / "lang/en_US")
        (t / "data").symlink_to(copia / "data")
        for x in (copia / "override").iterdir():
            if x.suffix.lower() == ".ids" or x.name.lower() in quais:
                shutil.copy(x, t / "override" / x.name.lower())
        shutil.copy(AQUI / tph, t / "m")
        (t / "m/m.tp2").write_text(f"BACKUP ~m/backup~\nAUTHOR ~univo~\nBEGIN ~m~\nINCLUDE ~m/{tph}~\n")
        s = subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "m/m.tp2", "--force-install", "0"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=110).stdout
        if "SUCCESSFULLY INSTALLED" not in s:
            sys.exit(s[-1500:])
        return {x.name.lower(): x.read_bytes() for x in (t / "override").iterdir() if x.name.lower() in quais}


def sem_ettin(are):
    """a area com o ettin fora do horario de toda hora: nunca aparece, como se ja estivesse dissipado"""
    d = bytearray(are)
    o, n = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
    achou = 0
    for z in range(o, o + 0x110 * n, 0x110):
        if d[z + 0x80:z + 0x88].split(b"\0")[0].lower() == b"ohnettin":
            struct.pack_into("<I", d, z + 0x40, 0)
            achou += 1
    assert achou == 1, f"ettin: {achou} na area"
    return bytes(d)


def fases(caso):
    ini = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')")]
    grava = [(3000, "uvLog('livre')"), (3000, E("SaveGame(1)")), (500, "uvLog('fim')")]
    if caso in ("ettin", "vivo"):
        return ini + [(9000, "uvC:MoveToArea('OH6000')"), (2500, E("ActionOverride(Player1,JumpToPoint([640.700]))") + " uvLog('chegou')"), (15000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('ali')"), *grava]
    gente = [("NEERA8", "[3927.485]"), ("OHNMERET", "[3810.378]"), ("OHNLANNE", "[3921.340]"), ("OHNREDW", "[3769.437]"), ("OHNWARWI", "[3721.410]"), ("OHNELLIS", "[3848.448]")]
    return ini + [(9000, "uvC:MoveToArea('AR0500')"), (1500, E('ActionOverride("inspect",DestroySelf())') + " " + E(f"ActionOverride(Player1,JumpToPoint({LONGE}))") + " " + " ".join(E(f'CreateCreature("{q}",{o},S)') for q, o in gente) + " uvLog('chegou')"),
                  (9000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('de longe')"), (3000, E("SaveGame(1)")), (4000, (E('Kill("OHNLANNE")') if caso == "neera" else "") + " uvLog('golpe')"), (15000, E("ActionOverride(Player1,MoveToPointNoInterrupt([3850.390]))") + " uvLog('anda')"), (45000, "uvLog('espera a cena')"), *grava]


def passos(caso):
    return "log:UVREF.chegou espera:3 foto:chegou espera:20 foto:cena " + "log:UVREF.livre " * 4 + "foto:livre log:UVREF.fim saves:s0,1 foto:fim"


def mais_nova(pasta):
    """a gravacao rapida mais nova. Nem a data nem o numero servem: o motor guarda 4 e a 5a entra por cima da 1a, com o nome sem numero"""
    return saves_rapidos.mais_novo(x for x in Path(pasta).glob("000000001-*") if (x / "BALDUR.gam").is_file())


def neera_na_historia(pasta):
    """a cena da Ponte foi ate o fim? (OHN_NEERA_RENC, que a ultima parte dela escreve); None sem save"""
    x = mais_nova(pasta)
    g = x and x / "BALDUR.gam"
    return None if not g else {k.lower(): v for k, v in provar_boo.variaveis(g.read_bytes()).items()}.get("ohn_neera_renc", 0) == 1


def julgar(linhas, ponte):
    """linhas = {(caso, lado): [registro]}; ponte = {(caso, lado): a cena da Neera foi ate o fim?}"""
    for (caso, lado), z in linhas.items():
        if caso in ("neera", "ponte"):
            foi = ponte.get((caso, lado))
            yield (None if foi is None else foi == (lado == "novo" or caso == "ponte")), f"{caso}, roteiro {lado}: {'a cena vai ate o fim' if foi else 'a cena para no meio e a Neera se perde' if foi is False else 'sem save'}"
            continue
        chegou, fim = "chegou" in z, "fim" in z
        quer = lado == "novo" or caso == "vivo"
        yield (None if not chegou else fim == quer), f"{caso}, roteiro {lado}: {'a cena acaba e o jogo segue' if fim else 'o jogo fica preso na cena' if chegou else 'a partida nao chegou la'}"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--casos", default="ettin,vivo,neera,ponte")
    a.add_argument("--lados", default="velho,novo")
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    casos = [(c, l) for c in a.casos.split(",") for l in a.lados.split(",")]
    if not a.so_comparar:
        novos, over = consertados(copia), copia / "override"
        base = provar_boo.base_bg2(a.destino / "_base-bg2/000000007-Prova")
        for caso, lado in casos:
            por = dict(novos) if lado == "novo" else {}
            if caso == "ettin":
                por["oh6000.are"] = sem_ettin(Leitor(copia).ler("oh6000", "are"))
            nomes = {x.name.lower(): x for x in over.iterdir()}
            guarda = {n: (nomes[n], nomes[n].read_bytes()) if n in nomes else (over / n, None) for n in por}
            try:
                for n, b in por.items():
                    guarda[n][0].write_bytes(b)
                nome = f"{caso}-{lado}"
                z = p.rodar(copia, a.destino, {nome: fases(caso)}, {nome: passos(caso)}, base=base, juntos=1, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"})[nome]
                (a.destino / f"{nome}.txt").write_text("\n".join(z))
                print(f"{nome}:", *z, sep="\n   ", flush=True)
            finally:
                for x, b in guarda.values():
                    x.write_bytes(b) if b is not None else x.unlink(missing_ok=True)
    js = list(julgar({(c, l): (a.destino / f"{c}-{l}.txt").read_text().splitlines() if (a.destino / f"{c}-{l}.txt").exists() else [] for c, l in casos}, {(c, l): neera_na_historia(a.destino / f"{c}-{l}/s0") for c, l in casos}))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
