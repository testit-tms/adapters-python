import os

import pytest

from testit_adapter_nose import utils


def _make_test_function(module_name: str, qualname: str = "test_with_all_decorators_failed"):
    def test_with_all_decorators_failed():
        pass

    test_with_all_decorators_failed.__module__ = module_name
    test_with_all_decorators_failed.__qualname__ = qualname
    test_with_all_decorators_failed.__name__ = qualname
    return test_with_all_decorators_failed


@pytest.fixture
def nose_layout(tmp_path, monkeypatch):
    project_root = tmp_path / "nose"
    tests_dir = project_root / "tests"
    tests_dir.mkdir(parents=True)
    module_file = tests_dir / "test_annotations.py"
    module_file.write_text("def test_with_all_decorators_failed():\n    pass\n")

    monkeypatch.chdir(project_root)
    monkeypatch.setattr(
        utils,
        "__get_module_file_name_by_test_function",
        lambda function: str(module_file),
    )

    return {
        "project_root": str(project_root),
        "tests_dir": str(tests_dir),
        "module_file": str(module_file),
    }


def test_fullname_when_toplevel_equals_tests_dir_keeps_tests_prefix(nose_layout):
    function = _make_test_function("test_annotations")
    top_level = nose_layout["tests_dir"]

    fullname = utils.__get_fullname(function, top_level)

    assert fullname == (
        "tests.test_annotations.test_with_all_decorators_failed"
    )
    assert "home" not in fullname
    assert not fullname.startswith(".")
    assert os.sep not in fullname
    assert ":\\" not in fullname and ":/" not in fullname


def test_convert_when_toplevel_equals_file_dir_returns_tests(nose_layout):
    node = utils.__convert_absolute_module_path_to_nose_module_node(
        nose_layout["tests_dir"],
        nose_layout["tests_dir"],
    )

    assert node == "tests"


def test_fullname_when_toplevel_is_project_root_short_module(nose_layout):
    function = _make_test_function("test_annotations")
    top_level = nose_layout["project_root"]

    fullname = utils.__get_fullname(function, top_level)

    assert fullname == (
        "tests.test_annotations.test_with_all_decorators_failed"
    )


def test_fullname_when_module_already_includes_path_node_no_double_tests(nose_layout):
    """Discovery without -s: __module__ is tests.test_* — do not prepend tests again."""
    function = _make_test_function("tests.test_annotations")
    top_level = nose_layout["project_root"]

    fullname = utils.__get_fullname(function, top_level)

    assert fullname == (
        "tests.test_annotations.test_with_all_decorators_failed"
    )
    assert not fullname.startswith("tests.tests.")


def test_join_skips_empty_parts():
    assert utils.__join_nose_test_node(["", "test_annotations", "foo"]) == (
        "test_annotations.foo"
    )
