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
Together, they let :doc:`/using/reference/tools/machinetracker` trace an IP
address to the switch port a host is connected to, at any time in the past.

Both logs are built by :doc:`/reference/ipdevpoll`, and stored in the
database for as long as you keep them. NAV never deletes them on its own. See
:doc:`/faq/faq` for how to delete old records, which privacy laws may require.


Records with a start and an end
===============================

Routers and switches only know the current state: which addresses are in
their caches right now. NAV turns these snapshots into a history by storing
each mapping as a record with a start time and an end time.

Every time NAV collects from a device, it compares the mappings the device
reports with the records that are still *open* for that device:

* A mapping that has no open record gets a new record, with the current time
  as its start time. Its end time is set to *infinity*, which marks it as
  open. Machine Tracker shows such records as *Still active*.
* A mapping that already has an open record is left alone.
* An open record whose mapping the device no longer reports is *closed*, by
  setting its end time to the current time.

A record therefore covers one continuous period in which NAV saw the same
mapping on the same device. A host that comes and goes gets a new record each
time it comes back.

Because NAV only looks at intervals, and the devices keep entries for a while
after the host has gone quiet, the times are approximate. The start time can
be up to one collection interval late. The end time is late by the device's
cache timeout plus up to one collection interval.


The ARP log
===========

The ARP log is collected by the ``ip2mac`` job, every 30 minutes by default,
from :term:`IP devices <IP device>` in the *GW* and *GSW* categories. NAV
reads their IPv4 ARP cache and IPv6 neighbor cache through SNMP, from these
MIB tables:

* ``ipNetToPhysicalTable`` and ``ipNetToMediaTable`` from IP-MIB (RFC 4293),
  which are both read and combined. The former covers both IPv4 and IPv6,
  the latter only IPv4.
* ``ipv6NetToMediaTable`` from IPV6-MIB (RFC 2465), which RFC 4293 replaced
  but some vendors still use, if IP-MIB gave no IPv6 addresses.
* ``cInetNetToMediaTable`` from CISCO-IETF-IP-MIB, Cisco's version of a draft
  of the revised IP-MIB, if there are still no IPv6 addresses.

Palo Alto firewalls with an HTTP API management profile whose service is
*Palo Alto ARP* are read through their API instead, whatever their category
(see :doc:`/reference/management-profiles`).

Each ARP record stores the router it came from, the IP address, the MAC
address and the prefix the address belongs to.

If a router cannot be reached, NAV cannot tell whether its mappings are still
there. The :program:`dbclean` job therefore closes the open ARP records of
routers that NAV has considered down for more than 30 minutes (see
:doc:`/reference/backend-processes`). Open ARP records are also closed when
their router, or their prefix, is deleted from NAV.

Cisco routers keep ARP entries for 4 hours after the last packet from a host
by default, so with the default interval, their ARP records usually end 4 to
4.5 hours after the host was last active. Other routers, and IPv6 neighbor
caches, often use much shorter timeouts.


The CAM log
===========

The CAM log is collected by the ``topo`` job, every 15 minutes by default,
from the forwarding tables of switches, through Q-BRIDGE-MIB or BRIDGE-MIB.

NAV uses the same forwarding tables to detect the network topology. A port
where NAV sees the MAC address of another IP device it monitors is a *link
port*, and NAV does not log CAM records for it. Only *access ports* are logged. This way, a host is found on the port
it is connected to, and not on every port between it and its router.

A side effect is that hosts behind a device that NAV knows about, but has no
management profile for and so cannot poll, are not logged at all. The ``log_unmanaged_neighbor_macs`` option in
:doc:`/reference/ipdevpoll` makes NAV log them on the port that leads to that
device.

CAM records are closed like ARP records, with one difference. A closed CAM
record is reopened, instead of a new one being created, if the same MAC
address appears on the same port again within the next two collections. Short
gaps in a host's activity therefore do not split its record.

Unlike ARP records, the open CAM records of a switch that cannot be reached
stay open until NAV can poll it again. CAM records are closed when their
switch is deleted from NAV.

Switches typically forget a MAC address about 5 minutes after the last frame
from it. With the default interval, a CAM record usually ends 5 to 20 minutes
after the host was last active.


IPv4 and IPv6
=============

The ARP log treats IPv4 and IPv6 addresses the same way. A host often has
several IPv6 addresses, for instance when it uses temporary addresses for
privacy, and each of them gets its own records. Since the MAC address stays
the same, a MAC search in Machine Tracker shows all the addresses a host has
used.
