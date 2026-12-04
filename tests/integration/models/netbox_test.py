import pytest

from nav.models.manage import (
    NetboxEntity,
    Netbox,
    Device,
    NetboxInfo,
    SNMP_ENGINE_ID_KEY,
)

ENGINE_ID = "80000a4c010a000001"
OTHER_ENGINE_ID = "80000a4c010a000002"


def test_netbox_should_be_annotated_with_chassis_serial(db, localhost):
    """Mainly, this verifies that regressions haven't rendered the raw SQL used to
    annotate netboxes with serial numbers incompatible with the current schema.
    """
    for index, serial in enumerate(["first", "second"]):
        device = Device(serial=serial)
        device.save()
        chassis = NetboxEntity(
            netbox=localhost,
            device=device,
            index=index,
            physical_class=NetboxEntity.CLASS_CHASSIS,
        )
        chassis.save()

    netbox = Netbox.objects.with_chassis_serials().filter(id=localhost.id)[0]
    assert netbox.chassis_serial == "first"


def test_netbox_mac_addresses_should_return_distinct_set_of_addresses(
    db, localhost: Netbox
):
    mac = "00:c0:ff:ee:ba:be"
    localhost.info_set.create(key="lldp", variable="chassis_mac", value=mac)
    localhost.info_set.create(key="bridge_info", variable="base_address", value=mac)

    assert localhost.mac_addresses == set([mac])


class TestNetboxSnmpEngineId:
    def test_when_none_is_stored_then_get_snmp_engine_id_should_return_none(  # noqa: E501
        self, db, localhost
    ):
        assert localhost.get_snmp_engine_id() is None

    def test_when_one_is_stored_then_get_snmp_engine_id_should_return_it(
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        assert localhost.get_snmp_engine_id() == ENGINE_ID

    def test_when_stored_twice_then_get_snmp_engine_id_should_return_the_latest(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        localhost.set_snmp_engine_id(OTHER_ENGINE_ID)
        assert localhost.get_snmp_engine_id() == OTHER_ENGINE_ID

    def test_when_port_differs_then_get_snmp_engine_id_should_return_none(
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        assert localhost.get_snmp_engine_id(port=1161) is None

    def test_when_ip_has_changed_then_get_snmp_engine_id_should_return_none(
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        localhost.ip = "127.0.0.2"
        assert localhost.get_snmp_engine_id() is None

    def test_when_ip_is_given_then_set_snmp_engine_id_should_store_it_for_that_ip(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID, ip="127.0.0.2")
        assert localhost.get_snmp_engine_id(ip="127.0.0.2") == ENGINE_ID
        assert localhost.get_snmp_engine_id() is None

    def test_when_ip_is_ipv6_then_set_snmp_engine_id_should_key_it_compressed_in_brackets(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID, ip="2001:0db8:0:0::0001")
        rows = localhost.info_set.filter(key=SNMP_ENGINE_ID_KEY)
        assert [row.variable for row in rows] == ["[2001:db8::1]:161"]

    def test_when_stored_for_a_new_ip_then_set_snmp_engine_id_should_remove_the_old_one(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        localhost.ip = "127.0.0.2"
        localhost.set_snmp_engine_id(OTHER_ENGINE_ID)
        rows = localhost.info_set.filter(key=SNMP_ENGINE_ID_KEY)
        assert [(row.variable, row.value) for row in rows] == [
            ("[127.0.0.2]:161", OTHER_ENGINE_ID)
        ]

    def test_when_stored_for_another_port_then_set_snmp_engine_id_should_keep_both(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        localhost.set_snmp_engine_id(OTHER_ENGINE_ID, port=1161)
        assert localhost.get_snmp_engine_id() == ENGINE_ID
        assert localhost.get_snmp_engine_id(port=1161) == OTHER_ENGINE_ID

    def test_when_storing_then_set_snmp_engine_id_should_keep_other_netbox_info(
        self, db, localhost
    ):
        NetboxInfo(netbox=localhost, key="other", variable="var", value="x").save()
        localhost.set_snmp_engine_id(ENGINE_ID)
        assert localhost.info_set.filter(key="other").exists()

    def test_when_given_in_upper_case_then_set_snmp_engine_id_should_store_lower_case(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id("80000A4C010A0000FF")
        assert localhost.get_snmp_engine_id() == "80000a4c010a0000ff"

    @pytest.mark.parametrize("engine_id", ["80" * 5, "80" * 32])
    def test_when_engine_id_has_5_or_32_octets_then_set_snmp_engine_id_should_store_it(  # noqa: E501
        self, db, localhost, engine_id
    ):
        localhost.set_snmp_engine_id(engine_id)
        assert localhost.get_snmp_engine_id() == engine_id

    @pytest.mark.parametrize("engine_id", ["not hex", "8000", "80" * 33])
    def test_when_engine_id_is_invalid_then_set_snmp_engine_id_should_raise_value_error(  # noqa: E501
        self, db, localhost, engine_id
    ):
        with pytest.raises(ValueError):
            localhost.set_snmp_engine_id(engine_id)

    def test_when_deleted_then_get_snmp_engine_id_should_return_none(
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        localhost.delete_snmp_engine_id()
        assert localhost.get_snmp_engine_id() is None

    def test_when_another_id_is_stored_then_delete_snmp_engine_id_should_keep_it(
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(OTHER_ENGINE_ID)
        localhost.delete_snmp_engine_id(ENGINE_ID)
        assert localhost.get_snmp_engine_id() == OTHER_ENGINE_ID

    def test_when_engine_id_is_formatted_differently_then_delete_snmp_engine_id_should_delete_it(  # noqa: E501
        self, db, localhost
    ):
        localhost.set_snmp_engine_id(ENGINE_ID)
        localhost.delete_snmp_engine_id("80 00 0A 4C 01 0A 00 00 01")
        assert localhost.get_snmp_engine_id() is None

    def test_when_engine_id_is_malformed_then_delete_snmp_engine_id_should_raise_value_error(  # noqa: E501
        self, db, localhost
    ):
        with pytest.raises(ValueError):
            localhost.delete_snmp_engine_id("not hex")
