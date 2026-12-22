:diataxis: reference
:audience: operator

=========
ipdevpoll
=========

ipdevpoll is the main SNMP collection engine of NAV. Its work is divided into
jobs, which runs a series of collection plugins for each IP device at set
intervals. These jobs are fully user-configurable.

Usage
=====

.. program-output:: ipdevpolld --help

Manually running a job for a given netbox
-----------------------------------------

Unscheduled runs of jobs can be run against any NAV-monitored device from the
command line. To run the ``inventory`` job for the switch
``some-sw.example.org``, type::

  ipdevpolld -J inventory -n some-sw

The ``-n`` argument can be given as a prefix of a device's sysname, or as an
IP address (the device still needs to be registered in NAV).


Configuring ipdevpoll
=====================

ipdevpoll is configured in :file:`ipdevpoll.conf`. This is an "ini"-style
configuration file with multiple sections.

Section [ipdevpoll]
-------------------

``logfile``
  Where to put log messages.  If this starts with ``/`` or ``.`` it will be
  interpreted literally.  Otherwise, the file will be created in the NAV log
  directory.

``max_concurrent_jobs``
  The maximum number of concurrent jobs within a single ipdevpoll process. It
  may be necessary to adjust this if you keep running out of available file
  descriptors

Section [snmp]
--------------

This section is used to change the SNMP polling parameters from their
defaults.

``timeout``
  The initial timeout value for a request, given as a number of seconds. All
  requests will be retried up to three times, with an exponential increase in
  the timeout value. The default is *1.5* seconds.

``max-repetitions``
  How many values to ask for in each SNMP `GETBULK` request, 10 being the
  default.


Section [plugins]
-----------------

Used to list all the plugins to load into an ipdevpoll process, and assign
them short aliases.  Plugins are loaded from the built-in
:py:mod:`nav.ipdevpoll.plugins` package unless a fully qualified class name is
supplied as a value.  To load your homebrew plugin class :py:class:`Foo` from
the :py:mod:`homebrew.foo` module, add::

  foo = homebrew.foo.Foo

To load the built-in :py:mod:`snmpcheck` plugin from the
:py:mod:`nav.ipdevpoll.plugins` package, all that is needed is::

  snmpcheck=

Section [prefix]
----------------

``ignored``
  A list of IPv4 and/or IPv6 prefixes that should never be inserted into the
  database, even if they are collected from a device's interfaces.

``vlan_pattern``
  A regular expression used to extract VLANs from interface names.
  The expression must contain a named group called ``vlan`` that captures
  the VLAN id (integers only).
  Matching is case-insensitive. Setting this value replaces the default value,
  it does not add to it. To add support for more interface types,
  copy the default value and extend it.
  The pattern must match at the start of the interface name, but need not
  match all of it. Setting it to an empty value disables VLAN extraction
  from interface names, and so does an invalid pattern (which also logs an
  error).
  The default value is::

    (Vl(an)?|irb\.|reth\d+\.|bond\d+\.)(?P<vlan>\d+)

  Example of custom value that extends the default value to support
  Aggregated Ethernet (``ae``) Juniper interfaces, while ignoring ``.0``
  subinterfaces::

    (Vl(an)?|irb\.|reth\d+\.|bond\d+\.|ae\d+\.)(?P<vlan>[1-9]\d*)

Section [netbox_filters]
------------------------

``groups_included``
  Allows you to specify the devices that WILL be handled by this instance of
  ipdevpoll using a space separated list of group ids.

``groups_excluded``
  Allows you to specify the devices that WON'T be handled by this instance of
  ipdevpoll using a space separated list of group ids.

Section [cam]
-------------

``log_unmanaged_neighbor_macs``
  When set to ``yes``, switch ports whose only detected neighbor is an
  unmanaged device (i.e. a device with no management profiles) will be treated
  as *hybrid* ports: their CAM records are logged for Machine Tracker, and
  adjacency candidates are still created for topology discovery.

  The default value is ``no``.  See `GitHub issue #14
  <https://github.com/Uninett/nav/issues/14>`_ for background on why this is
  off by default.  The default may change to ``yes`` in a future release once
  the feature has been validated in production environments.

.. _ipdevpoll-access-sessions:

Section [access_sessions]
-------------------------

ipdevpoll collects the client authentication sessions (802.1X, MAB and web
authentication) active on switch ports, including any VLANs the clients were
dynamically assigned.  Currently, this is only supported on Cisco switches.
Some of them don't report which authentication method was used, in which case
it is shown as unknown. The sessions are shown on the port details page in IP
Device Info.

The sessions are collected by the ``cisco_access_sessions`` plugin, which runs
in its own job.  The example :file:`ipdevpoll.conf` defines it as:

.. literalinclude:: ../../python/nav/etc/ipdevpoll.conf
   :language: ini
   :start-at: [job_access_sessions]
   :end-before: [job_statuscheck]

To collect sessions more or less often, change the job's ``interval``.  Keep
the plugin out of other jobs: if a plugin fails, its job saves none of the
data it collected.  By default, sessions are recorded anonymously.

Sessions are identified across polls by a hash keyed with the ``SECRET_KEY``
setting in :file:`nav.conf`, so that the switches' own session identifiers
never need to be stored.  These identifiers may also appear in RADIUS logs,
and the hash can't be matched against them without knowing the key.  This
protection only holds if you have changed ``SECRET_KEY`` from its default
value.  Changing the key makes every session look new on the next poll.

``collect_client_identity``
  When set to ``yes``, the client's MAC address and authenticated user name
  are also collected for each session.  This is personally identifiable
  information, so make sure your organization is allowed to track it before
  enabling this option. In the web interface, only administrators can see it.

  The default value is ``no``.  Changing it back to ``no`` clears any
  collected MAC addresses and user names as each switch is polled.

Section [linkstate]
-------------------

``filter``
  Selects a filter for generating ``linkState`` alerts when link state changes
  are detected on interfaces. The default value is ``topology``, indicating
  that alerts should only be generated for interfaces that have been detected
  as an uplink or downlink.

  The value ``any`` will generate alerts for all link state changes, but
  **this is not recommended** for performance reasons.


Job sections
------------

Any section whose name starts with the ``job_`` prefix defines a new job
configuration. The following settings can be configured for jobs:

``interval``
  How often the job should be scheduled for each device. Values can be given a
  unit suffix of ``s``, ``m`` or ``h`` to indicate seconds, minutes or hours.

``plugins``
  A sequence of plugins to run in this job. Given as a space-separated list of
  names as configured in the global ``[plugins]`` section.

``intensity``
  An internal per-process limit on how many concurrent jobs of this type can
  run at any given time.


.. _ipdevpoll-arp-cam:

ARP and CAM logging
===================

.. index::
   single: ARP; collection
   single: CAM; collection

The ARP and CAM logs searched by Machine Tracker are collected by two of the
default jobs. Why the logs work the way they do is explained in
:doc:`/using/explanation/ip-and-mac-logging`.

ARP log
-------

:Job: ``ip2mac``, every 30 minutes by default
:Plugins: ``paloaltoarp``, ``arp``
:Devices: :term:`IP devices <IP device>` in the *GW* and *GSW* categories,
  and Palo Alto firewalls in any category

The ``arp`` plugin reads the IPv4 ARP cache and IPv6 neighbor cache through
SNMP, from these MIB tables:

* ``ipNetToPhysicalTable`` and ``ipNetToMediaTable`` from IP-MIB (RFC 4293),
  which are both read and combined. The former covers both IPv4 and IPv6,
  the latter only IPv4.
* ``ipv6NetToMediaTable`` from IPV6-MIB (RFC 2465), if IP-MIB gave no IPv6
  addresses.
* ``cInetNetToMediaTable`` from CISCO-IETF-IP-MIB, if there are still no IPv6
  addresses.

The ``paloaltoarp`` plugin reads the ARP table of Palo Alto firewalls through
their API instead. It is used for devices with an HTTP API management profile
whose service is *Palo Alto ARP* (see :doc:`/reference/management-profiles`).

Each ARP record stores the router, IP address, MAC address and prefix.

Open ARP records are closed when:

* the router no longer reports the mapping,
* the router has been down for more than 30 minutes, by :program:`navclean`
  in the ``dbclean`` cron job (see :doc:`/reference/backend-processes`), or
* the router, or the prefix, is deleted from NAV.

CAM log
-------

:Job: ``topo``, every 15 minutes by default
:Plugins: ``cam``
:Devices: Any device with interfaces (in practice, switches), through
  Q-BRIDGE-MIB or BRIDGE-MIB

Only access ports are logged. Ports where NAV sees the MAC address of another
IP device it monitors are not. The exception is a port whose only neighbor is
a device without a management profile, which is logged if
``log_unmanaged_neighbor_macs`` is enabled (see `Section [cam]`_).

Open CAM records are closed when the switch no longer reports the mapping, or
when the switch is deleted from NAV. They are not closed while the switch is
unreachable. A closed CAM record is reopened if the same MAC address is seen
on the same port within the next two collections.


.. _ipdevpoll-multiprocess:

Multiprocess mode
=================

ipdevpoll runs all polling tasks asynchronously in a single thread. Threads
are reserved for synchronous communication with the PostgreSQL database
backend. Even on a multi-core server, this means all of ipdevpoll's work is
limited to a single core. Once ipdevpoll's workload grows beyond what a single
core can handle, ipdevpoll can optionally run in a *multiprocess mode*, using
the ``--multiprocess`` option.

In multiprocess mode, ipdevpoll spawns a number of worker processes, while the
master process becomes a simple job scheduler, distributing the actual jobs to
the individual workers.

.. warning::

   ipdevpoll's default number of workers processes and threads aren't
   necessarily sane for multiprocess usage. Unless a number of workers is
   supplied to the ``--multiprocess`` option, it will spawn a number of
   workers corresponding to the number of cores it detects on your system. The
   default number of database threads in ipdevpoll's threadpool is **10** per process,
   which means each worker process will create **10 individual connections to
   PostgreSQL**.

   These numbers multiply fast, and can end up easily saturating PostgreSQL's
   default pool of 100 available connections, causing other NAV processes to
   be unable to connect to the database. When enabling multiprocess mode, you
   should really tune down the threadpool size by adding the
   ``--threadpoolsize`` option.


Another good thing about the multiprocess mode is that you can limit the
number of jobs any worker process will run before it is killed and respawned.
This may provide additional protection against unintended resource leaks. See
the ``--max-jobs-per-worker`` option.

You can make sure ipdevpoll always runs in multiprocess mode by altering the
``command`` option in the ``ipdevpoll`` entry of the configuration file
:file:`daemons.yml`.
