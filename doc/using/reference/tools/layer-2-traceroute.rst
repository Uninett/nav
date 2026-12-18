:diataxis: reference
:audience: user

==================
Layer 2 Traceroute
==================

.. index::
   single: Layer 2 Traceroute
   single: traceroute; layer 2

*Layer 2 Traceroute* is a web tool for anyone troubleshooting connectivity, or
looking for where a host is connected. It shows the likely path through your
switches from a host up to its router, or between two hosts, as NAV's best
guess from its topology data, not a trace of actual traffic. It is in the
toolbox, or at ``/l2trace/`` on your NAV server.


Where the path comes from
=========================

The tool builds the path from NAV's model of your VLAN topology, which the
:doc:`topology process </reference/backend-processes>` derives from data
collected from your :term:`IP devices <IP device>`. The path ends where that
model has a gap.

An IP device is traced from the VLAN of its management address. Any other
host is located through NAV's ARP and CAM logs, which map its IP address to a
MAC address and a switch port. Both logs must have a current entry for the
host, so a host that is disconnected, for example, cannot be traced.


Tracing a path
==============

Enter a host name or IP address in :guilabel:`From`, and click
:guilabel:`Trace`:

* With :guilabel:`From` only, the tool traces the path from the host up to
  the router of its VLAN.
* With :guilabel:`To` as well, it traces the path between the two hosts. If
  they are on the same VLAN, the path goes up to the device where their paths
  meet, and down again. Otherwise, the result shows the first host's path up
  towards its router, then an ``L3`` row, then the second host's path down
  from its router. The same happens if either path has a gap, and *Path not
  found* marks where the gap is.

Host names are resolved through DNS, and also match any IP device whose name
starts with them: ``sw1`` matches both ``sw1.example.org`` and
``sw10.example.org``. If a name matches more than one IP device, the tool
reports it as ambiguous. Enter a longer name or an IP address instead.


The result
==========

This result traces between two hosts on different VLANs, where the second
host's path has a gap:

.. image:: layer-2-traceroute-result.png
   :class: screenshot
   :width: 646px
   :alt: A trace listing the first host, its switch and its router, then an
         L3 row and a Path not found row, then the second host's switch and
         the second host.

Most rows are hops, starting with the first host. The columns are:

#
  The row number, counting from 0.

Level
  ``L2`` for each hop, routers included. A row with only ``L3`` separates the
  two hosts' paths where they are not joined within one VLAN.

Vlan
  The hop's VLAN, linked to its page in NAV.

IP
  The host's IP address or the IP device's management address, linked to
  *IP Device Info*.

Interface In
  The port where the path enters the device, linked to its page in NAV.

Sysname
  The name of the device or host, linked to *IP Device Info* for IP devices.

Interface Out
  The port where the path leaves the device towards the next hop, linked to
  its page in NAV.

*Path not found* means that NAV could not find the next hop: a host name
could not be resolved, a host is not in the ARP and CAM logs, the VLAN
topology has a gap, or the VLAN has no router in NAV.


Related documentation
=====================

* :doc:`/reference/backend-processes`, for NAV administrators: the topology
  process that builds the VLAN topology.
* :doc:`/howto/debugging-topology`, for NAV administrators finding out why a
  path is incomplete.
