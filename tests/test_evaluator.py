"""Tests for milestone 2. Run: python -m pytest tests/test_evaluator.py"""

import random

import pytest
from treys import Card as TreysCard
from treys import Evaluator as TreysEvaluator

from pokerbot.cards import Card, Deck
from pokerbot.evaluator import (
    FLUSH,
    FOUR_OF_A_KIND,
    FULL_HOUSE,
    HIGH_CARD,
    PAIR,
    STRAIGHT,
    STRAIGHT_FLUSH,
    THREE_OF_A_KIND,
    TWO_PAIR,
    evaluate,
    evaluate5,
    is_flush,
    straight_high,
)


def cards(text):
    """'Ah Kh Qh' -> [Card, Card, Card]"""
    return [Card.from_str(t) for t in text.split()]


# ---------- TODO 1: is_flush ----------

def test_is_flush():
    assert is_flush(cards("Ah 9h 7h 4h 2h"))
    assert not is_flush(cards("Ah 9h 7h 4h 2d"))


# ---------- TODO 2: straight_high ----------

@pytest.mark.parametrize("ranks, expected", [
    ([14, 13, 12, 11, 10], 14),
    ([9, 8, 7, 6, 5], 9),
    ([5, 9, 7, 8, 6], 9),           # any order
    ([14, 5, 4, 3, 2], 5),          # the wheel
    ([6, 5, 4, 3, 2], 6),
    ([14, 13, 12, 11, 9], 0),
    ([13, 12, 11, 10, 8], 0),
    ([14, 13, 4, 3, 2], 0),         # no wrapping around the ace
])
def test_straight_high(ranks, expected):
    assert straight_high(ranks) == expected


# ---------- TODO 3: evaluate5, categories ----------

@pytest.mark.parametrize("hand, category", [
    ("Ah Kd 9c 5s 3h", HIGH_CARD),
    ("Kh Kd 9c 5s 3h", PAIR),
    ("Kh Kd 9c 9s 3h", TWO_PAIR),
    ("Kh Kd Kc 9s 3h", THREE_OF_A_KIND),
    ("9h 8d 7c 6s 5h", STRAIGHT),
    ("Ah 2d 3c 4s 5h", STRAIGHT),
    ("Ah 9h 7h 4h 2h", FLUSH),
    ("Kh Kd Kc 9s 9h", FULL_HOUSE),
    ("Kh Kd Kc Ks 3h", FOUR_OF_A_KIND),
    ("9h 8h 7h 6h 5h", STRAIGHT_FLUSH),
    ("Ah Kh Qh Jh Th", STRAIGHT_FLUSH),
    ("Ah 2h 3h 4h 5h", STRAIGHT_FLUSH),
])
def test_categories(hand, category):
    assert evaluate5(cards(hand))[0] == category


# ---------- TODO 3: evaluate5, tiebreakers ----------

@pytest.mark.parametrize("better, worse", [
    ("Ah Ad 4c 3s 2h", "Kh Kd Qc Js 9h"),     # higher pair wins
    ("Ah Ad Kc 3s 2h", "As Ac Qd Jh 9s"),     # same pair: first kicker
    ("Ah Ad Kc Qs 3h", "As Ac Kd Qh 2s"),     # same pair: last kicker
    ("Ah Ad 3c 3s 2h", "Kh Kd Qc Qs Jh"),     # two pair: high pair first
    ("Ah Ad 3c 3s 5h", "As Ac 3d 3h 4s"),     # two pair: kicker
    ("2h 2d 2c Ks Qh", "Ah Ad Kc Ks Qh"),     # trips beat two pair
    ("6h 5d 4c 3s 2h", "Ah 2d 3c 4s 5h"),     # six-high straight beats the wheel
    ("Ah Kh Qh Jh 9h", "As Ks Qs Js 8s"),     # flush: compare card by card
    ("Kh Kd Kc 2s 2h", "Qh Qd Qc As Ah"),     # full house: trips decide first
    ("2h 2d 2c 2s 3h", "Ah Ad Ac Ks Kh"),     # quads beat full house
    ("Ah Kd Qc Js 9h", "As Kh Qd Jc 8s"),     # high card: last card decides
])
def test_tiebreakers(better, worse):
    assert evaluate5(cards(better)) > evaluate5(cards(worse))


def test_split_pot():
    assert evaluate5(cards("Ah Kd 9c 5s 3h")) == evaluate5(cards("As Kc 9d 5h 3c"))


# ---------- TODO 4: evaluate (best 5 of 7) ----------

def test_best_of_seven():
    assert evaluate(cards("Ah Kh 2c 9h 5h 7d 3h"))[0] == FLUSH
    assert evaluate(cards("Ah Kd 2c 3s 4h 5d 9c"))[0] == STRAIGHT
    assert evaluate(cards("Kh Kd Kc 9s 9h 2c 2d")) == (FULL_HOUSE, 13, 9)
    assert evaluate(cards("Ah Ad 7c 7s 4h 4d Kc")) == (TWO_PAIR, 14, 7, 13)


def test_five_and_six_cards():
    assert evaluate(cards("Kh Kd 9c 5s 3h")) == evaluate5(cards("Kh Kd 9c 5s 3h"))
    assert evaluate(cards("Kh Kd 9c 5s 3h Ks"))[0] == THREE_OF_A_KIND


# ---------- the "perft" of this milestone: agree with treys ----------

TREYS = TreysEvaluator()    # building it is slow, so create it once


def _treys_score(hand):
    # treys: lower number = better hand, so negate it to make higher = better
    ints = [TreysCard.new(str(c)) for c in hand]
    return -TREYS.evaluate(ints[2:], ints[:2])


def _treys_category(hand):
    ints = [TreysCard.new(str(c)) for c in hand]
    rank_class = TREYS.get_rank_class(TREYS.evaluate(ints[2:], ints[:2]))
    return 9 - max(rank_class, 1)    # treys: 0 royal, 1 straight flush ... 9 high card


@pytest.mark.parametrize("n_cards", [5, 7])
def test_agrees_with_treys(n_cards):
    rng = random.Random(2027)
    for _ in range(2000):
        deck = Deck(seed=rng.randrange(10**9))
        a = deck.deal(n_cards)
        b = deck.deal(n_cards)
        assert evaluate(a)[0] == _treys_category(a), f"wrong category for {a}"
        mine = (evaluate(a) > evaluate(b)) - (evaluate(a) < evaluate(b))
        theirs = (_treys_score(a) > _treys_score(b)) - (_treys_score(a) < _treys_score(b))
        assert mine == theirs, f"{a} vs {b}: mine {mine}, treys {theirs}"
