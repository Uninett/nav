=======================
Alert message templates
=======================

When NAV notifies a user about an alert, by email, SMS or Slack, the text of
the notification comes from an *alert message template*. NAV ships English
templates for all its predefined event and alert types. You can change these
templates, add templates for your own event and alert types, and add
translations to other languages.

Alert message templates are not the same as :doc:`event templates
<event-templates>`. See :ref:`alert-message-templates-vs-event-templates`
below.


How alert message templates are used
====================================

The :program:`Event Engine` renders alert message templates at the moment it
generates an alert. For each alert, it renders every template that matches the
alert's event type and alert type, one for each combination of message type
and language. It stores the resulting texts in the database, along with the
alert.

The :program:`Alert Engine` then picks the stored text that matches the
notification channel and the recipient's preferred language, and sends it.
The NAV web interface also uses the stored texts as short descriptions of
alerts, e.g. in the status widgets and in ipdevinfo.

This has some consequences:

* Changing a template only affects alerts generated after the change. Texts
  that have already been stored for existing alerts are never re-rendered.
* A template can only use information that is available when the
  :program:`Event Engine` generates the alert.
* A message is only available in a language if a template for that language
  existed when the alert was generated.
* The :program:`Event Engine` caches templates it has already loaded. After
  you change an existing template, restart the :program:`Event Engine` for the
  change to take effect:

  .. code-block:: console

     # nav restart eventengine


Where the templates are located
===============================

The templates are located in the :file:`alertmsg/` directory of NAV's
configuration directory. Run :samp:`nav config where` to find NAV's
configuration directory. In a default installation from source, the
templates are in :file:`/usr/local/nav/etc/alertmsg/`.

The directory contains one subdirectory per event type, and each
subdirectory contains the templates for that event type's alert types. For
example, the templates for ``boxState`` events look like this::

  alertmsg/
  ├── default-email.txt
  ├── default-sms.txt
  └── boxState/
      ├── boxDown-email.txt
      ├── boxDown-sms.txt
      ├── boxUp-email.txt
      ├── boxUp-sms.txt
      └── ...

For a list of all event and alert types, see :doc:`alerttypes`.


File names
----------

Each template file is named according to this pattern::

  <event-type>/<alert-type>-<message-type>[.<language>].txt

``<event-type>``
  The name of the event type, e.g. ``boxState``.

``<alert-type>``
  The name of the alert type, e.g. ``boxDown``. Use ``default`` for a
  template that applies to all alert types of the event type that do not
  have their own templates.

``<message-type>``
  The kind of message the template produces, ``email`` or ``sms``. See
  :ref:`alert-message-types`.

``<language>``
  Optional. The language of the template, as a two-letter language code,
  e.g. ``no``. A template without a language code is an English template.
  See :ref:`alert-message-languages`.

The file names are case sensitive.

Some examples:

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - File name
     - Used for
   * - :file:`boxState/boxDown-email.txt`
     - English email messages for ``boxDown`` alerts
   * - :file:`boxState/boxDown-sms.no.txt`
     - Norwegian SMS messages for ``boxDown`` alerts
   * - :file:`whatsup/default-email.txt`
     - English email messages for all ``whatsup`` alerts


How templates are selected
--------------------------

When the :program:`Event Engine` generates an alert, it looks for templates
in this order, and uses all the templates it finds at the first level where
it finds any:

1. :file:`<event-type>/<alert-type>-*.txt`, the templates for the alert's
   alert type.
2. :file:`<event-type>/default-*.txt`, the default templates for the alert's
   event type.
3. :file:`default-email.txt` and :file:`default-sms.txt` in the top
   directory. These generic templates contain a dump of all the variables
   that were available to the template. When they are used, the
   :program:`Event Engine` also logs an error saying that no templates are
   defined for the alert.

The templates at each level replace those of the next level. They are not
combined. E.g. if :file:`boxState/boxDown-email.txt` exists, but
:file:`boxState/boxDown-sms.txt` does not, ``boxDown`` alerts get no SMS
message, even if :file:`boxState/default-sms.txt` exists.


.. _alert-message-types:

Message types
=============

The :program:`Alert Engine` uses these message types:

``email``
  Used for email notifications. The first line of the rendered message is
  used as the subject of the email, and the rest as the body. The first line
  should always start with ``Subject:``, which is removed from the subject::

    Subject: Box {{netbox.sysname}} is down

    Box {{netbox.sysname}} ({{netbox.ip}}) is down since {{time}}.

``sms``
  Used for SMS and Slack notifications, and as the short description of an
  alert in the web interface. Keep it short, preferably to a single line::

    box down {{netbox.sysname}} {{netbox.ip}}

If an alert has no message of the type needed, the :program:`Alert Engine`
falls back to another message for the alert.

You can add templates with other message types. The :program:`Event Engine`
will render and store them, but the :program:`Alert Engine` will only use
them if you write your own notification dispatcher that does so.


.. _alert-message-languages:

Languages
=========

Each user selects their preferred language for alert notifications under
:menuselection:`Alert profiles --> Account details --> Groups and
permissions`. The :program:`Alert Engine` sends each user the message in
their preferred language. If no message exists in
that language, it falls back to an English message.

NAV only ships English templates. To support another language, add a
template for each event and alert type you want translated, with the
language code in the file name. For example, to translate ``boxDown`` alerts
to Norwegian, create :file:`boxState/boxDown-email.no.txt`::

  Subject: Boksen {{netbox.sysname}} er nede

  Boksen {{netbox.sysname}} ({{netbox.ip}}) har vært nede siden {{time}}.

and :file:`boxState/boxDown-sms.no.txt`::

  boks nede {{netbox.sysname}} {{netbox.ip}}

The web interface currently only lets users choose between English (``en``)
and Norwegian (``no``).


Writing templates
=================

Alert message templates are plain text `Django templates
<https://docs.djangoproject.com/en/5.2/ref/templates/language/>`_. You can use
all of Django's built-in template tags and filters. Leading and trailing
whitespace is removed from the rendered message.

Django's automatic HTML escaping is on, so characters like ``<``, ``>``
and ``&`` in variables are escaped. Use the ``safe`` filter to turn this off
for a variable, e.g. ``{{ alert|safe }}``.


Template variables
------------------

These variables are available in all alert message templates:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Variable
     - Description
   * - ``netbox``
     - The device the alert is about, as a :py:class:`nav.models.manage.Netbox`
       object, e.g. ``{{ netbox.sysname }}`` or ``{{ netbox.ip }}``. May be
       empty for alerts that are not about a device.
   * - ``device``
     - The physical device the alert is about, as a
       :py:class:`nav.models.manage.Device` object, if any.
   * - ``subid``
     - The ID of the alert's subject within the device, e.g. the ID of an
       interface or a module. Its meaning depends on the event type.
   * - ``time``
     - The time of the event.
   * - ``event_type``
     - The event type, as a :py:class:`nav.models.event.EventType` object.
   * - ``alert_type``
     - The name of the alert type.
   * - ``state``
     - The state of the event: ``s`` (start), ``e`` (end) or ``x``
       (stateless).
   * - ``value``
     - The value of the event.
   * - ``severity``
     - The severity of the alert.
   * - ``source``
     - The NAV subsystem that posted the event, as a
       :py:class:`nav.models.event.Subsystem` object.
   * - ``event``
     - The event the alert was generated from, as a
       :py:class:`nav.models.event.EventQueue` object. E.g.
       ``{{ event.get_subject }}`` gives the object the event is about, such
       as an interface.
   * - ``msgtype``
     - The message type of the template being rendered, e.g. ``email``.
   * - ``language``
     - The language of the template being rendered, e.g. ``en``.
   * - ``context_dump``
     - A dump of all the variables available to the template. Useful when
       writing a new template.

In addition, each variable attached to the event by the subsystem that posted
it is available under its own name. Which variables these are depends on the
event type. E.g. ``thresholdState`` events have the variables ``metric`` and
``measured_value``, among others::

  Subject: Threshold exceeded on {{ metric }}

  A configured threshold rule was exceeded:

  Metric: {{ metric }}
  Time: {{ time }}
  Value: {{ measured_value }}
  Threshold: {{ alert|safe }}
  {% if description %}Description: {{ description }}{% endif %}

To find out which variables are available for an event type, temporarily
add ``{{ context_dump|safe }}`` to its template, or look at the generic
:file:`default-email.txt` messages for alerts that have no templates.


.. _alert-message-templates-vs-event-templates:

Alert message templates and event templates
===========================================

NAV has two template systems for alerts, which are easily confused:

.. list-table::
   :header-rows: 1
   :stub-columns: 1
   :widths: 20 40 40

   * -
     - Alert message templates
     - :doc:`Event templates <event-templates>`
   * - Purpose
     - The text of alert notifications sent by email, SMS and Slack
     - Extra details shown about an alert in the web interface
   * - Location
     - :file:`alertmsg/` in the configuration directory
     - :file:`templates/alertmsg/` in the configuration directory
   * - Format
     - Plain text Django templates (:file:`.txt`)
     - HTML Django templates (:file:`.html`)
   * - Rendered
     - Once, by the :program:`Event Engine` when the alert is generated
     - Every time the alert is shown in the web interface
   * - Changes apply to
     - New alerts only
     - All alerts, including existing ones
