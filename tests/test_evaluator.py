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
    return [Card.from_str(t) for t in text.split()]


def test_is_flush():
    assert is_flush(cards("Ah 9h 7h 4h 2h"))
    assert not is_flush(cards("Ah 9h 7h 4h 2d"))


@pytest.mark.parametrize("ranks, expected", [
    ([14, 13, 12, 11, 10], 14),
    ([9, 8, 7, 6, 5], 9),
    ([5, 9, 7, 8, 6], 9),
    ([14, 5, 4, 3, 2], 5),
    ([6, 5, 4, 3, 2], 6),
    ([14, 13, 12, 11, 9], 0),
    ([13, 12, 11, 10, 8], 0),
    ([14, 13, 4, 3, 2], 0),
])
def test_straight_high(ranks, expected):
    assert straight_high(ranks) == expected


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


@pytest.mark.parametrize("better, worse", [
    ("Ah Ad 4c 3s 2h", "Kh Kd Qc Js 9h"),
    ("Ah Ad Kc 3s 2h", "As Ac Qd Jh 9s"),
    ("Ah Ad Kc Qs 3h", "As Ac Kd Qh 2s"),
    ("Ah Ad 3c 3s 2h", "Kh Kd Qc Qs Jh"),
    ("Ah Ad 3c 3s 5h", "As Ac 3d 3h 4s"),
    ("2h 2d 2c Ks Qh", "Ah Ad Kc Ks Qh"),
    ("6h 5d 4c 3s 2h", "Ah 2d 3c 4s 5h"),
    ("Ah Kh Qh Jh 9h", "As Ks Qs Js 8s"),
    ("Kh Kd Kc 2s 2h", "Qh Qd Qc As Ah"),
    ("2h 2d 2c 2s 3h", "Ah Ad Ac Ks Kh"),
    ("Ah Kd Qc Js 9h", "As Kh Qd Jc 8s"),
])
def test_tiebreakers(better, worse):
    assert evaluate5(cards(better)) > evaluate5(cards(worse))


def test_split_pot():
    assert evaluate5(cards("Ah Kd 9c 5s 3h")) == evaluate5(cards("As Kc 9d 5h 3c"))


def test_best_of_seven():
    assert evaluate(cards("Ah Kh 2c 9h 5h 7d 3h"))[0] == FLUSH
    assert evaluate(cards("Ah Kd 2c 3s 4h 5d 9c"))[0] == STRAIGHT
    assert evaluate(cards("Kh Kd Kc 9s 9h 2c 2d")) == (FULL_HOUSE, 13, 9)
    assert evaluate(cards("Ah Ad 7c 7s 4h 4d Kc")) == (TWO_PAIR, 14, 7, 13)


def test_five_and_six_cards():
    assert evaluate(cards("Kh Kd 9c 5s 3h")) == evaluate5(cards("Kh Kd 9c 5s 3h"))
    assert evaluate(cards("Kh Kd 9c 5s 3h Ks"))[0] == THREE_OF_A_KIND


TREYS = TreysEvaluator()


def _treys_score(hand):
    ints = [TreysCard.new(str(c)) for c in hand]
    return -TREYS.evaluate(ints[2:], ints[:2])


def _treys_category(hand):
    ints = [TreysCard.new(str(c)) for c in hand]
    rank_class = TREYS.get_rank_class(TREYS.evaluate(ints[2:], ints[:2]))
    return 9 - max(rank_class, 1)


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
