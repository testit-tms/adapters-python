from unittest.mock import Mock, patch

from testit_adapter_nose.plugin import TmsPlugin


class TestTmsPlugin:
    def test_start_test_run_creates_listener(self):
        plugin = TmsPlugin()
        mock_manager = Mock()
        mock_adapter = Mock()
        mock_step = Mock()
        mock_adapter.get_test_run_id.return_value = "run-id"
        mock_adapter.get_autotests_for_launch.return_value = []

        with patch(
            "testit_adapter_nose.plugin.TmsPluginManager.get_adapter_manager",
            return_value=mock_adapter,
        ), patch(
            "testit_adapter_nose.plugin.TmsPluginManager.get_step_manager",
            return_value=mock_step,
        ), patch(
            "testit_adapter_nose.plugin.TmsPluginManager.get_plugin_manager",
            return_value=mock_manager,
        ):
            plugin.startTestRun(Mock())

        mock_manager.register.assert_called_once()
        mock_adapter.on_running_started.assert_called()
        assert plugin._TmsPlugin__listener is not None
