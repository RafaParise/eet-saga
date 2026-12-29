"""restos_relatos.tph (1630) instalado uma e duas vezes num jogo de rascunho com os arquivos da saga: o conferidor sai de 9 defeitos para 0, e a regra do diario roda em Lua"""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest
import restos_relatos as t

JOGO = Path.home() / "Jogos/_prova-e"  # copia ainda sem o 1630
MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
NOMES = {"ui.menu", "doppsm.dlg", "pdialog.2da", "speldesc.2da", "t-dagg02.itm", "t-dagg03.itm", "cdrdagg.itm", *(f"{n}.cre" for n in ("xan4", "xan6", "quayle", "quayle6", "quaylem"))}
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@pytest.mark.skipif(not shutil.which("luajit"), reason="precisa do luajit")
@pytest.mark.parametrize("notas,certo", [("{1,10}", 1), ("{2,10}", 2), ("{2,10},{1,20}", 1), ("{1,20},{2,10}", 1), ("{1,10},{2,10}", 2), ("{2,10},{0,30}", 2), ("{1,10},{2,20}", 2)])
def test_a_mais_recente_vale(notas, certo):
    lua = f"""const={{ENTRY_TYPE_INPROGRESS=1,ENTRY_TYPE_COMPLETE=2,ENTRY_TYPE_NONE=0}} dofile('{MOD}/lib/restos_diario.lua')
    local e={{}} for _,n in ipairs({{{notas}}}) do e[#e+1]={{stateType=n[1],recvTime=n[2]}} end print(uvEstadoDaMissao({{objectives={{{{entries=e}}}}}},0))"""
    assert subprocess.run(["luajit", "-e", lua], capture_output=True, text=True).stdout.strip() == str(certo)


@precisa
def test_instala_e_confere(tmp_path):
    for d in ("override", "lang/pt_BR", "lang/en_US", "data"):
        (tmp_path / d).mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", tmp_path)
    for x in ("pt_BR", "en_US"):
        shutil.copy(JOGO / f"lang/{x}/dialog.tlk", tmp_path / "lang" / x)
    for p in (JOGO / "data").iterdir():
        (tmp_path / "data" / p.name).symlink_to(p.resolve())
    for p in (JOGO / "override").iterdir():
        n = p.name.lower()
        if n in NOMES or p.suffix.lower() in (".ids", ".spl"):
            shutil.copy(p, tmp_path / "override" / n)
    assert len(t.conferir(tmp_path)) == 9
    menu, saidas = (tmp_path / "override/ui.menu").read_bytes(), []
    for i in range(2):
        m = tmp_path / f"m{i}"
        m.mkdir()
        shutil.copy(MOD / "lib/restos_relatos.tph", m / "x.tph")
        (tmp_path / "univo_eet/lib").mkdir(parents=True, exist_ok=True)
        shutil.copy(MOD / "lib/restos_diario.lua", tmp_path / "univo_eet/lib")
        (m / f"m{i}.tp2").write_text(f"BACKUP ~m{i}/backup~\nAUTHOR ~univo~\nBEGIN ~m{i}~\nINCLUDE ~m{i}/x.tph~\n")
        r = subprocess.run(["weidu", f"m{i}/m{i}.tp2", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"],
                           cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert "SUCCESSFULLY INSTALLED" in r.stdout and "WARNINGS" not in r.stdout, r.stdout[-1500:]
        saidas.append({p.name: p.read_bytes() for p in (tmp_path / "override").iterdir() if p.name in NOMES | {"m_uvdiar.lua"}})
        assert t.conferir(tmp_path) == []
    assert saidas[0] == saidas[1]
    a, b = menu.splitlines(), saidas[0]["ui.menu"].splitlines()
    assert len(a) - len(b) == 2 and sum(x not in a for x in b) == 1  # tres linhas viram uma; o resto da tela fica igual


def arma(marca, ao_vestir=b""):
    h = bytearray(56)
    h[0] = 2
    struct.pack_into("<I", h, 0x26, marca)
    b = bytearray(0x72)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 56, 0, len(ao_vestir) // 48)
    return bytes(b + h) + ao_vestir


def test_forca_do_arremesso_pela_marca_ou_pelo_vigia():
    vigia = struct.pack("<H18x8s20x", 272, b"UVFLVQ")
    outro = struct.pack("<H18x8s20x", 272, b"OUTRO")
    assert not t.sem_forca(arma(1)) and not t.sem_forca(arma(8, vigia))
    assert t.sem_forca(arma(8)) == [0] and t.sem_forca(arma(8, outro)) == [0]
