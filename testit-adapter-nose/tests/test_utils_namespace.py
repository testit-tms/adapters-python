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
def project_layout(tmp_path, monkeypatch):
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    module_file = tests_dir / "test_annotations.py"
    module_file.write_text("def test_annotations():\n    pass\n")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        utils,
        "__get_module_file_name_by_test_function",
        lambda function: str(module_file),
    )

    return {
        "project_root": str(tmp_path),
        "top_level": str(tests_dir),
        "module_file": str(module_file),
    }


def test_module_path_stable_for_short_and_full_module(project_layout):
    top = project_layout["top_level"]
    root = project_layout["project_root"]

    short_module = _make_test_function("test_annotations")
    full_module = _make_test_function("tests.test_annotations")

    short_namespace = utils.__get_module_path_relative_to_top_level(
        short_module, top, root
    )
    full_namespace = utils.__get_module_path_relative_to_top_level(
        full_module, top, root
    )

    assert short_namespace == "tests.test_annotations"
    assert full_namespace == "tests.test_annotations"
    assert short_namespace == full_namespace


def test_fullname_stable_for_short_and_full_module(project_layout):
    top = project_layout["top_level"]
    root = project_layout["project_root"]

    short_module = _make_test_function("test_annotations")
    full_module = _make_test_function("tests.test_annotations")

    short_key = utils.__get_fullname(short_module, top, root)
    full_key = utils.__get_fullname(full_module, top, root)

    assert short_key == "tests.test_annotations.test_annotations"
    assert full_key == "tests.test_annotations.test_annotations"
    assert short_key == full_key


def test_namespace_from_uses_filesystem_path_by_default(project_layout):
    top = project_layout["top_level"]
    root = project_layout["project_root"]
    item = types.SimpleNamespace(id=lambda: "tests.test_annotations.test_annotations")

    short_module = _make_test_function("test_annotations")
    full_module = _make_test_function("tests.test_annotations")

    assert utils.__get_namespace_from(item, short_module, top, root) == (
        "tests.test_annotations"
    )
    assert utils.__get_namespace_from(item, full_module, top, root) == (
        "tests.test_annotations"
    )


def test_pinned_project_root_survives_chdir_into_tests(project_layout, monkeypatch):
    top = project_layout["top_level"]
    root = project_layout["project_root"]

    # Simulate nose2 -s tests chdir into start-dir after plugin __init__.
    monkeypatch.chdir(top)

    short_module = _make_test_function("test_annotations")
    namespace = utils.__get_module_path_relative_to_top_level(
        short_module, top, root
    )

    assert namespace == "tests.test_annotations"


def test_bad_pin_equal_to_top_level_still_keeps_tests_prefix(project_layout):
    top = project_layout["top_level"]
    short_module = _make_test_function("test_annotations")

    # Bad pin: project_root collapsed to nose2 start-dir (.../tests).
    assert utils.__get_module_path_relative_to_top_level(
        short_module, top, top
    ) == "tests.test_annotations"


def test_top_level_alone_keeps_tests_prefix(project_layout):
    top = project_layout["top_level"]
    short_module = _make_test_function("test_annotations")

    assert utils.__get_module_path_relative_to_top_level(
        short_module, top, None
    ) == "tests.test_annotations"


def test_nested_dirs_include_full_path_from_project_root(tmp_path, monkeypatch):
    smoke_dir = tmp_path / "tests" / "smoke"
    release_dir = tmp_path / "tests" / "release"
    smoke_dir.mkdir(parents=True)
    release_dir.mkdir(parents=True)

    smoke_file = smoke_dir / "test_annotations.py"
    release_file = release_dir / "test_methods.py"
    smoke_file.write_text("def test_annotations():\n    pass\n")
    release_file.write_text("def test_methods():\n    pass\n")

    monkeypatch.chdir(tmp_path)
    top_level = str(tmp_path / "tests")
    root = str(tmp_path)

    monkeypatch.setattr(
        utils,
        "__get_module_file_name_by_test_function",
        lambda function: str(smoke_file)
        if function.__name__ == "test_annotations"
        else str(release_file),
    )

    smoke_fn = _make_test_function("test_annotations", "test_annotations")
    release_fn = _make_test_function("test_methods", "test_methods")
    release_fn.__name__ = "test_methods"

    assert (
        utils.__get_module_path_relative_to_top_level(smoke_fn, top_level, root)
        == "tests.smoke.test_annotations"
    )
    assert (
        utils.__get_module_path_relative_to_top_level(release_fn, top_level, root)
        == "tests.release.test_methods"
    )

    # Nested paths must stay full even without an explicit project_root pin.
    assert (
        utils.__get_module_path_relative_to_top_level(smoke_fn, top_level, None)
        == "tests.smoke.test_annotations"
    )
