"""provar_oswald.py sem abrir o jogo: o julgamento vê cada defeito, e o Lua das três partidas é Lua de verdade."""
import shutil
import subprocess

import pytest

import provar_oswald as o

CINCO = {"MINSC": "IW4001", "UVFAM1": "IW4001"}
ANTES = {"area": "IW1100", "seis": {"IW1100"}, "equipe": 6, "cinco": dict.fromkeys(CINCO, "IW1100"), "hora": 1000}
DEPOIS = {"area": "IW4001", "seis": {"IW4001"}, "equipe": 6, "caidos": [], "cinco": CINCO, "hora": 1000 + int(4.3 * o.DIA)}
LOG = "\n".join(["UVREF OUVIU Soube dos gêmeos.", "UVREF OUVIU A nave está pronta.", "UVREF OPCAO Para o acampamento.", "UVREF OPCAO Para Kuldahar.", "UVREF OPCAO Por enquanto, ficamos aqui.",
                 "UVREF OUVIU São quatro dias", "UVREF OUVIU Claro, claro.", "UVREF OUVIU Posso ajudá-lo em algo mais?"])


def test_o_voo_certo_passa():
    assert o.julgar("acamp", ANTES, DEPOIS, LOG) == []


@pytest.mark.parametrize("muda,log,diz", [
    ({"seis": {"IW1100", "IW4001"}}, LOG, "a equipe está em"),
    ({"cinco": CINCO | {"UVFAM1": "IW1100"}}, LOG, "ficaram para trás"),
    ({"cinco": {"MINSC": "IW4001"}}, LOG, "viraram"),
    ({"hora": 1000 + o.DIA}, LOG, "passaram"),
    ({}, LOG.replace("UVREF OUVIU Claro, claro.", ""), "não ouvi"),
    ({}, LOG.replace("OPCAO Para o acampamento", "OPCAO Para Targos"), "onde a equipe já está"),
    ({}, LOG.replace("OPCAO Para o acampamento.", "OPCAO ^0xff3345d91^-: ^0xff212effPara Targos.^-").replace("OPCAO Por", "OPCAO ^0xff3345d93^-: ^0xff212effPor"), "onde a equipe já está"),
    ({}, LOG + "\nUVREF ERRO x", "o Lua errou"),
])
def test_cada_defeito_aparece(muda, log, diz):
    assert any(diz in x for x in o.julgar("acamp", ANTES, DEPOIS | muda, log))


def test_desmaio_so_se_perdoa_na_cena_da_queda():
    caido = DEPOIS | {"caidos": ["Kivan"]}
    assert o.julgar("acamp", ANTES, caido, LOG) == []
    assert any("inconscientes" in x for x in o.julgar("volta", ANTES, caido, LOG))


def test_comecar_em_outro_lugar_e_sem_prova():
    assert o.julgar("kuldahar", ANTES, DEPOIS, LOG)[0].startswith("SEM PROVA")


@pytest.mark.skipif(not shutil.which("luajit"), reason="sem luajit")
@pytest.mark.parametrize("qual", o.VOO)
def test_o_lua_compila(qual):
    assert subprocess.run(["luajit", "-bl", "-"], input=o.lua(qual), text=True, capture_output=True).returncode == 0


@pytest.mark.parametrize("todos,quer", [(False, [400, 20, 20]), (True, [400, 400, 400])])
def test_vida_de_sobra_na_copia_e_nunca_na_base(tmp_path, todos, quer):
    import struct
    base = tmp_path / "base"
    base.mkdir()
    g = bytearray(0x40 + 3 * 352 + 3 * 0x40)
    struct.pack_into("<II", g, 0x20, 0x40, 3)
    fichas = [0x40 + 3 * 352 + 0x40 * k for k in range(3)]
    for k, f in enumerate(fichas):
        struct.pack_into("<II", g, 0x40 + 352 * k + 4, f, 0x40)
        struct.pack_into("<HH", g, f + 0x24, 20, 20)
    (base / "BALDUR.gam").write_bytes(g)
    novo = o.v.gam_de(o.c.forte(base, tmp_path / "nova", todos=todos)).read_bytes()
    assert [struct.unpack_from("<HH", novo, f + 0x24) for f in fichas] == [(x, x) for x in quer]
    assert (base / "BALDUR.gam").read_bytes() == g
