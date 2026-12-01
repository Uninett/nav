:diataxis: reference
:audience: user

==========
Thresholds
==========

*Thresholds* is a web tool for adding threshold rules to the metrics NAV
stores in Graphite, such as CPU load, interface traffic, response times and
sensor readings. When a metric crosses the threshold set by a rule, NAV raises
an alert.

The tool is found in the toolbox, or at ``/threshold/`` on your NAV server.
The metric tables in *IP Device Info* (system metrics, port metrics and
sensors) also show the rules for each metric, and link to the tool to add or
edit one.


Who can use it
==============

By default, only members of the *Administrators* group have access to
Thresholds. A NAV administrator can give other groups access by granting them
the ``web_access`` privilege to ``^/threshold``, using the *User and API
Administration* tool.

Threshold rules are shared: everyone with access to the tool can see, edit
and delete all rules.


Threshold rules
===============

The front page of the tool lists all rules. Click :guilabel:`Add rule` to
add a new one, or click a rule's target to edit it. To delete a rule, click
the delete icon next to it, or :guilabel:`Delete` on its edit page. Click :guilabel:`Help` on the rule form for
a short guide.

A rule has these fields:

Target
  The Graphite metric path to monitor. Type at least three characters to
  search for metrics. All devices are found under ``nav.devices``; type a dot
  (``.``) to list the next level of the path. Pick a metric from the
  suggestions, or press :kbd:`Enter`, to show a graph of its values over the
  last day next to the form.

Alert threshold
  An expression for when to raise an alert (see `Threshold expressions`_).

Clear alert
  An expression for when an alert is resolved. If left empty, the alert is
  resolved as soon as the alert threshold no longer matches.

Period
  The time interval to calculate an average value over, as a number
  followed by ``s``, ``m``, ``h`` or ``d``, e.g. ``15m``. A number alone
  means seconds, and the period is shown in seconds. The metric should have
  at least two data points in this interval. If left empty, the period is 15 minutes for interface metrics
  (``nav.devices.*.ports.*``), and 10 minutes for other metrics.

Description
  A free text description, included in the alert.

Raw
  (Advanced) Send the target to Graphite as it is. Normally, NAV transforms
  some targets before querying Graphite (see `Threshold expressions`_).


Wildcards
---------

A target can match many metrics at once, using Graphite's wildcards: ``*``
matches any part of a path element, and ``{a,b}`` matches any of the listed
alternatives. Each matching metric is evaluated on its own, so one rule can
cover all your devices instead of one rule per device. Examples:

``nav.devices.*.ping.roundTripTime``
  The response time of all devices, in seconds.

``nav.devices.*.sensors.*Temp*``
  All sensors whose name contains ``Temp``, on all devices. Sensor names
  vary between vendors, and matching is case sensitive.

``nav.devices.*.ports.*.if{In,Out}Octets``
  The incoming and outgoing traffic of every interface on every device.


Threshold expressions
---------------------

The alert and clear thresholds are written as ``>`` or ``<`` followed by a
number, e.g. ``>80`` or ``<0.5``. The number is compared to the metric's
average value over the period.

Unless :guilabel:`Raw` is ticked, some metrics are transformed before they
are compared, the same way as in NAV's graphs:

* Interface traffic counters (``ifInOctets``, ``ifOutOctets`` and similar)
  become traffic rates in bits per second.
* Interface error, discard and packet counters (``ifInErrors``,
  ``ifInDiscards``, ``ifInUcastPkts`` and similar) become rates per second.
  The 64-bit ``ifHC...Pkts`` counters are not transformed.
* Uptime (``sysuptime``) becomes days.

For interface traffic counters, the number can be followed by ``%``, e.g.
``>90%``, to compare against a percentage of the interface's speed. A
percentage never matches other metrics, or interfaces that NAV cannot identify
or whose speed is unknown. Do not combine ``%`` with :guilabel:`Raw`.

A clear threshold below the alert threshold gives hysteresis. For example, a
rule with the alert threshold ``>30`` and the clear threshold ``<20`` raises
an alert when the value goes above 30, and resolves it only when the value
has gone back below 20.


Alerts
======

The ``thresholdmon`` cron job evaluates all rules every five minutes. For
each metric matching a rule:

* If the metric matches the alert threshold, and has no unresolved alert for
  the rule, an ``exceededThreshold`` alert is raised.
* If the metric has an unresolved alert for the rule, and matches the clear
  threshold, a ``belowThreshold`` alert is raised, and the alert is resolved.

Both alerts belong to the ``thresholdState`` event type. Alerts for
interface, sensor and system metrics (such as uptime) are associated with
their device, and with the interface or sensor. Alerts for other metrics, such
as ``ping``, ``cpu`` and ``memory`` metrics, are not associated with a device.
You can subscribe to the alerts in *Alert Profiles* (the predefined filter
group *G15: All threshold alerts* matches all of them), and see unresolved ones
in the *Status* tool.

A metric with no data in the period is not evaluated. If a metric stops being
collected while it has an unresolved alert, for example because the device
is gone, the alert stays unresolved until the rule is changed or deleted, as
described below.

Editing a rule's target or alert threshold, or deleting the rule, resolves
all its unresolved alerts. No ``belowThreshold`` alert is raised for them,
so no notifications are sent.


Related documentation
=====================

* :doc:`/reference/backend-processes`: the ``thresholdmon`` cron job.
* :doc:`/reference/alerttypes`: the ``thresholdState`` event type.
* `Graphite paths and wildcards
  <https://graphite.readthedocs.io/en/latest/render_api.html#paths-and-wildcards>`_:
  the full wildcard syntax.
