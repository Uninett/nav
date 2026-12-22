:diataxis: reference
:audience: user

==========
Thresholds
==========

.. index::
   single: Thresholds
   single: Thresholds; rules
   single: thresholdmon

*Thresholds* is a web tool for adding threshold rules to the metrics NAV
stores in Graphite, such as CPU load, interface traffic, response times and
sensor readings. When a metric crosses the threshold set by a rule, NAV raises
an alert.

The tool is found in the toolbox, or at ``/threshold/`` on your NAV server.
The metric tables in *IP Device Info* (system metrics, port metrics and
sensors) also show each metric's rules, with links to add or edit one.


Threshold rules
===============

The front page lists all rules. Rules are shared: everyone with access to the
tool can see, edit and delete all of them.

Click :guilabel:`Add rule` to add a rule, or a rule's target to edit it. To
delete a rule, click the delete icon next to it, or :guilabel:`Delete` on its
edit page. Click :guilabel:`Help` on the rule form for a short guide.

A rule has these fields:

Target
  The Graphite metric path to monitor. Type at least three characters to
  search. All devices are under ``nav.devices``; type a dot (``.``) to list
  the next level of the path. Pick a suggestion, or press :kbd:`Enter`, to
  graph the metric's values over the last day next to the form.

Alert threshold
  When to raise an alert (see `Threshold expressions`_).

Clear alert
  When to resolve the alert. If empty, the alert is resolved as soon as the
  alert threshold no longer matches.

Period
  The interval to average the metric over, as a number followed by ``s``,
  ``m``, ``h`` or ``d``, e.g. ``15m``. A number alone means seconds, and
  periods are always shown in seconds. The interval should hold at least two
  data points. If empty, it is 15 minutes for interface metrics
  (``nav.devices.*.ports.*``), and 10 minutes for other metrics.

Description
  Free text, included in the alert.

Raw
  (Advanced) Send the target to Graphite unchanged, skipping the
  transformations described in `Threshold expressions`_.


Wildcards
---------

A target can use Graphite's wildcards to match many metrics: ``*`` matches
any part of a path element, and ``{a,b}`` any of the listed alternatives.
Each matching metric is evaluated on its own, so one rule can cover all your
devices. Examples:

``nav.devices.*.ping.roundTripTime``
  The response time of all devices, in seconds.

``nav.devices.*.sensors.*Temp*``
  All sensors whose name contains ``Temp``, on all devices. Sensor names
  vary between vendors, and matching is case sensitive.

``nav.devices.*.ports.*.if{In,Out}Octets``
  Incoming and outgoing traffic on every interface of every device.


Threshold expressions
---------------------

Thresholds are written as ``>`` or ``<`` followed by a number, e.g. ``>80``
or ``<0.5``, and compared to the metric's average value over the period.

Unless :guilabel:`Raw` is ticked, some metrics are first transformed, the
same way as in NAV's graphs:

* Interface traffic counters (``ifInOctets``, ``ifOutOctets`` and similar)
  become bits per second.
* Interface error, discard and packet counters (``ifInErrors``,
  ``ifInDiscards``, ``ifInUcastPkts`` and similar) become rates per second,
  except the 64-bit ``ifHC...Pkts`` counters.
* Uptime (``sysuptime``) becomes days.

For interface traffic counters, a ``%`` after the number, e.g. ``>90%``,
compares against a percentage of the interface's speed. A percentage never
matches other metrics, or interfaces that NAV cannot identify or whose speed
is unknown. Do not combine ``%`` with :guilabel:`Raw`.

A clear threshold below the alert threshold gives hysteresis: with the alert
threshold ``>30`` and the clear threshold ``<20``, an alert is raised when the
value goes above 30, and resolved only when it is back below 20.


Alerts
======

The ``thresholdmon`` cron job evaluates all rules every five minutes. For
each metric matching a rule:

* If it matches the alert threshold, and has no unresolved alert for the
  rule, an ``exceededThreshold`` alert is raised.
* If it has an unresolved alert for the rule, and matches the clear
  threshold, a ``belowThreshold`` alert is raised, and the alert is resolved.

Both alerts belong to the ``thresholdState`` event type. Alerts for
interface, sensor and system metrics (such as uptime) are associated with
their device, and with the interface or sensor. Alerts for other metrics,
such as ``ping``, ``cpu`` and ``memory``, are not associated with a device.
You can subscribe to the alerts in *Alert Profiles* (the predefined filter
group *G15: All threshold alerts* matches all of them), and see unresolved
ones in the *Status* tool.

A metric with no data in the period is not evaluated. If a metric stops being
collected while it has an unresolved alert, e.g. because the device is gone,
the alert stays unresolved until the rule is deleted, or its target or alert
threshold is edited. Doing so resolves all the rule's unresolved alerts
without raising ``belowThreshold`` alerts, so no notifications are sent.


Related documentation
=====================

* :doc:`/reference/backend-processes`: the ``thresholdmon`` cron job.
* :doc:`/reference/alerttypes`: the ``thresholdState`` event type.
* `Graphite paths and wildcards
  <https://graphite.readthedocs.io/en/latest/render_api.html#paths-and-wildcards>`_:
  the full wildcard syntax.
