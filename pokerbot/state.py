from dataclasses import dataclass

from pokerbot.cards import Card


@dataclass
class GameState:
    hole_cards: list[Card]
    board: list[Card]
    street: str
    pot: int
    to_call: int
    can_check: bool
    min_raise_to: int
    stack: int
    bet_this_street: int
    opponents_in_hand: int


@dataclass
class Action:
    kind: str
    amount: int = 0
