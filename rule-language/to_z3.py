"""Shared tree form -> Z3.  Used by both notations."""
import z3


class Situation:
    """One Z3 variable per fact, plus the allowed-range constraints."""
    def __init__(self, facts):
        self.facts, self.vars, self.enums, self.ranges = facts, {}, {}, []
        for name, spec in facts.items():
            if spec["type"] == "bool":
                self.vars[name] = z3.Bool(name)
            elif spec["type"] == "int":
                v = z3.Int(name)
                self.vars[name] = v
                self.ranges += [v >= spec["min"], v <= spec["max"]]
            else:
                sort, consts = z3.EnumSort(name + "_T", spec["values"])
                self.enums[name] = dict(zip(spec["values"], consts))
                self.vars[name] = z3.Const(name, sort)
        self.domain = z3.And(self.ranges)

    def cond(self, c):
        kind = c[0]
        if kind == "and":
            return z3.And([self.cond(x) for x in c[1]])
        if kind == "or":
            return z3.Or([self.cond(x) for x in c[1]])
        if kind == "not":
            return z3.Not(self.cond(c[1]))
        _, f, op, v = c
        x = self.vars[f]
        y = self.enums[f][v] if f in self.enums else v
        if op == "==": return x == y
        if op == "!=": return x != y
        return {"<": lambda: x < y, "<=": lambda: x <= y,
                ">": lambda: x > y, ">=": lambda: x >= y}[op]()

    def rule(self, r):
        _, cond, then = r
        return self.cond(then) if cond is None else z3.Implies(self.cond(cond), self.cond(then))

    def policy(self, rules):
        """Compliant = every rule holds."""
        return z3.And([self.rule(r) for r in rules]) if rules else z3.BoolVal(True)


def to_json(c):
    """Shared tree form -> Notation B condition (used to write tasks_B.json)."""
    if c[0] in ("and", "or"):
        return {"all" if c[0] == "and" else "any": [to_json(x) for x in c[1]]}
    if c[0] == "not":
        return {"not": to_json(c[1])}
    return {"fact": c[1], "op": c[2], "value": c[3]}
