#!/usr/bin/env python3
"""Testes do instalar_mods.py com um eet/ falso (no btrfs do home, porque a foto usa reflink), zips falsos e weidu falso."""
import io
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import instalar_mods as M  # noqa: E402


def montar(raiz):
    base, dl = raiz / "EET", raiz / "dl"
    eet = base / "eet"
    eet.mkdir(parents=True)
    dl.mkdir()
    (eet / "WeiDU.log").write_text("~EET/EET.TP2~ #0 #0 // EET core: v15.0\n")
    (eet / "weidu").write_text("#!/bin/sh\n")
    (eet / "EET_end").mkdir()
    (eet / "EET_end/EET_end.tp2").write_text("LANGUAGE ~English~ ~en_US~\n")
    for nome in M.PASTAS:  # os que vem de pasta; o univo_eet so tem portugues
        _, _, pasta, tp2, _ = M.PASSOS[M.NOMES.index(nome)]
        lingua = "Portugues do Brasil" if pasta == "univo_eet" else "English"
        (raiz / "pastas" / nome / pasta).mkdir(parents=True)
        (raiz / "pastas" / nome / tp2).write_text(f"LANGUAGE ~{lingua}~\r\n")
    for nome, zipname, pasta, tp2, _ in M.PASSOS:
        if zipname is None:
            continue
        # um mod de zip de TAG (uma pasta a mais no meio) e com o russo como idioma 0, como era o Subrace
        prefixo = "hgo-5.3/" if nome == "hgo" else ""
        langs = "LANGUAGE ~Russian~ ~ru_RU~\nLANGUAGE ~English~ ~en_US~\n" if nome == "hgo" else "LANGUAGE ~English~\n"
        with zipfile.ZipFile(dl / zipname, "w") as z:
            # O nome do tp2 (caminho completo) deve estar dentro da pasta do mod
            z.writestr(f"{prefixo}{pasta}/{Path(tp2).name}", langs)
            z.writestr(f"{prefixo}{pasta}/setup-{pasta}", "weidu de Windows/Linux que nao usamos")
            if nome == "scs":
                # o zip publicado traz o texto com CRLF (o git do autor tem LF); binario com bytes CRLF nao se toca
                z.writestr(f"{pasta}/ai/mago.ssl", "IF\r\n  True()\r\nTHEN\r\n")
                z.writestr(f"{pasta}/lib/x.tpa", "DEFINE_ACTION_FUNCTION x BEGIN END\r\n")
                z.writestr(f"{pasta}/bam/x.bam", b"BAM V1  \r\n\x00\x01")
                # o zip do SCS 35.21 guarda 9 arquivos SOMENTE LEITURA (o unzip respeita); a normalizacao precisa regravar
                ro = zipfile.ZipInfo(f"{pasta}/lang/italian/ascension.tra")
                ro.external_attr = 0o100444 << 16
                z.writestr(ro, "@1 = ~x~\r\n")
    return base, dl


def weidu_falso(chamadas, falhar_em=None, pular=(), saida=0):
    """Imita o WeiDU 251: --force-install pede UM numero; grava no WeiDU.log o que instalou."""
    def executar(cmd, cwd, log):
        chamadas.append(cmd)
        tp2 = cmd[-1]
        if tp2 == "--aplicar":  # o passo do mapa chama o mapa.py, nao o weidu
            cmd = ["--force-install", "0", "bp-bgt-worldmap/setup-bp-bgt-worldmap.tp2"]
            tp2 = cmd[-1]
        if falhar_em and falhar_em in tp2:
            return 1
        comps = [int(cmd[i + 1]) for i, a in enumerate(cmd) if a == "--force-install"]
        if not all(cmd[i + 1].isdigit() for i, a in enumerate(cmd) if a == "--force-install"):
            return 2
        with open(Path(cwd) / "WeiDU.log", "a") as f:
            for c in comps:
                if c not in pular:
                    f.write(f"~{tp2.upper()}~ #0 #{c} // componente: v1\n")
        return saida
    return executar


def jogo_abre(eet, log):
    return 0


class Testes(unittest.TestCase):
    def setUp(self):
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=cache)
        self.raiz = Path(self._tmp.name)
        self.base, self.dl = montar(self.raiz)
        falsas = mock.patch.object(M, "PASTAS", {n: self.raiz / "pastas" / n for n in M.PASTAS})
        falsas.start()
        self.addCleanup(falsas.stop)
        sem_jogo = mock.patch.multiple(M, gerar_dominios=mock.DEFAULT, gerar_magias=mock.DEFAULT, gerar_feiticos_ocultos=mock.DEFAULT, gerar_estocada=mock.DEFAULT, gerar_figuras=mock.DEFAULT, gerar_feiticos_dificuldade=mock.DEFAULT, gerar_gigantes=mock.DEFAULT, gerar_tinta_inicial=mock.DEFAULT)
        sem_jogo.start()
        self.addCleanup(sem_jogo.stop)

    def tearDown(self):
        self._tmp.cleanup()

    def aplicar(self, chamadas, ate=None, **kw):
        reg = M.ler_registro(self.base)
        teste = kw.pop("teste", jogo_abre)
        with redirect_stdout(io.StringIO()):
            try:
                return M.aplicar(self.base, self.dl, reg, ate or M.NOMES[-1], executar=weidu_falso(chamadas, **kw),
                                 teste=teste)
            except SystemExit as e:
                return str(e)

    def test_nosso_mod_e_atualizado_e_o_backup_fica(self):
        self.aplicar([], ate="univo-eet")
        jogo, fonte = self.base / "eet/univo_eet", M.PASTAS["univo-espera"]
        (jogo / "backup").mkdir(exist_ok=True)
        (jogo / "backup/x").write_text("do WeiDU")
        (jogo / "novo.tpa").write_text("velho")
        (fonte / "univo_eet/novo.tpa").write_text("novo")
        with mock.patch.object(M, "NOSSOS", fonte):
            self.aplicar([], ate="univo-espera")
        self.assertEqual(((jogo / "novo.tpa").read_text(), (jogo / "backup/x").read_text()), ("novo", "do WeiDU"))

    def test_listas_batem_com_o_doc(self):
        # os 51 do CDTweaks e os 36 do SCS da versao modificada dele (22/12/2026), mais 1075 e 3123
        self.assertEqual((len(M.CDTWEAKS), len(set(M.CDTWEAKS))), (50, 50))  # sem os 3 icones do Lava (23/12/2026)
        self.assertEqual((len(M.SCS), len(set(M.SCS))), (61, 61))  # 36 dele + 25 do BG2
        self.assertFalse({8180, 8090, 8130, 6800, 6810, 6820, 6830, 6840, 6850, 8085} & set(M.SCS))  # historia, regra ou Ascension
        self.assertTrue({1080, 3040, 3230, 2330, 3200, 150, 4150, 1075, 3123} <= set(M.CDTWEAKS))
        self.assertFalse({110, 171, 190} & set(M.CDTWEAKS))  # icones: valem os classicos do Nostalgia 50
        self.assertEqual(next(p[4] for p in M.PASSOS if p[0] == "iwd-menu"), [100])  # nada de XP e criatura de campanha avulsa
        n = M.NOMES.index
        self.assertEqual(M.NOMES[-31:], ["eet-end", "univo-espera", "itens-iwd", "continuidade", "univo-fichas", "univo-pericias", "univo-classes", "univo-classe-dupla", "continuidade-5", "univo-dupla-2", "mapa", "univo-dupla-3", "party-banter", "banterpack", "a7-banter", "univo-920", "vozes-iwd2", "vozes-desperados", "univo-950", "univo-magias-iwd2", "univo-ocultos", "univo-dominios", "univo-textos", "univo-alto-nivel", "univo-golpes", "univo-estalagem", "univo-figuras", "univo-dificuldade", "univo-gigantes", "univo-tintas", "univo-saga"])
        self.assertGreater(n("continuidade"), n("iwd-fim"))  # esvazia as listas que o iwd_eet_end cria
        for antes, depois in (("ub", "almateria"), ("almateria", "bggo"), ("hammers", "cdtweaks"), ("iwdification", "scs"),
                              ("cdtweaks", "scs"), ("univo-subracas", "univo-eet"), ("msfm", "univo-eet"),
                              ("bggo", "iwd1"), ("iwd1", "iwd2"), ("iwd2", "leui"), ("leui", "iwdification"), ("leui", "univo-subracas"), ("leui", "vozes-iwd"), ("vozes-iwd", "eet-end"), ("scs", "iwd-fim"), ("iwd-fim", "iwd-menu"),
                              ("cdtweaks", "nostalgia"), ("nostalgia", "eet-end")):
            self.assertLess(n(antes), n(depois))
        self.assertNotIn("subrace", M.NOMES)  # P84: fora do WeiDU.log
        self.assertFalse({740, 750} & {c for p in M.PASSOS if p[2] == "univo_eet" for c in p[4]})  # consertos dele, ja dentro do nosso

    def test_sem_teste_nao_abre_o_jogo_e_nao_grava_teste(self):
        M.aplicar(self.base, self.dl, M.ler_registro(self.base), "ub", weidu_falso([]), None)
        feito = M.ler_registro(self.base)["feitos"]["ub"]
        self.assertEqual((feito["weidu"], "teste" in feito), (0, False))

    def test_texto_em_portugues_antes_do_970(self):
        self.assertTrue(M.TRADUZ <= set(M.NOMES))
        self.assertLess(M.NOMES.index("a7-banter"), M.NOMES.index("univo-950"))

    def test_leui_no_motor_27(self):
        f = self.raiz / "LeUI/copy/UI.menu"
        f.parent.mkdir(parents=True)
        f.write_text("text lua \"t('A') .. t(x)\"\nformat(a) obj.t(1) obj:t(2) cont(3)\n")
        self.assertEqual(M.consertar_leui(self.raiz / "LeUI"), 2)
        self.assertEqual(f.read_text(), "text lua \"getUiString('A') .. getUiString(x)\"\nformat(a) obj.t(1) obj:t(2) cont(3)\n")
        self.assertEqual(M.consertar_leui(self.raiz / "LeUI"), 0)

    def test_musica_em_minuscula_sem_apagar_a_que_ja_existe(self):
        m = self.base / "eet/music"
        (m / "ID1000").mkdir(parents=True)
        (m / "ID1000/ID1000A.acm").write_text("a")
        for nome in ("ID1000.mus", "BF1.mus", "bf1.mus"):
            (m / nome).write_text(nome)
        self.assertEqual(M.musica_minuscula(self.base / "eet"), 3)
        self.assertTrue((m / "id1000/id1000a.acm").is_file() and (m / "id1000.mus").is_file())
        self.assertEqual((m / "bf1.mus").read_text(), "bf1.mus")
        self.assertTrue((m / "BF1.mus").is_file())
        self.assertEqual(M.musica_minuscula(self.base / "eet"), 0)

    def test_progressao_de_magia_e_a_da_versao_do_rafael(self):
        """O CDTweaks recusa 2391 e 2401 se a IWDification 160 e 170 ja entraram; no jogo dele vale a do CDTweaks."""
        iwd = next(p[4] for p in M.PASSOS if p[0] == "iwdification")
        self.assertFalse({160, 170} & set(iwd))
        self.assertTrue({2391, 2401} <= set(M.CDTWEAKS))

    def test_base_terminada_recusa_mod_de_antes_do_eet_end(self):
        log = self.base / "eet/WeiDU.log"
        log.write_text(log.read_text() + "~EET_END/EET_END.TP2~ #0 #0 // fim\n")
        with redirect_stdout(io.StringIO()) as s:
            cod = M.main(["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0", "--aplicar"])
        self.assertEqual(cod, 2)
        self.assertIn("ANTES dele", s.getvalue())
        self.assertFalse((self.base / "_fotos").exists())

    def test_disco_e_medido_antes_de_cada_passo(self):
        livres = iter([9e9, 5e9])
        chamadas = []
        with mock.patch.object(M.shutil, "disk_usage", lambda _: mock.Mock(free=next(livres))), redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                M.aplicar(self.base, self.dl, M.ler_registro(self.base), M.NOMES[-1], executar=weidu_falso(chamadas),
                          teste=jogo_abre, minimo_gb=6)
        self.assertIn("endless", str(e.exception))
        self.assertEqual(len(chamadas), 1)

    def test_acento_cru_no_tlk_para_o_passo(self):
        lang = self.base / "eet/lang/pt_BR"
        lang.mkdir(parents=True)
        for texto, ruins in (("cora\u00e7\u00e3o".encode(), 0), ("cora\u00e7\u00e3o".encode("cp1252"), 1)):
            (lang / "dialog.tlk").write_bytes(struct.pack("<8sHII", b"TLK V1  ", 0, 1, 44) + struct.pack("<H8siiII", 1, b"", 0, 0, 0, len(texto)) + texto)
            self.assertEqual(M.acentos_quebrados(self.base / "eet"), ruins)
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.aplicar(self.base, self.dl, M.ler_registro(self.base), "endless", executar=weidu_falso([]), teste=jogo_abre,
                      idioma="pt_BR", acrescentar=lambda *_: None)
        self.assertIn("acento quebrado", str(e.exception))
        chamadas = []
        self.assertIn("--desfazer --passo classic-movies", self.aplicar(chamadas))  # repetir nao pula o passo estragado
        self.assertEqual(chamadas, [])

    def test_iconv_acha_o_arquivo_em_maiusculas(self):
        (self.raiz / "Lang").mkdir()
        (self.raiz / "Lang/TEXTO.TRA").write_bytes("cora\u00e7\u00e3o".encode("cp1252"))
        log = self.raiz / "saida.tra"
        (self.raiz / "SAIDA.TRA").write_bytes(b"cru")  # a gemea que o WeiDU le depois
        self.assertEqual(M.rodar(["iconv", "-f", "cp1252", "-t", "UTF-8", "lang/texto.tra"], self.raiz, log), 0)
        self.assertEqual(log.read_text(), "cora\u00e7\u00e3o")
        self.assertEqual((self.raiz / "SAIDA.TRA").read_text(), "cora\u00e7\u00e3o")

    def test_mod_sem_language_entra_sem_o_parametro(self):
        # 22/12/2026: o bggo nao declara LANGUAGE e parou a instalacao por horas
        f = self.raiz / "x.tp2"
        f.write_text("BACKUP ~x~\nBEGIN ~Core~\n")
        self.assertIsNone(M.idioma_do_mod(f, "pt_BR"))
        self.assertIsNone(M.idioma_do_mod(f, "en_US"))
        with zipfile.ZipFile(self.dl / M.PASSOS[M.NOMES.index("bggo")][1], "w") as z:
            z.writestr("bggo/bggo.tp2", "BACKUP ~x~\nBEGIN ~Core~\n")
        chamadas = []
        self.assertEqual(self.aplicar(chamadas, ate="bggo"), 0)
        self.assertNotIn("--language", chamadas[-1])
        self.assertIn("--force-install", chamadas[-1])

    def test_idioma_impossivel_e_recusado_antes_do_primeiro_passo(self):
        with zipfile.ZipFile(self.dl / M.PASSOS[M.NOMES.index("ppe")][1], "w") as z:
            z.writestr("PPE/setup-PPE.tp2", "LANGUAGE ~Polski~\nLANGUAGE ~Russian~\n")
        with redirect_stdout(io.StringIO()) as s:
            cod = M.main(["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0", "--aplicar"])
        self.assertEqual(cod, 2)
        self.assertIn("ppe", s.getvalue())
        self.assertFalse((self.base / "_fotos").exists())

    def test_mod_de_pasta_entra_com_lf_e_a_origem_fica_intacta(self):
        self.assertEqual(self.aplicar([]), 0)
        self.assertEqual((self.base / "eet/rupert/rupert.tp2").read_bytes(), b"LANGUAGE ~English~\n")
        self.assertIn(b"\r\n", (self.raiz / "pastas/rupert/rupert/rupert.tp2").read_bytes())

    def test_simulacao_nao_muda_nada(self):
        antes = sorted(p.relative_to(self.raiz) for p in self.raiz.rglob("*"))
        with redirect_stdout(io.StringIO()):
            cod = M.main(["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0"])
        self.assertEqual(cod, 0)
        self.assertEqual(antes, sorted(p.relative_to(self.raiz) for p in self.raiz.rglob("*")))

    def test_segundo_instalador_sai_com_3_sem_tocar_em_nada(self):
        args = ["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0"]
        with M.um_por_vez(self.base):
            antes = {p: p.stat().st_mtime_ns for p in self.raiz.rglob("*")}
            for pedido in ("--aplicar", "--desfazer"):
                saida = io.StringIO()
                with redirect_stdout(saida):
                    self.assertEqual(M.main([*args, pedido]), 3)
                self.assertIn("pid", saida.getvalue())
            with redirect_stdout(io.StringIO()):
                self.assertEqual(M.main(args), 0)  # a simulacao continua livre
            self.assertEqual(antes, {p: p.stat().st_mtime_ns for p in self.raiz.rglob("*")})
        with M.um_por_vez(self.base):  # o primeiro acabou: a base abre
            pass

    def test_weidu_aberto_por_fora_ocupa_a_base(self):
        # 22/12/2026: quatro ./weidu chamados direto no terminal, na base principal, sem passar pela trava
        falso = self.raiz / "weidu"
        falso.symlink_to(shutil.which("sleep"))
        p = subprocess.Popen([str(falso), "30"], cwd=self.base / "eet")
        try:
            for _ in range(50):
                if M.weidu_na_base(self.base):
                    break
                time.sleep(0.1)
            self.assertEqual(M.weidu_na_base(self.base), [p.pid])
            self.assertEqual(M.weidu_na_base(self.dl), [])  # outra pasta nao conta
            with self.assertRaises(M.Ocupada):
                with M.um_por_vez(self.base):
                    self.fail("entrou com um WeiDU de fora gravando")
        finally:
            p.kill()
            p.wait()
        with M.um_por_vez(self.base):
            pass

    def test_weidu_orfao_segura_a_trava(self):
        """o instalador morre (SIGKILL) e o filho dele continua gravando: a base segue ocupada ate o filho acabar"""
        pronto = self.raiz / "pronto"
        codigo = ("import sys; sys.path.insert(0, sys.argv[1]); import instalar_mods as M; from pathlib import Path; b = Path(sys.argv[2])\n"
                  "with M.um_por_vez(b): M.rodar(['sh', '-c', 'echo $$ > \"$0\"; exec sleep 30', sys.argv[3]], b, b / 'x.log')")
        pai = subprocess.Popen([sys.executable, "-c", codigo, str(Path(M.__file__).parent), str(self.base), str(pronto)],
                               stdout=subprocess.DEVNULL)
        fim = time.time() + 10
        while not (pronto.exists() and pronto.read_text().strip()) and time.time() < fim:
            time.sleep(0.05)
        filho = int(pronto.read_text())
        try:
            pai.kill()
            pai.wait()
            with self.assertRaises(M.Ocupada):
                with M.um_por_vez(self.base):
                    pass
        finally:
            os.kill(filho, signal.SIGKILL)
        fim = time.time() + 5
        while True:
            try:
                with M.um_por_vez(self.base):
                    break
            except M.Ocupada:
                self.assertLess(time.time(), fim, "a trava nao abriu depois do filho acabar")
                time.sleep(0.05)

    def test_recusa_sem_eet_core(self):
        (self.base / "eet/WeiDU.log").write_text("")
        with redirect_stdout(io.StringIO()):
            cod = M.main(["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0", "--aplicar"])
        self.assertEqual(cod, 2)

    def test_aplica_tudo_idempotente_e_ingles(self):
        chamadas = []
        self.assertEqual(self.aplicar(chamadas), 0)
        self.assertEqual(len(chamadas), len(M.PASSOS))
        eet = self.base / "eet"
        for passo in M.PASSOS:
            self.assertEqual(M.faltam(eet, passo), [], passo[0])
        # pasta do mod direto na raiz do jogo, mesmo vindo de zip de tag
        self.assertTrue((eet / "HiddenGameplayOptions/HiddenGameplayOptions.tp2").is_file())
        self.assertFalse((eet / "hgo-5.3").exists())
        sub = next(c for c in chamadas if c[-1].endswith("HiddenGameplayOptions.tp2"))
        self.assertEqual(sub[sub.index("--language") + 1], "1")
        cdt = next(c for c in chamadas if "cdtweaks" in c[-1])
        self.assertEqual(cdt.count("--force-install"), 50)
        self.assertEqual(len(list((self.base / "_fotos").iterdir())), len(M.PASSOS))
        chamadas2 = []
        self.assertEqual(self.aplicar(chamadas2), 0)
        self.assertEqual(chamadas2, [])

    def test_ate_para_no_passo(self):
        chamadas = []
        self.assertEqual(self.aplicar(chamadas, ate="iwdification"), 0)
        self.assertEqual(len(chamadas), M.NOMES.index("iwdification") + 1)
        self.assertFalse((self.base / "eet/PPE").exists())

    def test_componente_que_falta_para_e_depois_segue(self):
        chamadas = []
        msg = self.aplicar(chamadas, pular=(130,))
        self.assertIn("iwdification", msg)
        self.assertIn("130", msg)
        self.assertEqual(len(chamadas), M.NOMES.index("iwdification") + 1)
        reg = M.ler_registro(self.base)
        self.assertEqual(reg["feitos"]["iwdification"]["faltaram"], [130])
        chamadas2 = []
        self.assertEqual(self.aplicar(chamadas2), 0)
        self.assertNotIn("iwdification", " ".join(c[-1] for c in chamadas2))

    def test_instalado_com_aviso_segue_e_e_testado(self):
        """Saida 3 do WeiDU = tudo instalado, com aviso (SCS, 22/12/2026). Faltando componente, ou outra saida, continua parando."""
        testados = []
        self.assertEqual(self.aplicar([], ate="ub", saida=3, teste=lambda eet, log: testados.append(log) or 0), 0)
        self.assertEqual(len(testados), M.NOMES.index("ub") + 1)
        self.assertEqual(M.ler_registro(self.base)["feitos"]["ub"]["weidu"], 3)

    def test_aviso_com_componente_faltando_para(self):
        self.assertIn("faltaram [130]", self.aplicar([], saida=3, pular=(130,)))

    def test_outra_saida_do_weidu_para(self):
        self.assertIn("weidu saiu 1", self.aplicar([], saida=1))

    def test_teste_do_jogo_ruim_para(self):
        chamadas = []
        msg = self.aplicar(chamadas, teste=lambda eet, log: 1)
        self.assertIn("classic-movies", msg)
        self.assertEqual(len(chamadas), 1)

    def test_desfazer_volta_a_foto(self):
        chamadas = []
        self.aplicar(chamadas, ate="ppe")
        eet = self.base / "eet"
        self.assertTrue((eet / "PPE").is_dir())
        reg = M.ler_registro(self.base)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(M.desfazer(self.base, reg), 0)
        self.assertFalse((eet / "PPE").exists())
        self.assertTrue((eet / "iwdification").is_dir())
        self.assertNotIn("~PPE/", (eet / "WeiDU.log").read_text())
        reg = M.ler_registro(self.base)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(M.desfazer(self.base, reg, "classic-movies"), 0)
        self.assertFalse((eet / "iwdification").exists())
        self.assertEqual(M.ler_registro(self.base)["feitos"], {})
        self.assertTrue(any(p.name.startswith("eet-desfeito-ppe-") for p in (self.base / "_fotos").iterdir()))

    def test_texto_do_mod_vira_lf_e_binario_nao(self):
        self.assertEqual(self.aplicar([]), 0)
        scs = self.base / "eet/stratagems"
        self.assertEqual((scs / "ai/mago.ssl").read_bytes(), b"IF\n  True()\nTHEN\n")
        self.assertEqual((scs / "lib/x.tpa").read_bytes(), b"DEFINE_ACTION_FUNCTION x BEGIN END\n")
        self.assertEqual((scs / "bam/x.bam").read_bytes(), b"BAM V1  \r\n\x00\x01")
        reg = (self.base / "_instaladores/scs/.normalizado.json").read_text()
        self.assertIn("mago.ssl", reg)
        self.assertNotIn("x.bam", reg)

    def test_arquivo_somente_leitura_tambem_vira_lf(self):
        self.assertEqual(self.aplicar([]), 0)
        self.assertEqual((self.base / "eet/stratagems/lang/italian/ascension.tra").read_bytes(), b"@1 = ~x~\n")

    def test_componente_novo_no_passo_ja_feito_tira_foto_nova(self):
        # 24/12/2026: o 760 entrou com a foto de antes do 640; o --desfazer levaria junto os que ja estavam
        i = M.NOMES.index("classic-movies")
        n, z, pasta, tp2, comps = M.PASSOS[i]
        self.assertEqual(self.aplicar([], ate=n), 0)
        with mock.patch.object(M, "PASSOS", M.PASSOS[:i] + [(n, z, pasta, tp2, comps + [9990])] + M.PASSOS[i + 1:]), \
                mock.patch.object(M, "hora", lambda: "29990101-000000"):
            self.assertEqual(self.aplicar([], ate=n), 0)
        foto = Path(M.ler_registro(self.base)["feitos"][n]["foto"])
        self.assertIn("29990101", foto.name)
        self.assertIn(f"#{comps[0]} ", (foto / "WeiDU.log").read_text())
        self.assertNotIn("#9990 ", (foto / "WeiDU.log").read_text())

    def test_passo_que_caiu_antes_do_weidu_nao_e_pulado(self):
        # 20/12: o SCS caiu na extracao depois da foto; o registro ja tinha o passo e o --aplicar seguinte o pularia
        import json
        self.base.joinpath(M.REGISTRO).write_text(json.dumps({"feitos": {"scs": {"foto": "x", "hora": "h"}}}))
        chamadas = []
        self.assertEqual(self.aplicar(chamadas), 0)
        self.assertTrue(any("stratagems" in c[-1] for c in chamadas))
        self.assertEqual(M.faltam(self.base / "eet", M.PASSOS[M.NOMES.index("scs")]), [])

    def test_registro_velho_de_eet_refeito_nao_pula(self):
        # 21/12: o eet/ foi refeito em pt_BR (WeiDU.log so com o EET core) e o registro ainda dizia que o SCS e o EET_end
        # tinham passado pelo weidu em 20/12 (faltaram []); o --aplicar pulou os dois calado e o jogo abriu com o aviso
        # "EET mod installation has not been finished yet". Pular so o que faltava DEPOIS daquele weidu.
        import json
        velho = {"foto": "x", "hora": "20261220", "weidu": 0, "faltaram": []}
        self.base.joinpath(M.REGISTRO).write_text(json.dumps({"feitos": {"scs": velho, "eet-end": dict(velho)}}))
        chamadas = []
        self.assertEqual(self.aplicar(chamadas), 0)
        feitos = " ".join(c[-1] for c in chamadas)
        self.assertIn("stratagems", feitos)
        self.assertIn("EET_end", feitos)
        for passo in M.PASSOS:
            self.assertEqual(M.faltam(self.base / "eet", passo), [], passo[0])
        out = io.StringIO()
        self.base.joinpath(M.REGISTRO).write_text(json.dumps({"feitos": {"scs": velho}}))
        (self.base / "eet/WeiDU.log").write_text("~EET/EET.TP2~ #0 #0 // EET core: v15.0\n")
        with redirect_stdout(out):
            M.main(["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0"])
        self.assertRegex(out.getvalue(), r"scs\s+falta \d+ de \d+")

    def test_extracao_antiga_sem_normalizar_e_refeita(self):
        velho = self.base / "_instaladores/scs/stratagems"
        velho.mkdir(parents=True)
        (velho / "setup-stratagems.tp2").write_text("LANGUAGE ~English~\r\n")
        self.assertEqual(self.aplicar([]), 0)
        self.assertTrue((self.base / "eet/stratagems/ai/mago.ssl").is_file())
        self.assertNotIn(b"\r\n", (self.base / "eet/stratagems/setup-stratagems.tp2").read_bytes())

    def test_idioma_ingles(self):
        f = self.raiz / "x.tp2"
        f.write_text('BACKUP ~x~\nLANGUAGE "Russian"\n  ~ru~\nLANGUAGE "English"\n')
        self.assertEqual(M.idioma_ingles(f), 1)
        f.write_text("LANGUAGE ~Polski~\n")
        with self.assertRaises(SystemExit):
            M.idioma_ingles(f)

    def test_idiomas_ignora_comentado(self):
        # o SCS tem LANGUAGE coreano e de teste dentro de /* */: contar esses troca o numero de todos os seguintes
        f = self.raiz / "x.tp2"
        f.write_text('LANGUAGE\n"English"\nE\n\n/*\n LANGUAGE\n"Korean"\nK\n*/\n// LANGUAGE ~Velho~\nLANGUAGE ~Portugues do Brasil~\n')
        self.assertEqual(M.idiomas(f), ["English", "Portugues do Brasil"])
        self.assertEqual(M.idioma_do_mod(f, "pt_BR"), 1)
        self.assertEqual(M.idioma_do_mod(f, "en_US"), 0)
        f.write_text("LANGUAGE ~Russian~\nLANGUAGE ~English~\n")
        self.assertEqual(M.idioma_do_mod(f, "pt_BR"), 1)  # mod sem pt-BR cai no ingles

    def test_aplicar_pt_br_acrescenta_a_traducao_antes_do_weidu(self):
        chamadas, acrescentados = [], []

        def acrescentar(mod, eet):
            acrescentados.append(mod)
            tp2 = next((eet / "stratagems").glob("*.tp2")) if mod == "scs" else None
            if tp2:
                tp2.write_text(tp2.read_text() + "LANGUAGE ~Portugues do Brasil~\n")

        with redirect_stdout(io.StringIO()):
            M.aplicar(self.base, self.dl, M.ler_registro(self.base), "scs", executar=weidu_falso(chamadas),
                      teste=jogo_abre, idioma="pt_BR", acrescentar=acrescentar)
        self.assertEqual(acrescentados, ["classic-movies", "ub", "iwd1", "iwd2", "rupert", "msfm", "hammers", "iwdification", "cdtweaks",
                                         "scs"])
        scs = next(c for c in chamadas if "stratagems" in c[-1])
        self.assertEqual(scs[scs.index("--language") + 1], "1")

    def test_pt_br_sem_traducao_montada_recusa_antes_de_mexer(self):
        with redirect_stdout(io.StringIO()) as s:
            cod = M.main(["--base", str(self.base), "--downloads", str(self.dl), "--minimo-gb", "0", "--aplicar",
                          "--idioma", "pt_BR"])
        self.assertEqual(cod, 2)
        self.assertIn("montar", s.getvalue())
        self.assertFalse((self.base / "_fotos").exists())

    def test_instalados_le_o_log_sem_confundir_mod(self):
        eet = self.base / "eet"
        (eet / "WeiDU.log").write_text("~EET/EET.TP2~ #0 #0 // a\n~EET_END/EET_END.TP2~ #0 #0 // b\n")
        self.assertEqual(M.instalados(eet, "EET_end/EET_end.tp2"), {0})
        self.assertTrue(re.search("EET/EET.TP2", M.ler_log(eet)))


class BarraFinal(unittest.TestCase):
    def test_tira_so_a_barra_do_bash_for(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "x.tp2"
            f.write_bytes(b"ACTION_BASH_FOR ~%MOD_FOLDER%/bams/~ ~^.+$~ BEGIN\r\nCOPY ~a/b/~ ~override~\nPATCH_BASH_FOR ~c/d~ ~.*~ \xe7")
            self.assertEqual(M.tirar_barra_final(Path(t)), ["x.tp2"])
            self.assertEqual(f.read_bytes(), b"ACTION_BASH_FOR ~%MOD_FOLDER%/bams~ ~^.+$~ BEGIN\r\nCOPY ~a/b/~ ~override~\n"
                                             b"PATCH_BASH_FOR ~c/d~ ~.*~ \xe7")
            self.assertEqual(M.tirar_barra_final(Path(t)), [])

    def test_limpa_so_a_sobra_da_conversao(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "lang" / "pt_br"
            d.mkdir(parents=True)
            for n in ("fl#utf8.mrk", "fl#utf8_SETUP.TRA", "setup.tra"):
                (d / n).write_text("x")
            self.assertEqual(M.limpar_conversao(Path(t)), 2)
            self.assertEqual([f.name for f in d.iterdir()], ["setup.tra"])


if __name__ == "__main__":
    unittest.main()


def test_perfil_do_jogador_volta_depois_do_mod(tmp_path, capsys):
    """o SCS troca uma opcao do perfil real: volta; a opcao nova do mod fica; sem mudanca nada se grava"""
    import instalar_mods as im
    lua = tmp_path / "Baldur.lua"
    linha = "SetPrivateProfileString('Game Options','{}','{}')\r\n".format
    lua.write_bytes((linha("Suppress Extra Difficulty Damage", 0) + linha("Difficulty Level", 5)).encode())
    with im.perfil_intacto(lua):
        lua.write_bytes((linha("Suppress Extra Difficulty Damage", 1) + linha("Difficulty Level", 5) + linha("Nova", 7)).encode())
    assert lua.read_bytes().decode() == linha("Suppress Extra Difficulty Damage", 0) + linha("Difficulty Level", 5) + linha("Nova", 7)
    assert "Suppress Extra" in capsys.readouterr().out
    quando = lua.stat().st_mtime_ns
    with im.perfil_intacto(lua):
        pass
    assert lua.stat().st_mtime_ns == quando
    with im.perfil_intacto(tmp_path / "nao-ha.lua"):
        pass


def test_os_textos_se_traduzem_antes_de_corrigir():
    """01/01/2027: o corretor antes do tradutor trocou o nome dentro do ingles, e 66 textos da _prova-zero ficaram misturados ("Viuva Chorosa Key")"""
    import inspect
    import re
    import instalar_mods
    assert re.findall(r"(traduzir_tlk|traduzir_local|corrigir_textos)\.main\(", inspect.getsource(instalar_mods.executar_pedido)) == ["traduzir_tlk", "traduzir_local", "corrigir_textos"]
