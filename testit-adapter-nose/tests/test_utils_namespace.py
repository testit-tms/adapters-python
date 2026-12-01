import types

import pytest

from testit_adapter_nose import utils


def _make_test_function(module_name: str, qualname: str = "test_annotations"):
    def test_annotations():
        pass

    test_annotations.__module__ = module_name
    test_annotations.__qualname__ = qualname
    return test_annotations


@pytest.fixture
def module_under_tests(tmp_path, monkeypatch):
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    module_file = tests_dir / "test_annotations.py"
    module_file.write_text("def test_annotations():\n    pass\n")

    monkeypatch.setattr(
        utils,
        "__get_module_file_name_by_test_function",
        lambda function: str(module_file),
    )

    return str(tmp_path), str(module_file)


def test_module_path_stable_for_short_and_full_module(module_under_tests):
    top_level_directory, _ = module_under_tests

    short_module = _make_test_function("test_annotations")
    full_module = _make_test_function("tests.test_annotations")

    short_namespace = utils.__get_module_path_relative_to_top_level(
        short_module, top_level_directory
    )
    full_namespace = utils.__get_module_path_relative_to_top_level(
        full_module, top_level_directory
    )

    assert short_namespace == "tests.test_annotations"
    assert full_namespace == "tests.test_annotations"
    assert short_namespace == full_namespace


def test_fullname_stable_for_short_and_full_module(module_under_tests):
    top_level_directory, _ = module_under_tests

    short_module = _make_test_function("test_annotations")
    full_module = _make_test_function("tests.test_annotations")

    short_key = utils.__get_fullname(short_module, top_level_directory)
    full_key = utils.__get_fullname(full_module, top_level_directory)

    assert short_key == "tests.test_annotations.test_annotations"
    assert full_key == "tests.test_annotations.test_annotations"
    assert short_key == full_key


def test_namespace_from_uses_filesystem_path_by_default(module_under_tests):
    top_level_directory, _ = module_under_tests
    item = types.SimpleNamespace(id=lambda: "tests.test_annotations.test_annotations")

    short_module = _make_test_function("test_annotations")
    full_module = _make_test_function("tests.test_annotations")

    short_namespace = utils.__get_namespace_from(
        item, short_module, top_level_directory
    )
    full_namespace = utils.__get_namespace_from(
        item, full_module, top_level_directory
    )

    assert short_namespace == "tests.test_annotations"
    assert full_namespace == "tests.test_annotations"
