from pokerbot.cards import Card
from pokerbot.state import Action, GameState


def from_engine(raw: dict) -> GameState:
    me = raw["seat_to_act"]
    opponents = 0
    for player in raw["players"]:
        if player["seat"] != me and player["state"] in ("active", "all_in"):
            opponents += 1

    return GameState(
        hole_cards=[Card.from_str(c) for c in raw["your_cards"]],
        board=[Card.from_str(c) for c in raw["community_cards"]],
        street=raw["street"],
        pot=raw["pot"],
        to_call=raw["amount_owed"],
        can_check=raw["can_check"],
        min_raise_to=raw["min_raise_to"],
        stack=raw["your_stack"],
        bet_this_street=raw["your_bet_this_street"],
        opponents_in_hand=opponents,
    )


def to_engine(action: Action) -> dict:
    if action.kind == "raise":
        return {"action": "raise", "amount": action.amount}
    return {"action": action.kind}
