:diataxis: reference
:audience: user

======================
Unrecognized Neighbors
======================

.. index::
   single: Unrecognized Neighbors
   single: LLDP
   single: CDP

*Unrecognized Neighbors* is a web tool that lists the devices that your
:term:`IP devices <IP device>` see as neighbors through LLDP or CDP, but that
NAV does not know about. Use it to find devices that are missing from NAV, and
either add them or ignore them.

By default, only NAV administrators have access to the tool.


Where the list comes from
=========================

NAV regularly collects the LLDP and CDP neighbors of every port on your IP
devices. A neighbor that NAV cannot match to an IP device it already knows is
listed here. A neighbor disappears from the list when it is no longer seen,
or when NAV has polled it as a newly added IP device and recognizes it as the
neighbor.

Unrecognized neighbors that are not ignored are also shown in *IP Device
Info*, under the device's :guilabel:`Neighbors` tab and on the page of the
port they were seen on.


The list
========

Each row is one neighbor, seen on one port:

Remote ID
  The neighbor's identifier. For LLDP, this is its chassis ID, which is often
  a MAC address. For CDP, it is its IP address, if it reports one.

Remote Name
  For LLDP, the neighbor's system name. For CDP, its device ID, which is
  usually its host name. May be empty.

Seen on interface
  The port the neighbor was seen on, linked to its page in NAV.

Source
  The protocol the neighbor was seen through, ``lldp`` or ``cdp``.

First seen
  When NAV first saw the neighbor on this port.

Ignored since
  When the neighbor was ignored. Only shown when :guilabel:`Show ignored
  neighbors` is ticked.

Type in the :guilabel:`Filter` field to show only the matching rows.


Adding a neighbor to NAV
========================

Click the :guilabel:`+` icon next to a remote ID or name, to open the form for
adding an IP device in *Seed Database*, with that value filled in as the
device's address. Seed Database accepts an IP address or a host name that
resolves in DNS, so a MAC address will not work. If Seed Database says the
device already exists, NAV knows the device but could not match it to the
neighbor; see :doc:`/howto/debugging-topology`.

Adding devices requires access to Seed Database. See
:doc:`/intro/getting-started` for how to add an IP device.


Ignoring neighbors
==================

Some neighbors, such as servers or phones, are not meant to be monitored by
NAV. To hide them, tick the neighbors and click :guilabel:`Ignore selected`.
Ignored neighbors are hidden from this list and from *IP Device Info*.

To see them again, tick :guilabel:`Show ignored neighbors`. To stop ignoring
neighbors, tick them and click :guilabel:`Unignore selected`.

Ignoring applies to one row: a neighbor seen on several ports, or through
both protocols, must be ignored on each. If an ignored neighbor stops being
seen, its row is removed, and it comes back un-ignored if it is seen again.
