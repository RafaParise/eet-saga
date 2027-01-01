from funcao import junta

class Efeito:
    def __init__(self, op=0, p1=0, p2=0, p3=0, timing=0, resist=0, duration=0, prob1=0, prob2=0, resource='', dice=0, attrib=0, unk1=0, unk2=0):
        self.op = op; self.p1 = p1; self.p2 = p2; self.p3 = p3; self.timing = timing; self.resist = resist; self.duration = duration; self.prob1 = prob1; self.prob2 = prob2; self.resource = resource; self.dice = dice; self.attrib = attrib; self.unk1 = unk1; self.unk2 = unk2
    def _replace(self, **kw):
        return Efeito(op=kw.get('op', self.op), p1=kw.get('p1', self.p1), p2=kw.get('p2', self.p2), p3=kw.get('p3', self.p3), timing=kw.get('timing', self.timing), resist=kw.get('resist', self.resist), duration=kw.get('duration', self.duration), prob1=kw.get('prob1', self.prob1), prob2=kw.get('prob2', self.prob2), resource=kw.get('resource', self.resource), dice=kw.get('dice', self.dice), attrib=kw.get('attrib', self.attrib), unk1=kw.get('unk1', self.unk1), unk2=kw.get('unk2', self.unk2))
    def __eq__(self, other):
        return (self.op == other.op and self.p1 == other.p1 and self.p2 == other.p2 and self.p3 == other.p3 and self.timing == other.timing and self.resist == other.resist and self.duration == other.duration and self.prob1 == other.prob1 and self.prob2 == other.prob2 and self.resource == other.resource and self.dice == other.dice and self.attrib == other.attrib and self.unk1 == other.unk1 and self.unk2 == other.unk2)
    def __repr__(self):
        return f"Efeito(op={self.op}, p1={self.p1}, p2={self.p2}, p3={self.p3}, timing={self.timing}, resist={self.resist}, duration={self.duration}, prob1={self.prob1}, prob2={self.prob2}, resource={self.resource!r}, dice={self.dice}, attrib={self.attrib}, unk1={self.unk1}, unk2={self.unk2})"

def _e(op, p1, **kw):
    return Efeito(op=op, p1=p1, **kw)

# 1) lista vazia
assert junta([]) == []

# 2) efeito único (op não em NAO_SOMA)
r = junta([_e(2, 5)])
assert len(r) == 1 and r[0].op == 2 and r[0].p1 == 5

# 3) dois efeitos iguais (op não em NAO_SOMA) somam p1
r = junta([_e(2, 3), _e(2, 4)])
assert len(r) == 1 and r[0].p1 == 7

# 4) op em NAO_SOMA não combina
r = junta([_e(101, 5), _e(101, 3)])
assert len(r) == 2

# 5) op == 1 (ataques por rodada): 2 + 3 = 5 ataques
# p1=2 -> meios=4, p1=3 -> meios=6, soma=10 -> p1=5
r = junta([_e(1, 2), _e(1, 3)])
assert len(r) == 1 and r[0].p1 == 5

# 6) op == 1 limite: 6 (meio) + 6 (meio) = 1 ataque -> p1=1
r = junta([_e(1, 6), _e(1, 6)])
assert len(r) == 1 and r[0].p1 == 1

# 7) op == 1 limite: 7 (1.5) + 7 (1.5) = 3 ataques -> p1=3
r = junta([_e(1, 7), _e(1, 7)])
assert len(r) == 1 and r[0].p1 == 3

# 8) op == 1 limite par/ímpar: 5 (2.5) + 6 (0.5) = 3 ataques -> meios 10+1=11 ímpar -> p1=11//2+6=11
r = junta([_e(1, 5), _e(1, 6)])
assert len(r) == 1 and r[0].p1 == 11

# 9) campos diferentes (p2) não combinam
r = junta([_e(2, 5, p2=1), _e(2, 3, p2=2)])
assert len(r) == 2

# 10) múltiplos efeitos, alguns combinam
r = junta([_e(2, 1), _e(3, 2), _e(2, 4)])
assert len(r) == 2
assert any(x.op == 2 and x.p1 == 5 for x in r)
assert any(x.op == 3 and x.p1 == 2 for x in r)

# 11) op == 1 com p1=0 (0 ataques) + p1=1 (0.5) -> meios 0+2=2 -> p1=1
r = junta([_e(1, 0), _e(1, 1)])
assert len(r) == 1 and r[0].p1 == 1

# 12) op == 1 limite superior: 10 (4.5) + 10 (4.5) = 9 ataques -> meios 9+9=18 -> p1=9
r = junta([_e(1, 10), _e(1, 10)])
assert len(r) == 1 and r[0].p1 == 9

print("CERTO")
