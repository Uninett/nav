:diataxis: how-to
:audience: operator

===============================
How to customize alert messages
===============================

.. index::
   single: alert message templates; customizing
   single: alerts; translating messages

The texts of the alert notifications NAV sends by email, SMS and Slack come
from alert message templates. For a full description of the templates, see
:doc:`/using/reference/configuration/alert-message-templates`.

Changes only apply to alerts generated after the change. Messages for
existing alerts are not updated.


Change the text of an alert message
===================================

1. Find NAV's configuration directory:

   .. code-block:: console

      $ nav config where

2. Find the template for the alert in the :file:`alertmsg/` directory, at
   :file:`alertmsg/{<event-type>}/{<alert-type>}-{<message-type>}.txt`. E.g.
   the email message for ``boxDown`` alerts is in
   :file:`alertmsg/boxState/boxDown-email.txt`.

3. Edit the template. For an email template, keep the ``Subject:`` line
   first.

4. Restart the :program:`Event Engine`:

   .. code-block:: console

      # nav restart eventengine


Translate alert messages
========================

To send alerts to users in a language other than English, add a template for
each message you want translated, with the language code in the file name.

1. For each template you want to translate, copy it to a file with the
   language code before :file:`.txt`. E.g. for Norwegian, copy
   :file:`alertmsg/boxState/boxDown-email.txt` to
   :file:`alertmsg/boxState/boxDown-email.no.txt`.

2. Translate the text in the copy, and leave the template variables as they
   are::

     Subject: Boksen {{netbox.sysname}} er nede

     Boksen {{netbox.sysname}} ({{netbox.ip}}) har vært nede siden {{time}}.

3. Restart the :program:`Event Engine`:

   .. code-block:: console

      # nav restart eventengine

Users who have selected that language in :menuselection:`Alert profiles -->
Account details --> Groups and permissions` now get the translated messages.
For alerts without a translated message, they get the English message.


Add messages for a new event or alert type
==========================================

1. Create a directory for the event type in :file:`alertmsg/`, if it doesn't
   exist, e.g. :file:`alertmsg/myEvent/`.

2. Add an ``email`` and an ``sms`` template for each alert type, e.g.
   :file:`alertmsg/myEvent/myAlert-email.txt` and
   :file:`alertmsg/myEvent/myAlert-sms.txt`. To use the same messages for
   all alert types of the event type, name them
   :file:`default-email.txt` and :file:`default-sms.txt` instead.

3. Restart the :program:`Event Engine`:

   .. code-block:: console

      # nav restart eventengine


Find the variables available to a template
==========================================

Which variables an alert message template can use depends on the event type.
To see them for a given alert:

1. Add this line to the template::

     {{ context_dump|safe }}

2. Restart the :program:`Event Engine`, and wait for, or trigger, an alert
   that uses the template.

3. Read the variables in the notification you receive, and remove the line
   from the template again.

Alerts that have no templates at all already include this dump, as they use
the generic :file:`default-email.txt` template.
