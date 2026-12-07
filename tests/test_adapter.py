from pokerbot.adapter import from_engine, to_engine
from pokerbot.cards import Card
from pokerbot.state import Action, GameState


RIVER = {
    "type": "action_request",
    "hand_id": "local_5920dc20_h0000",
    "street": "river",
    "seat_to_act": 0,
    "pot": 250,
    "community_cards": ["Kd", "As", "6d", "9d", "6c"],
    "current_bet": 0,
    "min_raise_to": 100,
    "amount_owed": 0,
    "can_check": True,
    "your_cards": ["Jh", "3d"],
    "your_stack": 9900,
    "your_bet_this_street": 0,
    "players": [
        {"seat": 0, "bot_id": "probe", "stack": 9900, "state": "active", "is_folded": False,
         "is_all_in": False, "bet_this_street": 0, "hole_cards": None},
        {"seat": 1, "bot_id": "shark", "stack": 9950, "state": "folded", "is_folded": True,
         "is_all_in": False, "bet_this_street": 0, "hole_cards": None},
        {"seat": 2, "bot_id": "template", "stack": 9900, "state": "active", "is_folded": False,
         "is_all_in": False, "bet_this_street": 0, "hole_cards": None},
    ],
    "action_log": [],
}

PREFLOP = {
    "street": "preflop",
    "seat_to_act": 3,
    "pot": 450,
    "community_cards": [],
    "current_bet": 300,
    "min_raise_to": 500,
    "amount_owed": 300,
    "can_check": False,
    "your_cards": ["As", "Kh"],
    "your_stack": 10000,
    "your_bet_this_street": 0,
    "players": [
        {"seat": 0, "bot_id": "a", "stack": 9950, "state": "active", "is_folded": False,
         "is_all_in": False, "bet_this_street": 50, "hole_cards": None},
        {"seat": 1, "bot_id": "b", "stack": 9900, "state": "active", "is_folded": False,
         "is_all_in": False, "bet_this_street": 100, "hole_cards": None},
        {"seat": 2, "bot_id": "c", "stack": 0, "state": "all_in", "is_folded": False,
         "is_all_in": True, "bet_this_street": 300, "hole_cards": None},
        {"seat": 3, "bot_id": "me", "stack": 10000, "state": "active", "is_folded": False,
         "is_all_in": False, "bet_this_street": 0, "hole_cards": None},
        {"seat": 4, "bot_id": "d", "stack": 10000, "state": "folded", "is_folded": True,
         "is_all_in": False, "bet_this_street": 0, "hole_cards": None},
        {"seat": 5, "bot_id": "e", "stack": 0, "state": "busted", "is_folded": True,
         "is_all_in": False, "bet_this_street": 0, "hole_cards": None},
    ],
    "action_log": [],
}


def test_from_engine_returns_game_state():
    assert isinstance(from_engine(RIVER), GameState)


def test_cards_are_converted():
    state = from_engine(RIVER)
    assert state.hole_cards == [Card.from_str("Jh"), Card.from_str("3d")]
    assert state.board == [Card.from_str(c) for c in ["Kd", "As", "6d", "9d", "6c"]]


def test_empty_board_preflop():
    assert from_engine(PREFLOP).board == []


def test_numbers_river():
    state = from_engine(RIVER)
    assert state.street == "river"
    assert state.pot == 250
    assert state.to_call == 0
    assert state.can_check is True
    assert state.min_raise_to == 100
    assert state.stack == 9900
    assert state.bet_this_street == 0


def test_numbers_preflop():
    state = from_engine(PREFLOP)
    assert state.to_call == 300
    assert state.can_check is False
    assert state.min_raise_to == 500


def test_opponents_in_hand():
    assert from_engine(RIVER).opponents_in_hand == 1
    assert from_engine(PREFLOP).opponents_in_hand == 3


def test_to_engine_simple_actions():
    assert to_engine(Action("fold")) == {"action": "fold"}
    assert to_engine(Action("check")) == {"action": "check"}
    assert to_engine(Action("call")) == {"action": "call"}
    assert to_engine(Action("all_in")) == {"action": "all_in"}


def test_to_engine_raise():
    assert to_engine(Action("raise", 1200)) == {"action": "raise", "amount": 1200}
