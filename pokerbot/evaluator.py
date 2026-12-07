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
    for c in cards:
        if c.suit != cards[0].suit:
            return False
    return True

def straight_high(ranks: list[int]) -> int:
    sl = sorted(ranks, reverse=True)
    diffno = len(set(ranks))
    if sl[0]-sl[4]==4 and diffno==5:
        return sl[0]
    if sl==[14,5,4,3,2]:
        return 5
    return 0


def evaluate5(cards: list[Card]) -> tuple:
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
    best = None
    for combo in combinations(cards, 5):
        score = evaluate5(list(combo))
        if best == None or score>best:
            best=score
    return best


def describe(score: tuple) -> str:
    return CATEGORY_NAMES[score[0]]
