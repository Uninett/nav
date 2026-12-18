:diataxis: how-to
:audience: operator

===============================
 Install from source on Debian
===============================

.. highlight:: sh

This details what the Debian package does for you automatically.
Adapt this if you can't use an official ``.deb`` or need to install on
something that isn't Debian-based.

.. note:: This howto is based on Debian 13 (Trixie).

1. OS dependencies
==================

First get the following OS packages::

   apt-get install -y python3-pip python3-venv python3-wheel git postgresql apache2 libapache2-mod-wsgi-py3 libsnmp40t64 nodejs npm cron


2. Get the source
=================

Get the source::

   git clone https://github.com/Uninett/nav.git
   cd nav

You might want to choose your version now, otherwise you'll be installing the
bleeding edge `master` branch. All release versions have git tags, so you can
easily find and checkout the latest stable version (although these instructions
are not valid for versions of NAV prior to 4.9). Use ``git tag`` to list the
available tags, and ``git checkout x.y.z`` to checkout version ``x.y.z``.


3. NAV/Python dependencies
==========================

To install NAV's Python requirements::

   apt-get install -y libpq-dev libjpeg-dev libz-dev libldap2-dev libsasl2-dev

4. Install NAV itself
=====================

Note: Running ``pip install`` will most likely require you to be running in a virtual environment.
A basic one can be created and activated like this::

   python3 -m venv /opt/nav
   source /opt/nav/bin/activate

Use a location readable by the ``postgres``, ``navcron`` and Apache users, not
e.g. :file:`/root`.

The compiled CSS is not part of the source code, so build it before installing
NAV::

   npm install
   npm run build:sass

Then install NAV::

   pip install -c constraints.txt .
   nav config install /etc/nav

.. tip::

   You can override the default configuration search path by setting the
   :envvar:`NAV_CONFIG_DIR` environment variable to point to a directory
   containing your NAV configuration files. When set, this directory will be
   searched with highest priority, before any of the default locations.

The configuration files are now found in :file:`/etc/nav/`. Verify that NAV can
actually find :file:`nav.conf`::

   nav config where

5. Build the docs
=================

If you like, you can build the complete HTML documentation using::

   pip install --group docs -c constraints.txt
   sphinx-build doc/ build/sphinx/html/

To serve it on your NAV web server, copy the :file:`html` directory into
place::

   sudo mkdir -p /usr/share/doc/nav
   sudo cp -r build/sphinx/html /usr/share/doc/nav/

6. Initialize the database
==========================

In :file:`/etc/nav/db.conf` there should be an option called
``userpw_nav``. Choose a password and append it here, then run::

   sudo -u postgres /opt/nav/bin/navsyncdb -c

The full path is needed, because ``sudo`` resets :envvar:`PATH`.

You should now have a database ``nav`` with a user ``nav``.


7. Create users and groups
==========================

Create a ``navcron`` user and a corresponding group for NAV to run as::

   sudo addgroup --system nav
   sudo adduser --system --home /usr/share/nav \
                --shell /bin/sh --ingroup nav navcron

You should also make sure ``navcron`` has permission to write log files, pid
files and various other state information. The same log directory as used
by the Debian package can be used here, but any permanent directory writable
by ``navcron`` will work::

   sudo mkdir -p /var/log/nav
   sudo chown navcron:nav /var/log/nav

Then change the ``LOG_DIR`` option in :file:`/etc/nav/nav.conf` to::

   LOG_DIR=/var/log/nav

Pid files can stay in :file:`/tmp`, as set by ``PID_DIR``, since they are not
needed after a reboot. If this causes problems, change ``PID_DIR`` to a
dedicated directory that is writable by ``navcron``.


Sending SMS messages using a locally attached GSM device
--------------------------------------------------------

If you want to use NAV's SMS functionality in conjunction with Gammu, you
should make sure the ``navcron`` user is allowed to write to the serial device
you've connected your GSM device to. Often, this device has a group ownership
set to the ``dialout`` group, so the easiest route is to add the ``navcron`` user
to the ``dialout`` group::

   sudo adduser navcron dialout


8. Ensure that a writeable uploads directory exists
===================================================

The NAV web ui allows you to upload and attach images to room and location
objects. These images will be stored in the file system, so NAV needs a
writeable directory to store them in (and from where the web server can serve
them).

We suggest::

   mkdir -p /usr/share/nav/var/uploads
   chown navcron:nav /usr/share/nav/var/uploads

Then, ensure you set this option in :file:`nav.conf`::

   UPLOAD_DIR=/usr/share/nav/var/uploads


9. Install the static resources
===============================

Run::

   django-admin collectstatic --settings=nav.django.settings

If your virtual environment is not activated, use the full path::

   /opt/nav/bin/django-admin collectstatic --settings=nav.django.settings

It'll respond with something like:

.. code-block:: console

    You have requested to collect static files at the destination
    location as specified in your settings:

        /usr/share/nav/www/static

    This will overwrite existing files!
    Are you sure you want to do this?

    Type 'yes' to continue, or 'no' to cancel:

Take note of the path (:file:`/usr/share/nav/www`, without the ``static``
subdir), as you'll need it in the next step and type :code:`yes` and hit
:kbd:`Enter`.

This will copy static files (css, javascript, images, fonts and similar) into
that path.


10. Configure Apache
====================

Copy the file :file:`/etc/nav/apache/apache.conf.example` to
:file:`/etc/nav/apache/apache.conf` and edit the defines inside the copy.

* ``document_root`` should be the path from step 9.
* ``documentation_path`` should be :file:`/usr/share/doc/nav`, if
  you built the docs in step 5. Apache serves the ``html`` subdirectory.
* ``nav_uploads_path`` is the upload path you created in step 8.
* ``nav_python_base`` should be where the ``nav`` Python module was installed,
  i.e. :file:`/opt/nav/lib/python3.13/site-packages`.
* ``nav_virtual_env`` should be uncommented and set to :file:`/opt/nav`.

We suggest creating a new Apache site config:
Inside a ``VirtualHost``-directive, add:

.. code-block:: apacheconf
   :caption: /etc/apache2/sites-available/nav.conf

   <VirtualHost *:80>
       ServerName nav.example.org
       ServerAdmin webmaster@example.org

       Include /etc/nav/apache/apache.conf
   </VirtualHost>

You should, of course, replace ``nav.example.org`` with a DNS name that your
server can actually be reached under.

Then, disable the default Apache site, enable the ``nav`` site, and enable
``mod_wsgi``, before restarting Apache::

   a2dissite 000-default
   a2ensite nav
   a2enmod wsgi
   systemctl reload apache2

You should now be able to browse the NAV web interface.

.. important:: You should always protect your NAV web site using SSL!



11. Installing and configuring Graphite
=======================================

NAV uses :xref:`Graphite` to store and retrieve time-series data. If you do not
already have a Graphite installation you wish to integrate with NAV, here is a
:doc:`separate guide on how to install and use Graphite with NAV on your Debian
system </howto/installing-graphite-on-debian>`.


Start using NAV
===============

You should now be ready to move on the the :doc:`/intro/getting-started` guide.
