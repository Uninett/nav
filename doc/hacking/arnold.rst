:diataxis: reference
:audience: developer

================
Arnold internals
================

This page describes how Arnold, NAV's port detention tool, is put together,
and how to use it from your own code. For how to use and configure Arnold,
see :doc:`/reference/arnold`.

Components
==========

``nav.arnold``
  The module that detains ports and lifts detentions. It disables and enables
  ports with SNMP, and changes vlans through PortAdmin's management handlers
  (``nav.portadmin.management``). All the other parts of Arnold go through
  this module.

``nav.web.arnold``
  The web interface, available from the toolbox.

``start_arnold``, ``autoenable`` and ``t1000``
  Command line programs, implemented in ``nav.bin``. ``autoenable`` and
  ``t1000`` are meant to be run periodically by cron.

``nav.models.arnold``
  The Django models. The tables are in the ``arnold`` schema of the NAV
  database.

Using Arnold from other code
============================

Other programs can use ``nav.arnold`` to detain computers directly, instead of
going through the web interface or ``start_arnold``. Like any other code that
uses NAV's Django models, a standalone program must call
``nav.bootstrap.bootstrap_django()`` first. The main functions are:

* ``check_target()``, which checks that an address can be detained.
* ``find_computer_info()``, which finds the port an address was last seen on.
* ``disable()`` and ``quarantine()``, which detain that port.
* ``open_port()``, which lifts a detention.

``disable()`` and ``quarantine()`` do not check ``nonblock.conf``, so call
``check_target()`` first. Most errors subclass ``nav.errors.GeneralException``,
but a missing write-enabled SNMP profile raises
``nav.portadmin.handlers.ManagementError``. See the docstrings in
``nav.arnold`` for details.
