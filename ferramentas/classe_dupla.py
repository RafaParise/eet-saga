#!/usr/bin/env python3
"""classe_dupla.py - P65: numa COPIA do save, o humano de classe dupla cuja classe nova ja PASSOU a antiga vira multiclasse, e as duas sobem juntas.

O jogo so devolve a classe antiga quando o nivel da nova fica MAIOR; antes disso nao mexe. O que muda na ficha (docs/CLASSES.md):
- some a marca de "classe original"; as outras marcas ficam;
- XP em dobro: a multiclasse divide o XP por 2, e assim cada classe fica com o que a nova ja tinha;
- pericias: vale a maior das duas classes, como o proprio jogo faz.
Kit, magias, vida e itens nao mudam. O save original e so lido.
Uso: python3 ferramentas/classe_dupla.py SAVE [--aplicar DESTINO]
     python3 ferramentas/classe_dupla.py --vigiar PASTA_SAVE [--registro ARQ]   (o crash_eet.py jogar faz isto sozinho, com o jogo aberto)
O vigia poe ao lado de cada save que precisa um OUTRO, "Classes unidas ...", que aparece na tela Carregar. O save do jogador nunca e tocado; so se
refaz um "Classes unidas" que o proprio vigia escreveu e ninguem regravou.
Sai 0 se nao ha o que converter ou converteu; 3 se ha e foi so simulacao; 2 se o pedido esta errado. Desfazer: apagar o DESTINO.
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402
import consertar_personagem as K  # noqa: E402

GUERREIRO, MAGO, CLERIGO, LADRAO, DRUIDA, PATRULHEIRO = 0x8, 0x10, 0x20, 0x40, 0x80, 0x100
MARCAS = 0x1F8
# classe da ficha (0x273) -> classe do 1o e do 2o nivel (0x234)
CLASSES = {7: (GUERREIRO, MAGO), 8: (GUERREIRO, CLERIGO), 9: (GUERREIRO, LADRAO), 13: (MAGO, LADRAO), 14: (CLERIGO, MAGO),
           15: (CLERIGO, LADRAO), 16: (GUERREIRO, DRUIDA), 18: (CLERIGO, PATRULHEIRO)}
PERICIA = 233


def situacao(c):
    """None se nao e classe dupla; senao (nivel antigo, nivel novo)"""
    marca, par = struct.unpack_from("<I", c, 0x10)[0] & MARCAS, CLASSES.get(c[0x273])
    if not par or marca not in par:
        return None
    i = par.index(marca)
    return c[0x234 + i], c[0x235 - i]


def converter(c):
    """a ficha multiclasse, do mesmo tamanho"""
    c = bytearray(c)
    struct.pack_into("<I", c, 0x10, struct.unpack_from("<I", c, 0x10)[0] & ~MARCAS)
    struct.pack_into("<I", c, 0x18, min(2 * struct.unpack_from("<I", c, 0x18)[0], 0x7FFFFFFF))
    eo, en = struct.unpack_from("<II", c, 0x2C4)
    for i in range(en):
        p = eo + i * (264 if c[0x33] else 48)
        op, onde = (struct.unpack_from("<I", c, p + 8)[0], p + 0x14) if c[0x33] else (struct.unpack_from("<H", c, p)[0], p + 4)
        if op == PERICIA:
            v = struct.unpack_from("<I", c, onde)[0]  # bits 0-2 = classe ativa, 3-5 = a outra
            struct.pack_into("<I", c, onde, v & ~0x3F | max(v & 7, v >> 3 & 7))
    return bytes(c)


def registros(g, so_equipe=False):
    """[(nome, inicio, tamanho)] de todos no save, recrutaveis inclusive"""
    for off in (0x20,) if so_equipe else (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, off)
        for r in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, r + 4)
            if ct and g[co:co + 8] == b"CRE V1.0":
                yield C.txt(g[r + 0xC0:r + 0xE0]) or C.txt(g[co + 0x280:co + 0x2A0]), co, ct


def converter_gam(g):
    """(gam novo, [linhas do que mudou], [linhas de quem ainda espera]). So quem esta na equipe: Imoen, Nalia e Anomen ja nascem de classe dupla e,
    parados fora dela, fariam todo save parecer que precisa de conversao"""
    g, mudou, espera = bytearray(g), [], []
    for nome, co, ct in list(registros(g, so_equipe=True)):
        s = situacao(g[co:co + ct])
        if not s:
            continue
        if s[1] <= s[0]:
            espera.append(f"{nome}: classe nova no nivel {s[1]}, antiga no {s[0]}; converte quando a nova chegar ao {s[0] + 1}")
            continue
        xp = struct.unpack_from("<I", g, co + 0x18)[0]
        g[co:co + ct] = converter(g[co:co + ct])
        mudou.append(f"{nome}: classe antiga {s[0]}, nova {s[1]}: vira multiclasse; XP {xp} -> {struct.unpack_from('<I', g, co + 0x18)[0]} ({xp} por classe)")
    return bytes(g), mudou, espera


UNIDAS = "Classes unidas"


def resumo(b):
    return hashlib.sha256(b).hexdigest()


def varrer(pasta, registro, parado=3):
    """uma volta do vigia: devolve [(save novo, linhas)]. registro (JSON, fora da pasta dos saves) lembra o que ja foi feito"""
    pasta, registro, feitos = Path(pasta), Path(registro), []
    visto = json.loads(registro.read_text(encoding="utf-8")) if registro.exists() else {}
    for save in sorted(p for p in pasta.glob("[0-9]*-*") if p.is_dir()):
        alvo = K.gam_de(save)
        arquivos = [x for x in save.iterdir() if x.is_file()]
        if not alvo or not any(x.name.lower() == "baldur.sav" for x in arquivos) or time.time() - max(x.stat().st_mtime for x in arquivos) < parado:
            continue  # o jogo ainda esta gravando
        carimbo = [alvo.stat().st_mtime_ns, alvo.stat().st_size]
        antes = visto.get(save.name, {})
        if antes.get("carimbo") == carimbo:
            continue
        novo, mudou, _ = converter_gam(alvo.read_bytes())
        visto[save.name] = {**antes, "carimbo": carimbo}
        if mudou:
            destino = pasta / antes["destino"] if antes.get("destino") else None
            nosso = destino and destino.is_dir() and K.gam_de(destino) and resumo(K.gam_de(destino).read_bytes()) == antes["resumo"]
            if not nosso:
                n = max([99] + [int(p.name.split("-")[0]) for p in pasta.glob("[0-9]*-*") if p.name.split("-")[0].isdigit()]) + 1
                destino = pasta / f"{n:09d}-{UNIDAS} {re.sub(r'^[0-9]+-', '', save.name).replace(UNIDAS + ' ', '')}"
            meio = pasta.parent / f".{destino.name}.tmp"
            shutil.rmtree(meio, ignore_errors=True)
            shutil.copytree(save, meio, copy_function=shutil.copyfile)
            (meio / alvo.name).write_bytes(novo)
            if nosso:
                shutil.rmtree(destino)
            meio.rename(destino)
            visto[save.name].update(destino=destino.name, resumo=resumo(novo))
            feitos.append((destino, mudou))
        registro.parent.mkdir(parents=True, exist_ok=True)
        tmp = registro.with_name(registro.name + ".tmp")
        tmp.write_text(json.dumps(visto, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(registro)
    return feitos


def vigiar(pasta, registro, parar=None, avisar=print, intervalo=3):
    """ate parar (threading.Event) ser ligado; um erro aqui nunca pode atrapalhar o jogo"""
    while True:
        try:
            for destino, linhas in varrer(pasta, registro):
                avisar(destino, linhas)
        except Exception as e:  # noqa: BLE001
            print(f"vigia da classe dupla: {type(e).__name__}: {e}", flush=True)
        if parar is None:
            time.sleep(intervalo)
        elif parar.wait(intervalo):
            return


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("save", nargs="?")
    ap.add_argument("--vigiar", metavar="PASTA_SAVE", type=Path)
    ap.add_argument("--registro", type=Path, default=Path.home() / "Jogos" / "_logs-eet" / "classes-unidas.json")
    ap.add_argument("--aplicar", metavar="DESTINO")
    a = ap.parse_args(argv)
    if bool(a.save) == bool(a.vigiar):
        ap.error("diga o SAVE ou --vigiar")
    if a.vigiar:
        vigiar(a.vigiar.expanduser(), a.registro, avisar=lambda d, linhas: print(d.name, *linhas, sep="\n  ", flush=True))
    save = Path(a.save).expanduser().resolve()
    alvo = K.gam_de(save) if save.is_dir() else None
    if not alvo:
        print("SAVE precisa ter o BALDUR.gam")
        return 2
    destino = Path(a.aplicar).expanduser().resolve() if a.aplicar else None
    if destino and (destino.exists() or save in destino.parents):
        print(f"destino ja existe ou fica dentro do save: {destino}")
        return 2
    g, mudou, espera = converter_gam(alvo.read_bytes())
    for linha in espera + mudou:
        print(linha)
    if not mudou:
        print("nada a converter")
        return 0
    if not destino:
        print("simulacao: nada gravado (use --aplicar DESTINO)")
        return 3
    shutil.copytree(save, destino)
    (destino / alvo.name).write_bytes(g)
    print(f"copia convertida em {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
