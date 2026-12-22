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
import pytest

from nav.models.manage import InterfaceAccessSession as Session


class TestInterfaceAccessSessionHasFailed:
    @pytest.mark.parametrize(
        "status,expected",
        [
            (Session.STATUS_PENDING, False),
            (Session.STATUS_AUTHENTICATED, False),
            (Session.STATUS_AUTHORIZED, False),
            (Session.STATUS_AUTHENTICATION_FAILED, True),
            (Session.STATUS_AUTHORIZATION_FAILED, True),
            (Session.STATUS_UNKNOWN, False),
        ],
    )
    def test_when_status_varies_then_it_should_only_be_true_for_refused_clients(
        self, status, expected
    ):
        assert Session(status=status).has_failed is expected
