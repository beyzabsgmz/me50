from __future__ import annotations

from typing import Dict, Iterable, List, Set, Union


class Sentence:
    def evaluate(self, model: Dict[str, bool]) -> bool:
        raise NotImplementedError

    def formula(self) -> str:
        raise NotImplementedError

    def symbols(self) -> Set[str]:
        raise NotImplementedError

    def __repr__(self) -> str:
        return self.formula()


class Symbol(Sentence):
    def __init__(self, name: str):
        self.name = name

    def evaluate(self, model: Dict[str, bool]) -> bool:
        if self.name not in model:
            raise KeyError(f"Model does not define a truth value for symbol '{self.name}'.")
        return bool(model[self.name])

    def formula(self) -> str:
        return self.name

    def symbols(self) -> Set[str]:
        return {self.name}


class Not(Sentence):
    def __init__(self, operand: Sentence):
        self.operand = operand

    def evaluate(self, model: Dict[str, bool]) -> bool:
        return not self.operand.evaluate(model)

    def formula(self) -> str:
        return f"¬({self.operand.formula()})"

    def symbols(self) -> Set[str]:
        return set(self.operand.symbols())


class And(Sentence):
    def __init__(self, *conjuncts: Sentence):
        # Allow nesting Ands to be flattened for simpler evaluation/printing
        flattened: List[Sentence] = []
        for c in conjuncts:
            if isinstance(c, And):
                flattened.extend(c.conjuncts)
            else:
                flattened.append(c)
        self.conjuncts = flattened

    def evaluate(self, model: Dict[str, bool]) -> bool:
        for conjunct in self.conjuncts:
            if not conjunct.evaluate(model):
                return False
        return True

    def formula(self) -> str:
        if not self.conjuncts:
            return "⊤"
        if len(self.conjuncts) == 1:
            return self.conjuncts[0].formula()
        return "(" + " ∧ ".join(c.formula() for c in self.conjuncts) + ")"

    def symbols(self) -> Set[str]:
        all_symbols: Set[str] = set()
        for conjunct in self.conjuncts:
            all_symbols.update(conjunct.symbols())
        return all_symbols


class Or(Sentence):
    def __init__(self, *disjuncts: Sentence):
        flattened: List[Sentence] = []
        for d in disjuncts:
            if isinstance(d, Or):
                flattened.extend(d.disjuncts)
            else:
                flattened.append(d)
        self.disjuncts = flattened

    def evaluate(self, model: Dict[str, bool]) -> bool:
        for disjunct in self.disjuncts:
            if disjunct.evaluate(model):
                return True
        return False

    def formula(self) -> str:
        if not self.disjuncts:
            return "⊥"
        if len(self.disjuncts) == 1:
            return self.disjuncts[0].formula()
        return "(" + " ∨ ".join(d.formula() for d in self.disjuncts) + ")"

    def symbols(self) -> Set[str]:
        all_symbols: Set[str] = set()
        for disjunct in self.disjuncts:
            all_symbols.update(disjunct.symbols())
        return all_symbols


class Implication(Sentence):
    def __init__(self, premise: Sentence, conclusion: Sentence):
        self.premise = premise
        self.conclusion = conclusion

    def evaluate(self, model: Dict[str, bool]) -> bool:
        return (not self.premise.evaluate(model)) or self.conclusion.evaluate(model)

    def formula(self) -> str:
        return f"({self.premise.formula()} → {self.conclusion.formula()})"

    def symbols(self) -> Set[str]:
        return set(self.premise.symbols()).union(self.conclusion.symbols())


class Biconditional(Sentence):
    def __init__(self, left: Sentence, right: Sentence):
        self.left = left
        self.right = right

    def evaluate(self, model: Dict[str, bool]) -> bool:
        return self.left.evaluate(model) == self.right.evaluate(model)

    def formula(self) -> str:
        return f"({self.left.formula()} ↔ {self.right.formula()})"

    def symbols(self) -> Set[str]:
        return set(self.left.symbols()).union(self.right.symbols())


def _check_all_models(
    knowledge: Sentence,
    query: Sentence,
    symbols: List[str],
    model: Dict[str, bool],
    idx: int = 0,
) -> bool:
    # Depth-first enumeration of all truth assignments
    if idx == len(symbols):
        try:
            knowledge_truth = knowledge.evaluate(model)
        except KeyError:
            # If any required symbol missing, treat as not satisfying the knowledge
            return True
        if not knowledge_truth:
            # Only models that satisfy the knowledge are relevant
            return True
        # For models where knowledge holds, query must be true for entailment
        return query.evaluate(model)

    current_symbol = symbols[idx]
    # Branch where current symbol is False
    model[current_symbol] = False
    if not _check_all_models(knowledge, query, symbols, model, idx + 1):
        return False
    # Branch where current symbol is True
    model[current_symbol] = True
    if not _check_all_models(knowledge, query, symbols, model, idx + 1):
        return False
    # Cleanup for parent calls
    del model[current_symbol]
    return True


def model_check(knowledge: Sentence, query: Sentence) -> bool:
    """Return True if knowledge entails query via model checking."""
    # Collect all atomic symbols referenced anywhere
    symbol_names: Set[str] = set(knowledge.symbols()).union(query.symbols())
    ordered_symbols = sorted(symbol_names)
    return _check_all_models(knowledge, query, ordered_symbols, {})
