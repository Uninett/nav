#
# Copyright (C) 2011 Uninett AS
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License version 3 as published by
# the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.  You should have received a copy of the GNU General Public
# License along with NAV. If not, see <http://www.gnu.org/licenses/>.
#
"""selects a proper SNMP backend for ipdevpoll"""

try:
    import pynetsnmp.twistedsnmp  # noqa: F401 - unused imports
except ImportError:
    raise ImportError("No supported SNMP backend was found")
else:
    from nav.ipdevpoll.snmp.pynetsnmp import (
        AgentProxy,
        snmpprotocol,
        UnknownEngineIDError,
    )

from .common import OutOfFileDescriptorsError, SnmpError

__all__ = [
    "AgentProxy",
    "OutOfFileDescriptorsError",
    "snmpprotocol",
    "SnmpError",
    "UnknownEngineIDError",
]
