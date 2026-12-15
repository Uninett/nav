#
# Copyright (C) 2014, 2015 Uninett AS
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License version 3 as published by
# the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
# details.  You should have received a copy of the GNU General Public License
# along with NAV. If not, see <http://www.gnu.org/licenses/>.
#
"""NAV status app views"""

import datetime
import json
import logging
from typing import Optional

from django.forms import MultipleChoiceField
from django.shortcuts import render
from django.views.generic import View
from django.http import HttpResponse, Http404
from django.urls import reverse

from nav.maintengine import check_devices_on_maintenance
from nav.event2 import EventFactory
from nav.models.event import AlertHistory
from nav.models.manage import Netbox, NetboxEntity, Module
from nav.models.profiles import Account
from nav.models.msgmaint import MaintenanceTask, MaintenanceComponent
from nav.models.fields import INFINITY
from nav.web.auth.utils import get_account, set_account
from . import forms, STATELESS_THRESHOLD

_logger = logging.getLogger(__name__)

device_event = EventFactory('ipdevpoll', 'eventEngine', 'deviceState')


class StatusView(View):
    """Generic Status view"""

    def get_saved_status_form(self):
        """Returns a status panel form populated with the saved status preferences
        of the account on the request, or an unbound form with default values if
        there are no saved preferences.

        Saved choices that no longer exist (e.g. an organization that has since
        been deleted) are dropped individually. Any other saved value that no longer
        validates costs only its own field, or falls back to its default.
        """
        account = get_account(self.request)
        preferences = load_status_preferences(account)
        if preferences is None:
            return forms.StatusPanelForm()

        form = forms.StatusPanelForm(preferences)
        if form.is_valid():
            return form

        _logger.info(
            "Saved status preferences for user %s have invalid values in %s",
            account.login,
            sorted(form.errors),
        )
        pruned_form = forms.StatusPanelForm(
            drop_unavailable_choices(preferences, form.fields)
        )
        if pruned_form.is_valid():
            return pruned_form

        valid_preferences = dict(pruned_form.cleaned_data)
        self.set_default_parameters(valid_preferences)
        return forms.StatusPanelForm(valid_preferences)

    @staticmethod
    def set_default_parameters(parameters):
        """Populates the parameters with the default stateless threshold."""
        if 'stateless_threshold' not in parameters:
            parameters.update({'stateless_threshold': STATELESS_THRESHOLD})

    def get_permits(self):
        """Get the permits relevant for the page for the account"""
        account = get_account(self.request)
        can_acknowledge_alerts = account.has_perm('can_acknowledge_alert', '')
        can_clear_alerts = account.has_perm('can_clear_alert', '')
        can_put_on_maintenance = account.has_perm(
            'web_access', reverse('maintenance-new')
        )
        return {
            'any': any(
                [can_acknowledge_alerts, can_clear_alerts, can_put_on_maintenance]
            ),
            'can_acknowledge_alerts': can_acknowledge_alerts,
            'can_clear_alerts': can_clear_alerts,
            'can_put_on_maintenance': can_put_on_maintenance,
        }

    def get(self, request):
        """Produces a list view of AlertHistory entries"""
        legacy_filter_ignored = False
        if request.GET:
            parameters = request.GET.copy()
            self.set_default_parameters(parameters)
            form = forms.StatusPanelForm(parameters)
        else:
            form = self.get_saved_status_form()
            legacy_filter_ignored = has_ignored_legacy_status_preferences(
                get_account(request)
            )

        return render(
            request,
            'status2/status.html',
            {
                'title': 'NAV - Status',
                'navpath': [('Home', '/'), ('Status', '')],
                'form': form,
                'permits': self.get_permits(),
                'legacy_filter_ignored': legacy_filter_ignored,
            },
        )


def save_status_preferences(request):
    """Saves the status preferences for the logged in user."""

    form = forms.StatusPanelForm(request.POST)
    if form.is_valid():
        account = get_account(request)
        account.preferences[account.PREFERENCE_KEY_STATUS] = json.dumps(
            form.cleaned_data
        )
        account.save()
        set_account(request, account, cycle_session_id=False)
        return HttpResponse()
    else:
        return HttpResponse('Form was not valid', status=400)


def load_status_preferences(account: Account) -> Optional[dict]:
    """Returns the saved status preferences of an account, or None if it has no
    saved preferences in the expected JSON format.

    Older NAV versions saved these preferences as base64-encoded pickles. Those
    are ignored, never unpickled: Anything stored in account preferences must be
    treated as untrusted input, and unpickling it could execute arbitrary code.
    """
    if has_ignored_legacy_status_preferences(account):
        _logger.info(
            "Ignoring saved status preferences in an unknown or legacy format for "
            "user %s",
            account.login,
        )
    stored = account.preferences.get(account.PREFERENCE_KEY_STATUS)
    return _parse_status_preferences(stored)


def has_ignored_legacy_status_preferences(account: Account) -> bool:
    """Returns True if the account has a saved status filter that NAV cannot read
    as a JSON object, and therefore ignores.

    NAV only saves status filters as JSON objects, so such a value can only have
    been written by an older NAV version. In practice, that means the old pickle
    format.
    """
    stored = account.preferences.get(account.PREFERENCE_KEY_STATUS)
    return bool(stored) and _parse_status_preferences(stored) is None


def _parse_status_preferences(stored: Optional[str]) -> Optional[dict]:
    """Parses a stored status-preferences value as a JSON object, or returns None
    if it is absent, not valid JSON, or not a JSON object. Never unpickles, and
    never logs, so it is safe to call purely to probe the stored format.
    """
    if not stored:
        return None
    try:
        preferences = json.loads(stored)
    except (ValueError, RecursionError):
        return None
    return preferences if isinstance(preferences, dict) else None


def drop_unavailable_choices(preferences: dict, fields) -> dict:
    """Returns a copy of saved status preferences without the choices that their
    multiple-choice fields no longer offer, such as a deleted organization.

    Choices are compared as strings, just like the fields themselves validate them.
    """
    pruned = dict(preferences)
    for name, field in fields.items():
        value = pruned.get(name)
        if isinstance(field, MultipleChoiceField) and isinstance(value, list):
            choices = (str(choice) for choice in value)
            pruned[name] = [choice for choice in choices if field.valid_value(choice)]
    return pruned


def get_alerts_from_request(request, event_type_filter=None):
    """Gets all the alerts from the request by looking for a list of ids

    If no alerts are found, raises 404

    :param event_type_filter: event type ids to filter on
    :type event_type_filter: list[string]
    """
    alerts = AlertHistory.objects.filter(pk__in=request.POST.getlist('id[]'))
    if event_type_filter is not None:
        alerts = [a for a in alerts if a.event_type.id in event_type_filter]
    if not alerts:
        raise Http404
    return alerts


def handle_resolve_alerts(request):
    """Handles a resolve alerts request"""
    if request.method == 'POST':
        resolve_alerts(get_alerts_from_request(request))
        return HttpResponse()
    else:
        return HttpResponse(status=400)


def resolve_alerts(alerts):
    """Resolves alerts by setting end_time of the alerts to now"""
    for alert in alerts:
        alert.end_time = datetime.datetime.now()
        alert.save()


def acknowledge_alert(request):
    """Acknowledges all alerts and gives them the same comment"""
    if request.method == 'POST':
        alerts = get_alerts_from_request(request)
        comment = request.POST.get('comment')
        account = get_account(request)
        for alert in alerts:
            alert.acknowledge(account, comment)
        return HttpResponse()
    else:
        return HttpResponse('Wrong request type', status=400)


def put_on_maintenance(request):
    """Puts the subject of the alerts on maintenance"""
    if request.method == 'POST':
        account = get_account(request)
        alerts = get_alerts_from_request(request)
        netboxes = Netbox.objects.filter(pk__in=[x.netbox_id for x in alerts])
        if not netboxes:
            return HttpResponse("No netboxes found", status=404)

        default_descr = (
            "On maintenance till up again; set from status page by " + account.login
        )
        description = request.POST.get('description') or default_descr
        candidates = [n for n in netboxes if not is_maintenance_task_posted(n)]
        if candidates:
            add_maintenance_task(account, candidates, description)
            check_devices_on_maintenance()
        return HttpResponse(status=200)
    else:
        return HttpResponse('Wrong request type', status=400)


def delete_module_or_chassis(request):
    """Deletes a module or chassis from the database

    This is done by looking up the device from the alerthistory ids in the
    request, and deleting all netbox entities and modules corresponding to that
    device.
    """
    accepted_event_types = ['moduleState', 'chassisState']

    if request.method == 'POST':
        alerts = get_alerts_from_request(
            request, event_type_filter=accepted_event_types
        )
        module_ids = []
        entity_ids = []
        notify_events = []

        for alert in alerts:
            if alert.event_type.pk == 'moduleState':
                module_ids.append(alert.subid)
                notify_events.append(
                    (alert.device, alert.netbox, "deviceDeletedModule")
                )
            elif alert.event_type.pk == 'chassisState':
                entity_ids.append(alert.subid)
                notify_events.append(
                    (alert.device, alert.netbox, "deviceDeletedChassis")
                )

        Module.objects.filter(pk__in=module_ids).delete()
        NetboxEntity.objects.filter(pk__in=entity_ids).delete()
        resolve_alerts(alerts)

        for device, netbox, alert_type in notify_events:
            device_event.notify(
                device=device,
                netbox=netbox,
                alert_type=alert_type,
            ).save()

        return HttpResponse()

    return HttpResponse('Wrong request type', status=400)


def is_maintenance_task_posted(netbox):
    """Verify that a maintenance task for this netbox is not already posted"""
    return MaintenanceComponent.objects.filter(
        key='netbox',
        value=str(netbox.id),
        maintenance_task__state=MaintenanceTask.STATE_ACTIVE,
        maintenance_task__end_time=datetime.datetime.max,
    ).count()


def add_maintenance_task(owner, netboxes, description=""):
    """Add a maintenance task with a component for each netbox"""
    if not netboxes:
        return

    task = MaintenanceTask(
        start_time=datetime.datetime.now(),
        end_time=INFINITY,
        description=description,
        author=owner.login,
        state=MaintenanceTask.STATE_SCHEDULED,
    )
    task.save()

    for netbox in netboxes:
        component = MaintenanceComponent(
            maintenance_task=task, key='netbox', value='%d' % netbox.id
        )
        component.save()
