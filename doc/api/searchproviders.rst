-----------------------
NAVbar search providers
-----------------------

The search bar at the top of every NAV page (the *NAVbar*) is answered by a
configurable list of *search providers*. Each provider searches one kind of
thing (rooms, IP devices, VLANs, ...) and returns a list of matches. You can
write your own provider and plug it in without modifying NAV, e.g. to make the
search bar find objects in a third party system.


How a search is processed
-------------------------

Searches are served at two URLs:

* ``/search/search-preview/?query=...`` returns the drop-down preview below the
  search bar, requested whenever the user pauses typing for 500 ms.
* ``/search/?query=...`` is the full search results page, shown when the user
  presses :kbd:`Enter`, clicks :guilabel:`Search` or clicks :guilabel:`View all
  results`.

For each search, NAV does the following:

1. Strips leading and trailing whitespace from the query (which is at most 100
   characters long). If the query is empty, nothing more happens.
2. Imports each class listed in the ``SEARCHPROVIDERS`` setting, in order, and
   instantiates it with the query as its only argument. Instantiating a
   provider runs its search. Providers run sequentially, within the web
   request.
3. Discards providers without results, and displays the rest in the order
   they are listed in ``SEARCHPROVIDERS``.
4. If no provider found anything, and none failed, runs the hard-coded
   ``FallbackSearchProvider``: If the query looks like an IP address or a host
   name, the full search page redirects to its IP Device Info page, while the
   preview shows "No results".
5. On the full search page, if there is exactly one result in total and no
   provider failed, redirects straight to that result.

The time each successful provider takes is logged at the ``DEBUG`` level by
the ``nav.web.info.views`` logger (see :doc:`/howto/setting-up-logging`).


Configuring the list of search providers
----------------------------------------

``SEARCHPROVIDERS`` is a Django setting listing the full dotted path
(``module.ClassName``) of each provider class. The default list is:

.. literalinclude:: ../../python/nav/django/settings.py
   :language: python
   :start-after: # Classes that implement a search engine for the web navbar
   :end-before: # Web security options

To add, remove or reorder providers, override the setting in a
``local_settings`` module, as described in
:doc:`/hacking/extending-nav-locally`:

.. code-block:: python
   :caption: ${configdir}/python/local_settings.py

   LOCAL_SETTINGS = True
   from nav.django.settings import *

   SEARCHPROVIDERS += [
       'mysearch.providers.TicketSearchProvider',
   ]

Your provider's module can be placed in :file:`${configdir}/python/`,
or installed as a package into NAV's Python environment.
The former is added to the *end* of Python's search path, so give
your package a distinctive name, or it may be shadowed by an installed module
of the same name. The provider does not need to be in ``INSTALLED_APPS``,
unless it comes with Django models or app-packaged templates.

Restart the NAV web server after changing ``local_settings.py`` or your
provider's code.


.. _searchprovider-interface:

The search provider interface
-----------------------------

A search provider is a subclass of
:py:class:`nav.web.info.searchproviders.SearchProvider` that sets the
``name``, ``headers`` and ``link`` class attributes, and overrides
``fetch_results()``.

NAV instantiates the class once per search. The constructor sets
``self.query`` to the query, sets ``self.results`` to an empty list, and calls
``fetch_results()``, which must store its matches in ``self.results`` as
:py:class:`~nav.web.info.searchproviders.SearchResult` namedtuples.
``self.results`` must be a real list (not e.g. a generator), as NAV counts and
slices it.

.. warning:: The *return value* of ``fetch_results()`` is ignored. Results
             that are returned instead of stored in ``self.results`` are
             silently lost.

Class attributes
~~~~~~~~~~~~~~~~

``name``
  The caption for this provider's results. It must be unique among the
  configured providers, as it is also used (with spaces removed) as an HTML
  element ID. ``Fallback`` is reserved for NAV's fallback provider.

``headers``
  A sequence of ``(column title, attribute path)`` pairs defining the columns
  of the result table on the full search page. Each cell's value is looked up
  on the result's ``inst`` object, and paths can be chained with dots, e.g.
  ``'netbox.sysname'``. A missing attribute gives an empty cell, while a value
  of ``None`` is shown as the text ``None``.

  .. note:: Methods are *not* called, unlike in Django templates: A path to a
            method displays the method object itself. Use a property for
            computed values.

``link``
  The *column title* (not the attribute path) of the column to render as
  links to each result's ``href``. If it matches no title in ``headers``,
  nothing is linked.

How results are displayed
~~~~~~~~~~~~~~~~~~~~~~~~~

* The **search preview** shows each provider's name and total number of
  results, followed by at most five results. Each one is shown as a link with
  the ``str()`` of its ``inst`` as text, so give your result objects a
  meaningful string representation. ``headers`` and ``link`` are not used.
* The **full search page** shows one tab per provider, with a table of all its
  results, as defined by ``headers`` and ``link``.

The preview sets ``count``, ``truncated`` and ``truncated_count`` on provider
instances, so don't use these attribute names yourself.

Error handling
~~~~~~~~~~~~~~

If a provider fails to import, or raises an exception from
``fetch_results()``, the error is logged and the other providers still run.
The full search page then lists the failed provider's dotted path and the
``repr()`` of the exception, so exception messages must not contain sensitive
information. The preview does not show failures.

A failing provider affects the whole search, not just its own results: It
disables both the fallback and the single-result redirect. A provider should
therefore handle expected errors itself (such as an external system being
unavailable) by logging them and leaving ``self.results`` empty.

Two pitfalls:

* ``AttributeError`` and ``ImportError`` are logged only as ``Could not import
  <provider path>``, *without* a traceback, even when raised from
  ``fetch_results()``.
* Exceptions raised while results are *rendered*, i.e. from ``inst.__str__()``
  or from a property named in ``headers``, are not caught, and break the whole
  preview or search page. The only exception is an ``AttributeError`` from a
  ``headers`` property, which gives an empty cell.

Access control
~~~~~~~~~~~~~~

Access to the search bar is governed by the web access privileges for the
``/search`` path, which every authenticated user has by default. Providers are
not given the request or the logged-in user, so they cannot filter results per
user: Anyone who can search can see every result, even if the linked page is
protected.

Tips
~~~~

* All providers run for every search, including on every pause in typing, so
  a slow provider makes the search bar slow for everyone. Return early if the
  query cannot match anything your provider searches, use efficient database
  queries, and use short timeouts against external systems.
* The query's letter case is preserved. Make case-insensitive searches
  yourself, e.g. with Django's ``__icontains`` lookup.
* NAV's database is searched with the Django ORM; see
  :doc:`/reference/models-manage`. Explore the models interactively with
  :samp:`django-admin shell --settings=nav.django.settings`. Note that some
  model attributes are properties, not fields, and can't be used in
  ``filter()`` (e.g. ``Netbox.device``).


Example: Searching an external ticket system
--------------------------------------------

This provider searches a hypothetical external ticket system, whose ticket IDs
look like ``INC1234``, and links each result to the ticket's web page:

.. code-block:: python
   :caption: ${configdir}/python/mysearch/providers.py

   import logging
   import re

   from nav.web.info.searchproviders import SearchProvider, SearchResult

   from mysearch import ticketclient  # your own client for the external system

   _logger = logging.getLogger(__name__)

   TICKET_PATTERN = re.compile(r'^INC\d+$', re.IGNORECASE)
   TICKET_URL = "https://tickets.example.org/ticket/{id}"


   class Ticket:
       """A search result object for a single ticket"""

       def __init__(self, ticket_id, title, status):
           self.ticket_id = ticket_id
           self.title = title
           self.status = status

       def __str__(self):
           # This is the text shown in the NAVbar's search preview
           return f"{self.ticket_id}: {self.title}"


   class TicketSearchProvider(SearchProvider):
       """Finds tickets in the external ticket system by their ID"""

       name = "Tickets"
       headers = [
           ('Ticket', 'ticket_id'),
           ('Title', 'title'),
           ('Status', 'status'),
       ]
       link = 'Ticket'

       def fetch_results(self):
           if not TICKET_PATTERN.match(self.query):
               return  # this cannot be a ticket ID, so don't bother searching

           try:
               items = ticketclient.find_tickets(self.query.upper(), timeout=2)
           except ticketclient.Error as error:
               # Don't let an unavailable ticket system break NAV's search
               _logger.warning("Could not search for tickets: %s", error)
               return

           for item in items:
               ticket = Ticket(item["id"], item["title"], item["status"])
               self.results.append(
                   SearchResult(TICKET_URL.format(id=ticket.ticket_id), ticket)
               )

Add an empty :file:`${configdir}/python/mysearch/__init__.py` to make
``mysearch`` a package, and add the provider to ``SEARCHPROVIDERS`` as shown
above.

To test a provider, instantiate it with a query and inspect its ``results``.
Importing ``nav.web.info.searchproviders`` requires Django to be set up, so set
the environment variable ``DJANGO_SETTINGS_MODULE=nav.django.settings``, and
call ``django.setup()`` before importing your provider, e.g. in a pytest
:file:`conftest.py`. Database queries then run against the NAV database
configured in :file:`db.conf`, so mock them or use a test database:

.. code-block:: python
   :caption: conftest.py

   import django

   django.setup()

.. code-block:: python
   :caption: test_providers.py

   from unittest.mock import patch

   from mysearch.providers import TicketSearchProvider


   def test_ticket_search_should_find_ticket():
       ticket = {"id": "INC1234", "title": "Switch is down", "status": "open"}
       with patch("mysearch.providers.ticketclient.find_tickets") as find:
           find.return_value = [ticket]
           provider = TicketSearchProvider("inc1234")

       assert len(provider.results) == 1
       expected_url = "https://tickets.example.org/ticket/INC1234"
       assert provider.results[0].href == expected_url

Examples from NAV
~~~~~~~~~~~~~~~~~

The built-in providers in ``nav.web.info.searchproviders`` show how to search
NAV's own database. This one finds rooms by ID, description or alias:

.. literalinclude:: ../../python/nav/web/info/searchproviders.py
   :language: python
   :pyobject: RoomSearchProvider

``_find_matching_aliases()`` is internal to NAV and may change without notice.


API reference
-------------

The SearchProvider base class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. autoclass:: nav.web.info.searchproviders.SearchProvider
   :members:

The SearchResult namedtuple
~~~~~~~~~~~~~~~~~~~~~~~~~~~

``href``
  The URL the result links to. Any URL works, including external ones; use
  :py:func:`django.urls.reverse` to build URLs to pages within NAV.

``inst``
  The object representing the result, typically a Django model instance. Its
  attributes fill the ``headers`` columns, and its ``str()`` is shown in the
  search preview.

``matched_aliases``
  Optional list of alternative names that matched the query, shown after the
  result in the search preview with the matching parts highlighted. NAV shows
  every item as-is, so only include the aliases you want displayed. Defaults
  to ``None``.

.. autoclass:: nav.web.info.searchproviders.SearchResult
