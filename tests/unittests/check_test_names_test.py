#
# Copyright (C) 2026 Sikt
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under the
# terms of the GNU General Public License version 3 as published by the Free
# Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License along with
# NAV. If not, see <http://www.gnu.org/licenses/>.
#
import importlib.util
from pathlib import Path

import pytest


class TestCheckName:
    @pytest.mark.parametrize(
        "name",
        [
            "test_when_queue_is_empty_then_it_should_return_false",
            "test_given_expired_token_then_it_should_raise_error",
            "test_given_cached_entry_when_ttl_has_passed_then_get_should_return_none",
        ],
    )
    def test_when_name_follows_convention_then_it_should_accept_it(self, checker, name):
        assert checker.check_name(name)

    @pytest.mark.parametrize(
        "name",
        [
            "test_returns_false",
            "test_when_queue_is_empty_then_returns_false",
            "test_when_queue_is_empty_it_should_return_false",
            "test_then_it_should_return_false",
            "test_it_should_create_incident",
            "test_should_return_false_then_when_queue_is_empty",
            "test_when_queue_is_empty_then_should_return_false",
        ],
    )
    def test_when_name_breaks_convention_then_it_should_reject_it(self, checker, name):
        assert not checker.check_name(name)

    @pytest.mark.parametrize(
        "name",
        [
            "test_when_degree_is_given_then_bucket_should_clamp_at_four",
            "test_when_given_all_components_to_remove_then_it_should_return_none",
            "test_when_name_override_given_then_it_should_use_stripped_override",
            "test_given_job_that_should_run_when_tick_then_it_should_run",
        ],
    )
    def test_when_part_contains_a_keyword_then_it_should_accept_the_name(
        self, checker, name
    ):
        assert checker.check_name(name)

    def test_when_keywords_are_only_parts_of_words_then_it_should_reject_the_name(
        self, checker
    ):
        assert not checker.check_name("test_whenever_thenceforth_shoulder")

    def test_when_name_has_uppercase_letters_then_it_should_ignore_case(self, checker):
        assert checker.check_name(
            "test_When_Queue_Is_Empty_Then_It_Should_Return_False"
        )

    def test_given_its_own_examples_then_it_should_accept_them(self, checker):
        for example in checker.EXAMPLES:
            assert checker.check_name(example), example


class TestGetNewTestNamesFromDiff:
    @pytest.mark.parametrize("keyword", ["def", "async def"])
    def test_when_diff_adds_test_then_it_should_find_it(self, checker, keyword):
        diff = (
            f"+++ b/tests/foo_test.py\n+    {keyword} test_when_x_then_it_should_y():\n"
        )

        assert checker.get_new_test_names_from_diff(diff) == [
            ("tests/foo_test.py", "test_when_x_then_it_should_y")
        ]


class TestGetDiffFiles:
    @pytest.mark.parametrize("keyword", ["def", "async def"])
    def test_when_file_has_test_then_it_should_include_it(
        self, checker, keyword, tmp_path, monkeypatch
    ):
        test_file = tmp_path / "tests" / "foo_test.py"
        test_file.parent.mkdir()
        test_file.write_text(f"{keyword} test_when_x_then_it_should_y():\n    pass\n")
        monkeypatch.chdir(tmp_path)

        diff = checker.get_diff_files(["tests/foo_test.py"])

        assert checker.get_new_test_names_from_diff(diff) == [
            ("tests/foo_test.py", "test_when_x_then_it_should_y")
        ]


@pytest.fixture(scope="module")
def checker():
    """Returns the checks/check_test_names.py script, loaded as a module"""
    path = Path(__file__).parents[2] / "checks" / "check_test_names.py"
    spec = importlib.util.spec_from_file_location("check_test_names", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
