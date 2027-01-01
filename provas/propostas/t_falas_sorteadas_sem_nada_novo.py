from funcao import sem_nada_novo

assert sem_nada_novo([]) == {}
assert sem_nada_novo([{"conversa": "A", "falas": [{"texto": ""}]}]) == {}
assert sem_nada_novo([{"conversa": "A", "falas": [{"texto": "um dois tres"}]}]) == {}
assert sem_nada_novo([{"conversa": "A", "falas": [{"texto": "um dois tres quatro"}]}]) == {}
assert sem_nada_novo([
    {"conversa": "A", "falas": [{"texto": "um dois tres quatro"}]},
    {"conversa": "B", "falas": [{"texto": "um dois tres quatro"}]},
]) == {"A": ["B"], "B": ["A"]}
assert sem_nada_novo([
    {"conversa": "A", "falas": [{"texto": "[som] O RATO ROEU A ROUPA DO REI"}]},
    {"conversa": "B", "falas": [{"texto": "o rato roeu a roupa do rei"}]},
]) == {"A": ["B"], "B": ["A"]}
assert sem_nada_novo([
    {"conversa": "A", "falas": [{"texto": "um dois tres quatro"}, {"texto": "cinco seis sete oito"}]},
    {"conversa": "B", "falas": [{"texto": "um dois tres quatro"}]},
    {"conversa": "C", "falas": [{"texto": "cinco seis nove dez"}]},
]) == {"B": ["A"]}
assert sem_nada_novo([
    {"conversa": "A", "falas": [{"texto": "um dois tres quatro"}]},
    {"conversa": "B", "falas": [{"texto": "cinco seis sete oito"}]},
]) == {}
assert sem_nada_novo([
    {"conversa": "A", "falas": [{"texto": "um dois tres quatro"}]},
    {"conversa": "B", "falas": [{"texto": "um dois tres quatro"}]},
    {"conversa": "C", "falas": [{"texto": "um dois tres quatro"}]},
]) == {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"]}
assert sem_nada_novo([
    {"conversa": "A", "falas": [{"texto": "um dois tres quatro cinco"}]},
    {"conversa": "B", "falas": [{"texto": "um dois tres quatro cinco"}]},
]) == {"A": ["B"], "B": ["A"]}

print("CERTO")
