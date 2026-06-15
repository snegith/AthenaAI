from app.agent.graph import route_after_decide_for_test


def test_route_below_60_revise():
    assert route_after_decide_for_test({"score": 45, "next_action": "revise_topic"}) == "revise_topic"


def test_route_60_to_80_next_topic():
    state = {"score": 70, "next_action": "next_topic"}
    assert route_after_decide_for_test(state) == "next_topic"


def test_route_above_80_harder():
    state = {"score": 95, "next_action": "harder_difficulty"}
    assert route_after_decide_for_test(state) == "harder_difficulty"


def test_decide_next_step_node_sets_action():
    from app.agent.nodes import decide_next_step

    assert decide_next_step({"score": 30})["next_action"] == "revise_topic"
    assert decide_next_step({"score": 70})["next_action"] == "next_topic"
    assert decide_next_step({"score": 90})["next_action"] == "harder_difficulty"
