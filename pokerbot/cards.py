import random

RANKS = "23456789TJQKA"
SUITS = "cdhs"


class Card:

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __str__(self):
        return RANKS[self.rank - 2] + self.suit

    def __repr__(self):
        return str(self)

    @classmethod
    def from_str(cls, text):
        if len(text)!=2:
            raise ValueError("Invalid Card")
        if text[0] not in RANKS or text[1] not in SUITS:
            raise ValueError(f"Invalid Card: {text}")
        rank = RANKS.index(text[0]) + 2
        return cls(rank, text[1])

    def __eq__(self, other):
        return self.rank == other.rank and self.suit == other.suit

    def __hash__(self):
        return hash((self.rank, self.suit))


class Deck:
    def __init__(self, seed=None):
        self.cards = []
        for r in range(2,15):
            for s in SUITS:
                self.cards.append(Card(r, s))
        rng = random.Random(seed)
        rng.shuffle(self.cards)

    def __len__(self):
        return len(self.cards)

    def deal(self, n):
        dealt = self.cards[:n]
        self.cards = self.cards[n:]
        return dealt

    def remove(self, cards):
        for card in cards:
            self.cards.remove(card)
