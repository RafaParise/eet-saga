import re
import unittest
from pathlib import Path

from PIL import Image

import iwd2_criacao
import iwd2_ui as u
import telas_iwd2 as t


def test_a_opcao_das_cores_nao_conta_como_menu_mudado():
    """a linha sai do proprio 2240; qualquer outra linha a mais continua acusada"""
    tph = (Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/cores_da_fala.tph").read_text(encoding="utf-8")
    linha = re.search(r"\n\t\{'Cores nas Respostas'[^\n]*\},", tph)[0]
    menu = "ui2Todas = {\n\t{'Outra', -500},\n}"
    assert u.sem_as_cores(menu.replace("{\n", "{" + linha + "\n", 1)) == menu
    assert u.sem_as_cores(menu.replace("Outra", "Mudada")) != menu
    atos = re.findall(r"\n\t\{'(?:Alinhamento Pelos Atos|Queda do Paladino e do (?:Patrulheiro|Mateiro))'[^\n]*\},", (Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/virtude.tph").read_text(encoding="utf-8"))
    assert len(atos) == 2 and u.sem_as_cores(menu.replace("{\n", "{" + "".join(atos) + "\n", 1)) == menu
    linha += "".join(atos)
    todas = re.findall(r", (-5\d\d), 0, 0, 0,", (u.FONTE / "menus/OPTIONS_GAMEPLAY.menu").read_text(encoding="utf-8") + linha)
    assert len(todas) == len(set(todas)) > 50  # cada opcao com o seu numero


def quadro(w, h, cor, furo=None):
    im = Image.new("RGBA", (w, h), cor)
    if furo:
        im.putpixel(furo, (0, 0, 0, 0))
    return im


class Teste(unittest.TestCase):
    def test_a_pintura_por_cima_nao_conta_como_menu_velho(self):
        base = "menu\n{\n\tname 'X'\n\tbutton\n\t{\n\t\tarea 1 2 3 4\n\t}\n}"
        pinta = "\n\tlabel\n\t{\n\t\tenabled \"uvItIcTem('weapon0',1)\"\n\t}\n"
        self.assertEqual(u.sem_pintura(base[:-1] + pinta + "}"), u.sem_pintura(base))
        self.assertNotEqual(u.sem_pintura(base[:-1] + pinta.replace("uvItIcTem", "outraCoisa") + "}"), u.sem_pintura(base))
        self.assertNotEqual(u.sem_pintura(base.replace("1 2 3 4", "1 2 3 5")), u.sem_pintura(base))

    def test_mos_ida_e_volta(self):
        im = quadro(130, 70, (10, 200, 30, 255), (129, 69))
        im.putpixel((0, 0), (0, 255, 0, 255))  # verde puro opaco nao pode virar furo
        v = t.mos(u.gravar_mos(im))
        self.assertEqual(v.size, im.size)
        self.assertEqual((v.getpixel((1, 1)), v.getpixel((129, 69))[3], v.getpixel((0, 0))[3]), ((10, 200, 30, 255), 0, 255))

    def test_bam_ida_e_volta(self):
        b = t.Bam(u.gravar_bam([[quadro(5, 3, (255, 0, 0, 255), (4, 2)), quadro(2, 7, (0, 0, 255, 255))], [quadro(1, 1, (9, 9, 9, 255))]]))
        self.assertEqual(b.ciclos, [[0, 1], [2]])
        self.assertEqual([b.quadro(i).size for i in range(3)], [(5, 3), (2, 7), (1, 1)])
        self.assertEqual((b.quadro(0).getpixel((0, 0)), b.quadro(0).getpixel((4, 2))[3], b.quadro(1).getpixel((1, 6))),
                         ((255, 0, 0, 255), 0, (0, 0, 255, 255)))

    def test_bloco(self):
        m = "`\nx\n`\nmenu\n{\n\tname 'A'\n}\nmenu\n{\n\tname \"B\"\n\tlabel\n\t{\n\t}\n}\n"
        self.assertEqual(u.bloco(m, "B"), "menu\n{\n\tname \"B\"\n\tlabel\n\t{\n\t}\n}")
        self.assertIsNone(u.bloco(m, "C"))

    def test_menus_do_projeto_no_molde(self):
        for f in (u.FONTE / "menus").glob("*.menu"):
            s = f.read_text(encoding="utf-8")
            self.assertIsNotNone(u.bloco(s, f.stem), f.name)
            self.assertEqual((s.count("{"), s.count('"') % 2), (s.count("}"), 0), f.name)

    def test_nome_de_arte_cabe_no_motor(self):
        """O motor le 8 letras; com 9 o botao aparece sem arte e sem aviso (UI2CLASSE, 24/12/2026)."""
        for f in (u.FONTE / "menus").glob("*.menu"):
            self.assertEqual([n for n in re.findall(r"\bUI2\w+", f.read_text(encoding="utf-8")) if len(n) > 8], [], f.name)

    def test_nome_lua_com_um_dono_so(self):
        """Funcao e variavel com o mesmo nome em menus diferentes: a segunda apaga a primeira (ui2Painel, 24/12/2026)."""
        donos = {}
        for f in (u.FONTE / "menus").glob("*.menu"):
            for bloco in re.findall(r"^`$(.*?)^`$", f.read_text(encoding="utf-8"), re.M | re.S):
                for corpo, a, b in re.findall(r"^(function (ui2\w+).*?^end|(ui2\w+) *=)", bloco, re.M | re.S):
                    donos.setdefault(a or b, set()).add(corpo)  # a mesma funcao repetida igual (LOAD e SAVE) nao faz mal
        self.assertTrue(donos)
        self.assertEqual({n: d for n, d in donos.items() if len(d) > 1}, {})

    def test_opcoes_nao_perdem_nada(self):
        """Cada numero de opcao que o menu da LeUI le ou grava continua lido e gravado."""
        m = {n: (u.FONTE / "menus" / f"OPTIONS_{n}.menu").read_text(encoding="utf-8") for n in ("GAMEPLAY", "SOUND", "FEEDBACK", "GRAPHICS")}
        for n, quer in (("GAMEPLAY", ("3, keyboardSLDR, 8", "2, mouseSLDR, 8", "12, difficultySLDR + 1, 8")), ("GRAPHICS", ("22, fontSizeSLDR, 6", "22, fontSizeCancel, 6")),
                        ("SOUND", ("1, ambientSLDR, 7", "2, sfxSLDR, 7", "3, voiceSLDR, 7", "4, musicSLDR, 7", "22, movieSLDR, 7")),
                        ("FEEDBACK", ("8, markerFeedSLDR, 9", "9, locatorFeedSLDR, 9", "1, ttDelaySLDR, 8"))):
            for q in quer:
                self.assertIn(f"Infinity_ChangeOption({q})", m[n])

    def test_magias_com_as_travas_da_leui(self):
        m = {n: (u.FONTE / "menus" / f"{n}.menu").read_text(encoding="utf-8") for n in ("MAGE", "PRIEST", "SPELL_DESCRIPTION")}
        for n, quer in (("MAGE", ("MAGE_CHOOSE_CONTINGENCY", "MAGE_CONTINGENCY", "mageBookEnabled", "unmemorizingMageSpell", "MemorizeSpell", "removeMageSpell")),
                        ("PRIEST", ("priestBookEnabled", "unmemorizingPriestSpell", "MemorizeSpell", "removePriestSpell", "popSidebars")),
                        ("SPELL_DESCRIPTION", ("EraseKnownSpell", "incrSpellDescription", "TogglePauseGame", "spellDescriptionSplit"))):
            for q in quer:
                self.assertIn(q, m[n])

    def test_nada_da_interface_antiga_se_perde(self):
        """Todo encaixe do inventario e toda trava nossa que os menus trocados tinham continuam la."""
        m = {f.stem: f.read_text(encoding="utf-8") for f in (u.FONTE / "menus").glob("*.menu")}
        ids = {int(n) for n in re.findall(r"slot_inv_(\d+)", m["INVENTORY"])}
        self.assertEqual(ids, {*range(1, 8), *range(11, 18), *range(21, 27), *range(30, 46), *range(68, 76)})
        quem = re.findall(r"characters\[id\]\.equipment\.(\w+)", m["INVENTORY"])
        self.assertEqual((len(quem), len(set(quem))), (len(ids), len(ids)))
        for trava in ("uvKitGuarda()", "uvPericias()", "uvPericiasAbre()", "uvKitVolta()", "uvGuarda()", "uvDuplaGuarda()", "uvDuplaVolta()"):
            self.assertIn(trava, m["CHARACTER"])

    def test_criacao_nao_perde_nada(self):
        """Toda chamada ao motor e toda funcao nossa da criacao antiga continua na nova (menu de antes = a copia que o WeiDU guardou)."""
        velho = next(iter((Path.home() / "Jogos" / "_prova-iwd2ui" / "iwd2_ui" / "backup").rglob("ui.menu")), None)
        if velho is None:
            self.skipTest("sem a copia de prova")
        velho, acha = velho.read_text(encoding="utf-8", errors="replace"), r"createCharScreen:\w+|\buv\w+\(|\bInfinity_\w+"
        self.assertEqual({n: f for n in iwd2_criacao.menus() if (f := set(re.findall(acha, u.bloco(velho, n)))
                          - set(re.findall(acha, (u.FONTE / "menus" / f"{n}.menu").read_text(encoding="utf-8"))))},
                         {"CHARACTER_PORTRAIT": {"createCharScreen:OnMainBackButtonClick"},  # Voltar agora leva a janela do genero
                          "CHARGEN_MEMORIZE_MAGE": {"Infinity_FetchString"}, "CHARGEN_MEMORIZE_PRIEST": {"Infinity_FetchString"}})  # grade: o nome vem na descricao

    def test_feitico_da_escola_tem_borda_verde(self):
        """P206: o motor so deixa o especialista seguir com um feitico da escola, e a ajuda manda procurar a borda verde."""
        aprende = iwd2_criacao.aprender()
        self.assertIn("ui2DaEscola(m) and 4", aprende)
        self.assertIn(".specialist", aprende)
        m = iwd2_criacao.menus()
        self.assertEqual(m["CHARGEN_MEMORIZE_MAGE"].count("ui2QuadroMemoriza("), 6)
        self.assertNotIn("ui2QuadroMemoriza(", m["CHARGEN_MEMORIZE_PRIEST"])

    def test_borda_verde_e_o_quinto_quadro(self):
        solto, escolhido = quadro(4, 4, (10, 10, 10, 255)), quadro(4, 4, (200, 30, 5, 255))
        r = u.com_borda_da_escola([[solto, solto, escolhido, solto]])
        self.assertEqual(len(r[0]), 5)
        self.assertEqual(r[0][4].getpixel((0, 0)), (30, 200, 5, 255))
        self.assertEqual(r[0][2].getpixel((0, 0)), (200, 30, 5, 255))

    def test_final_recusada(self):
        if (u.FINAL / "WeiDU.log").is_file():
            self.assertEqual(u.main(["instalar", str(u.FINAL), "--aplicar"]), 2)


if __name__ == "__main__":
    unittest.main()


def test_a_caixa_do_retrato_ajustada_e_a_unica_diferenca_aceita():
    import iwd2_ui
    b = 'label\n{\n\tarea 689 116 24 39\n\tbitmap res "gameSaves.files[1].portrait0"\n}\n'
    certo = iwd2_ui.com_caixas(b)
    assert certo != b and "116 25 27" in certo and iwd2_ui.com_caixas(certo) == certo
    assert iwd2_ui.com_caixas(b.replace("gameSaves", "outra")) == b.replace("gameSaves", "outra")
