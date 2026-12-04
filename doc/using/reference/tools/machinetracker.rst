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
hosts have been active in your network. Use it to find which IP addresses a
MAC address has used, which switch port a host is connected to, which hosts
have been seen on a port, or which addresses in a subnet are free.

By default, every logged-in user has access to the tool.


Where the data comes from
=========================

Machine Tracker searches three logs that NAV builds up over time:

ARP log
  Which MAC address each IP address (IPv4 or IPv6) has been mapped to. NAV
  collects it from the ARP and IPv6 neighbor caches of your routers, every 30
  minutes by default.

CAM log
  Which switch port each MAC address has been seen on. NAV collects it from
  the forwarding tables of your switches, every 15 minutes by default. NAV
  only logs MAC addresses on ports that lead to end hosts. A port where NAV
  sees another :term:`IP device` that it monitors is a *link port*, and is
  left out, so a host is found on the port it is connected to, not on every
  switch between it and the router.

NetBIOS log
  The NetBIOS names of hosts, found by scanning the IPv4 addresses that are
  currently in the ARP log, every 15 minutes by default. Only collected if
  your NAV administrator has set it up.

Each record has a start time, when NAV first saw it, and an end time, when NAV
noticed that it was gone. A record that is still current shows *Still active*
as its end time. An ARP record also ends if its router has been down for a
while, and ARP and CAM records end if their device is removed from NAV. NAV
keeps ARP and CAM records indefinitely, unless your NAV administrator deletes
old ones (see :doc:`/faq/faq`).

How the records are created and closed is explained in
:doc:`/using/explanation/ip-and-mac-logging`.


Interpreting the times
----------------------

The times are when NAV *noticed* a change, not when the host was actually
active. Routers and switches keep entries for some time after the host was
last heard from, and NAV only checks them at intervals:

* An ARP record can end hours after the host was last active. Cisco routers
  keep ARP entries for 4 hours by default, so their records usually end 4 to
  4.5 hours after the host was last active. Other routers, and IPv6 neighbor
  caches, often use much shorter timeouts.
* A CAM record usually ends 5 to 20 minutes after the host was last active,
  since switches typically forget a MAC address after about 5 minutes.
* A start time can be up to one collection interval after the host became
  active.

The exact timeouts depend on the configuration of your routers and switches.

A CAM record that has ended can become *Still active* again, if the MAC
address shows up on the same port within the next two collections. The short
gap is then not recorded.

A red exclamation mark next to *Still active* means that NAV has not tried to
collect from the router or switch the record came from for longer than its
collection interval, for instance because collection has stopped. Hover over
the icon to see the device and how long ago NAV last collected from it. Failed
collection attempts do not show the icon, so a record from a device that NAV
cannot reach may be outdated without it.


Common search options
=====================

:guilabel:`Days`
  How many days back to search, counted from midnight today. The default is
  7. A record is included if it was still active at any time in that period.

:guilabel:`Only active`
  Shows only records that are still active. Spelled :guilabel:`Only Active`
  on the IP Search tab.

:guilabel:`Dns`
  Adds a column with the host name of each IP address, looked up in DNS when
  you search. The name is today's, and may not be the one the address had at
  the time of the record.

:guilabel:`Vendor`
  Adds a column with the vendor of each MAC address, based on the first half
  of the address (the OUI).

Not every tab has every option. Click :guilabel:`Help` on each tab for what
you can enter in its search field.

Links in the results lead to new searches: an IP address to an IP search, a
MAC address to a MAC search, and a switch or port to a switch search. The
icons next to them, and the names in the uplink and interface tables of a MAC
search, open the device or port in *IP Device Info*.


IP Search
=========

Lists which MAC addresses an IP address or range of addresses has been mapped
to, from the ARP log. You can enter:

* a single address, such as ``10.0.0.1`` or ``2001:db8::1``
* a range, such as ``10.0.0.0-10.0.1.255``, ``10.0.0.0-255`` or
  ``2001:db8::aaa-fff``
* a subnet, such as ``10.0.0.0/24``
* an address followed by ``/``, such as ``10.0.0.0/``, to search the
  smallest prefix NAV knows that contains the address. If NAV knows no
  such prefix, a /24 is used.

:guilabel:`Active`, :guilabel:`Inactive` and :guilabel:`Both` choose whether
to list the addresses that have been in use in the period, the addresses that
have not, or both. :guilabel:`Inactive` lists the addresses NAV has not seen in use in the
period, which are likely to be free. Inactive addresses are not listed if the
range is larger than a /20 (4096 addresses).

Besides the common options, you can add these columns:

:guilabel:`Netbios`
  The host's NetBIOS name, if any.

:guilabel:`Source`
  The router the record was collected from.

The :guilabel:`Active IPs` column of the prefix report, and
:guilabel:`View active addresses` in the subnet matrix, open an IP search for
the prefix with :guilabel:`Only Active` ticked.


MAC Search
==========

Shows where a MAC address has been seen. You can enter a whole address, or
the start of one, at least 6 hex digits long, to search for all addresses that
begin with it: ``00aabbcc`` finds everything from ``00:aa:bb:cc:00:00`` to
``00:aa:bb:cc:ff:ff``. Separators (``:``, ``-`` or ``.``) are optional.

The results are shown in up to four tables:

Uplink search results
  :term:`IP devices <IP device>` in NAV that have the MAC address, and their
  uplinks.

Interface search results
  Interfaces in NAV that have the MAC address as their own physical address.

MAC Search results
  The switch, module and interface the address has been seen on, from the
  CAM log.

IP search results
  The IP addresses the MAC address has been mapped to, from the ARP log.

The CAM results are history, while the interface they link to in *IP Device
Info* shows what is on the interface now. The two may only have the
interface in common.

Besides the common options, you can add the hosts' :guilabel:`Netbios` names
to the IP search results.


Switch Search
=============

Lists the MAC addresses that have been seen on a switch, from the CAM log.

:guilabel:`Switch`
  The start of the switch's name, which is not case sensitive.
  ``blapp-sw`` finds both ``blapp-sw.example.org`` and
  ``blapp-sw2.example.org``.

:guilabel:`Module`
  Optional. Only show results from this module.

:guilabel:`Port`
  Optional. Only show results from this interface. Enter its name exactly as
  NAV shows it, such as ``Gi1/0/1``. This is case sensitive.

Leave :guilabel:`Module` and :guilabel:`Port` empty to list every port on the
switch. Click a MAC address in the results to see the IP addresses it has
used.

You can also reach the switch search from a switch port's page in *IP Device
Info*, with :guilabel:`Track MAC behind port`, and from the interfaces in the
switch port reports.


Netbios Search
==============

Searches the NetBIOS log by NetBIOS name, or by the start of an IP or MAC
address. The name may be any part of the NetBIOS name, and is not case
sensitive. A MAC address must be written with colons, such as ``00:aa:bb``.

Each result shows the host's IP address, NetBIOS name, MAC address, the
server and user names it reported, if any, and the record's start and end
times. Only hosts that answer NetBIOS queries are found, which mostly means
Windows machines, and only on IPv4.


Related pages
=============

* :doc:`/using/explanation/ip-and-mac-logging`, for how the ARP and CAM logs
  are built.
* :doc:`/reference/ipdevpoll`, for the options that control data collection,
  such as logging MAC addresses behind devices that NAV has no management
  profile for.
