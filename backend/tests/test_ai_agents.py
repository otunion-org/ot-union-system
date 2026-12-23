from app.ai_agents import AGENTS, get_agent, route_query


def test_ai_agent_registry_has_unique_ids():
    ids = [agent.id for agent in AGENTS]
    assert len(ids) == len(set(ids))
    assert get_agent("mn_law") is not None


def test_auto_routing_sends_mongolian_law_questions_to_law_agent():
    assert route_query("Хөдөлмөрийн тухай хуулийн заалт тайлбарла") == "mn_law"


def test_auto_routing_sends_international_labor_questions_to_ilo_agent():
    assert route_query("ILO конвенцын ратификацын төлөв") == "intl_labor"


def test_auto_routing_sends_technical_questions_to_architect():
    assert route_query("FastAPI backend серверийн систем") == "system_architect"


def test_unclassified_question_goes_to_coordinator():
    assert route_query("Энэ ажлыг яаж эхлэх вэ?") == "coordinator"
