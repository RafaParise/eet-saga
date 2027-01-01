import hashlib
import io
import shutil
import struct
import subprocess
from pathlib import Path

import pytest
import retratos_da_equipe as R
from PIL import Image

DELE = Path.home() / "Documentos/Baldur's Gate - Enhanced Edition/portraits"


@pytest.fixture
def grandes(tmp_path, monkeypatch):
    """seis imagens de mentira no lugar das dele, com as mesmas medidas e caixas de rosto"""
    pasta, novos = tmp_path / "originais", {}
    pasta.mkdir()
    for i, (n, q) in enumerate(R.ROSTOS.items()):
        p = pasta / f"{n}.jpg"
        Image.effect_noise((q.tamanho[0] // 8, q.tamanho[1] // 8), 60 + i).resize(q.tamanho).convert("RGB").save(p)
        novos[n] = q._replace(jpg=hashlib.sha256(p.read_bytes()).hexdigest()[:16], bmp=R.digital(Image.new("RGB", (210, 330), (i, 0, 0))))
    monkeypatch.setattr(R, "ROSTOS", novos)
    monkeypatch.setattr(R, "ORIGINAIS", pasta)
    return pasta


def roda(pasta, *a):
    return R.main(["--originais", str(pasta), *map(str, a)])


@pytest.mark.parametrize("n", R.ROSTOS)
@pytest.mark.parametrize("t", R.TAMANHOS)
def test_enquadramento_de_cada_um(n, t):
    q = R.ROSTOS[n]
    assert R.enquadramento(q, t) == []
    e, c, d, b = R.janela(q, t)
    assert e >= 0 and c >= 0 and d <= q.tamanho[0] + 1e-9 and b <= q.tamanho[1] + 1e-9


@pytest.mark.parametrize("t,caixa", [("S", R.BARRA), ("M", (169, 266)), ("L", (210, 330))])
def test_circulo_aparece_redondo(t, caixa):
    """um circulo no lugar do rosto tem de aparecer redondo na caixa em que a tela desenha o arquivo"""
    from PIL import ImageDraw
    q = R.ROSTOS["SHADO"]
    im = Image.new("RGB", q.tamanho)
    x, y = (q.rosto[0] + q.rosto[2]) / 2, (q.rosto[1] + q.rosto[3]) / 2
    ImageDraw.Draw(im).ellipse((x - 150, y - 150, x + 150, y + 150), fill="white")
    tela = R.desenhar(im, q, t).resize((caixa[0] * 8, caixa[1] * 8), Image.BICUBIC).convert("L").point(lambda v: 255 * (v > 127))
    e, c, d, b = tela.getbbox()
    assert (d - e) / (b - c) == pytest.approx(1, abs=0.03)


def test_gera_e_confere(grandes, tmp_path):
    assert roda(grandes, "--saida", tmp_path / "s") == 0
    assert len(list((tmp_path / "s").iterdir())) == 18
    assert roda(grandes, "--conferir", tmp_path / "s") == 0


@pytest.mark.parametrize("estrago", ["falta", "sem esticar", "png", "cortado", "trocado"])
def test_conferente_pega(grandes, tmp_path, estrago, capsys):
    s = tmp_path / "s"
    roda(grandes, "--saida", s)
    p, q = s / "SHADOS.bmp", R.ROSTOS["SHADO"]
    if estrago == "falta":
        p.unlink()
    elif estrago == "sem esticar":  # certo no arquivo, achatado na barra
        p.write_bytes(R.bmp(R.abrir("SHADO", grandes).resize(R.TAMANHOS["S"], box=R.janela(q, "S", R.TAMANHOS["S"]))))
    elif estrago == "png":
        Image.open(s / "SHADOS.bmp").save(p, "PNG")
    elif estrago == "cortado":
        p.write_bytes(p.read_bytes()[:-500])
    else:
        p.write_bytes((s / "PRIESS.bmp").read_bytes())
    capsys.readouterr()
    assert roda(grandes, "--conferir", s) == 1
    assert "SHADOS" in capsys.readouterr().out


@pytest.mark.parametrize("como", ["trocada", "falta"])
def test_sem_o_original_certo_recusa(grandes, tmp_path, como):
    p = grandes / "BERSE.jpg"
    p.unlink()
    if como == "trocada":
        Image.new("RGB", (1021, 1600)).save(p)
    assert roda(grandes, "--saida", tmp_path / "s") == 2
    with pytest.raises(ValueError):  # quem usa pela funcao tambem nao fica com o recorte velho sem saber
        R.recortar(R.bmp(Image.new("RGB", (210, 330), (list(R.ROSTOS).index("BERSE"), 0, 0))))


def test_recortar_como_a_eet_usa(grandes):
    r = R.recortar(R.bmp(Image.new("RGB", (210, 330), (0, 0, 0))))
    assert {t: Image.open(io.BytesIO(b)).size for t, b in r.items()} == R.TAMANHOS
    assert R.recortar(R.bmp(Image.new("RGB", (210, 330), "white"))) is None


@pytest.mark.parametrize("rosto,defeito", [((0, 500, 200, 1000), "centro"), ((380, 500, 520, 700), "minimo")])
def test_caixa_ruim_reprova(rosto, defeito):
    assert any(defeito in x for x in R.enquadramento(R.ROSTOS["TOTEM"]._replace(rosto=rosto), "M"))


@pytest.mark.skipif(not (DELE.is_dir() and R.ORIGINAIS.is_dir()), reason="as imagens dele so existem no PC")
def test_as_dele_de_verdade():
    achados = {r["L"] for p in DELE.glob("*L.bmp") if (r := R.recortar(p.read_bytes()))}  # ha copias da mesma imagem com outro nome
    assert len(achados) == 6


MENU = b"""`\r
function getDialogPortrait()\r
end
`
	button
	{
		area 71 132 56 86
		bitmap lua "partyImport.character[1].portrait"
		clickable lua "partyImport.character[1].name ~= ''"
	}
	button
	{
		area 452 40 61 91
		clickable lua "worldScreen:GetPickPartyPortrait(7) ~= ''"
		bitmap lua "worldScreen:GetPickPartyPortrait(7)"
	}
	button
	{
		area 689 116 24 39
		bitmap res "gameSaves.files[currentPage + 1].portrait0"
	}
	button
	{
		area 38 238 132 99
		bitmap res "gameSaves.files[currentPage + 2].screenshot"
	}
"""


def test_miniatura_tem_a_proporcao_da_barra():
    assert R.MINIATURA[0] / R.MINIATURA[1] == pytest.approx(R.BARRA[0] / R.BARRA[1], rel=0.01)


def test_telas_do_pequeno():
    assert len(R.conferir_telas(MENU)) == 4  # a funcao e as tres telas
    b = R.telas(MENU)
    assert R.conferir_telas(b) == [] and R.telas(b) == b
    assert b'bitmap lua "uvRetratoM(worldScreen:GetPickPartyPortrait(7))"' in b and b'bitmap lua "uvRetratoM(partyImport.character[1].portrait)"' in b
    assert b"clickable lua \"worldScreen:GetPickPartyPortrait(7) ~= ''\"" in b and b"area 688 116 25 27" in b and b"area 38 238 132 99" in b
    # so mudou o que devia: tirando a funcao, o mesmo numero de linhas
    assert b.replace(R.NO_M, b"").count(b"\n") == MENU.count(b"\n")


@pytest.mark.parametrize("some", [b"GetPickPartyPortrait(7)\"", b"partyImport.character[1].portrait", b"portrait0"])
def test_tela_que_sumiu_nao_passa(some):
    assert any("nao foi achada" in x for x in R.conferir_telas(R.telas(MENU.replace(some, b'outra"' if some.endswith(b'"') else b"outra"))))


def test_funcao_do_menu_em_lua(tmp_path):
    lua = next((x for x in ("luajit", "lua", "lua5.1", "lua5.4") if shutil.which(x)), None)
    if not lua:
        pytest.skip("sem lua")
    a = tmp_path / "a.lua"
    a.write_bytes(b"ipairs = ipairs\nn = 0\nfunction Infinity_GetFilesOfType() n = n + 1 return {{'BLADEM'}, {'BLADES'}, {'SUNAS'}} end\n" + R.NO_M
                  + b"assert(uvRetratoM('BLADES') == 'BLADEM' and uvRetratoM('blades') == 'bladeM' and uvRetratoM('SUNAS') == 'SUNAS' and uvRetratoM('') == '' and uvRetratoM(nil) == nil and uvRetratoM('BLADEL') == 'BLADEL' and n == 1)")
    subprocess.run([lua, a], check=True)


def test_ligar_troca_so_o_campo_pequeno_dos_seis(tmp_path, grandes):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/UI.menu").write_bytes(MENU)
    (tmp_path / "characters").mkdir()

    def ficha(peq, grande):
        return b"CHR V2.0".ljust(0x28, b"\0") + struct.pack("<I", 0x64) + bytes(0x38) + bytes(0x34) + peq.ljust(8, b"\0") + grande.ljust(8, b"\0") + b"UVSEIS"

    for n in R.ROSTOS:
        (tmp_path / "characters" / f"{n}.chr").write_bytes(ficha(f"{n}M".encode(), f"{n}L".encode()))
    outro = tmp_path / "characters/AJANTIS.chr"
    outro.write_bytes(ficha(b"AJANTISM", b"AJANTISL"))
    antes = outro.read_bytes()
    ims = {n: R.abrir(n, R.ORIGINAIS) for n in R.ROSTOS}
    assert len(R.conferir_jogo(ims, tmp_path)) == 6 + 4 + 18
    assert R.ligar(ims, tmp_path) == 25 and R.ligar(ims, tmp_path) == 0
    assert R.conferir_jogo(ims, tmp_path) == [] and outro.read_bytes() == antes
    assert (tmp_path / "characters/BLADE.chr").read_bytes() == ficha(b"BLADES", b"BLADEL")
