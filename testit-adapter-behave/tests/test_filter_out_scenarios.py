from unittest.mock import MagicMock

from testit_adapter_behave.utils import filter_out_scenarios


def _scenario(external_id: str):
    scenario = MagicMock()
    scenario.keyword = "Scenario"
    scenario.tags = [f"ExternalId={external_id}"]
    scenario.feature.tags = []
    return scenario


def test_filter_out_scenarios_none_means_no_filter():
    scenarios = [_scenario("a"), _scenario("b")]

    assert filter_out_scenarios(None, scenarios) is scenarios


def test_filter_out_scenarios_empty_list_means_run_nothing():
    scenarios = [_scenario("a"), _scenario("b")]

    assert filter_out_scenarios([], scenarios) == []
