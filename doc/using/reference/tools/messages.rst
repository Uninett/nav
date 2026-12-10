:diataxis: reference
:audience: user

========
Messages
========

.. index::
   single: messages
   single: Tool name; main concept

*Messages* is a web tool where you can publish operational messages. The
messages will by default be visible on the home page of NAV, even for
unauthenticated guests.

The format of a message
=======================

A message consists of the following data (obligatory marked with a star in the below list):

Title*
        The title/subject of the message. Should be be short, shown on a single line.

        Visible on the home page

Description*
        The body/main content of the message.

        Visible on the home page
Technical description
        Furter details.

        Not visible on the home page. Not visible for unauthenticated users.
Publish from*
        Time the message is first published. Default value is now.
Publish to*
        Time the message will expire. Default value is one week from now.
Maintenance tasks
        A message may be coupled to one or more maintenance tasks.

The dashboard view
==================

The messages-box is available in the dashboard by default but can be removed.

If there are any still active messages (current date is between "publish from"
and "publish to") they will be listed in the messages box.

Logged in users with the correct authorization can click on the message to see the
technical description.

The messages view
=================

Messages can be viewed, created and edited in the mesages-view, at
"/messages/active/". The currently active messages are by default visible to
non-logged in users.

There's also a link to an RSS-feed, and in addition to the "Active" list there
are links to access scheduled and archived messages, but these are only for
authorized users.

Authorized users have a "Create new message" button on every tab. Scheduled or
archived messages have an "Edit this message" button and a "Follow up this
message" button.

Follow up
---------

For a given case there may be a development that should be posted. Clicking on
the "Follow up" button will open a form with the contents of the original
message, with all fields editable. Saving a follow-up will replace the original
in the messages-box if it is active.The follow-up has a link back to the
original message, likewise the original message will have a link to its
follow-up.

..
        Related documentation
        =====================

        * ...
