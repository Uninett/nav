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
"""Client authentication sessions for the port details page"""

from dataclasses import dataclass
from typing import NamedTuple, Optional

from nav.django.utils import reverse_with_query
from nav.models.manage import (
    ClientVlan,
    Interface,
    InterfaceAccessSession,
    Netbox,
    Vlan,
)
from nav.web.ipdevinfo.collection_status import (
    CollectionStatus,
    get_collection_status,
)

ACCESS_SESSION_PLUGINS = ("cisco_access_sessions",)
MAX_SESSIONS_WITHOUT_SCROLLING = 10


class VlanLink(NamedTuple):
    """How to present a VLAN tag, and where to find more about it"""

    label: str
    title: str
    url: str


@dataclass(frozen=True, kw_only=True)
class AccessSessionInfo:
    """What the port details page shows about a port's access sessions"""

    sessions: list[InterfaceAccessSession]
    client_vlans: list[ClientVlan]
    vlan_links: dict[int, VlanLink]
    collection: CollectionStatus
    show_client_vlans: bool
    show_identity: bool

    @property
    def needs_scrolling(self) -> bool:
        return len(self.sessions) > MAX_SESSIONS_WITHOUT_SCROLLING


def get_access_session_info(
    port: Interface, *, may_see_identity: bool
) -> AccessSessionInfo:
    """Returns the access sessions of a port, and how fresh they are.

    :param may_see_identity: Whether the user may see who the clients are.
    """
    sessions = sorted(port.access_sessions.all(), key=_session_sort_key)
    client_vlans = port.get_client_vlans()
    return AccessSessionInfo(
        sessions=sessions,
        client_vlans=client_vlans,
        vlan_links=_get_vlan_links(port, client_vlans),
        collection=get_collection_status(port.netbox, ACCESS_SESSION_PLUGINS),
        show_client_vlans=bool(sessions) or _has_access_sessions(port.netbox),
        show_identity=may_see_identity
        and any(session.client_mac or session.username for session in sessions),
    )


def _has_access_sessions(netbox: Netbox) -> bool:
    """False if the device doesn't use client authentication, or if NAV has never
    collected its sessions
    """
    return InterfaceAccessSession.objects.filter(interface__netbox=netbox).exists()


def _get_vlan_links(
    port: Interface, client_vlans: list[ClientVlan]
) -> dict[int, VlanLink]:
    vlans = port.netbox.resolve_vlan_tags(vlan.tag for vlan in client_vlans)
    return {tag: _make_vlan_link(tag, vlan) for tag, vlan in vlans.items()}


def _make_vlan_link(tag: int, vlan: Optional[Vlan]) -> VlanLink:
    if vlan:
        return VlanLink(
            label=str(vlan),
            title=f"Details of VLAN {vlan}",
            url=vlan.get_absolute_url(),
        )
    return VlanLink(
        label=str(tag),
        title=f"Search for VLAN {tag}",
        url=reverse_with_query("vlan-index", query=tag),
    )


def _session_sort_key(session: InterfaceAccessSession) -> tuple:
    """Sorts failed sessions first, then by VLAN and age"""
    return not session.has_failed, session.vlan_tag or 0, session.first_seen
