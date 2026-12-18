:diataxis: mixed
:audience: developer

=====================
Hacker's guide to NAV
=====================

If you are contributing code to Network Administration Visualized,
please read this first.


Contributing to NAV
===================

Originally, NAV was a closed source project, initiated by the Norwegian
University of Science and Technology (NTNU), and eventually sponsored by Sikt
(back then, known as *Uninett*) on behalf of the Norwegian higher education
community.  In 2004, however, NTNU and Sikt started distributing NAV under the
*GNU General Public License*, making it a truly free software system.

While Sikt is still the main contributor to NAV, developing NAV to support the
needs of the Norwegian higher education community, contributions from third
parties are highly appreciated.

We communicate mainly through GitHub_ issues, discussions and pull requests.
The mailing lists remain an alternative for those who prefer email. At times,
Sikt also arranges workshops and gatherings for its customers: Norwegian
universities, university colleges and research institutions.

To contribute:

Go to https://nav.uninett.no/ and

* If you prefer email, join the mailing lists. The ``nav-dev`` mailing list
  in particular is for discussing NAV development.
* Get a copy of the latest development sources by cloning the
  Git-repository at GitHub_.
* Take a look at the `project reports from previous development projects at
  NTNU <https://nav.uninett.no/wiki/navprojects>`_ (NAVMe, NAVMore, tigaNAV
  and others) - design specifications and other useful bits of historic NAV
  information is mostly to be found in these. Unfortunately, some of the
  oldest project documentation is in Norwegian only. Do not hesitate to ask
  for help on GitHub or the mailing lists.

.. _submitting_patches:

Submitting pull requests / patches
----------------------------------

Unless you are submitting one-off fixes for bugs and small issues,
please take the time to discuss your change proposals with us first. This will
increase the chances of having your patches accepted. We prefer a `GitHub
issue`_ or `GitHub discussion`_ for this, but the ``nav-dev`` mailing list is
also an option.

Base your patches on the relevant Git branches. If you are submitting
a patch for a bug that affects the *latest stable series*, base your patch
on that series branch (``<major>.<minor>.x``). Base everything else on the
``master`` branch.

Please submit your changes in the form of a **pull request** against the
`official NAV Github repository`__. From there, we can review and
comment on your changes. The entire CI test suite will be automatically
run against your pull request, unless it only changes the documentation, and
the automatic CLA signing process is initiated by the CLA Assistant.

.. _pr-expectations:

What we expect from a pull request
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Reviewing takes time, and our reviewers are few. To make the best use of
their time, every pull request should:

* **Follow the pull request template.** GitHub pre-fills the description of
  a new pull request with our template. Fill in the description and the
  contributor checklist. Only check the boxes for things you have actually
  done. If an item does not apply, strike through the whole item, checkbox
  included. For example: ``* ~~[ ] Item text~~``. GitHub then leaves it out
  of the task count, so the count only includes items that apply. If you
  leave an item unchecked for any other reason, explain why below it.
* **Explain what the change does, and why.** Link to the issue it fixes, using
  ``Fixes #<issue number>``. If the linked issue explains everything, you can
  keep the description short.
* **Be fully understood by its author.** You should be able to explain every
  change in your pull request. You should also answer review comments
  yourself.
* **Be based on the correct branch**, as explained above.
* **Add or amend tests** for new or changed code. See `Testing and Continuous
  Integration`_.
* **Include a changelog fragment** in most cases. See `Adding a changelog
  entry`_.
* **Follow our coding style**, and add the license boilerplate header to new
  Python files. See `Coding style`_ and `Python boilerplate headers`_.
* **Have well-written commit messages.** See `Commit messages`_.
* **Update the documentation** if the change affects how NAV is installed,
  configured or used.
* **Tell reviewers how to observe the change**, unless a linked issue already
  does. List the commands to run, the URLs to visit or the steps to take in
  the web interface. Changes to the user interface should include
  screenshots from before and after the change.

.. _commit-messages:

Commit messages
~~~~~~~~~~~~~~~

Years from now, the commit log may be the only explanation of why the code
looks the way it does. Please follow the guidelines in `How to Write a Git
Commit Message`_. In short:

* The subject line completes the sentence "If applied, this commit will ...".
* The subject line starts with a capital letter, does not end with
  punctuation, and is 50 characters or less.
* A blank line separates the subject from the body, and the body is wrapped
  at 72 characters.
* The body explains *why* the change was made, whenever the subject line and
  the diff do not make that obvious.

We prefer a series of small, focused commits over one large commit.
``fixup!`` and ``amend!`` commits are fine while a pull request is under
review, but they must be squashed before it is merged. The CI check *Ensure
no fixup! or amend! commits are present* will fail until they are.

.. _ai-contributions:

AI-assisted contributions
~~~~~~~~~~~~~~~~~~~~~~~~~

You are welcome to use AI tools when contributing to NAV. That includes coding
agents and large language models. However:

* **You are the author.** Every contributor must sign our `Contributor License
  Agreement`_ before we can merge their work. An AI tool cannot sign it, and
  it cannot be held responsible for a contribution. AI tools can therefore not
  be credited as authors. Do not add a ``Co-authored-by`` trailer (or similar)
  that names an AI tool.
* **You must understand your contribution**, as explained above. Code written
  by an AI tool is no exception.
* **A human must be in the loop.** We may close pull requests that an agent
  has opened on its own, with no human prepared to take part in the review.
* **Disclosure is appreciated.** If AI tools did a significant part of the
  work, please say so in the pull request description. It helps reviewers know
  what to look for.

All the other guidelines on this page apply equally to AI-assisted
contributions.

.. _closing-prs:

Pull requests that do not follow these guidelines
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Maintainers may close a pull request without a detailed review if it does
not follow the guidelines above. Examples are a pull request that ignores the
template, or one whose author cannot explain the change. This is not a
judgment of you as a contributor. Once you have addressed the problems, feel
free to open a new pull request. You can also ask us to reopen the old one.

.. _pr-expectations:

What we expect from a pull request
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Reviewing takes time, and our reviewers are few. To make the best use of
their time, every pull request should:

* **Follow the pull request template.** GitHub pre-fills the description of
  a new pull request with our template. Fill in the description and the
  contributor checklist. Only check the boxes for things you have actually
  done. If an item does not apply, strike through the whole item, checkbox
  included. For example: ``* ~~[ ] Item text~~``. GitHub then leaves it out
  of the task count, so the count only includes items that apply. If you
  leave an item unchecked for any other reason, explain why below it.
* **Explain what the change does, and why.** Link to the issue it fixes, using
  ``Fixes #<issue number>``. If the linked issue explains everything, you can
  keep the description short.
* **Be fully understood by its author.** You should be able to explain every
  change in your pull request. You should also answer review comments
  yourself.
* **Be based on the correct branch**, as explained above.
* **Add or amend tests** for new or changed code, and name them according to
  our convention. See `Testing and Continuous Integration`_ and `Naming
  tests`_.
* **Include a changelog fragment** in most cases. See `Adding a changelog
  entry`_.
* **Follow our coding style**, and add the license boilerplate header to new
  Python files. See `Coding style`_ and `Python boilerplate headers`_.
* **Have well-written commit messages.** See `Commit messages`_.
* **Update the documentation** if the change affects how NAV is installed,
  configured or used.
* **Tell reviewers how to observe the change**, unless a linked issue already
  does. List the commands to run, the URLs to visit or the steps to take in
  the web interface. Changes to the user interface should include
  screenshots from before and after the change.

.. _commit-messages:

Commit messages
~~~~~~~~~~~~~~~

Years from now, the commit log may be the only explanation of why the code
looks the way it does. Please follow the guidelines in `How to Write a Git
Commit Message`_. In short:

* The subject line completes the sentence "If applied, this commit will ...".
* The subject line starts with a capital letter, does not end with
  punctuation, and is 50 characters or less.
* A blank line separates the subject from the body, and the body is wrapped
  at 72 characters.
* The body explains *why* the change was made, whenever the subject line and
  the diff do not make that obvious.

We prefer a series of small, focused commits over one large commit.
``fixup!`` and ``amend!`` commits are fine while a pull request is under
review, but they must be squashed before it is merged. The CI check *Ensure
no fixup! or amend! commits are present* will fail until they are.

.. _ai-contributions:

AI-assisted contributions
~~~~~~~~~~~~~~~~~~~~~~~~~

You are welcome to use AI tools when contributing to NAV. That includes coding
agents and large language models. However:

* **You are the author.** Every contributor must sign our `Contributor License
  Agreement`_ before we can merge their work. An AI tool cannot sign it, and
  it cannot be held responsible for a contribution. AI tools can therefore not
  be credited as authors. Do not add a ``Co-authored-by`` trailer (or similar)
  that names an AI tool.
* **You must understand your contribution**, as explained above. Code written
  by an AI tool is no exception.
* **A human must be in the loop.** We may close pull requests that an agent
  has opened on its own, with no human prepared to take part in the review.
* **Disclosure is appreciated.** If AI tools did a significant part of the
  work, please say so in the pull request description. It helps reviewers know
  what to look for.

All the other guidelines on this page apply equally to AI-assisted
contributions.

.. _closing-prs:

Pull requests that do not follow these guidelines
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Maintainers may close a pull request without a detailed review if it does
not follow the guidelines above. Examples are a pull request that ignores the
template, or one whose author cannot explain the change. This is not a
judgment of you as a contributor. Once you have addressed the problems, feel
free to open a new pull request. You can also ask us to reopen the old one.


Contributor License Agreement
-----------------------------

To contribute code to NAV, you need to sign our contributor license
agreement, straightforwardly based on The Free Software Foundation's
`Fiduciary License Agreement 2.0
<https://fsfe.org/activities/ftf/fla.en.html>`_.

To streamline the process, we ask that you *sign it digitally*, as part
of the GitHub pull request process. We have implemented this process
through the help of `CLA assistant`_. The assistant will allow you to
digitally sign the agreement using your Github account. If you create a
pull request against the NAV repository and have not previously signed
our agreement, the assistant will automatically post a comment on your
pull request with instructions on how to do so.

`The full agreement text can be read directly from the GitHub gist used
by the CLA assistant.
<https://gist.github.com/lunkwill42/0ee830087cb7c4ebfab814d34f406ef5>`_


Rationale
~~~~~~~~~

NAV is a software project primarily made by Sikt. Sikt is a government agency
that provides shared services in research and education in Norway, which
includes operating Norway's national research and education network.

Due to our experiences with FOSS license compatibility issues, and with
switching the 20-year old NAV project explicitly from the GPLv2 to the
GPLv3 license, we have decided to implement a *contributor license
agreement* for NAV. This will help us ease the transition if we in the
future find we need to switch to yet another FOSS license to keep the
project going.

For the sake of transparency, we've chosen FLA-2.0, which is a fairly
standardized agreement. If you already know the terms of the FLA-2.0,
you won't need to read an entirely new license agreement just to
contribute to NAV.

.. _CLA assistant: https://cla-assistant.io/

Adding a changelog entry
------------------------

We are using `towncrier`_ to automatically produce the changelog from separate files
at the time of a release. These files can be found in the folder :file:`changelog.d/`.
Every entry should explain what a change does in terms its audience will
understand. Depending on the change, that audience may be NAV users or NAV
developers.

When creating a pull request you should also add such a file. This includes
changes that affect NAV developers, not just NAV users. Some changes need no
changelog entry, but there is no fixed rule for which ones. When in doubt, add
one. The reviewer has the final say.

The name of the file consists of three parts separated by a period:

1. The identifier: either the issue number (in case the pull request fixes that issue)
   or the pull request number. If you don't want to add a link to the resulting
   changelog entry then a + followed by a unique short description.
2. The type of the change: we use security, removed, deprecated, added, changed and
   fixed.
3. The file suffix, e.g. .md, towncrier does not care which suffix a fragment has.

So an example for a file name related to an issue/pull request would be
:file:`214.added.md` or for a file without corresponding issue
:file:`+fixed-pagination-bug.fixed.md`.

This file can either be created manually with a file name as specified above and the
changelog text as content or you can use towncrier to create such a file as following:

.. code-block:: console

   $ towncrier create -c "Changelog content" 214.added.md

When opening a pull request there will be a check to make sure that a news fragment is
added and it will fail if it is missing. If a change needs no changelog
entry, the ``nonews`` label must be added to the pull request to skip the
check. Only maintainers can add labels. If you are an external contributor,
explain in the pull request why you think no entry is needed. A maintainer
will add the label if they agree.

.. _towncrier: https://towncrier.readthedocs.io/


Directory layout
================

A rough guide to the source tree:

=================================  =================================================================
Directory                          Description
=================================  =================================================================
:file:`contrib/`                   User contributed NAV tools. NAV doesn't depend on these, and any
                                   maintenance of them is left up to the original developers. We do
                                   not offer support for these tools.
:file:`doc/`                       User and developer documentation.
:file:`tests/`                     Automated tests.
:file:`tools/`                     Scripts for aiding in various development, build and release
                                   processes.
:file:`python/`                    Python source code.
:file:`python/nav/etc/`            Example/initial configuration files.
:file:`python/nav/web/sass/`       SCSS stylesheets.
:file:`python/nav/web/static/`     Static media such as CSS stylesheets, images and JavaScript to be
                                   served by a webserver.
:file:`python/nav/web/templates/`  Main/global Django HTML templates. More be located in individual
                                   sub-packages/Django apps.
:file:`python/nav/models/sql`      SQL schema definitions.
=================================  =================================================================


Development languages and frameworks
====================================

All NAV back-end code is written in **Python**. The web-based user
interface is implemented using the Python-based **Django** framework. In
addition, there is an increasing amount of **Javascript** in the web-based
user interface.

If you wish to contribute something really useful that doesn't use Python,
we may consider including it in the :file:`contrib/` directory.


Coding style
============

NAV code should adhere to the Python style guide documented in
:pep:`8`. Ruff_ and SonarCloud_ are used to automatically validate much of
these coding styles in our CI system.

More importantly, all Python code in NAV is automatically formatted using
Ruff_, a great tool for both linting and automatically formatting your code,
obviating the need for discussing most coding style issues in code reviews.

Conventions for writing good Python documentation strings (a.k.a. "docstrings")
are immortalized in :pep:`257`.

Much of the legacy NAV code was, however, written without using any specific
guidelines for coding style. While all the old code has been formatted
automatically using Ruff_, other :pep:`8` conventions aren't necessarily
enforced here. We always accept patches that clean existing code.

Pre-commit hooks and Ruff
-------------------------

To ensure all Python code is automatically formatted using Ruff_, we employ
the pre-commit_ framework. This framework ensures our pre-commit rules (as
specified in :file:`.pre-commit-config.yaml`) are run when you issue the ``git
commit`` command. This includes automated formatting and simple linting rules to
uphold our coding standards.

Once you have checked out the NAV source code repository from Git, run the
following commands to enable our pre-commit hooks:


.. code-block:: sh

   pip install pre-commit
   pre-commit install

If your Python code is not already formatted according to Ruff's rules when you
issue ``git commit``, your code will be automatically formatted using Ruff, and
the commit will initially fail, allowing you to inspect the automated changes
before attempting to commit again.

.. note:: The NAV codebase has been reformatted multiple times using automated
          tools. Every commit that potentially reformats the whole codebase is
          listed in :file:`.git-blame-ignore-revs`. Git can be configured to
          explicitly ignore these formatting commits when running ``git
          blame``. See `this blog post for more information
          <https://www.moxio.com/blog/43/ignoring-bulk-change-commits-with-git-blame>`_.
          *TL;DR*: Run :samp:`git config blame.ignoreRevsFile
          .git-blame-ignore-revs`

Python boilerplate headers
--------------------------

We will only accept code into NAV if it can be licensed under GPL v3.  Each
Python source code file should contain the following boilerplate at the top::

    #
    # Copyright (C) 2018,2019 You or your employer
    #
    # This file is part of Network Administration Visualized (NAV).
    #
    # NAV is free software: you can redistribute it and/or modify it under the
    # terms of the GNU General Public License version 3 as published by the Free
    # Software Foundation.
    #
    # This program is distributed in the hope that it will be useful, but WITHOUT
    # ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
    # FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
    # more details.  You should have received a copy of the GNU General Public
    # License along with NAV. If not, see <http://www.gnu.org/licenses/>.
    #

In this case, *"Somebody"* is normally you personally, or your employer,
depending on who legally owns the copyright of your contribution.

If a file uses non-ASCII characters, it **must** be encoded as *UTF-8*, and an
encoding statement should be inserted at the top::

    # -*- coding: utf-8 -*-

Javascript
----------

When writing Javascript code, try to focus on modules, not pages. If the
code is HTML-related, it should take selectors or objects as input and
concern itself solely about those. This makes for much easier testing and
reuse. And of course - write the tests first.

When the module is done you write a controller for the page that plugs the
needed plugins to the page elements. This should fail gracefully if the
needed elements are not present.

NAV's Javascript uses RequireJS_ - use this to create modules and specify
dependencies.

To avoid stale cached JavaScript while developing, see
:ref:`javascript-avoiding-caching`.

CSS
---

NAV uses Sass for styling. If you want to modify the styling,
you can do so by editing the SCSS files in the :file:`python/nav/web/static/scss`
directory. To build the CSS assets, you will need to have Node.js
and npm installed. Once you have these installed, you can run
the following command to build the CSS files::

  npm install
  npm run build:sass

This will build the CSS assets and place them in the :file:`python/nav/web/static/css`
directory. If you want to watch for changes in the SCSS files and rebuild the
CSS assets automatically, you can run the following command instead::

  npm run watch:sass



Database
========

NAV uses *PostgreSQL* as its database backend.  Namespaces (schemas) are
employed to logically group tables and relations.  NAV versions prior
to 3.5 employed separate PostgreSQL databases instead of namespaces.

The namespaces currently in use are:

=========  ===================================================================
Namespace  Description
=========  ===================================================================
manage     The core knowledge database of NAV, containing all sorts of
           information about the monitored IP Devices, events, alerts,
           network topology and machine tracking data.
profiles   Contains NAV user accounts and groups, user preferences and alert
           profiles.
logger     Anything related to NAV's syslog parser/browser system.
arnold     The port detention system Arnold stores it's data here.
radius     Radius accounting logs, updated directly by FreeRadius' PostgreSQL
           module.
=========  ===================================================================

.. note:: **Django vs. the database schema**

          NAV existed long before Django, which was "shoe-horned" into the
          legacy NAV application at a later stage. As a consequence of this,
          NAV is quite tied to PostgreSQL as the database backend, and does not
          always present itself as as a typical Django application.

	  The most obvious difference, is that NAV does not employ Django's ORM
	  for defining the initial schema or the schema migrations. NAV
	  implements its schema definitions as pure SQL scripts, and implements
	  a home-grown system for schema migrations, which also written as pure
	  SQL.


Connecting to the database (Python)
-----------------------------------

Raw SQL / Legacy database connections
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To obtain a raw SQL connection to the NAV database, use the legacy API
accordingly, e.g.::

    import nav.db
    # Get a connection to the NAV database
    connection = nav.db.getConnection('default')

The above code will open a connection to NAV's database, or, if a
previous connection with these parameters is already open in the current
process, returns the already existing connection from a connection
pool.

The ``default`` parameter is there for legacy reasons; it specifies the
name of a subsystem. The :file:`db.conf` file allows configuration of
separate database users for each subsystem (known as a *script* in
:file:`db.conf`) of NAV. The default :file:`db.conf` file specifies a
database user for a subsystem called ``default``, and also specifies the
same database user for all known subsystem names. At present, using a
subsystem name that is not configured in :file:`db.conf` will cause
:py:func:`nav.db.getConnection()` to revert to using the ``default`` name.

Django ORM
~~~~~~~~~~

Since version 3.5, NAV has provided Django ORM models for its database.
Unless you have very specific requirements, only solvable by using pure
SQL, you would be best served by accessing the database via the Django
ORM.

Most of these models are defined in submodules in in the
:py:mod:`nav.models` package (since NAV was not originally divided into
separate "Django applications").


Changing the schema / migrations
--------------------------------

The baseline schema is located in :file:`python/nav/models/sql/baseline/` - the
:program:`navsyncdb` program is responsible for running this when creating
a new database. To make a schema change, you **do not** change the
baseline, but go to the :file:`python/nav/models/sql/changes/` directory and create a new
schema change script there.

Schema change scripts as numbered, using the following pattern::

    sc.<major>.<minor>.<point>.sql

The ``<major>`` and ``<minor>`` numbers are those of the release series your
branch belongs to. On ``master``, that is the upcoming feature release, never a
series that has already been released. On a stable branch, such as ``5.19.x``, it
is the branch's own series.

The ``<point>`` number is a sequence id. Pick a number higher than that of every
existing script in the same series, even if there are gaps in the sequence.
:program:`navsyncdb` refuses to apply a script that is older than the newest one
already applied to the database, unless it is forced to by the ``-o`` option.

Remember these points when creating a schema change script:

* Create separate change scripts for unrelated schema changes.
* Remember to write SQL to **migrate** existing data, if necessary.
* Do not use transactional statements - :program:`navsyncdb` will take care
  of that.

To apply your change scripts, just run :program:`navsyncdb`. It will look
inside the ``schema_change_log`` table to see which change scripts have
already been applied, and it will detect your new change script and apply
this to the database.

.. NOTE:: When changing the schema, don't forget to update the Django
          models in the :py:mod:`nav.models` package. An integration
          test exists to verify that the Django models can at least be used
          to run proper SELECT statements against the database.

.. WARNING:: Do not set ``OWNER`` on anything in the schema!
          If using Django's own migration system to generate a schema
          for you (via sqlmigrate) or some other helper, you will have to look
          for and alter or remove any lines that explicitly set OWNER.

          For Django that is any line looking like this:

          ``ALTER TABLE some_tablename OWNER TO something;``


Version Control
===============

NAV uses Git_ for distributed version control. The official repository
is located at GitHub_ . Fork that and submit pull-requests for review.


Push access
-----------

Push access to the official repositories is limited to developers
employed or commissioned by Sikt.

Testing and Continuous Integration
==================================

Much of NAV is **legacy code**, as defined by *Michael C. Feathers*: "Code that
has no tests".  Our goal is to improve this, and since about 2010 our test
coverage has been slowly increasing. As of September 2024, our coverage is
over 60%, and we aim to increase it further.

All test suites (except those for Javascript) are located in the
:file:`tests/` subdirectory.

Running tests
-------------

We use pytest_ as our test runner, and tox_ to enable running the test suites
in matrix environments for different combinations of Python and Django
versions. Our test suite is divided into two parts (``unittests`` and
``integration``).  The unit test suite can usually be run just fine from your
local computer as long as tox_ and pytest_ are available.  The integration test
suite (which includes functional Playwright-based browser tests) requires
access to a PostgreSQL server.  The standard ``PG*`` environment variables
(``PGHOST``, ``PGPORT``, ``PGUSER``, ``PGPASSWORD``) must point to a user with
``CREATEDB`` privileges, as the test setup will create a temporary database.
The project's devcontainer takes care of all of this out of the box.  Beyond
PostgreSQL, each conftest configures the remaining environment automatically
via :file:`tests/setup_test_config.py`.

To run integration tests (including functional browser tests):

.. code-block:: console

   $ tox run -e integration-py311-django52
   ...

To run only the functional browser tests:

.. code-block:: console

   $ tox run -e integration-py311-django52 -- tests/functional
   ...

.. _test-naming:

Naming tests
------------

A test's name should say what behavior it checks, so that a failing test tells
you what went wrong. Python test functions and methods are named after this
pattern:

.. code-block:: text

   test_given_<state>_when_<event>_then_<subject>_should_<outcome>

* ``given_<state>`` describes a state that is set up before the test acts.
* ``when_<event>`` describes something that happens, or a state (see below).
* ``<subject>`` is what is being tested. Use ``it`` if the test class already
  names the function under test. Otherwise, use the function's name.
* ``<outcome>`` is what the subject should do, or what should be true
  afterwards.

You can leave out either the ``given`` part or the ``when`` part, but not
both. One of them is usually enough. There is no need to agonize over which
one to use, since ``when`` reads naturally for states too:

.. code-block:: python

   class TestHasOverdueCallbacks:
       def test_when_queue_is_empty_then_it_should_return_false(self, engine): ...


   class TestLoadNewEventsYieldBehavior:
       def test_when_callbacks_are_overdue_then_it_should_break_early(self, engine): ...

Use both parts when a test sets up a state and then triggers an event. The
event must be something other than a call to the subject:

.. code-block:: python

   def test_given_cached_entry_when_ttl_has_passed_then_get_should_return_none(): ...

A ``when`` part that only describes a call to the subject repeats the subject.
In a ``TestRefresh`` class, ``test_given_expired_token_then_it_should_raise_error``
says everything that
``test_given_expired_token_when_refreshing_then_it_should_raise_error`` does.

Descriptive names get long, and that is fine. Ruff complains about lines that
exceed the line length limit (rule E501). A long test name can make a ``def``
line do that. Such a name is a good reason to break the rule, so don't shorten
the name to please the linter. Instead, silence the rule for that line by
adding ``# noqa: E501`` to it:

.. code-block:: python

   def test_given_unreachable_device_when_poll_times_out_then_get_should_retry_with_exponential_backoff(  # noqa: E501
       device,
   ): ...

Much of NAV's test suite predates this convention, so many existing tests do
not follow it. New tests should. Renaming existing tests is also worthwhile
when you are changing those tests or the code they cover anyway.

When a pull request adds tests whose names do not follow the convention, our
CI posts a comment that lists them. The comment does not block the pull
request. The check verifies the structure of a name, but it cannot tell
whether the name describes the test well. It is only a guideline, and it will
sometimes be wrong. Whether a test name is acceptable is at the reviewer's
discretion.

You can run the same check locally before pushing. Use the branch your pull
request targets as the base, and make sure your copy of it is up to date:

.. code-block:: console

   $ python3 checks/check_test_names.py --base master


Javascript testing
------------------

For JavaScript code, we use Karma_ as a testrunner, Mocha_ as the
testing framework and Chai_ as the assertion library. Assuming you are
inside the Docker CI image:

.. code-block:: sh

   tox -e javascript

This will take care of installing the required JS modules using npm, and running the
test suite in headless Chrome.

All tests are located under :file:`python/nav/web/static/js/test/`. Create new tests
there. For syntax, assertions and related stuff take a look at the tests
already there and the relevant documentation linked above.



GitHub and Continuous Integration
---------------------------------

We use `GitHub Actions`_ workflows for continuous integration testing of
NAV. Multiple workflows are defined in :file:`.github/workflows/`. Most
of these are automatically run every time a change is pushed to a branch
in the offical NAV Github repository, or when a pull request is opened
against this repository.

Development environments
========================

A complete NAV development environment has many dependencies, and not all are
necessarily easy to satisfy on an arbitrary developer's computer.  We have
therefore built different development environment specifications, which should
make running NAV for development smoother.

1. A `devcontainers`_ specification, which integrates more smoothly into most
   popular IDEs for Python developers (such as PyCharm or VS Code). This is the
   setup most NAV developers use today. Read :doc:`using-devcontainers` for
   further instructions.
2. A more lightweight variant uses docker compose only for graphite and
   the database, while NAV itself runs in a local virtualenv.  It suits
   developers who prefer to work without an IDE or with an IDE that does not
   support devcontainers. Read :doc:`using-minimal-docker` for further
   instructions.
3. The oldest of these is a plain docker compose specification running
   everything in containers. Read :doc:`using-legacy-docker` for further
   instructions.

   .. note:: This method is deprecated, please switch to one of the others.


Tips and tricks
===============

Make fixtures for integration testing
-------------------------------------

Use pytest fixtures to create test data for integration tests. Fixtures can
depend on other fixtures, as shown in this example from
:file:`tests/integration/conftest.py`:

.. code-block:: python

   @pytest.fixture()
   def localhost(management_profile):
       from nav.models.manage import Netbox, NetboxProfile

       box = Netbox(
           ip='127.0.0.1',
           sysname='localhost.example.org',
           organization_id='myorg',
           room_id='myroom',
           category_id='SRV',
       )
       box.save()
       NetboxProfile(netbox=box, profile=management_profile).save()
       yield box
       box.delete()

The ``localhost`` fixture depends on ``management_profile``, which pytest
automatically creates first. Shared fixtures like these in :file:`conftest.py`
can be used across multiple test modules.

Fixtures that create database objects should in many cases depend on the ``db``
fixture (either directly or transitively through another fixture). This wraps
each test in a database transaction that is rolled back after the test
completes, so explicit cleanup code is not strictly necessary:

.. code-block:: python

   @pytest.fixture
   def my_netbox(db):
       box = Netbox(...)
       box.save()
       yield box
       # No cleanup needed - transaction is rolled back automatically

Use ``get_or_create`` for objects that might already exist in the test database
(e.g. rooms or organizations created by :file:`test-data.sql`).

Force the custom Django 500 error handler to run
------------------------------------------------

If working on the custom Django 500 error handler view,
:py:func:`nav.django.views.custom_500`, a 500 error can be produced
intentionally by browsing the URI ``/500/`` on your NAV installation. This view
will by default only be available when logged in as a NAV administrator.

.. _GitHub: https://github.com/Uninett/nav
__ Github_
.. _GitHub issue: https://github.com/Uninett/nav/issues
.. _GitHub discussion: https://github.com/Uninett/nav/discussions
.. _RequireJS: http://requirejs.org/
.. _Git: https://git-scm.com/
.. _pytest: http://pytest.org/
.. _tox: https://tox.readthedocs.io/en/latest/
.. _Node.js: http://nodejs.org/
.. _GitHub Actions: https://docs.github.com/en/actions
.. _Karma: https://github.com/karma-runner/karma-mocha
.. _Mocha: http://mochajs.org/
.. _Chai: http://chaijs.com/
.. _pre-commit: https://pre-commit.com/
.. _Ruff: https://docs.astral.sh/ruff/
.. _SonarCloud: https://sonarcloud.io/
.. _devcontainers: https://containers.dev/
.. _How to Write a Git Commit Message: https://cbea.ms/git-commit/
