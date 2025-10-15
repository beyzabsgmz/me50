from __future__ import annotations

from logic import And, Biconditional, Implication, Not, Or, Symbol, model_check

# Define symbols for character identities
AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")
BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")
CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Helper constraints: each person is either a knight or a knave, but not both
A_is_one = And(Or(AKnight, AKnave), Not(And(AKnight, AKnave)))
B_is_one = And(Or(BKnight, BKnave), Not(And(BKnight, BKnave)))
C_is_one = And(Or(CKnight, CKnave), Not(And(CKnight, CKnave)))

# Puzzle 0
# A says "I am both a knight and a knave."
puzzle0 = And(
    A_is_one,
    Biconditional(AKnight, And(AKnight, AKnave)),
)

# Puzzle 1
# A says "We are both knaves."
puzzle1 = And(
    A_is_one,
    B_is_one,
    Biconditional(AKnight, And(AKnave, BKnave)),
)

# Puzzle 2
# A says "We are the same kind."
# B says "We are of different kinds."
same_kind = Or(And(AKnight, BKnight), And(AKnave, BKnave))
different_kind = Or(And(AKnight, BKnave), And(AKnave, BKnight))

puzzle2 = And(
    A_is_one,
    B_is_one,
    Biconditional(AKnight, same_kind),
    Biconditional(BKnight, different_kind),
)

# Puzzle 3
# A says either "I am a knight." or "I am a knave." (we don't know which)
# B says "A said 'I am a knave'." and also says "C is a knave."
# C says "A is a knight."
ASaidKnight = Symbol("A said 'I am a Knight'")
ASaidKnave = Symbol("A said 'I am a Knave'")

puzzle3 = And(
    A_is_one,
    B_is_one,
    C_is_one,
    # A uttered exactly one of the two statements
    Or(ASaidKnight, ASaidKnave),
    Not(And(ASaidKnight, ASaidKnave)),
    # A cannot say a falsehood if a knight; cannot say a truth if a knave
    Implication(AKnight, ASaidKnight),
    Implication(AKnight, Not(ASaidKnave)),
    Implication(AKnave, Not(ASaidKnave)),
    # B makes two separate claims; if B is a knight both are true, else both are false
    Biconditional(BKnight, ASaidKnave),
    Biconditional(BKnight, CKnave),
    # C claims A is a knight
    Biconditional(CKnight, AKnight),
)


def main() -> None:
    puzzles = [
        ("Puzzle 0", puzzle0, [AKnight, AKnave]),
        ("Puzzle 1", puzzle1, [AKnight, AKnave, BKnight, BKnave]),
        ("Puzzle 2", puzzle2, [AKnight, AKnave, BKnight, BKnave]),
        ("Puzzle 3", puzzle3, [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave]),
    ]

    for title, knowledge, symbols in puzzles:
        print(title)
        for s in symbols:
            if model_check(knowledge, s):
                print(f"  {s}")
        print()


if __name__ == "__main__":
    main()
