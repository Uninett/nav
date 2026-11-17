# -*- coding: utf-8 -*-

import base64
import json
import os
import pickle

import pytest

from django.forms import BooleanField, MultipleChoiceField
from django.urls import reverse
from django.utils.encoding import smart_str

from nav.web.status2 import STATELESS_THRESHOLD
from nav.web.status2.forms import StatusPanelForm


#########
# Tests #
#########


def test_set_and_get_default_status_filter_should_show_filter(client):
    url = reverse('status2_save_preferences')
    response = client.post(
        url,
        follow=True,
        data={
            "status_filters": "alert_type",
            "alert_type": "linkDegraded",
            "stateless_threshold": "24",
        },
    )
    assert response.status_code == 200

    url = reverse('status2-index')
    response = client.get(url)
    assert response.status_code == 200
    assert '<option value="linkDegraded" selected>linkDegraded</option>' in smart_str(
        response.content
    )


@pytest.mark.parametrize("wrap_as_bytes_repr", [False, True])
def test_when_status_preferences_contain_a_pickle_then_status_page_should_ignore_it_without_running_code(  # noqa: E501
    db, client, admin_account, tmp_path, wrap_as_bytes_repr
):
    canary = tmp_path / "pickle-payload-was-executed"
    payload = base64.b64encode(pickle.dumps(CodeExecutingPayload(canary))).decode()
    if wrap_as_bytes_repr:
        # Older NAV versions also accepted this broken encoding of a pickle
        payload = f"b'{payload}'"
    save_status_preferences(admin_account, payload)

    response = client.get(reverse("status2-index"))

    assert response.status_code == 200
    assert not canary.exists()
    assert not response.context["form"].is_bound


def test_when_saving_status_preferences_then_they_should_be_stored_as_json(
    db, client, admin_account
):
    response = client.post(
        reverse("status2_save_preferences"),
        data={
            "status_filters": "alert_type",
            "alert_type": "linkDegraded",
            "stateless_threshold": "24",
        },
    )
    assert response.status_code == 200

    admin_account.refresh_from_db()
    stored = admin_account.preferences[admin_account.PREFERENCE_KEY_STATUS]
    assert json.loads(stored)["alert_type"] == ["linkDegraded"]


def test_when_saving_every_status_filter_field_then_status_page_should_restore_them_all(  # noqa: E501
    db, client
):
    data = make_status_form_data_with_every_field_set()
    expected = StatusPanelForm(data)
    assert expected.is_valid(), expected.errors

    response = client.post(reverse("status2_save_preferences"), data)
    assert response.status_code == 200
    response = client.get(reverse("status2-index"))

    restored = response.context["form"]
    assert restored.is_valid(), restored.errors
    assert restored.cleaned_data == expected.cleaned_data


def test_when_a_saved_status_filter_value_no_longer_exists_then_status_page_should_drop_only_that_value(  # noqa: E501
    db, client, admin_account
):
    preferences = {
        "alert_type": ["linkDegraded"],
        "organization": ["no-such-organization"],
        "stateless_threshold": 48,
    }
    save_status_preferences(admin_account, json.dumps(preferences))

    response = client.get(reverse("status2-index"))

    form = response.context["form"]
    assert form.is_valid()
    assert form.cleaned_data["alert_type"] == ["linkDegraded"]
    assert form.cleaned_data["organization"] == []
    assert form.cleaned_data["stateless_threshold"] == 48


def test_when_saved_filters_mix_existing_and_missing_choices_then_status_page_should_keep_the_existing_ones(  # noqa: E501
    db, client, admin_account
):
    existing = make_status_form_data_with_every_field_set()
    multiple_choice_fields = [
        name for name, value in existing.items() if isinstance(value, list)
    ]
    preferences = {
        **existing,
        **{
            name: existing[name] + ["no-such-choice"] for name in multiple_choice_fields
        },
    }
    save_status_preferences(admin_account, json.dumps(preferences))

    response = client.get(reverse("status2-index"))

    form = response.context["form"]
    assert form.is_valid(), form.errors
    for name in multiple_choice_fields:
        assert form.cleaned_data[name] == [str(existing[name][0])], name
    assert form.cleaned_data["stateless_threshold"] == 48


def test_when_a_saved_multiple_choice_filter_is_not_a_list_then_status_page_should_drop_only_that_field(  # noqa: E501
    db, client, admin_account
):
    preferences = {
        "organization": 42,
        "alert_type": ["linkDegraded"],
        "stateless_threshold": 48,
    }
    save_status_preferences(admin_account, json.dumps(preferences))

    response = client.get(reverse("status2-index"))

    form = response.context["form"]
    assert form.is_valid()
    assert form.cleaned_data["organization"] == []
    assert form.cleaned_data["alert_type"] == ["linkDegraded"]
    assert form.cleaned_data["stateless_threshold"] == 48


def test_when_a_saved_choice_only_matches_before_string_conversion_then_status_page_should_drop_only_that_choice(  # noqa: E501
    db, client, admin_account
):
    preferences = {"severity": [True, 2], "stateless_threshold": 48}
    save_status_preferences(admin_account, json.dumps(preferences))

    response = client.get(reverse("status2-index"))

    form = response.context["form"]
    assert form.is_valid()
    assert form.cleaned_data["severity"] == ["2"]


def test_when_saved_stateless_threshold_is_invalid_then_status_page_should_use_the_default_threshold(  # noqa: E501
    db, client, admin_account
):
    preferences = {"alert_type": ["linkDegraded"], "stateless_threshold": "many"}
    save_status_preferences(admin_account, json.dumps(preferences))

    response = client.get(reverse("status2-index"))

    form = response.context["form"]
    assert form.is_valid()
    assert form.cleaned_data["alert_type"] == ["linkDegraded"]
    assert form.cleaned_data["stateless_threshold"] == STATELESS_THRESHOLD


def save_status_preferences(account, stored_value):
    account.preferences[account.PREFERENCE_KEY_STATUS] = stored_value
    account.save()


def make_status_form_data_with_every_field_set():
    """Returns status form data with a valid, non-empty value for every field"""
    data = {}
    for name, field in StatusPanelForm().fields.items():
        if isinstance(field, MultipleChoiceField):
            first_choice = next(iter_choice_values(field.choices), None)
            assert first_choice is not None, f"No choices for {name} in test data"
            data[name] = [first_choice]
        elif isinstance(field, BooleanField):
            data[name] = True
        elif name == "stateless_threshold":
            data[name] = 48
        else:
            raise AssertionError(f"Unexpected status form field {name!r}")
    return data


def iter_choice_values(choices):
    for value, label in choices:
        if isinstance(label, (list, tuple)):
            yield from iter_choice_values(label)
        else:
            yield value


class CodeExecutingPayload:
    """Creates a directory as a side effect of being unpickled"""

    def __init__(self, path):
        self.path = path

    def __reduce__(self):
        return os.mkdir, (str(self.path),)
