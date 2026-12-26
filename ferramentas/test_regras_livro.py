"""P276: o leitor das tabelas do livro, a comparacao e o componente 1730 instalado de verdade numa miniatura."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import livro_tabelas as lt  # noqa: E402
import regras_livro as rl  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
JOGO = Path.home() / "Jogos/_prova-iwd2ui"
LIVRO = json.loads((RAIZ / "docs/regras-livro.json").read_text())


def test_numeros_do_wikitexto():
    assert [lt.inteiro(x) for x in ("-", "nil", "+2(+3)", "1,250", "15%", "3rd", "99%*", "1/6 turns")] == [0, 0, 2, 1250, 15, 3, 99, "1/6 turns"]
    assert lt.faixa("10-14") == [10, 11, 12, 13, 14] and lt.faixa("17+") == [17, 18, 19, 20] and lt.faixa("13 & up")[-1] == 20
    assert lt.tabelas('{| class="x"\n|+ T\n! A\n! B\n|-\n| [[X (PHB)|Y]]\n| —\n|}')[0] == ("T", [["A", "B"], ["Y", "-"]])


def test_livro_inteiro_vira_casas():
    c = rl.casas(LIVRO)
    assert set(rl.NOMES) == {x[0] for x in c} and len(c) > 2700
    assert len({x[:2] for x in c}) == len(c), "casa repetida esconde diferenca"
    v = {x[:2]: x[2] for x in c}
    assert v["acerto", "FIGHTER nível 20"] == 1 and v["vida", "WAR nível 10 fixo"] == 3 and v["vida", "ROG nível 10 dado"] == 6
    assert v["sabedoria", "19 círculo 3"] == 2 and v["forca", "18/100 DAMAGE"] == 4


def test_item_le_os_campos_do_livro():
    b = bytearray(0x72 + 0x38 + 96)
    b[0x4C] = 7
    b[0x64:0x6A] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little")
    b[0x6A:0x6E] = (0x72 + 0x38).to_bytes(4, "little")
    b[0x72 + 0x12], b[0x72 + 0x16], b[0x72 + 0x18], b[0x72 + 0x1A] = 5, 8, 1, 2
    b[0x72 + 0x38 + 4], b[0x72 + 0x38 + 8], b[0x72 + 0x38 + 52] = 3, 16, 1  # classe 3 (tipo 16) e escudo +1 (tipo 0)
    assert rl.item(bytes(b)) == {"peso": 7, "velocidade": 5, "lados": 8, "dados": 1, "bônus": 2, "classe": 3, "escudo": 1, "corte": 0, "perfuração": 0, "impacto": 0, "tiros": 1}


def test_diferenca_e_origem():
    lista = [("a", "x", 1, "T", "l", "c"), ("a", "y", 2, "T", "m", "c"), ("a", "z", 3, "T", "n", "c")]
    jogo = {("l", False): 1, ("m", False): 5, ("m", True): 5, ("n", False): None, ("n", True): 3}
    d = rl.comparar(lista, lambda t, lin, c, o: jogo.get((lin, o)))
    assert d == [("a", "y", 2, 5, "original"), ("a", "z", 3, None, "mod")], "casa que falta tambem e diferenca"
    assert rl.sem_motivo(d, {r"\|y\|": "m", "nada": "v"}) == ([d[1]], ["nada"])


@pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")
def test_componente_1730_em_miniatura(tmp_path):
    from auditar_progressao import DOISDA
    from chave_jogo import K
    for x in ("chitin.key", "data", "movies"):
        (tmp_path / x).symlink_to(JOGO / x)
    for x in ("dialog.tlk", "engine.lua", "weidu.conf"):
        shutil.copy(JOGO / x, tmp_path / x)
    for lingua in ("pt_BR", "en_US"):  # com uma pasta de idioma so, o WeiDU nao acha nem ela
        (tmp_path / "lang" / lingua).mkdir(parents=True)
        (tmp_path / "lang" / lingua / "dialog.tlk").symlink_to(tmp_path / "dialog.tlk")
    (tmp_path / "override").mkdir()
    k = K(JOGO)
    niveis = "\n".join(f"{i} {min(200, 10 + 7 * i)}" for i in range(1, 51))  # como o cdtweaks 2090 deixa
    (tmp_path / "override/skillrng.2da").write_text(f"2DA V1.0\n0\n  MOVE_SILENTLY\n{niveis}\n")
    for t in ("DEXMOD", "MXSPLWIS"):
        (tmp_path / f"override/{t.lower()}.2da").write_bytes(k.ler(t, DOISDA))
    (tmp_path / "ens").mkdir()
    shutil.copy(RAIZ / "mods/univo_eet/lib/tabelas_do_livro.tph", tmp_path / "ens/t.tph")
    (tmp_path / "ens/ens.tp2").write_text("BACKUP ~ens/backup~\nAUTHOR ~x~\nBEGIN ~ensaio~\nINCLUDE ~ens/t.tph~\n")
    r = subprocess.run([str(JOGO / "weidu"), "ens/ens.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--force-install", "0"],
                       cwd=tmp_path, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60)
    assert "SUCCESSFULLY INSTALLED" in r.stdout and "ERROR" not in r.stdout, r.stdout[-1500:]
    so = {"destreza", "patrulheiro", "sabedoria"}
    difs = rl.comparar([x for x in rl.casas(LIVRO) if x[0] in so], rl.Leitor(tmp_path))
    assert difs == []
    assert rl.Leitor(tmp_path)("SKILLRNG", "50", "MOVE_SILENTLY", False) == 99


def test_livro_de_regras_cobre_o_indice():
    import regras_mesa as rm
    d = json.loads((RAIZ / "docs/regras-mesa.json").read_text())
    assert len(d["indice"]) == 115
    assert [x for x in rm.problemas(d) if not x[1].startswith("por medir")] == []
    linha = {"regra": "a", "livro": "b", "jogo": "c", "decisao": "outro pedido", "medida": "ali"}
    ruim = rm.problemas({"indice": {"X": 1, "Y": 1}, "paginas": {"X": [linha], "Z": [{**linha, "decisao": "medir"}]}})
    assert [m.split(":")[0] for _, m in ruim] == ["pagina do indice sem linha", "pagina que nao esta no indice", "diz outro pedido e nao diz qual", "por medir"]
