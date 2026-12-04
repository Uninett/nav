:diataxis: reference
:audience: user

======================
Unrecognized Neighbors
======================

.. index::
   single: Unrecognized Neighbors
   single: LLDP
   single: CDP

*Unrecognized Neighbors* is a web tool that lists the devices your
:term:`IP devices <IP device>` see as LLDP or CDP neighbors, but that NAV does
not know about. Use it to find devices missing from NAV, and add or ignore
them.


Where the list comes from
=========================

NAV regularly collects the LLDP and CDP neighbors of every port on your IP
devices, and lists those it cannot match to an IP device it knows. A neighbor
leaves the list when it is no longer seen, or when NAV recognizes it after it
has been added and polled as an IP device.

Neighbors that are not ignored are also shown in *IP Device Info*, under the
device's :guilabel:`Neighbors` tab and on the page of the port they were seen
on.


The list
========

Each row is one neighbor, seen on one port:

Remote ID
  For LLDP, the neighbor's chassis ID, often a MAC address. For CDP, its IP
  address, if it reports one.

Remote Name
  For LLDP, the neighbor's system name. For CDP, its device ID, usually its
  host name. May be empty.

Seen on interface
  The port the neighbor was seen on, linked to its page in NAV.

Source
  The protocol the neighbor was seen through, ``lldp`` or ``cdp``.

First seen
  When NAV first saw the neighbor on this port.

Ignored since
  When the neighbor was ignored. Only shown when :guilabel:`Show ignored
  neighbors` is ticked.

Type in the :guilabel:`Filter` field to show only matching rows.


Adding a neighbor to NAV
========================

Click the :guilabel:`+` icon next to a remote ID or name to open the *Seed
Database* form for adding an IP device, with that value as the address. This
requires access to Seed Database, which accepts an IP address or a host name
that resolves in DNS, but not a MAC address. If Seed Database says the device
already exists, NAV knows the device but could not match it to the neighbor;
see :doc:`/howto/debugging-topology`.


Ignoring neighbors
==================

To hide neighbors NAV should not monitor, such as servers or phones, tick them
and click :guilabel:`Ignore selected`. Ignored neighbors are hidden from this
list and from *IP Device Info*. To see them, tick :guilabel:`Show ignored
neighbors`; to stop ignoring them, tick them and click :guilabel:`Unignore
selected`.

Ignoring applies to one row: a neighbor seen on several ports, or through
both protocols, must be ignored on each. If an ignored neighbor stops being
seen, its row is removed, and it returns un-ignored if seen again.


Related documentation
=====================

* :doc:`/intro/getting-started` describes how to add an IP device to NAV.
* :doc:`/howto/debugging-topology` explains how to find out why NAV does not
  recognize a neighbor it should know about.
