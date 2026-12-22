#
# Copyright (C) 2026 Beehtrix
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under the
# terms of the GNU General Public License version 3 as published by the Free
# Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.  You should have received a copy of the GNU General Public
# License along with NAV. If not, see <http://www.gnu.org/licenses/>.
#
from types import SimpleNamespace
from unittest.mock import Mock

from nav.ipdevpoll.plugins.entity import Entity


def _plugin():
    logger = Mock()

    class TestEntity(Entity):
        _logger = logger

    return TestEntity.__new__(TestEntity)


def test_when_entity_is_its_own_parent_then_containment_loop_is_broken():
    parent = SimpleNamespace(index=10, contained_in=10)
    plugin = _plugin()

    plugin._fix_hierarchy([parent])

    assert parent.contained_in is None
    plugin._logger.info.assert_called_once()
    assert "10" in plugin._logger.info.call_args.args[-1]


def test_when_containment_has_longer_loop_then_lowest_index_becomes_top_level():
    first = SimpleNamespace(index=9, contained_in=10)
    second = SimpleNamespace(index=10, contained_in=25)
    third = SimpleNamespace(index=25, contained_in=9)
    plugin = _plugin()

    plugin._fix_hierarchy([third, second, first])

    assert first.contained_in is None
    assert second.contained_in is third
    assert third.contained_in is first
    plugin._logger.info.assert_called_once()
    assert "9" in plugin._logger.info.call_args.args[-1]


def test_when_entity_chain_is_valid_then_parent_links_are_unchanged():
    root = SimpleNamespace(index=1, contained_in=0)
    child = SimpleNamespace(index=2, contained_in=1)
    plugin = _plugin()

    plugin._fix_hierarchy([child, root])

    assert root.contained_in == 0
    assert child.contained_in is root
    plugin._logger.info.assert_not_called()
