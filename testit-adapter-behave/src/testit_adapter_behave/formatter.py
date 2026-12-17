from behave.formatter.base import Formatter

from testit_python_commons.services import TmsPluginManager

from .listener import AdapterListener
from .utils import filter_out_scenarios, parse_userdata


class AdapterFormatter(Formatter):
    __adapter_launch_is_started = False
    __tests_for_launch = None

    def __init__(self, stream_opener, config):
        super(AdapterFormatter, self).__init__(stream_opener, config)

        option = parse_userdata(config.userdata)

        self.__listener = AdapterListener(
            TmsPluginManager.get_adapter_manager(option),
            TmsPluginManager.get_step_manager())

        TmsPluginManager.get_plugin_manager().register(self.__listener)

    def start_adapter_launch(self):
        self.__listener.start_launch()

        self.__tests_for_launch = self.__listener.get_tests_for_launch()
        self.__adapter_launch_is_started = True

    def uri(self, uri):
        if not self.__adapter_launch_is_started:
            self.start_adapter_launch()

    def feature(self, feature):
        # Mode 0 filter: behave 1.3+ executes feature.run_items, not feature.scenarios.
        filtered = filter_out_scenarios(
            self.__tests_for_launch,
            feature.scenarios)
        feature.scenarios = filtered
        if hasattr(feature, "run_items"):
            allowed = set(filtered)
            feature.run_items = [item for item in feature.run_items if item in allowed]

    def scenario(self, scenario):
        self.__listener.get_scenario(scenario)

    def match(self, match):
        self.__listener.get_step_parameters(match)

    def result(self, step):
        self.__listener.get_step_result(step)

    def close_stream(self):
        self.__listener.stop_launch()
