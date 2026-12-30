"""2540 (P341) com o WeiDU de verdade: as seis racas grandes ficam com os bytes do gerar_racas.py e o texto que a tela mostra, e rodar de novo nao soma"""
import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import gerar_racas as r
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-final-r"
RAIZ = Path(__file__).resolve().parents[1]
MOD = RAIZ / "mods/univo_eet"
RACAS = json.loads((RAIZ / "docs/racas-jogaveis.json").read_text(encoding="utf-8"))["racas"]


def test_grandes_sao_as_do_livro():
    assert {n for n, x in RACAS.items() if r.grande(x)} == {"gnoll", "bugbear", "meio-ogro", "ogro", "ogro mago", "minotauro"}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
@pytest.mark.parametrize("com_minotauro", [False, True])
def test_componente(tmp_path, com_minotauro):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    lua = Leitor(COPIA).ler("m_uvracd", "lua").decode()
    no_jogo = {n: x for n, x in RACAS.items() if re.search(rf"magia = 'uvr{r.RACAS[n][0]}'", lua, re.I)}
    assert "ogro" in no_jogo
    emprestado = None
    if com_minotauro and "minotauro" not in no_jogo:  # a copia e de antes do minotauro: ele entra na tabela com o texto do orc
        emprestado = "orc"
        linha_orc = re.search(rf"desc = \d+, magia = 'uvr{r.RACAS['orc'][0]}'", lua, re.I)[0]
        lua = "-- { " + re.sub(r"'uvr\w+'", "'uvrmin'", linha_orc, flags=re.I) + " }\n" + lua
        no_jogo["minotauro"] = RACAS["minotauro"]
    (t / "override/m_uvracd.lua").write_text(lua)
    velha = {}
    for n, x in no_jogo.items():
        inteira = r.magia(r.da_raca(n, x))
        velha[n] = r.magia([e for e in (inteira[0x9A + 48 * i:0xCA + 48 * i] for i in range((len(inteira) - 0x9A) // 48)) if e not in (r.efeito(278, -1), r.efeito(0, -1))])
        assert (velha[n] != inteira) == r.grande(x)
        (t / f"override/uvr{r.RACAS[n][0].lower()}.spl").write_bytes(velha[n])
    shutil.copy(MOD / "lib/tamanho_grande.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/tamanho_grande.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        p = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert p.returncode == 0 and "ERROR" not in p.stdout and "WARNING" not in p.stdout, p.stdout[-1500:]
        vistos.append({x.name.lower(): x.read_bytes() for x in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert vistos[0] == vistos[1]
    g, antes = Leitor(t), Leitor(COPIA)
    for n, x in no_jogo.items():
        nome = f"uvr{r.RACAS[n][0].lower()}"
        assert vistos[0][nome + ".spl"] == r.magia(r.da_raca(n, x)), n
        ref = int(re.search(rf"desc = (\d+), magia = '{nome}'", lua, re.I)[1])
        linha = "- Tamanho grande: -1 no ataque e na classe de armadura, e sofre o dano que as armas causam em criaturas grandes.\n"
        assert g.txt(ref) == (antes.txt(ref).replace("- Classes: ", linha + "- Classes: ") if r.grande(x) or n == emprestado else antes.txt(ref)), n
        assert not r.grande(x) or linha in r.descricao(n, x)
