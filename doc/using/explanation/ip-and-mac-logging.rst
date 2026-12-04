:diataxis: explanation
:audience: operator

================================
About IP and MAC address logging
================================

.. index::
   single: ARP; log
   single: CAM; log
   single: IPv6; neighbor cache

NAV keeps a history of which hosts have been active in your network, and
where. Two logs make this possible: the *ARP log*, which maps IP addresses to
MAC addresses, and the *CAM log*, which maps MAC addresses to switch ports.
Together, they let :doc:`/using/reference/tools/machine-tracker` trace an IP
address to the switch port a host is connected to, at any time in the past.

This page explains why the logs work the way they do, and what that means for
the results you see. Which jobs, devices and MIBs the logs are collected from
is described in :ref:`ipdevpoll-arp-cam`.


Why two logs?
=============

No single device knows both where a host is and which address it uses. A
router knows which MAC address is behind each IP address on its subnets, from
its ARP cache, but not which switch port the host is connected to. A switch
knows which MAC addresses it has seen on each port, from its forwarding table,
but not which IP addresses they use. NAV collects both, and joins them on the
MAC address.

Neither does any device keep a history. Routers and switches only know the
current state: which addresses are in their caches right now. The history has
to be built by NAV.


From snapshots to history
=========================

NAV turns the snapshots it collects into a history by storing each mapping as
a record with a start time and an end time. Every time NAV collects from a
device, it compares the mappings the device reports with the records that are
still *open* for that device:

* A mapping that has no open record gets a new record, with the current time
  as its start time. Its end time is set to *infinity*, which marks it as
  open. Machine Tracker shows such records as *Still active*.
* A mapping that already has an open record is left alone.
* An open record whose mapping the device no longer reports is *closed*, by
  setting its end time to the current time.

A record therefore covers one continuous period in which NAV saw the same
mapping on the same device. Storing periods instead of every observation
keeps the logs small, while still answering questions about the past, such as
which host used an address on a given day.

NAV never deletes the records on its own. How long to keep them is a decision
for each site, and privacy laws may require deleting old records. See
:doc:`/faq/faq` for how to do it.


Why the times are approximate
=============================

NAV only sees what the devices report each time it collects, and the devices
keep entries for a while after a host has gone quiet. The times in the logs
are therefore when NAV *noticed* a change, not when it happened:

* The start time can be up to one collection interval late.
* The end time is late by the device's cache timeout, plus up to one
  collection interval.

The cache timeouts differ a lot. Cisco routers keep ARP entries for 4 hours
after the last packet from a host by default, so with the default collection
interval, their ARP records usually end 4 to 4.5 hours after the host was last
active. Other routers, and IPv6 neighbor caches, often use much shorter
timeouts. Switches typically forget a MAC address about 5 minutes after the
last frame from it, so a CAM record usually ends 5 to 20 minutes after the
host was last active.

In practice, this means that the CAM log is the better answer to *when* a
host was last active, while the ARP log is the better answer to *which*
address it used.


Why hosts are found on only one port
====================================

A switch sees the MAC address of a host not only on the port the host is
connected to, but also on every uplink between that switch and the host. If
NAV logged all of them, a search for a host would list a port on every switch
along the path.

NAV uses the same forwarding tables to detect the network topology. A port
where NAV sees the MAC address of another IP device it monitors is a *link
port*, which leads to another part of the network, and NAV does not log CAM
records for it. Only *access ports* are logged, so a host is found on the
port it is connected to.

The cost is that hosts behind a device NAV cannot see into are not logged at
all. If a port leads to a device that NAV knows about, but has no management
profile for and so cannot poll, the port counts as a link port, and NAV has
no other port to log the hosts behind it on. NAV can be configured to log
them on that port instead, but does not by default.


Why short gaps don't split CAM records
======================================

Switches forget a MAC address only minutes after the host goes quiet. A host
that is idle for a little while, such as a printer or a sleeping laptop, would
otherwise get a new CAM record every time it woke up, and its history would
be split into many short pieces.

To avoid this, a closed CAM record is given a grace period. If the same MAC
address is seen on the same port again within the next two collections, the
old record is reopened instead of a new one being created. The ARP log has no
such grace period.


When a device cannot be reached
===============================

If a device cannot be reached, NAV cannot tell whether its mappings are still
there. The two logs handle this differently:

* The open ARP records of a router that has been down for more than 30
  minutes are closed. Otherwise, the hosts behind a router that is gone would
  show as *Still active* for as long as it is gone.
* The open CAM records of a switch that cannot be reached stay open until NAV
  can poll it again. Machine Tracker may then show a host as *Still active* on
  a port it has since left.

Either way, the records of an unreachable device only describe what NAV last
saw. Machine Tracker marks records from devices that NAV has not collected
from for a while, but not records from devices that NAV tries and fails to
reach.


IPv4 and IPv6
=============

The ARP log treats IPv4 and IPv6 addresses the same way. A host often has
several IPv6 addresses, for instance when it uses temporary addresses for
privacy, and each of them gets its own records. Since the MAC address stays
the same, a MAC search in Machine Tracker shows all the addresses a host has
used.
