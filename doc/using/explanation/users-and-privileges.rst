:diataxis: explanation
:audience: operator

====================
Users and privileges
====================

.. index::
   single: account
   single: account group
   single: privilege
   single: privilege; web_access
   single: privilege; alert_by
   single: default account
   single: anonymous user

NAV decides what each person can see and do in its web interface from three
things: their *account*, the *groups* the account belongs to, and the
*privileges* granted to those groups. This page explains how these fit
together, why NAV's defaults look the way they do, and how visitors who
haven't logged in fit into the picture.

The API has a separate access model, described in `API tokens`_ at the end.

As a NAV administrator, you manage accounts, groups and privileges in the *User
and API Administration* tool. Some tools have access rules of their own,
managed elsewhere. See `Access managed in other tools`_.

.. TODO: Link to the tool page for User and API Administration once it exists
   (part two of #4318).


Accounts
========

Every person who logs in to NAV has an account. An account can be local, with
a password stored in NAV, or it can belong to an external login service, such
as LDAP or a single sign-on service in front of NAV. NAV creates an account
for an external user the first time they log in.

The external service only tells NAV *who* a user is. What the user may do is
still decided by the account's groups in NAV. The one exception is LDAP, which
can be configured to decide who is a NAV administrator. See `Administrators`_
below.

Every NAV installation has two special accounts:

``admin``
  The initial administrator account, created when NAV is installed.

``default``
  The anonymous user, which stands for everyone who has not logged in. It is
  not a real account, and nobody can log in as it. See `Anonymous
  visitors`_.

An account can also be a member of one or more *organizations*, the same
organizations that devices and VLANs belong to in Seed Database. This
membership does not affect access to NAV in general, but PortAdmin can use it
to decide which ports a user may change. See `Which ports a user may change`_.


Groups and privileges
=====================

Privileges are never granted to an account directly. They are granted to a
group, and every member of the group gets them. It helps to think of a group
as a *role*, such as "Helpdesk" or "Network operators": you decide once what
the role may do, and then give the role to the people who need it. An account
that is a member of several groups gets all the privileges of all its groups.

Privileges can only *grant* access. There is no privilege that denies access to
something, so adding an account to a group can never take anything away from
it. To keep a user out of a tool, make sure that none of the user's groups
grant access to it. This matters most for the groups that everyone is a member
of, described in `The built-in groups`_.

Each privilege has a *type* and a *target*. The type says what kind of access
it grants, and the target says what it grants access to. Each type has its own
rules for what its target means. NAV has these types:

``web_access``
  Grants access to a part of the web interface. The target is a `regular
  expression`_, matched against the path of the requested page, including any
  query string, e.g. ``/machinetracker/ip/?ip_range=10.0.0.0/24``. The
  expression can match anywhere in the path, so most targets start with ``^``
  to only match at the beginning, e.g. ``^/machinetracker\b``.

  The toolbox and the navigation menus only list the tools that a user has
  ``web_access`` to.

``alert_by``
  Allows the members to receive alerts through a particular channel. The only
  target in use is ``sms``. NAV doesn't send SMS alerts to users without it,
  even if their alert profiles ask for them. Administrators always have it.

  The privilege dates from NAV's early years, when each text message cost
  about 1 NOK. NAV already combines alerts to the same phone number into
  fewer messages, but sites still wanted to control who could run up the
  bill.

.. TODO: master has six unused privilege types for PortAdmin
   (portadmin_vlan, portadmin_description, portadmin_admin_status,
   portadmin_poe, portadmin_voice_vlan, portadmin_trunk; sc.05.19.0004.sql).
   Their targets name device groups. Nothing enforces them yet: #4152 does,
   behind a new `require_privileges` option, and #4261 (stacked on it) changes
   the targets from regular expressions to exact device group names. Add them
   to this list once they are in use, and describe them under "Access managed
   in other tools" below. Caveat: sc.05.19.0004.sql is misnamed. It came to
   master after 5.19.0 was released, while 5.19.x has since got
   sc.05.19.0005.sql, so a site upgrading from 5.19.x would get 0004 out of
   order. Check that it has been renamed to a 5.20 script before
   documenting the types.


The built-in groups
-------------------

NAV comes with four groups. The first three are part of how NAV works, and
can't be deleted:

NAV Administrators
  Members have full administrator access to NAV. NAV doesn't check this group's
  privileges at all, so it doesn't need any.

Everyone
  Every account is a member, including the anonymous ``default`` account.
  The privileges of this group define what any visitor is allowed to do before they log in.

Authenticated users
  Every account, except the anonymous one, is a member. The privileges of this
  group are what every logged-in user gets as a minimum.

SMS
  An ordinary group that grants ``alert_by`` for ``sms``, for sites that send
  alerts by SMS. Add the users who should be able to receive SMS alerts.

NAV adds every new account to *Everyone* and *Authenticated users*
automatically, and accounts can't be removed from these two groups. To give
a user more access than every other user, add them to another group. To give
them less, you have to reduce what *Everyone* and *Authenticated users*
grant, since privileges can't be taken away.

Out of the box, *Everyone* can see the front page, the *About* page, and the
lists of messages and maintenance tasks. *Authenticated users* can also use
about a dozen tools, among them Status, Report, Machine Tracker, IP Device
Info, Netmap and Alert Profiles. These defaults date from NAV's early years.
Most tools added since then are only available to administrators, until
access to them is granted. Sites often change the defaults, so check the
groups in your own installation.


Anonymous visitors
==================

NAV treats visitors who haven't logged in as if they were logged in to the
special ``default`` account. This account is a member of *Everyone* only, so
an anonymous visitor can open exactly the pages that *Everyone* has
``web_access`` to.

When a visitor opens a page they don't have access to, NAV takes them to the
login page. After logging in, they come back to the page they asked for, if
their account has access to it.

This design lets each site decide how open its NAV should be, without any
separate setting. A site that wants anonymous visitors to see more, e.g. the
status page on a wall-mounted screen, can grant more privileges to
*Everyone*. A site that wants everyone to log in before they see anything
can remove the privileges of *Everyone* that cover pages, such as the one
for the front page.

.. TODO: Describe what a *logged-in* user without access to a page sees.
   Since 5.18.0, they end up in a redirect loop between the page and the
   allauth login page, which sends logged-in users straight back to `next`.
   Describe the intended behaviour once that bug is fixed.


Administrators
==============

Members of *NAV Administrators* can do everything in the web interface,
regardless of privileges. Receiving alerts is the exception: administrators
need alert permissions like everyone else, although out of the box, their
group may receive all alerts. See `Which alerts a user may receive`_. Some
tools give administrators extra abilities as well. For example, PortAdmin doesn't limit which ports they can change, and
the API lets them change data through the web session.

In User and API Administration, administrators can also *operate as*
another user. NAV then shows the web interface as that user would see it,
which is a practical way to check what a group's privileges actually grant.

When NAV uses LDAP for logins, it can be configured to decide who is an
administrator from an entitlement in LDAP. NAV then adds or removes the user
from *NAV Administrators* each time they log in, so changes made to their
membership in NAV are overwritten at the next login. See the
``admin_entitlement`` option in :doc:`/reference/ldap`.


Access managed in other tools
=============================

Privileges decide which tools a user can open. Some tools also limit what a
user can do once inside, with rules that are managed in the tool itself or
in its configuration, rather than as privileges in User and API
Administration. Most of these rules still apply to groups, so a user's group
memberships matter here too.


Which alerts a user may receive
-------------------------------

In Alert Profiles, each user sets up their own profile, which decides which
alerts they want and where to send them. Administrators decide which alerts
each group's members may receive at all, under :guilabel:`Permissions` in
Alert Profiles. Each permission gives a group access to the alerts that match
a *filter group*, the same kind of alert filter that users build their
profiles from.

NAV only sends an alert to a user if it matches both the user's profile and
a filter group that one of the user's groups has permission for. A profile
that asks for more than the permissions allow is not an error: the alerts
that fall outside the permissions are just not sent. This applies to
administrators too, but out of the box, *NAV Administrators* has permission
to receive all alerts. No other group has any alert permissions, so other
users get no alerts until an administrator grants some.

.. TODO: Coordinate with #4380 (Alert Profiles tool page), which migrates
   the wiki's "My permissions" section with a Venn diagram. Link to it from
   here, and from there to here, rather than explaining this twice.


Which ports a user may change
-----------------------------

PortAdmin can be configured to only let a user change ports on VLANs that
belong to the user's organizations. Administrators add accounts to
organizations in User and API Administration. VLANs get their organization
from the descriptions on router ports, which follow NAV's naming
conventions. See ``vlan_auth`` in :doc:`/reference/portadmin`.

.. TODO: Link to the router port description conventions once they have
   moved from the wiki to these docs. #4152 adds per-attribute PortAdmin
   privileges; describe them here when it lands, and link to its
   `portadmin-privileges` label.

.. TODO: Other tools with rules of their own? Candidates to check: Arnold,
   Status (preferences), dashboards (sharing). The tool page template's
   "Access within the tool" section should link here, so this list is worth
   getting right.


API tokens
==========

NAV's REST API does not use groups and privileges at all. ``web_access``
privileges don't cover the API.

Instead, a program using the API identifies itself with an *API token*. Each
token has its own list of API endpoints that it may use, a permission that is
either *read* or *write*, and an expiry date. A token is not tied to the
privileges of the account that created it, so think of a token as a separate
user, with its own access.

The API is meant to be used with tokens. NAV still accepts the login session
of a web browser, but only to a limited extent, because some of NAV's own web
pages fetch their data from the API. Users who aren't administrators can
only read from the few endpoints that these pages need. Administrators can
use every endpoint through their session. Session access to the API has
caused security problems, and NAV has restricted it over time.

Tokens can also be JSON Web Tokens (JWT), issued by NAV itself or by an
external service. They carry the same kind of endpoint list and permission.
See :doc:`/howto/using_the_api` and :doc:`/reference/jwt`.


Related documentation
=====================

* :doc:`/reference/authentication`: the ways users can log in to NAV
* :doc:`/reference/ldap`: LDAP logins, including administrator entitlements
* :doc:`/reference/portadmin`: PortAdmin, including VLAN authorization
* :doc:`/howto/using_the_api`: API tokens and how to use them

.. TODO: Add the how-to on giving a user or group access to a tool (part two
   of #4318), and the tool page for User and API Administration.


.. _regular expression: https://docs.python.org/3/howto/regex.html
