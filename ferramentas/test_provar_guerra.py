"""provar_guerra.py (P303): o marcador nao estraga o arquivo, a ficha aceita efeito e item, e o julgamento separa o certo do errado"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_guerra as g  # noqa: E402


def arquivo(passo, habilidades, globais=1):
    """magia (40) ou item (56): `habilidades` = quantos efeitos cada uma tem; o opcode de cada efeito e o numero dele"""
    oh, oe = 0x72, 0x72 + passo * len(habilidades)
    b = bytearray(oe)
    struct.pack_into("<IHI", b, 0x64, oh, len(habilidades), oe)
    struct.pack_into("<HH", b, 0x6E, 0, globais)
    j = globais
    for k, n in enumerate(habilidades):
        struct.pack_into("<HH", b, oh + passo * k + 0x1E, n, j)
        j += n
    return bytes(b) + b"".join(struct.pack("<H46x", 300 + k) for k in range(j))


def ficha(n_efeitos=1, itens=2):
    f = bytearray(0x2D4)
    f[0x33] = 1
    ov = len(f)
    f += struct.pack("<40h", *([-1] * 38), 0, 0)
    oi = len(f)
    f += b"".join(struct.pack("<8s12x", b"SW1H01") for _ in range(itens))
    oe = len(f)
    f += b"\1" * (264 * n_efeitos)
    struct.pack_into("<III", f, 0x2B8, ov, oi, itens)
    struct.pack_into("<II", f, 0x2C4, oe, n_efeitos)
    return bytes(f)


@pytest.mark.parametrize("passo", (40, 56))
def test_marca_poe_o_marcador_em_toda_habilidade_e_guarda_o_resto(passo):
    a = arquivo(passo, (2, 0, 3))
    b = g.marca(a, "UVGMAGIA", passo)
    oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
    ops = [struct.unpack_from("<H", b, z)[0] for z in range(oe, len(b), 48)]
    assert ops[:1] == [300]
    por = [ops[j:j + n] for n, j in (struct.unpack_from("<HH", b, oh + passo * k + 0x1E) for k in range(nh))]
    assert por == [[206, 265, 301, 302], [206, 265], [206, 265, 303, 304, 305]]


def test_contas_nao_se_misturam_nas_8_letras():
    assert len({g.conta(t) for t in g.TIPOS}) == len(g.TIPOS) and max(len(g.conta(t)) for t in g.TIPOS) == 8


def test_marcador_vence_na_hora_que_diz_o_uso():
    e = g.efeito(206, p1=-1, dura=g.DURA, nome="UVGPOCAO")
    assert len(e) == 48 and struct.unpack_from("<I", e, 14)[0] == g.DURA and e[20:28] == b"UVGPOCAO"


def test_ficha_ganha_efeito_sem_perder_os_que_tinha():
    f = g.com_efeitos(ficha(2), [g.contingencia(2)])
    o, n = struct.unpack_from("<II", f, 0x2C4)
    assert n == 3 and f[o:o + 528] == b"\1" * 528 and len(f) == o + 264 * 3
    z = o + 528
    assert struct.unpack_from("<IIIiI", f, z + 8) == (232, 1, 0, 0, 2) and g.res(f[z + 0x28:z + 0x30]) == "uvgcont"


def test_ficha_ganha_item_em_vaga_livre():
    f = g.dar(ficha(), [("potn52", 5), ("wand04", 20)])
    assert g.mochila(f) == ["sw1h01", "sw1h01", "potn52", "wand04"]
    ov = struct.unpack_from("<I", f, 0x2B8)[0]
    assert [struct.unpack_from("<h", f, ov + 2 * k)[0] for k in g.pe.VAGAS[:3]] == [2, 3, -1]


def test_melhor_janela_e_a_do_lado_mais_fraco():
    us = [("aliado", f"a{k}", "magia", 100 + k) for k in range(5)] + [("inimigo", "x", "pocao", 101), ("inimigo", "y", "varinha", 300), ("inimigo", "z", "magia", 301), ("aliado", "b", "magia", 302), ("aliado", "c", "magia", 303)]
    us.sort(key=lambda u: u[3])
    t0, quem, tipos = g.melhor(us, 6)
    assert t0 == 300 and quem["inimigo"] == {"y", "z"} and tipos["aliado"]["magia"] == 2


def test_melhor_sem_uso_nenhum():
    assert g.melhor([], 6)[1] == {}


def test_quadros_e_saltos_do_log():
    qs, saltos = g.quadros("UVREF quadros e42 58.9 21 1000\nUVREF quadros e42 30.0 400 2000\nUVREF salto e42 2500\n")
    assert qs == {"e42": [(58.9, 21), (30.0, 400)]} and saltos == [("e42", 2500)]


def test_totais_vale_a_ultima_conta():
    assert g.totais("UVREF contas 1 UVGMAGIA=2 UVGPOCAO=0\nUVREF contas 2 UVGMAGIA=9 UVGPOCAO=4\n") == {"magia": 9, "pocao": 4}


def gente(lado, n, tipos):
    ea = 255 if lado == "inimigo" else 4
    return {f"{lado}{k}": {"efeitos": [], "estado": 0, "vida": 50, "ea": ea, "pos": None, "marcas": [(tipos[k % len(tipos)], (1000 + k % 20 + g.DURA) * 15)]} for k in range(n)}


def cena(n=24, tipos=("UVGMAGIA", "UVGCONTI", "UVGVARIN", "UVGPOCAO")):
    eu = {"efeitos": [(63, 0, 0, 9, 0, g.APOTEOSE)], "estado": 0, "vida": 400, "ea": 2, "pos": (0, 0), "marcas": [("UVGMAGIA", (1001 + g.DURA) * 15)]}
    eq = {q: dict(eu) for q in ("EU", "UVT0", "UVT1")}
    s = lambda h: {"hora": h, "equipe": eq, "gente": {**gente("aliado", n, tipos), **gente("inimigo", n, tipos)}, "sujo": False, "mortes": {}}  # noqa: E731
    return dict(zip(g.SNAPS, (s(1030), s(1040), s(1200), s(11000))))


LOG = ("UVREF estado 42\nUVREF venceu\nUVREF quadros e42 58.0 25 1\nUVREF contas 9 UVGMAGIA=90 UVGCONTI=9 UVGVARIN=20 UVGPOCAO=30 UVGSOPRO=1 UVGGARRA=5\n")


def test_guerra_certa_passa():
    assert g.julgar("tudo", cena(), LOG, 30)[0] == []


@pytest.mark.parametrize("muda, frase", (
    (lambda s, t: (cena(6), t), "so "), (lambda s, t: (cena(24, ("UVGMAGIA", "UVGPOCAO")), t), "sem: contingencia, varinha"), (lambda s, t: (s, t.replace("UVREF venceu\n", "")), "nao foi vencida"),
    (lambda s, t: (s, t.replace("58.0 25", "12.0 25")), "abaixo de 30"), (lambda s, t: (s, t.replace("58.0 25", "58.0 1200")), "sem quadro novo"), (lambda s, t: (s, t + "UVREF salto e42 4000\n"), "buraco"),
    (lambda s, t: ({**s, "gravou2": {**s["gravou2"], "sujo": True}}, t), "recarga nao aconteceu"),
    (lambda s, t: ({**s, "fim": {**s["fim"], "gente": {"x": {"efeitos": [(15, 1, 0, 0x1000, 1100 * 15, "SPWI304")], "estado": 0, "vida": 9, "ea": 4, "pos": None, "marcas": []}}}}, t), "efeito preso")))
def test_cada_defeito_e_pego(muda, frase):
    s, t = muda(cena(), LOG)
    assert any(frase in x for x in g.julgar("tudo", s, t, 30)[0])


def test_ordens_so_de_um_alvo_ou_em_si():
    def magia(alvo, hostil):
        b = bytearray(arquivo(40, (1,)))
        b[0x72 + 0xC] = alvo
        struct.pack_into("<I", b, 0x18, 0x400 if hostil else 0)
        return bytes(b)

    class L:
        def ler(self, n, _t):
            return {"spwi112": magia(1, True), "spwi304": magia(4, True), "spwi408": magia(5, False)}[n]
    f = bytearray(ficha())
    struct.pack_into("<II", f, 0x2B0, len(f), 3)
    f += b"".join(struct.pack("<8sI", n, 1) for n in (b"SPWI112", b"SPWI304", b"SPWI408"))
    assert g.ordens(L(), bytes(f)) == [("spwi112", "ele"), ("spwi408", "eu")]


def test_recarrega_o_primeiro_save_rapido_que_nao_tem_numero():
    """30/12: pedir 'Rápida-1' nao recarregou nada, e o motor nao avisa"""
    assert sum("LoadGame('000000001-(Abdel)-Gravação-Rápida')" in x for _, x in g.fases([(1, "")])) == 1


def test_contingencia_dispara_uma_vez_so():
    assert struct.unpack_from("<i", g.contingencia(), 0x40)[0] == 1
    s = cena()
    s["gravou1"]["gente"]["inimigo1"]["marcas"] *= 2
    assert any("mais de uma vez" in x for x in g.julgar("tudo", s, LOG, 20)[0])


def test_foto_perdida_sai_no_relatorio():
    assert any(x.startswith("sem foto na hora certa: garras") for x in g.julgar("tudo", cena(), LOG + "UVREF sem_garras\n", 20)[1])


@pytest.mark.parametrize("sopra, fim", ((True, "soprou garras"), (False, "sem_sopro sem_garras")))
def test_a_foto_do_sopro_sai_no_quadro_dele_e_antes_de_gravar(tmp_path, sopra, fim):
    """o motor da luta no luajit: 30 quadros por segundo, uma volta a cada 1,5 s; o sopro acerta 2 s depois da ordem, ou nunca"""
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
local agora, log, sopro, hora = 1000, {}, nil, {}
function Infinity_GetClockTicks() return agora end
function uvTick() end
function uvLe(n) if n == 'bd_battle' then return 42 end if n == 'NUVGSOPR' and sopro and agora >= sopro then return 1 end if n == 'NUVGGARR' then return agora > 3000 and (SOPRA and agora >= 20000 and 2 or 1) or 0 end return 0 end
function uvLog(t) if not t:find('^quadros') and not t:find('^contas') then log[#log + 1] = t:match('%S+') hora[log[#log]] = agora end end
function uvA(t) if SOPRA and t:find('uvds04') and not sopro then sopro = agora + 2000 end if t:find('JumpToObject') then assert(t:find('UVT1')) hora.salto = agora end if t:find('MoveViewObject') then hora.camera = hora.camera or agora end end
""".replace("SOPRA", str(sopra).lower()) + g.MOTOR + """
uvMagias, uvVarinhas, uvSopro, uvGarras, uvNomes = {{}, {}, {}, {}, {}, {}}, {}, {'uvds04a'}, {'uvds13a'}, {'UVGSOPRO'}
uvFogueira, uvQuando, uvAos, uvPrazo, uvCedo = {0, 0}, 42, 25000, 1400000, 0
for q = 1, 6000 do agora = agora + 33 uvTick() if q % 45 == 0 and uvN ~= 9 then uvLaco(8, 9, 18) end end
print(table.concat(log, ' '), uvN, sopro and hora.soprou - sopro < 40, hora.soprou and hora.camera < hora.soprou and hora.garras >= 20000 and hora.garras < 20040 and hora.salto < hora.garras)
""")
    r = subprocess.run([luajit, tmp_path / "t.lua"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    log, n, no_quadro, camera = r.stdout.strip().split("\t")
    assert log == f"estado {fim}" and n == "9"
    assert not sopra or (no_quadro, camera) == ("true", "true")


def test_o_pulo_para_e_o_save_de_cedo_sai_uma_vez(tmp_path):
    """30/12, no PC: a garra nunca acertou e o discipulo pulou 224 vezes, cancelando o golpe em cada uma"""
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
local agora, log, n = 1000, {}, {pulo = 0, limpa = 0, save = 0, bate = 0}
function Infinity_GetClockTicks() return agora end
function uvTick() end
function uvLe(x) if x == 'bd_battle' then return 42 end if x == 'NUVGSOPR' and agora > 9000 then return 1 end return 0 end
function uvLog(t) if t:find('^gravou0') then log[#log + 1] = agora end end
function uvA(t)
  if t:find('JumpToObject') then n.pulo = n.pulo + 1 end
  if t:find('UVT1') and t:find('ClearActions') then n.limpa = n.limpa + 1 end
  if t == 'SaveGame(1)' then n.save = n.save + 1 assert(uvMede == nil) end
  if t:find('UVT1') and t:find('AttackOneRound') then n.bate = n.bate + 1 end
end
""" + g.MOTOR + """
uvMagias, uvVarinhas, uvSopro, uvGarras, uvNomes = {{}, {}, {}, {}, {}, {}}, {}, {'uvds04a'}, {'uvds13a'}, {'UVGSOPRO'}
uvFogueira, uvQuando, uvAos, uvPrazo, uvCedo = {0, 0}, 42, 250000, 1400000, 12000
for q = 1, 6000 do agora = agora + 33 uvTick() if q % 45 == 0 then uvLaco(8, 9, 18) end end
print(n.pulo, n.limpa, n.save, #log, log[1] > 13000 and log[1] < 16000, n.bate > 20)
""")
    r = subprocess.run([luajit, tmp_path / "t.lua"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert r.stdout.split() == ["3", "3", "1", "1", "true", "true"]


def test_com_save_de_cedo_a_recarga_e_a_do_meio():
    assert sum("LoadGame('000000001-(Abdel)-Gravação-Rápida-2')" in x for _, x in g.fases([(1, "")], 12000)) == 1


def test_quem_agiu_e_caiu_conta_e_ninguem_conta_duas_vezes():
    f = lambda ea, *ms: {"efeitos": [], "estado": 0, "vida": 9, "ea": ea, "pos": None, "marcas": [(t, (s + g.DURA) * 15) for t, s in ms]}  # noqa: E731
    cedo = {"hora": 1012, "equipe": {}, "gente": {"ORC#0": f(255, ("UVGPOCAO", 1005)), "ORC#1": f(255, ("UVGPOCAO", 1006)), "MAGO#2": f(255, ("UVGMAGIA", 1007)), "ALI#3": f(4)}}
    # caiu o ORC#0; o ORC#1 virou #0 e bebeu de novo; o MAGO#2 virou #1; o ALI, que nada tinha feito, lancou
    meio = {"hora": 1036, "equipe": {}, "gente": {"ORC#0": f(255, ("UVGPOCAO", 1006), ("UVGPOCAO", 1020)), "MAGO#1": f(255, ("UVGMAGIA", 1007), ("UVGMAGIA", 1021)), "ALI#2": f(4, ("UVGMAGIA", 1022))}}
    us = g.com_os_caidos(cedo, meio)
    assert len(us) == 6 and [u[3] for u in us] == sorted(u[3] for u in us)
    assert {u[1] for u in us if u[0] == "inimigo"} == {"ORC#0", "ORC#1", "MAGO#2"} and len({u[1] for u in us if u[0] == "aliado"}) == 1


def test_uso_no_segundo_do_save_nao_se_perde_e_a_equipe_guarda_o_nome():
    """guerra g9, 30/12: a avariel bebeu no segundo em que o primeiro save saiu; ele nao a tinha e a conta a deixava fora ("a avariel nao lutou")"""
    f = lambda ea, *ms: {"efeitos": [], "estado": 0, "vida": 9, "ea": ea, "pos": None, "marcas": [(t, (s + g.DURA) * 15) for t, s in ms]}  # noqa: E731
    cedo = {"hora": 1012, "equipe": {"UVT0": f(2), "UVT1": f(2, ("UVGPODER", 1012))}, "gente": {}}
    meio = {"hora": 1036, "equipe": {"UVT0": f(2, ("UVGPOCAO", 1012)), "UVT1": f(2, ("UVGPODER", 1012), ("UVGMAGIA", 1020))}, "gente": {}}
    assert sorted(u[1:] for u in g.com_os_caidos(cedo, meio)) == [("UVT0", "pocao", 1012), ("UVT1", "magia", 1020), ("UVT1", "poder", 1012)]


def test_sopro_e_garras_quem_prova_e_a_historia():
    sem = LOG.replace("UVGSOPRO=1", "UVGSOPRO=0")
    assert any("ninguem usou sopro" in x for x in g.julgar("historia", cena(), sem, 30)[0])
    ruim, diz = g.julgar("tudo", cena(), sem, 30)
    assert not any("sopro" in x for x in ruim) and any("ninguem usou sopro" in x and "a historia" in x for x in diz)


def test_o_julgamento_soma_os_caidos():
    s = cena(12)
    outros = {f"{q}x#9": f for q, f in cena(12)["gravou1"]["gente"].items()}
    assert any("so 12 pessoas do lado inimigo" in x for x in g.julgar("tudo", s, LOG, 30)[0])
    cedo = {**s["gravou1"], "hora": 1025, "gente": {**s["gravou1"]["gente"], **outros}}
    ruim, diz = g.julgar("tudo", s, LOG, 30, cedo)
    assert not any("agiram nos melhores" in x for x in ruim) and any(x.startswith("agiram ate gravar: 51 pessoas, contra 27") for x in diz)


def test_o_quinto_save_rapido_vai_por_cima_do_primeiro(tmp_path):
    from provar_estresse_itens import novo_em

    def etapa(nome, *relogios):
        for n, x in enumerate(relogios, 1):
            d = tmp_path / nome / ("000000001-(Abdel)-R" + (f"-{n}" if n > 1 else ""))
            d.mkdir(parents=True)
            (d / "BALDUR.gam").write_bytes(b"GAMEV2.0" + x.to_bytes(4, "little"))
        return tmp_path / nome
    a, b, c = etapa("a", 10, 20, 30), etapa("b", 10, 20, 30, 40), etapa("c", 50, 20, 30, 40)
    assert novo_em(a, None).name.endswith("R-3")
    assert novo_em(b, a).name.endswith("R-4") and novo_em(c, b).name.endswith("-R")
    assert novo_em(c, c) is None


@pytest.mark.parametrize("conta, corpo, defeito", ((1, True, False), (1, False, False), (0, False, True), (0, True, True)))
def test_quem_some_na_recarga_so_passa_se_o_motor_contou_a_morte(conta, corpo, defeito):
    s = cena()
    meio, voltou = s["gravou1"], s["gravou2"]
    meio["gente"] = {"BDWAVE1#3": {**meio["gente"]["inimigo1"]}, "BDWAVE1#4": {**meio["gente"]["inimigo2"]}, **meio["gente"]}
    voltou["gente"] = {"BDWAVE1#9": meio["gente"]["BDWAVE1#3"], **({"BDWAVE1#8": {**meio["gente"]["BDWAVE1#4"], "estado": g.ef.MORTO}} if corpo else {}), **voltou["gente"]}
    meio["mortes"], voltou["mortes"] = {"BDWAVE1": 10}, {"BDWAVE1": 10 + conta}
    assert g.perdidos(meio, voltou) == ({"BDWAVE1": 1} if defeito else {})
    assert any("a recarga perdeu" in x and "BDWAVE1 1" in x for x in g.julgar("tudo", s, LOG, 30)[0]) is defeito
