import unittest
import unicos_repetidos as u


class TesteEntregasDlg(unittest.TestCase):
    def test_createitem_sem_aspas_nao_entrega(self):
        """CreateItem() sem aspas: k=0, len(asp)=0. Original não entrega; corrupção >= crasha (IndexError)."""
        t = 'CreateItem()'
        self.assertEqual(u.entregas_dlg(t), set())

    def test_addstoreitem_uma_aspa_nao_entrega(self):
        """AddStoreItem("loja", item) com uma aspa: k=1, len(asp)=1. Original não entrega; corrupção >= crasha."""
        t = 'AddStoreItem("loja", item)'
        self.assertEqual(u.entregas_dlg(t), set())

    def test_createitemglobal_duas_aspas_nao_entrega(self):
        """CreateItemGlobal("item","global") com duas aspas: k=2, len(asp)=2. Original não entrega; ambas corrupções crasham."""
        t = 'CreateItemGlobal("item","global")'
        self.assertEqual(u.entregas_dlg(t), set())

    def test_createitemglobal_uma_aspa_nao_entrega(self):
        """CreateItemGlobal("item") com uma aspa: k=2, len(asp)=1. Original não entrega; corrupção or crasha."""
        t = 'CreateItemGlobal("item")'
        self.assertEqual(u.entregas_dlg(t), set())


if __name__ == "__main__":
    unittest.main()
