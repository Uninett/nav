:diataxis: reference
:audience: user

=================
Ranked Statistics
=================

.. index::
   single: ranked statistics
   single: statistics; ranked
   single: statistics; sorted


Background
==========

This is a tool to view a defined subset of the statistics collected into
Graphite. NAV maintains traffic statistics for all “intersections” in the
network; i.e. all router and switch ports. Octet, packet and error counters are
collected, along with CPU and memory statistics (and more). NAV also gathers
statistics on servers, i.e. disk usage, memory, load etc. See :ref:`ranked
statistics config` for what is available.


Ranked Statistics page
======================

This is a small page with a dropdown of predefined statistics under "View",
a selectable timeframe in the dropdown "Timeframe", and "Rows", a widget for
choosing the number of rows.

There is also a checkbox "Use cache" that is turned on by default. Turn it off
to fetch live data with the caevaet that it might take much longer to get
results.

Statistics are sorted as per the type of statistic, for instance: selecting
"CPU Highest Average" without altering the number of rows, and hitting the
"Show statistics"-button, will show the load average of the five (the default)
registered netboxes with the highest load, highest first.

The statistics are shown as either a line chart or a pie chart. In addition
there is a table to the right with the actrual values per netbox.


.. _ranked statistics config:

Configuration
=============

The configuration file is located at ``/etc/sortedstats.conf``.

It can be used to configure more statistics views than the default, using the
same predefined sources.

Example:

.. code:: ini
        [Hourly CPU]
        view=cpu_routers_highestmax
        timeframe=hour
        rows=5

.. list-table:: Sources
   :header-rows: 1

* - Name
  - Source
* - CPU Highest Average
  - cpu_routers_highestmax
* - Highest uptime
  - uptime
* - Most errors on traffic in to interface
  - ifinerrors
* - Most errors on traffic out of interface
  - ifouterrors
* - Most traffic in to interface
  - ifinoctets
* - Most traffic out of interface
  - ifoutoctets
* - Prefix utilization
  - leastfreeaddresses


..
        See python/web/sortedstats for implementation



..
        Related documentation
        =====================

        * ...
