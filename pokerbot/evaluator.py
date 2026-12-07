"""Milestone 2: hand evaluator.

Given 5 to 7 cards, find the best 5-card poker hand and give it a score
that can be compared with the score of any other hand.

The score is a tuple: (category, tiebreak1, tiebreak2, ...)
Python compares tuples element by element, left to right, so:
    (PAIR, 14, 13, 9, 5)  >  (PAIR, 13, 14, 12, 11)   # pair of aces beats pair of kings
    (FLUSH, 9, 7, 5, 4, 2) >  (STRAIGHT, 14)          # category decides first
Two hands with the same tuple split the pot.

Hand categories, from low to high (see CATEGORY_NAMES):
    HIGH_CARD       A K 9 5 3 (no match)
    PAIR            K K 9 5 3
    TWO_PAIR        K K 9 9 3
    THREE_OF_A_KIND K K K 9 3
    STRAIGHT        9 8 7 6 5 (five in a row; A 2 3 4 5 is the lowest, "the wheel")
    FLUSH           five cards of the same suit
    FULL_HOUSE      K K K 9 9
    FOUR_OF_A_KIND  K K K K 3
    STRAIGHT_FLUSH  straight and flush at the same time (A K Q J T = royal flush)
"""

from itertools import combinations
from collections import Counter

from pokerbot.cards import Card

(
    HIGH_CARD,
    PAIR,
    TWO_PAIR,
    THREE_OF_A_KIND,
    STRAIGHT,
    FLUSH,
    FULL_HOUSE,
    FOUR_OF_A_KIND,
    STRAIGHT_FLUSH,
) = range(9)

CATEGORY_NAMES = [
    "High card",
    "Pair",
    "Two pair",
    "Three of a kind",
    "Straight",
    "Flush",
    "Full house",
    "Four of a kind",
    "Straight flush",
]


def is_flush(cards: list[Card]) -> bool:
    """True if all 5 cards have the same suit."""
    for c in cards:
        if c.suit != cards[0].suit:
            return False
    return True

def straight_high(ranks: list[int]) -> int:
    """Return the highest rank of the straight, or 0 if the 5 ranks are not a straight.

    [14, 13, 12, 11, 10] -> 14   (ace-high straight)
    [9, 8, 7, 6, 5]      -> 9
    [14, 5, 4, 3, 2]     -> 5    (the wheel: the ace counts as 1 here)
    [14, 13, 12, 11, 9]  -> 0
    The ranks can come in any order.
    """
    sl = sorted(ranks, reverse=True)
    diffno = len(set(ranks))
    if sl[0]-sl[4]==4 and diffno==5:
        return sl[0]
    if sl==[14,5,4,3,2]:
        return 5
    return 0


def evaluate5(cards: list[Card]) -> tuple:
    """Score exactly 5 cards. Returns (category, tiebreakers...).

    Tiebreakers: the ranks that decide between two hands of the same category,
    most important first. Examples:
        K K 9 5 3   -> (PAIR, 13, 9, 5, 3)             pair rank, then kickers high to low
        K K 9 9 3   -> (TWO_PAIR, 13, 9, 3)            high pair, low pair, kicker
        K K K 9 9   -> (FULL_HOUSE, 13, 9)             trips rank, then pair rank
        A 2 3 4 5   -> (STRAIGHT, 5)                   only the straight's high card matters
        A K 9 5 3   -> (HIGH_CARD, 14, 13, 9, 5, 3)
    """
    ranks=[c.rank for c in cards]
    counts = Counter(ranks)
    ordered = sorted(counts, key=lambda r: (counts[r], r), reverse=True)
    shape = [counts[r] for r in ordered]

    flush = is_flush(cards)
    high = straight_high(ranks)

    if flush and high:
        return (STRAIGHT_FLUSH, high)
    if shape == [4, 1]:
        return (FOUR_OF_A_KIND, *ordered)
    if shape == [3, 2]:
        return (FULL_HOUSE, *ordered)
    if flush:
        return (FLUSH, *ordered)
    if high:
        return (STRAIGHT, high)
    if shape == [3, 1, 1]:
        return (THREE_OF_A_KIND, *ordered)
    if shape == [2, 2, 1]:
        return (TWO_PAIR, *ordered)
    if shape == [2, 1, 1, 1]:
        return (PAIR, *ordered)
    return (HIGH_CARD, *ordered)



def evaluate(cards: list[Card]) -> tuple:
    """Score the best 5-card hand out of 5, 6 or 7 cards."""
    best = None
    for combo in combinations(cards, 5):
        score = evaluate5(list(combo))
        if best == None or score>best:
            best=score
    return best


def describe(score: tuple) -> str:
    """Human-readable name of a score, e.g. 'Full house'."""
    return CATEGORY_NAMES[score[0]]
