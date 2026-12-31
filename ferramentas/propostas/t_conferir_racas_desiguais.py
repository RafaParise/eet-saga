from funcao import desiguais

assert desiguais({}) == []
assert desiguais({"MAGE": {"HUMAN": {"A", "B"}, "ELF": {"B", "C"}}}) == [("MAGE", "HUMAN", ["C"]), ("MAGE", "ELF", ["A"])]
assert desiguais({"MAGE": {"GNOME": {"ILLUSIONIST", "A"}}}) == []
assert desiguais({"MAGE": {"GNOME": {"A"}, "HUMAN": {"A", "ILLUSIONIST"}}}) == [("MAGE", "GNOME", ["ILLUSIONIST"])]
assert desiguais({"MAGE": {"GNOME": {"A", "ILLUSIONIST"}, "HUMAN": {"A", "ILLUSIONIST"}}}) == []
assert desiguais({"MAGE": {"HUMAN": {"A", "B"}, "ELF": {"A", "B", "C"}}}) == [("MAGE", "HUMAN", ["C"])]
assert desiguais({"MAGE": {"HUMAN": {"A", "B", "C"}, "ELF": {"A", "B"}}}) == [("MAGE", "ELF", ["C"])]
assert desiguais({"MAGE": {"HUMAN": {"A"}, "ELF": {"A"}}}) == []
assert desiguais({"MAGE": {"HUMAN": set(), "ELF": {"A"}}}) == [("MAGE", "HUMAN", ["A"])]
assert desiguais({"MAGE": {"HUMAN": {"A"}, "ELF": set()}}) == [("MAGE", "ELF", ["A"])]
assert desiguais({"FIGHTER": {"HUMAN": {"A"}}, "MAGE": {"ELF": {"B"}}}) == []
assert desiguais({"MAGE": {"GNOME": {"ILLUSIONIST"}, "HUMAN": {"ILLUSIONIST", "RESERVE"}}}) == []
assert desiguais({"MAGE": {"GNOME": {"ABJURER"}, "HUMAN": {"ABJURER", "RESERVE"}}}) == [("MAGE", "GNOME", ["RESERVE"])]
assert desiguais({"MAGE": {"GNOME": {"ILLUSIONIST", "A"}, "HUMAN": {"ILLUSIONIST", "A", "B"}}}) == [("MAGE", "GNOME", ["B"])]

print("CERTO")
