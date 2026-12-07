"""Tests for milestone 1. Run: python -m pytest"""

import pytest

from pokerbot.cards import Card, Deck


def test_card_from_str_round_trip():
    assert str(Card.from_str("Ah")) == "Ah"
    assert str(Card.from_str("Td")) == "Td"
    assert str(Card.from_str("2c")) == "2c"


def test_rank_comparison():
    assert Card.from_str("As").rank > Card.from_str("Ks").rank
    assert Card.from_str("Tc").rank > Card.from_str("9c").rank
    assert Card.from_str("3d").rank > Card.from_str("2d").rank


def test_equality_and_hash():
    assert Card.from_str("Ah") == Card.from_str("Ah")
    assert Card.from_str("Ah") != Card.from_str("Ad")
    assert len({Card.from_str("Ah"), Card.from_str("Ah"), Card.from_str("Kh")}) == 2


@pytest.mark.parametrize("bad", ["1x", "A", "Ahh", "Az", "", "ah"])
def test_invalid_card(bad):
    with pytest.raises(ValueError):
        Card.from_str(bad)


def test_deck_has_52_unique_cards():
    deck = Deck(seed=1)
    assert len(deck) == 52
    cards = deck.deal(52)
    assert len(set(cards)) == 52
    assert len(deck) == 0


def test_deal_removes_cards():
    deck = Deck(seed=1)
    hand = deck.deal(2)
    assert len(hand) == 2
    assert len(deck) == 50
    rest = deck.deal(50)
    assert not set(hand) & set(rest)


def test_same_seed_same_order():
    assert Deck(seed=42).deal(52) == Deck(seed=42).deal(52)
    assert Deck(seed=1).deal(52) != Deck(seed=2).deal(52)


def test_remove():
    deck = Deck(seed=3)
    known = [Card.from_str("Ah"), Card.from_str("Kd")]
    deck.remove(known)
    assert len(deck) == 50
    assert not set(known) & set(deck.deal(50))
