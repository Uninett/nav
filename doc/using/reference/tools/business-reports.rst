:diataxis: reference
:audience: user

================
Business reports
================

.. index::
   single: Business reports
   single: availability reports
   single: report subscriptions

*Business reports* is a web tool that shows how available your
:term:`IP devices <IP device>` and links have been over a period of time.
You can view the reports in the web interface, or subscribe to have them
e-mailed to you regularly.


Who can use it
==============

By default, only NAV administrators can use Business reports. Ask your NAV
administrator if you need access.


Available reports
=================

Device Availability
  Lists the IP devices that have been down during the period, based on
  ``boxDown`` alerts (see :doc:`/reference/alerttypes`). Devices that had no
  downtime are not listed.

Link Availability
  Lists the links (interfaces) that have been down during the period, based
  on ``linkDown`` alerts.

Each report is a table, sorted by availability with the least available
first:

.. list-table::
   :header-rows: 1
   :widths: 20 80
   :class: wrap-text

   * - Column
     - Content
   * - Subject
     - The device or link, linked to its page in NAV.
   * - Incidents
     - The number of times the device or link went down during the period.
       Click :guilabel:`Show` to list each incident with its start time,
       end time and total downtime. The total downtime is the length of
       the whole incident, which can be longer than the period if the
       incident started before the period or has not ended.
   * - Downtime
     - The total time the device or link was down during the period. Only
       downtime within the period is counted.
   * - Availability
     - The percentage of the period the device or link was up.

Incidents that have not ended yet are included. They count as downtime up
to the end of the period, or up to now in a report for the current month,
and are marked as not ended in the list of incidents.


Choosing a period
-----------------

In the web interface, reports cover one calendar month. Choose a month from
the list, which covers the current month and the twelve months before it,
and click :guilabel:`Fetch report`. A report for the current month covers
the time up until now.


Excluding maintenance
---------------------

If you tick :guilabel:`Exclude maintenance`, time that a device spent on
scheduled maintenance is subtracted from its downtime, so that planned
outages do not count against its availability. The maintenance periods are
listed together with the incidents.

This option only affects the Device Availability report. The Link
Availability report always includes all downtime.


E-mailed reports
================

You can subscribe to have a report sent to you by e-mail at the start of
every period. Each e-mail contains the report for the previous period.

To subscribe, go to the front page of Business reports, and under
:guilabel:`Subscribe to email reports`, choose:

* how often to send the report: daily, weekly or monthly,
* which report to send: device availability or link availability,
* which e-mail address to send it to, and
* whether to exclude maintenance.

Then click :guilabel:`Subscribe`.

If your account has e-mail addresses registered in *Alert Profiles*, you
choose one of them. If it has none, type in an address, and it is added to
your account. To send reports to an address that is not in the list, add
the address in *Alert Profiles* first.

Your subscriptions are listed under :guilabel:`Your subscriptions`. You
only see your own subscriptions, not those of other users. Click
:guilabel:`Unsubscribe` to remove one. If you remove one by mistake, click
:guilabel:`Undo` in the message that appears.


Related documentation
=====================

* :doc:`/reference/alerttypes` describes the ``boxDown`` and ``linkDown``
  alerts that the reports are based on.
