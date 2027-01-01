#!/usr/bin/env python3
"""trocar_final.py - a candidata provada vira a versao final da EET, por troca de nome de pasta, com volta (24/12/2026, para a sessao da EET).

  trocar_final.py CANDIDATA                        simula: confere tudo e diz o que faria (so le)
  trocar_final.py CANDIDATA --aplicar              a final vira eet-ANTES-interface-DATA e a candidata vira eet
  trocar_final.py --desfazer PASTA_ANTES [--aplicar]   poe a pasta de antes de volta; a que estava em uso fica guardada, nada se apaga
      --final PASTA    padrao ~/Jogos/EET-iwd/eet        --projeto PASTA   onde esta ferramentas/provar_final.sh

Recusa (saida 2) se: ha jogo aberto; a candidata nao e vizinha da final (a troca tem de ser so de nome); falta na candidata algum arquivo da final
(sem contar maiusculas nem as copias de desinstalacao do WeiDU, MOD/backup/N/); ou alguma prova do provar_final.sh ainda nao vale para ela. Nunca apaga nada.
Duas faltas sao aceitas, com prova (01/01/2027, a leva 21 seria recusada por 20054 arquivos sem nenhum problema): figura de mod que passou a morar num pacote
(.bif, pelo chitin.key) ou no override; e recurso que um componente NOSSO tirou por ser copia (RETIRAM: esta no backup dele). Neste caso, save que ainda o cita recusa a troca.
"""
import argparse
import os
import re
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path

PROJETO = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"


PREPARO = "univo_eet/salvaguarda/"   # fichas geradas para o instalador copiar ao override (1610): o jogo nao le esta pasta, o que conta e a do override (28/12)
DESINSTALAR = re.compile(r"[^/]+/backup/\d+/")   # copia de desinstalacao do WeiDU: e de cada montagem, muda com o componente que mexeu no arquivo


def arquivos(raiz):
    return {x for d, _, fs in os.walk(raiz) for f in fs if not DESINSTALAR.match(x := os.path.relpath(os.path.join(d, f), raiz).lower())}


RETIRAM = ("2750", "2770", "2780", "2870")   # univo_eet: um feitico so de cada, um item so de cada, efeito que nunca agia, um pacote por traco
TIPOS = {".bam": 0x3e8, ".itm": 0x3ed, ".spl": 0x3ee}   # Infinity Engine Structures Description Project, tipos de recurso
SAVES = Path.home() / ".local/share/Baldur's Gate - Enhanced Edition Trilogy/save"


def do_pacote(raiz):
    """nomes (com extensao) que o chitin.key da pasta entrega"""
    k = next((p for p in raiz.iterdir() if p.name.lower() == "chitin.key"), None)
    if not k:
        return set()
    b = k.read_bytes()
    n, o = struct.unpack_from("<I", b, 12)[0], struct.unpack_from("<I", b, 20)[0]
    ext = {v: e for e, v in TIPOS.items()}
    return {b[i:i + 8].split(b"\0")[0].decode("latin-1").lower() + ext[t] for i in range(o, o + n * 14, 14) if (t := struct.unpack_from("<H", b, i + 8)[0]) in ext}


def retirados(raiz):
    """o que os componentes RETIRAM guardaram para poder desinstalar: se falta no override, foram eles que tiraram"""
    return {x.lower() for n in RETIRAM if (d := raiz / "univo_eet/backup" / n).is_dir() for x in os.listdir(d)}


def dentro_do_save(arq):
    """os bytes de um .gam, ou de cada arquivo comprimido de um .sav"""
    b = arq.read_bytes()
    if arq.suffix.lower() != ".sav":
        yield b
        return
    i = 8
    while i + 4 <= len(b):
        i += 4 + struct.unpack_from("<I", b, i)[0]
        tam = struct.unpack_from("<I", b, i + 4)[0]
        yield zlib.decompress(b[i + 8:i + 8 + tam])
        i += 8 + tam


def saves_que_citam(nomes, pasta):
    """{save: nomes tirados que ele ainda usa}; o campo de recurso tem 8 bytes, completados com zero"""
    campos = {n.rsplit(".", 1)[0].encode("latin-1").ljust(8, b"\0"): n for n in nomes if n.endswith((".spl", ".itm"))}
    out = {}
    for a in sorted(pasta.glob("*/*")) if pasta.is_dir() and campos else []:
        if a.suffix.lower() in (".gam", ".sav"):
            for b in dentro_do_save(a):
                b = b.lower()
                out.setdefault(a.parent.name, set()).update(n for c, n in campos.items() if c in b)
    return {s: sorted(v) for s, v in out.items() if v}


def abertos(pastas, proc=Path("/proc")):
    """processos que trabalham dentro de uma das pastas (o jogo roda com a pasta dele como atual)"""
    out = []
    for p in proc.glob("[0-9]*"):
        try:
            c = Path(os.readlink(p / "cwd"))
        except OSError:
            continue
        if any(c == q or q in c.parents for q in pastas):
            out.append(f"{p.name} em {c}")
    return out


def faltam_provas(candidata, projeto):
    """nomes das provas em jogo que nao valem para esta candidata, mais a leitura; None = nao deu para saber"""
    copia = os.environ.get("COPIA") or next((str(p) for p in sorted(candidata.parent.parent.glob("_prova*")) if p.is_dir()), "")
    amb = {**os.environ, "JOGO": str(candidata), "COPIA": copia}   # o "jogo lista" so exige que COPIA exista; a padrao (_prova-final) saiu
    r = subprocess.run(["bash", "ferramentas/provar_final.sh", "jogo", "lista"], cwd=projeto, env=amb, capture_output=True, text=True)
    if r.returncode:
        return None
    return r.stdout.split()


def impede(final, candidata, projeto, volta=False, saves=SAVES):
    if not final.is_dir() or not (candidata / "WeiDU.log").is_file():
        return [f"falta a pasta {final if not final.is_dir() else candidata} (com WeiDU.log)"]
    if candidata.parent != final.parent or candidata == final:
        return [f"a candidata tem de ser outra pasta dentro de {final.parent}"]
    m = [f"pasta em uso: {x}" for x in abertos([final, candidata])]
    if volta:
        return m
    tem = arquivos(candidata)
    somem = sorted(x for x in arquivos(final) - tem if not (x.startswith(PREPARO) and "override/" + x[len(PREPARO):] in tem))
    pacote, tirados = (do_pacote(candidata), retirados(candidata)) if somem else (set(), set())
    nossos = [x for x in somem if x.startswith("override/") and x.split("/", 1)[1] in tirados]
    somem = [x for x in somem if x not in set(nossos) and not (x.endswith(".bam") and not x.startswith("override/") and (os.path.basename(x) in pacote or "override/" + os.path.basename(x) in tem))]
    for s, v in saves_que_citam([x.split("/", 1)[1] for x in nossos], saves).items():
        m.append(f"o save '{s}' usa {len(v)} recurso(s) que a candidata tirou: {' '.join(v[:5])}")
    if somem:
        m.append(f"{len(somem)} arquivo(s) da final nao existem na candidata: {somem[:5]}")
    f = faltam_provas(candidata, projeto)
    if f is None:
        m.append("provar_final.sh nao respondeu")
    elif f:
        m.append(f"{len(f)} prova(s) ainda nao valem para a candidata: {' '.join(f)}")
    return m


def trocar(final, nova, guarda):
    """final -> guarda, nova -> final. Se a segunda falha, a primeira volta."""
    if guarda.exists():
        raise SystemExit(f"ja existe {guarda}")
    os.rename(final, guarda)
    try:
        os.rename(nova, final)
    except OSError:
        os.rename(guarda, final)
        raise


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("candidata", type=Path, nargs="?")
    p.add_argument("--desfazer", type=Path, metavar="PASTA_ANTES")
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", type=Path, default=Path.home() / "Jogos/EET-iwd/eet")
    p.add_argument("--projeto", type=Path, default=PROJETO)
    p.add_argument("--saves", type=Path, default=SAVES)
    a = p.parse_args(argv)
    if bool(a.candidata) == bool(a.desfazer):
        p.error("diga a CANDIDATA ou --desfazer PASTA_ANTES")
    final, nova = a.final.resolve(), (a.candidata or a.desfazer).resolve()
    m = impede(final, nova, a.projeto, bool(a.desfazer), a.saves)
    if m:
        print("RECUSADO\n" + "\n".join(m))
        return 2
    guarda = final.parent / f"{final.name}-{'DESFEITA' if a.desfazer else 'ANTES'}-interface-{time.strftime('%Y%m%d-%H%M%S')}"
    print(f"{final} -> {guarda.name}\n{nova.name} -> {final.name}")
    if not a.aplicar:
        print("simulacao: nada mudou")
        return 0
    trocar(final, nova, guarda)
    print(f"feito. Voltar: python3 {Path(__file__).name} --desfazer '{guarda if a.candidata else final.parent / guarda.name}' --aplicar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
