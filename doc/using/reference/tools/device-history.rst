:diataxis: reference
:audience: user

==============
Device History
==============

.. index::
   single: Device History
   single: module; deleting
   single: error event; registering
   single: inactive device

*Device History* is a web tool that shows the alert history of your devices,
such as when they went down, were restarted, or had modules replaced. You can
also add your own notes about problems with a device to its history, and
delete modules that have been permanently removed. It is meant for anyone
following up on how devices have behaved over time.

The tool is found in the toolbox, or at ``/devicehistory/`` on your NAV
server. It has three tabs: :ref:`devicehistory-history`,
:ref:`devicehistory-register-error` and :ref:`devicehistory-delete-module`.


.. _devicehistory-history:

Device History
==============

The :guilabel:`Device History` tab shows the alerts NAV has recorded for the
devices you select.

You can also go directly to the history of a single :term:`IP device`, room or
location from:

* *IP Device Info*
* the room and location pages
* the *Status* page
* the room and location status dashboard widgets
* the details of an alert

The details of an alert also link to the history of that alert type, for all
devices.

Search
------

The :guilabel:`Search` field finds the components whose history you can view.
Results are listed as you type, in one list per kind of component:

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - Component
     - Matched by
     - History shown
   * - Location
     - ID or alias
     - All IP devices in the location, and in the locations below it.
   * - Room
     - ID or alias
     - All IP devices in the room.
   * - IP Device
     - Sysname, or the serial number of the device or any of its parts
     - The IP device, including alerts about its modules and other parts.
   * - Device Group
     - ID
     - All IP devices in the device group.
   * - Module
     - Name or serial number
     - The IP device the :term:`module` is installed in. If NAV has seen the
       module in other IP devices before, the alerts about the module itself
       from that time are included too.
   * - Inactive Device
     - Serial number
     - The :term:`device` with that serial number, including the alerts from
       when it was installed in an IP device. An inactive device is one that
       NAV knows the serial number of, such as a removed module, but which is
       not currently part of any IP device.

:guilabel:`View ... history` shows the history of the selected components,
and :guilabel:`Select all` selects every component in a list.

Filters
-------

From date, To date
  The period to show, from the start of *From date* to the start of *To
  date*. An alert is shown if any part of it falls within the period. By
  default, *From date* is seven days ago and *To date* is tomorrow, so the
  period includes today.

Type
  The alerts to show: All alerts of one event type (e.g. *All
  moduleState*), or a single alert type (e.g. *moduleDown*). See
  :doc:`/reference/alerttypes`.

Group by
  *Location*, *Room*, *Netbox*, *Device serial* or *Date*. The default is
  *Netbox*. The history of an inactive device is grouped by *Device serial* at
  first.

The filters are also shown above the results, where :guilabel:`Filter`
updates the results, and :guilabel:`New search` returns to the search.

Results
-------

This example shows the history of one IP device for the last week, grouped
by *Netbox*:

.. image:: device-history-results.png
   :class: screenshot
   :width: 991px
   :alt: The Device History results page, with the filters above a table for
         sw1.example.org. The table lists a registered deviceError, an
         unresolved moduleDown with the module's serial number, a
         deviceSwUpgrade, and a resolved boxDown with both its down and up
         messages.

The results have one table per group, with these columns:

Netbox
  The IP device the alert concerns, linked to *IP Device Info*.

Serial
  The serial number of the part the alert concerns, such as a module or power
  supply, if any.

Start time, End time
  When the alert started and ended. *Unresolved* means that it has not ended
  yet, and *None* that the alert has no duration, such as a restart.

Event type, Alert type
  The event type and alert type of the alert. See :doc:`/reference/alerttypes`.

Message
  The short alert message, linked to the alert's *Event details* page. Hover
  over the envelope icon to see the full message.


.. _devicehistory-register-error:

Register Error Event
====================

The :guilabel:`Register Error Event` tab adds a note about a problem to the
history of IP devices or modules, for future reference. Use it for problems
that NAV cannot detect by itself, such as a recurring malfunction, so that
whoever sees the problem next can find out that it has happened before.

Error comment
  A description of the error. The error is registered with the current time,
  so if it happened at another time, say so in the comment. If the comment is
  empty, NAV lists the selected components and asks you to
  :guilabel:`Confirm`. You can still add a comment before you confirm.

Search
  Finds components as on the :ref:`devicehistory-history` tab. Errors can only
  be registered on IP devices and modules. Inactive devices are also listed,
  but are ignored if selected. :guilabel:`Add ... error event` registers the
  error on the selected components.

Each registered error becomes a ``deviceError`` alert. Its message names the
user who registered it, and its full message includes the comment. Like other
alerts, it is shown in Device History, and users can subscribe to it in their
alert profiles.


.. _devicehistory-delete-module:

Delete Module
=============

NAV cannot tell a module that is temporarily down from one that has been
permanently removed from its chassis or stack, so a removed module is
reported as down until you delete it.

The :guilabel:`Delete Module` tab lists all modules that are currently down,
with their IP device (*Sysname*), *Name*, *Description*, *Down since* and
*Downtime*. :guilabel:`Remove modules` deletes the selected modules, after
asking for confirmation. Deleting a module:

* removes the module from its IP device in NAV. This cannot be undone.
* resolves its ``moduleDown`` alert.
* adds a ``deviceDeletedModule`` alert to the history of its IP device.
* keeps the module as an inactive device in NAV's history. Its alerts are
  still shown in the history of the IP device it was in. If the module has a
  serial number, you can also search for it as an inactive device.

If the module is put back into an IP device, NAV adds it as a new module the
next time it collects the device's inventory. If it has a serial number, NAV
recognizes it as the same device and adds a ``deviceNewModule`` alert.
Searching for the module then shows its earlier history too.

Modules can also be deleted from the *Status* page.


Related documentation
=====================

* :doc:`/reference/alerttypes` lists the event and alert types shown in
  Device History.
