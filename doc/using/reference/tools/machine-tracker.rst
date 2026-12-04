:diataxis: reference
:audience: user

===============
Machine Tracker
===============

.. index::
   single: Machine Tracker
   single: ARP
   single: CAM
   single: NetBIOS

*Machine Tracker* is a web tool that searches NAV's logs of where and when
hosts have been active in your network. Network and helpdesk staff use it to
find which IP addresses a MAC address has used, which switch port a host is
connected to, which hosts have been seen on a port, or which addresses in a
subnet are free.

The tool is found in the toolbox, or at ``/machinetracker/`` on your NAV
server.


Concepts
========

Machine Tracker searches three logs that NAV builds up over time:

ARP log
  Which MAC address each IP address (IPv4 or IPv6) has been mapped to,
  collected from your routers.

CAM log
  Which switch port each MAC address has been seen on, collected from your
  switches. Only ports that lead to end hosts are logged, not ports that lead
  to another :term:`IP device` that NAV monitors.

NetBIOS log
  The NetBIOS names of hosts on IPv4. Only collected if the :program:`nbtscan`
  program is installed on the NAV server.

Each record has a start time and an end time. A record that is still current
shows *Still active* as its end time. The times are when NAV *noticed* a
change, not when it happened. An ARP record can end hours after the host was
last active, and a CAM record some minutes after. Why is explained in
:doc:`/using/explanation/ip-and-mac-logging`.


Search options
==============

Each tab holds a search form, with its own search field described below. When
you submit it, the matches are listed below the form. Each form also has some
of these options:

.. list-table::
   :header-rows: 1
   :stub-columns: 1

   * - Option
     - IP Search
     - MAC Search
     - Switch Search
     - Netbios Search
   * - Days
     - yes
     - yes
     - yes
     - yes
   * - Only active
     - yes
     - yes
     - yes
     -
   * - Dns
     - yes
     - yes
     -
     - yes
   * - Vendor
     - yes
     - yes
     - yes
     - yes
   * - Netbios
     - yes
     - yes
     -
     -
   * - Source
     - yes
     -
     -
     -

:guilabel:`Days`
  How many days back to search, counted from midnight today. The default is
  7. A record is included if it was still active at any time in that period.
  How far back you can search depends on how long your site keeps the logs,
  as explained in :doc:`/using/explanation/ip-and-mac-logging`.

:guilabel:`Only active`
  Shows only records that are still active.

:guilabel:`Dns`
  Adds a column with the host name of each IP address, looked up in DNS when
  you search. The name is today's, and may not be the one the address had at
  the time of the record.

:guilabel:`Vendor`
  Adds a column with the vendor of each MAC address, based on the first half
  of the address (the OUI).

:guilabel:`Netbios`
  Adds a column with the host's NetBIOS name, if any.

:guilabel:`Source`
  Adds a column with the router the record was collected from.

Click :guilabel:`Help` on each tab for what you can enter in its search field.

Addresses, switches and ports in the results link to new searches. The icons
next to them open the address, device or port in *IP Device Info*.

An address that two routers both have in their ARP caches, such as on a pair
of redundant routers sharing a subnet, is listed once for each router.

A pink row means that NAV has not tried to collect from the record's router
or switch for longer than its collection interval. A *Still active* record
also gets a red exclamation mark; hover over it to see when NAV last
collected. Failed collection attempts do not mark the row, so a record from
an unreachable device may be outdated without warning.


.. _machine-tracker-ip-search:

IP Search
=========

The :guilabel:`IP Search` tab searches the ARP log for the MAC addresses that
an IP address, or a range of addresses, has been mapped to. You can enter:

* a single address, such as ``10.0.0.1`` or ``2001:db8::1``
* a range, such as ``10.0.0.0-10.0.1.255``, ``10.0.0.0-255`` or
  ``2001:db8::aaa-fff``
* a subnet, such as ``10.0.0.0/24``
* an address followed by ``/``, such as ``10.0.0.0/``, to search the
  smallest prefix NAV knows that contains the address. If NAV knows no
  such prefix, a /24 is used, for IPv6 addresses too.

:guilabel:`Active`, :guilabel:`Inactive` and :guilabel:`Both` choose
whether to list the addresses seen in use in the period, those not seen
(which are likely to be free), or both. Inactive addresses are silently left
out if the range is larger than a /20 (4096 addresses).

You can also go directly to an IP search for a prefix that lists only the
active addresses: from the :guilabel:`Active IPs` column of the *Prefixes*
report, and from :guilabel:`View active addresses` in the *Subnet Matrix*.
The search form that opens shows :guilabel:`Days` as ``-1``, which means
*only active*, with the :guilabel:`Only Active` box unticked.


.. _machine-tracker-mac-search:

MAC Search
==========

The :guilabel:`MAC Search` tab searches for where a MAC address has been seen.
You can enter a whole address, or the first part of one. A partial address must
be at least 6 hex digits long, and finds all addresses that begin with it:
``00aabbcc`` finds everything from ``00:aa:bb:cc:00:00`` to
``00:aa:bb:cc:ff:ff``. Separators (``:``, ``-`` or ``.``) are optional.

The results are shown in up to four tables:

Uplink search results
  :term:`IP devices <IP device>` in NAV that have the MAC address, and their
  uplinks.

Interface search results
  Interfaces in NAV that have the MAC address as their own physical address.

MAC Search results
  The switch and interface the address has been seen on, from the CAM log.

IP search results
  The IP addresses the MAC address has been mapped to, from the ARP log.

The CAM results are history; the interface page they link to in *IP Device
Info* shows what is on the port now.


.. _machine-tracker-switch-search:

Switch Search
=============

The :guilabel:`Switch Search` tab searches the CAM log for the MAC addresses
that have been seen on a switch.

:guilabel:`Switch`
  The start of the switch's name, which is not case sensitive.
  ``blapp-sw`` finds both ``blapp-sw.example.org`` and
  ``blapp-sw2.example.org``.

:guilabel:`Port`
  Optional. Only show results from this interface. Enter its name exactly as
  NAV shows it, such as ``Gi1/0/1``. This is case sensitive.

Leave the :guilabel:`Module` field empty. NAV no longer records modules, so
it only matches records from very old versions of NAV.

You can also go directly to a switch search from a switch port's page in *IP
Device Info*, with :guilabel:`Track MAC behind port`, and from the interfaces
in the *Switch ports* report.


.. _machine-tracker-netbios-search:

Netbios Search
==============

The :guilabel:`Netbios Search` tab searches the NetBIOS log by NetBIOS name,
or by the start of an IP or MAC address. The name may be any part of the
NetBIOS name, and is not case sensitive. An address only has to start with
what you enter, so ``10.0.0.1`` also finds ``10.0.0.12``. A MAC address must
be written with colons, such as ``00:aa:bb``.

Each result shows the host's IP address, NetBIOS name and MAC address, and the
record's start and end times. It also shows the server and user names that the
host reported, if any. Only hosts that answer NetBIOS queries are found, which
mostly means Windows machines, and only on IPv4.


Related documentation
=====================

* :doc:`/using/explanation/ip-and-mac-logging` explains how the ARP and CAM
  logs are built, and why their times are approximate.
* :ref:`ipdevpoll-arp-cam` describes how often, and from which devices, the
  logs are collected.
