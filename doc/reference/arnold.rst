:diataxis: mixed
:audience: operator

======
Arnold
======

Introduction
============

Arnold is a port-blocker and vlan changer, and was originally made to be able to
easier remove mischievers from the campus-internet.

This document will give you information about how Arnold works and how to use
and configure it. For developer documentation, see :doc:`/hacking/arnold`.

What does Arnold do?
====================

Arnold is a system that blocks or changes vlan on (we use the label *detains*)
switch-ports by using SNMP-set commands. Arnold uses an IP- or MAC-address to
locate the switch-port the address is operating from using the NAV-database, and
then attempts to detain it.

A *detention* refers to both of the actions Arnold can take: a *block*, which
disables the port, and a *quarantine*, which moves the port to a quarantine
vlan. Putting a computer in a quarantine vlan is often more helpful for the user
than suddenly losing the network connection, which often leads to frustration
and calls to the helpdesk.

Arnold does not scan for or in any other way judge which computers should be
detained. It leaves that to the people or scripts giving it input.

.. note:: You **must** assign a *write-enabled* SNMP profile to your devices,
          otherwise Arnold will not be able to detain or enable ports on
          them. You can select profiles for devices individually in the *Seed
          Database* tool.

          Quarantining a port changes its vlan the same way :doc:`portadmin`
          does. Devices that PortAdmin configures through NAPALM, such as
          Juniper devices, also need a NAPALM profile.

Using Arnold
============

Arnold consists of a couple of scripts, configuration files and a
web-interface. For basic use you will use the web-interface to disable and
enable ports. Automatic use of Arnold requires some setup and use of cron to
execute jobs periodically.

The web-interface
-----------------

The web-interface is accessible from the Toolbox. When using Arnold you have
several views available. They are as follows:

- **History** lists the detentions for the last x days. This will list both
  active detentions and detentions no longer in effect.
- **Detained ports** lists all active detentions.
- **Detention reasons** lists all existing reasons for a detention. A reason is
  directly connected to a detention, and makes it easy to group detentions by
  reasons.
- **Quarantine vlans** lists all existing quarantine vlans. Instead of shutting
  down the port, you can switch the access vlan to that of a quarantine
  vlan. This vlan could be configured for instance to rate limit traffic or be
  restricted in some other way. You must add a quarantine vlan here before you
  can quarantine any computers.
- **Detention profiles** lists all detention profiles. A detention profile is
  used when executing automatic detentions.

In addition you have two actions you can use - *Search* and *Manual detention*.

- **Search** lets you search for detentions given some search parameters.
- **Manual detention** lets you manually detain a port given an IP- or
  MAC-address. The address does not have to be active on the network at the
  time of the detention, but NAV must have seen it on a port Arnold is allowed
  to detain.

Predefined detentions
---------------------
A predefined detention (listed as a *detention profile* in the web-interface)
lets you specify the parameters of a detention before the detention is carried
out. It saves you from choosing all the parameters each time, and is useful
for detentions made by other scripts or a cron job, or when you have many
computers to detain at the same time.

A predefined detention has the following options:

- **Detention type** decides whether to block computers or put them on a
  quarantine vlan.
- **Title** is the name used to refer to the predefined detention.
- **Description** is shown in the web-interface, to tell other users why and
  how it is used.
- **Reason** is the reason used for detentions made with this predefined
  detention. The web interface only offers reasons that no other predefined
  detention uses, and does not offer reasons used by predefined detentions for
  manual detentions. This is how `t1000`_ finds the predefined detention a
  detention was made with.
- **Quarantinevlan** is the quarantine vlan to move ports to, when the
  detention type is quarantine.
- **Path to mailfile** is the name of the mail template used to send mail to
  the people responsible for the detained computers. See `Mailtemplates`_.
- **Detention pursuit** decides what Arnold does when a detained computer moves
  to another port (see `t1000`_). *Open on move* enables the old port once
  t1000 has tried to detain the new port, even if that fails. *All closed*
  keeps all the ports detained, so the computer leaves a trail of blocked ports
  or quarantine vlans behind it. Detentions whose reason
  is not used by any predefined detention, such as manual detentions, are
  always pursued as *All closed*.
- **Exponential increase** doubles the duration of the previous detention,
  when a computer is detained again on the same port for the same reason.
- **Detention duration** is the number of days before the port is enabled again
  by `autoenable`_. If it is 0, the port is not enabled automatically.
- **Active on vlans** limits the detentions to computers whose IP address is in
  a prefix on one of the given vlans, written as a comma-separated list of vlan
  numbers (for instance ``123,234``). Computers with other IP addresses are not
  detained. As a MAC address gives Arnold no IP address to check, a predefined
  detention with this option set never detains MAC addresses. If left blank,
  all vlans are used.

  When t1000 pursues a computer, it checks the IP address the computer had when
  it was detained, not its current one. A computer that moves to a port on
  another vlan is therefore still pursued.
- **Active** must be checked for the predefined detention to be used.

The only way to use a predefined detention is by using the ``start_arnold``
shell script. After creating a predefined detention you usually want to create a
cron-job for running the script with some input parameters. See section about
`start_arnold`_.


Using the scripts
=================

Arnold consists of three command line programs, which are installed alongside
NAV's other programs.

- **autoenable** enables ports based on the autoenable variable available for
  both manual and predefined detentions.
- **start_arnold** is used in combination with predefined detentions to
  invoke a series of detentions.
- **t1000** verifies that the MAC-addresses that should be offline are not
  active on other ports. If a detained MAC-address is online on another port, it
  will try to detain it there aswell.

More details about the different scripts can be seen below.

autoenable
----------

*autoenable* fetches all detained ports with an autoenable-value and enables
each of those detentions if the time is due. It can be run manually or as a
periodic cron job.

The simplest way of running automatic enabling periodically is to create a file
containing cron configuration that calls the *autoenable* program as often as
you would like::

  ## info: Enable ports whose detention has expired
  0 * * * * autoenable

Save this snippet in a file called ``autoenable`` in NAV's ``etc/cron.d/``
directory. That way, you can add it to the navcron user's crontab by calling
``nav start autoenable``.

start_arnold
------------

When a predefined detention is created you can use *start_arnold* to invoke a
series of detentions based on the input to the script.

If the file or list of addresses exist locally then you can pipe it in using for
instance ``cat``::

  # cat scanresult.txt | start_arnold -i 1

where ``1`` is the id of the predefined detention to use. Run
``start_arnold --list`` to list the predefined detentions and their ids.

If you have a separate server that scans your network for computers that
should be detained, you can send the results from that server to Arnold using
ssh::

  # cat scanresult.txt | ssh scanner@nav.example.org start_arnold -i 1

The ssh user must be allowed to read NAV's configuration files, including the
database password.

To avoid having to type passwords you want to create public keys, like described
for instance `here <http://www.linuxproblem.org/art_9.html>`_.

File format
~~~~~~~~~~~

Each line in this file is assumed to consist of an IP- or MAC-address and
optionally a comment (separated by a space). For each valid address a detention
will be made. Lines starting with *#* will be skipped.

.. warning:: *start_arnold* does not check `nonblock.conf`_. Only manual
   detentions of IP addresses in the web interface do. Remove any addresses
   that must not be detained from the input before running *start_arnold*.

t1000
-----

This script needs to be set up to run in the same way as `autoenable`_.

*t1000* fetches all detained ports and checks if the MAC-address which was
behind the detained port is active on another port. If it is, it enforces the
detention on that port aswell. Depending on the *Detention pursuit* setting
of the predefined detention, as it is when t1000 runs, it will either remove
the detention on the old port or just leave it.

.. warning:: This does not detain the new port immediately after a detained
   computer has moved to it, because it takes some time before NAV discovers the
   new location of the MAC-address. This combined with the interval ``t1000``
   runs in could give the user quite some time with access before being detained
   again. This on-and-off behavior of internet access has been known to cause
   confusion and annoyance among the users - use this script knowing that.

Configuring Arnold
==================

Config files
------------

The following configuration files are used by Arnold.

arnold.conf
~~~~~~~~~~~

The only option Arnold reads from ``nav/etc/arnold/arnold.conf`` is
``allowtypes`` in the ``arnold`` section. It is a comma-separated list of the
device categories Arnold is allowed to detain ports on, and is set to
``SW,EDGE`` in the shipped file.

Arnold will not detain ports on devices whose category is not in
``allowtypes``. When looking up an IP or MAC address, Arnold ignores any
switch ports on such devices where the address was seen. If the address has
recently been seen only on such devices, Arnold reports that it has no
information about it (``No information available for id``).

The other options in the file are leftovers from older versions of Arnold and
are ignored. The log levels are set in ``logging.conf``, see `Logging`_.

nonblock.conf
~~~~~~~~~~~~~

``nav/etc/arnold/nonblock.conf`` is not really a config-file but an exception
list. Some addresses should, for various reasons, not be detained. They can be
added to this file, one per line, either as a single IPv4 address (for
instance ``192.0.2.56``) or as a subnet given by its network address (for
instance ``192.0.2.0/26``). Other lines are ignored, including the *list*
format described in the file.

On reading this file you will maybe notice options for defining netbox types
that are to be ignored. This is a deprecated option that existed because Arnold
had trouble communicating with some types of equipment. These kind of problems
are now handled automatically.

Mailtemplates
~~~~~~~~~~~~~

``nav/etc/arnold/mailtemplates/*``

When creating a predefined detention there is an option for “Path to mailfile”.

*start_arnold* is able to send mail to those listed as responsible for the
addresses it has detained. The mail-address is the contact address of the
organisation of the vlan the IP address belongs to. Manual detentions and
*t1000* do not send mail. You have to create the mail template yourself,
place it in the ``mailtemplates`` directory, and enter its filename as “Path
to mailfile”. The default template directory contains a README-file that has
more information about how to create a template.

Logging
=======

The Arnold scripts log to individual files stored in
``nav/var/log/arnold/``. The web interface logs to STDERR, which Apache most
probably puts in its error.log. The loglevel used for each script can be set
in the ``[levels]`` section of ``logging.conf``.

The loggers are listed below. They all log at the ``INFO`` level by default,
inherited from the ``nav`` logger. To change the level, add lines like these::

  nav.start_arnold = DEBUG
  nav.t1000 = DEBUG
  nav.autoenable = DEBUG
  nav.arnold = DEBUG

``nav.arnold`` is the logger for the shared Arnold library used by all the
scripts and the web interface. Its messages appear in the log of whichever
one is using it. The web interface also logs to loggers under
``nav.web.arnold``.


FAQ
===

Missing interfaces
------------------

When an interface that is a part of a detention is removed from NAV, commonly
by removing the switch, Arnold will display a message regarding this. The
last known interface and switch will be displayed.

To close this detention just enable it manually. **This will not send any
commands to any network equipment**, only close the detention as seen from
the web interface.
