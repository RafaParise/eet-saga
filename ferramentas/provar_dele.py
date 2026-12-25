#!/usr/bin/env python3
"""provar_dele.py - P43: a versao modificada do Rafael abre no Linux, carrega uma COPIA de um save dele e salva de novo com a equipe inteira.

Roda na tela virtual, com perfil de mentira: nem a pasta dele nem os saves sao tocados. Monte antes: python3 ferramentas/bgee_dele.py --aplicar
Uso: python3 ferramentas/provar_dele.py [DESTINO]   (~1,5 min)     Saida 0 = carregou e salvou com os mesmos personagens
"""
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bgee_dele as b  # noqa: E402
import foto_jogo as f  # noqa: E402

SAVE = "000000034-Antes de sair da fortaleza da vela"
PASSOS = ("espera:22 tecla:Escape espera:3 tecla:Escape espera:4 clique:649,492 espera:3 clique:962,222 espera:3 clique:962,288 espera:3 "
          "clique:620,170 espera:1 clique:914,682 espera:28 foto:jogo clique:36,400 espera:4 clique:348,465 espera:4 foto:opcoes clique:946,157 espera:3 texto:prova foto:nome tecla:Return espera:8 foto:gravar saves:depois,0").split()


def equipe(gam):
    """[(nome, vida maxima, XP)] de quem esta na equipe, lido do BALDUR.gam"""
    d = gam.read_bytes()
    o, n = struct.unpack_from("<II", d, 0x20)
    out = []
    for k in range(n):
        p = o + 0x160 * k
        c = d[struct.unpack_from("<I", d, p + 4)[0]:]
        out.append((d[p + 0xC0:p + 0xE0].split(b"\0")[0].decode("utf-8", "replace"), *struct.unpack_from("<H", c, 0x26), *struct.unpack_from("<I", c, 0x18)))
    return out


def gam_de(pasta):
    return next(x for x in pasta.iterdir() if x.name.lower() == "baldur.gam")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    destino = Path(argv[0]) if argv else Path.home() / ".cache/eet-dele"
    shutil.rmtree(destino, ignore_errors=True)
    f.PERFIL = str(Path(f.PERFIL).parent / b.NOME)
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(b.SAVES_DE / "save" / SAVE, Path(t) / "save" / SAVE)
        shutil.copy2(b.SAVES_DE / "baldur.lua", Path(t) / "Baldur.lua")
        f.main([str(b.DESTINO), str(destino), "--perfil", t, *PASSOS])
    novos = [x for x in (destino / "depois").rglob("*") if x.name.lower() == "baldur.gam" and SAVE not in str(x)] if (destino / "depois").is_dir() else []
    if not novos:
        print("SEM PROVA: o jogo nao salvou depois de carregar")
        return 2
    antes, depois = equipe(gam_de(b.SAVES_DE / "save" / SAVE)), equipe(novos[0])
    print("antes ", antes)
    print("depois", depois)
    return int(antes != depois or not antes)


if __name__ == "__main__":
    sys.exit(main())
