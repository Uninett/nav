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
from unittest.mock import Mock

import pytest
import pytest_twisted

from nav.ipdevpoll.jobs import JobHandler
from nav.ipdevpoll.plugins import plugin_registry, system
from nav.models.event import EventQueue
from nav.models.manage import Device, NetboxEntity

SYSDESCR_OID = ".1.3.6.1.2.1.1.1.0"
OLD_SYSDESCR = "Example UPS agent, firmware 2.6.27"
NEW_SYSDESCR = "Example UPS agent, firmware 2.6.28"

pytestmark = pytest.mark.usefixtures("registered_system_plugin")


@pytest.mark.twisted
@pytest_twisted.ensureDeferred
async def test_when_box_has_no_entity_mib_then_system_should_reuse_its_chassis_device_on_every_run(  # noqa: E501
    localhost, new_devices
):
    await _run_system_job(localhost, OLD_SYSDESCR)
    first_device_id = _chassis_device_id_of(localhost)

    await _run_system_job(localhost, OLD_SYSDESCR)

    assert _chassis_device_id_of(localhost) == first_device_id
    assert new_devices().count() == 1


@pytest.mark.twisted
@pytest_twisted.ensureDeferred
async def test_when_firmware_is_upgraded_then_system_should_update_the_existing_chassis_device(  # noqa: E501
    localhost, new_devices
):
    await _run_system_job(localhost, OLD_SYSDESCR)
    await _run_system_job(localhost, NEW_SYSDESCR)

    device = Device.objects.get(id=_chassis_device_id_of(localhost))
    assert device.software_version == "2.6.28"
    assert new_devices().count() == 1


@pytest.mark.twisted
@pytest_twisted.ensureDeferred
async def test_when_firmware_is_upgraded_then_system_should_post_a_software_upgrade_event(  # noqa: E501
    localhost, new_devices
):
    await _run_system_job(localhost, OLD_SYSDESCR)
    await _run_system_job(localhost, NEW_SYSDESCR)

    events = EventQueue.objects.filter(
        device_id=_chassis_device_id_of(localhost), event_type_id="deviceNotice"
    )
    upgrades = [
        (
            event.varmap["alerttype"],
            event.varmap["old_version"],
            event.varmap["new_version"],
        )
        for event in events
    ]
    assert upgrades == [("deviceSwUpgrade", "2.6.27", "2.6.28")]


def _run_system_job(netbox, sysdescr):
    job = JobHandler("inventory", netbox.pk, plugins=["system"])
    job.agent = Mock()
    job.agent.walk.return_value = {SYSDESCR_OID: sysdescr}
    job._create_agentproxy = Mock()
    job._destroy_agentproxy = Mock()
    return job.run()


def _chassis_device_id_of(netbox):
    entity = NetboxEntity.objects.get(netbox=netbox, source="SNMPv2-MIB", index=0)
    return entity.device_id


@pytest.fixture
def new_devices():
    """Returns a callable that queries the device rows created during the test.

    Jobs commit their results from separate threads, so nothing rolls them back.
    Everything else they write is removed along with these rows or the netbox.
    """
    baseline = Device.objects.order_by("-id").values_list("id", flat=True).first()
    baseline = baseline or 0

    def query():
        return Device.objects.filter(id__gt=baseline)

    yield query
    query().delete()


@pytest.fixture
def registered_system_plugin(monkeypatch):
    """Registers the system plugin, so that jobs can find it by name.

    Tests don't load ipdevpoll's plugin configuration, so the registry starts
    out empty. monkeypatch restores it after each test.
    """
    monkeypatch.setitem(plugin_registry, "system", system.System)
