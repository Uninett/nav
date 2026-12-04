:diataxis: reference
:audience: user

==================
Layer 2 Traceroute
==================

.. index::
   single: Layer 2 Traceroute
   single: traceroute; layer 2

*Layer 2 Traceroute* is a web tool that shows the path through your switches
from a host up to its router, or between two hosts. For each hop, it shows the
device and the ports the path enters and leaves it through.

The tool is found in the toolbox, or at ``/l2trace/`` on your NAV server. By
default, every logged-in user has access to it.


Where the path comes from
=========================

The tool does not send any traffic through the network. It builds the path
from NAV's model of your VLAN topology, which NAV's
:doc:`topology process </reference/backend-processes>` derives from data
collected from your :term:`IP devices <IP device>`. If that model is
incomplete, so is the path; see :doc:`/howto/debugging-topology`.

A host that is not an IP device in NAV is located through NAV's ARP and CAM
logs, which map its IP address to a MAC address, and the MAC address to a
switch port. NAV must therefore currently see the host as active in the
network. A host that NAV no longer sees, for example one that has been
disconnected, cannot be traced. An IP device is traced from the VLAN of its
management address.


Tracing a path
==============

Enter a host name or IP address in :guilabel:`From`, and click
:guilabel:`Trace`:

* With :guilabel:`From` only, the tool traces the path from the host up to
  the router of its VLAN.
* With :guilabel:`To` as well, the tool traces the path between the two
  hosts. If they are on the same VLAN, the path goes up to the switch where
  their paths meet, and down again. If not, it goes up to the router of the
  first host's VLAN, and down from the router of the second host's VLAN.
  The same happens if either host's path is incomplete.

Host names are resolved through DNS. A name also matches an IP device whose
name starts with it, so ``sw1`` matches ``sw1.example.org``, but also
``sw10.example.org``. If it matches more than one IP device, the tool reports
that the input was ambiguous. Enter a longer name or an IP address instead.


The result
==========

Each row is one hop, starting with the first host:

#
  The row number, counting from 0.

Level
  ``L2`` for a hop, including the routers. A row with only ``L3`` separates
  the path from the first host and the path to the second host, where they
  are not joined within one VLAN.

Vlan
  The VLAN the hop is on, linked to its page in NAV.

IP
  The IP address of the host, or the management address of the IP device,
  linked to *IP Device Info*.

Interface In
  The port on the device where the path comes in, linked to its page in NAV.

Sysname
  The name of the device or host, linked to its page in *IP Device Info* if
  it is an IP device.

Interface Out
  The port on the device where the path leaves, towards the next hop, linked
  to its page in NAV.

A row that says *Path not found* means that NAV could not find the next hop.
This happens when a host name cannot be resolved, when NAV cannot locate the
host in its ARP and CAM logs, when the VLAN topology has a gap, or when the
VLAN has no router in NAV.
