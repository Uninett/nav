# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

This changelog format was introduced in NAV 5.4.0. Older changelogs can be
found in the [HISTORY](HISTORY) file.

This project uses [*towncrier*](https://towncrier.readthedocs.io/) and the changes for the upcoming release can be found in <https://github.com/Uninett/nav/tree/master/changelog.d/>.

<!-- towncrier release notes start -->

## [5.19.3] - 2026-12-15

### Security

- Fixed a remote code execution vulnerability, where a logged-in user, or a
  link followed by a logged-in user, could store a crafted status page filter
  that ran arbitrary code on the NAV server when the status page was opened.
  Saved status filters are now stored as plain data, and filters saved by
  earlier versions are ignored, with a warning on the status page for users who
  had one; see the release notes for the behaviour change this implies.
  (GHSA-g2c8-9m3p-28mr)

### Fixed

- The dashboard no longer sometimes fails to make widgets draggable because
  jQuery was loaded twice.
  ([#4187](https://github.com/Uninett/nav/issues/4187))
- Made auditlogging of account creation through remote user backend more
  similar to other account creation
  ([#4240](https://github.com/Uninett/nav/issues/4240))
- Report the actual reason when `nav` cannot read or update the crontab of the
  NAV user, instead of crashing with a traceback.
  ([#4267](https://github.com/Uninett/nav/issues/4267))
- Fixed broken summary in audit-log for remote-user account creation
  ([#4271](https://github.com/Uninett/nav/issues/4271))
- Fixed truncated software versions for some Juniper devices, such as SRX
  firewalls (e.g. `23.4R2` instead of `23.4R2-S8.13`). Expect one software
  upgrade event for each corrected device after upgrading NAV.
  ([#4286](https://github.com/Uninett/nav/issues/4286))
- Fixed Python warnings cluttering the command line help output embedded in the
  documentation. ([#4288](https://github.com/Uninett/nav/issues/4288))
- Removed a leftover debug `print()` from the `ALCATEL-IND1-PORT-MIB` sensor
  discovery. In multiprocess mode it wrote to the ipdevpoll worker's AMP
  channel, corrupting it and causing workers to be lost and jobs to fail.


## [5.19.2] - 2026-10-19

### Security

- Fixed a SQL injection vulnerability in the report subsystem, where filter and
  sort fields from a report URL reached the SQL query unescaped. These fields
  are now quoted as column names; see the release notes for the behaviour
  change this implies.
  ([GHSA-vq8x-6j3p-qqj2](https://github.com/Uninett/nav/security/advisories/GHSA-vq8x-6j3p-qqj2))
- Fixed a denial-of-service vulnerability in the report subsystem, where a
  report name in the URL was compiled as a regular expression; a crafted name
  could raise an error or consume excessive CPU. The name is now matched
  literally.
  ([GHSA-c365-jj25-8rh9](https://github.com/Uninett/nav/security/advisories/GHSA-c365-jj25-8rh9))
- Fixed cross-site scripting vulnerabilities in the report subsystem. Report
  cell data, including request-supplied extra column names, reached the browser
  unescaped, and request-supplied `uri_`/`url_` parameters could inject
  `javascript:` links. Cell data is now HTML-escaped, and report links and
  extra columns are taken only from report configuration. See the release notes
  for the behaviour change this implies.
  ([GHSA-8gqp-wvmf-4hjj](https://github.com/Uninett/nav/security/advisories/GHSA-8gqp-wvmf-4hjj))

### Fixed

- Made SeedDB show a more readable error message when checking connectivity of
  management profiles that have no connectivity check
  ([#3275](https://github.com/Uninett/nav/issues/3275))
- Sensor graphs in the room sensors tab and in the sensor dashboard widget now
  show their axes and range slider correctly when the page loads.
  ([#3409](https://github.com/Uninett/nav/issues/3409))
- Fixed the audit log recording a copied IP device as an edit of the original,
  instead of as a newly created device"
  ([#4017](https://github.com/Uninett/nav/issues/4017))
- Fixed dashboards being allowed to have empty or whitespace-only names.
  Existing dashboards with blank names are renamed to "New dashboard" on
  upgrade. ([#4061](https://github.com/Uninett/nav/issues/4061))
- Fixed widgets rendering blank when they fail to load
  ([#4164](https://github.com/Uninett/nav/issues/4164))
- Fixed status widget showing blank when the default admin user was
  locked/deactivated ([#4165](https://github.com/Uninett/nav/issues/4165))
- Fixed showing insecure password banner on accounts from REMOTE USER when
  password is empty ([#4172](https://github.com/Uninett/nav/issues/4172))
- Dashboard widgets using ajax to refresh no longer refresh twice as often
  after being edited and saved.
  ([#4199](https://github.com/Uninett/nav/issues/4199))


## [5.19.1] - 2026-09-24

### Fixed

- The browsable REST API no longer loads Bootstrap CSS from an external CDN, so
  it renders correctly on air-gapped/offline clients.
  ([#4089](https://github.com/Uninett/nav/issues/4089))
- Pinned `junos-eznc` below 2.8.1 to keep PortAdmin and SeedDB working for
  IPv6-addressed Juniper devices, until napalm brackets IPv6 hosts.
  ([#4119](https://github.com/Uninett/nav/issues/4119))
- Fixed the shipped OIDC `authentication.toml` example, which was rejected by
  config validation; OIDC providers now accept an entry-level `scope` setting
  like social providers do.
  ([#4121](https://github.com/Uninett/nav/issues/4121))
- Fixed a `UnicodeDecodeError` that could prevent ipdevpoll from loading
  `ipdevpoll.conf` under a non-UTF-8 locale such as `LANG=C`. Configuration
  files read by ipdevpoll and several other subsystems are now decoded as UTF-8
  regardless of the system locale.
  ([#4132](https://github.com/Uninett/nav/issues/4132))
- Add test dependency `cryptography` - `snmpsim` uses `pysnmp` which uses
  `cryptography`, but only declares it as *development* dependency
  ([#4162](https://github.com/Uninett/nav/issues/4162))
- `REMOTE_USER`/SSO authentication works again. Since NAV 5.17.0 the configured
  variable was ignored entirely, and every visitor was silently treated as the
  anonymous default account.
  ([#4168](https://github.com/Uninett/nav/issues/4168))
- Fixed intermittently broken widget drag-and-drop on dashboards, caused by a
  race between dashboard loading and JavaScript initialization.
  ([#4180](https://github.com/Uninett/nav/issues/4180))


## [5.19.0] - 2026-07-06

### Removed

- Stopped supporting Python versions older than 3.11
  ([#3994](https://github.com/Uninett/nav/issues/3994))
- Removed `tomli` dependency ([#3996](https://github.com/Uninett/nav/issues/3996))

### Added

- The ipdevpoll `cam` plugin can now optionally log CAM records for switch
  ports connected to _unmanaged_ neighbors, so that Machine Tracker can locate
  both the unmanaged device itself and any end hosts behind it. For now, this
  must be explicitly enabled: See the `[cam]` section in the ipdevpoll
  reference docs for details.
  ([#2915](https://github.com/Uninett/nav/issues/2915))
- `navtopology --l2` now logs a per-run summary line to `navtopology.log` with
  phase timings, per-source resolved-link counts, and database write counts.
  Per-edge DEBUG lines from the reducer are also tagged with the heuristic that
  produced each resolution.
  ([#4067](https://github.com/Uninett/nav/issues/4067))
- The interface details page now shows the full aggregate and stacking
  hierarchy as a tree, surfacing the derived layer-2 topology (including
  per-member MLAG neighbours) even when the link is recorded on a lower-layer
  member port rather than the aggregate itself.
  ([#4081](https://github.com/Uninett/nav/issues/4081))
- Collect Juniper DOM threshold values as sensors
  ([#2340](https://github.com/Uninett/nav/issues/2340))
- Added API endpoint for getting, creating and deleting maintenance tasks
  ([#2927](https://github.com/Uninett/nav/issues/2927))
- Room aliases are now shown as tooltips in IP device info
  ([#3881](https://github.com/Uninett/nav/issues/3881))
- Added new column to user admin tool user list to show which users have
  enabled 2-factor authentication
  ([#4005](https://github.com/Uninett/nav/issues/4005))
- Added `navdashboard` CLI tool for listing, exporting and importing dashboards
  ([#4028](https://github.com/Uninett/nav/issues/4028))
- Added REST API endpoint for organizations at `api/organization/`
- Added read-only REST API endpoint for router port information at
  `api/gwportprefix/`

### Changed

#### User-visible changes

- Upgraded Django from 4.2 to 5.2. Remove unused `pytz` dependency. Changed
  minimum required PostgreSQL version to 14.
  ([#3958](https://github.com/Uninett/nav/issues/3958))
- Upgraded Sphinx version to 9.0.4
  ([#3950](https://github.com/Uninett/nav/issues/3950))
- Excluded JavaScript test files from installed package.
  ([#3916](https://github.com/Uninett/nav/issues/3916))
- Improved the usability of the two-factor authentication pages with status
  indicators, clearer warnings, guided setup steps, and copy-to-clipboard
  support for recovery codes and TOTP secrets.
  ([#3961](https://github.com/Uninett/nav/issues/3961))
- Improved docs for configuring allauth social auth providers, sans OIDC.
  ([#5075](https://github.com/Uninett/nav/issues/5075))
- Updated "Installing NAV on Debian" guide to Debian Trixie
  ([#2886](https://github.com/Uninett/nav/issues/2886))
- Added PostgreSQL rule to never allow the `default` user to be active
  ([#4027](https://github.com/Uninett/nav/issues/4027))
- Hide map for rooms/locations without coordinates
  ([#4008](https://github.com/Uninett/nav/issues/4008))
- Hide empty lines in room detail view
  ([#3893](https://github.com/Uninett/nav/issues/3893))

#### Refactorings (developer-centric)

- Replaced TOML config parser with Pydantic models for authentication config.
  ([#4025](https://github.com/Uninett/nav/issues/4025))
- Migrated `gauge` and `linear_gauge` from D3 v3 to D3 v7.
  ([#3907](https://github.com/Uninett/nav/issues/3907))
- Migrated IPAM prefix visualizations from D3 v3 to D3 v7.
  ([#3965](https://github.com/Uninett/nav/issues/3965))
- Migrated the netmap force-directed graph from D3 v3 to D3 v7.
  ([#3966](https://github.com/Uninett/nav/issues/3966))
- Replace deprecated `USE_L10N = False` setting with a custom
  `FORMAT_MODULE_PATH` to preserve ISO date formatting for Django 5.0
  compatibility.
- Refactored the Watchdog page to fetch its statistics via HTMX instead of a
  custom RequireJS/jQuery module.
  ([#4054](https://github.com/Uninett/nav/issues/4054))
- Refactored the sensor-details page to fetch its current on/off state via HTMX
  instead of a custom RequireJS/jQuery module.
  ([#4056](https://github.com/Uninett/nav/issues/4056))
- Improve Devex when using docker compose for development.
  ([#4036](https://github.com/Uninett/nav/issues/4036))

### Fixed

- Restored audit-log and application-log recording of user logins, which
  stopped when the login flow moved to `django-allauth` in 5.18.0.
  ([#4106](https://github.com/Uninett/nav/issues/4106))
- Fixed topology detector assigning the wrong neighbor to aggregate (LAG)
  interfaces, such as Juniper `ae` interfaces, whose members are discovered
  through one or more layers of stacked interfaces.
  ([#4029](https://github.com/Uninett/nav/issues/4029))
- Fixed VLAN topology detection dropping detected VLANs from aggregated (LAG)
  uplinks, e.g. Juniper `ae` interfaces, where the layer-2 topology resolves on
  the physical member ports while the 802.1q configuration lives on the
  aggregate above them. ([#1687](https://github.com/Uninett/nav/issues/1687))
- Made 'My stuff' dropdown behave consistently
  ([#3799](https://github.com/Uninett/nav/issues/3799))
- Fixed a crash in the Room/Location Status navlets when an alert lacks an
  associated SMS message record.
  ([#3899](https://github.com/Uninett/nav/issues/3899))
- Fixed a race condition crash in asyncdns `ForwardResolver` where a DNS error
  on one record type (A/AAAA) could cause an `AttributeError` when the other
  record type resolved successfully.
  ([#3902](https://github.com/Uninett/nav/issues/3902))
- Fixed pipe characters in management profile names or netbox data breaking
  bulk dump/import ([#3960](https://github.com/Uninett/nav/issues/3960))
- Fixed the broken "approximate database size" indicator on the Watchdog page.
  ([#4052](https://github.com/Uninett/nav/issues/4052))
- Fixed `ipdevpoll` crashing shortly after startup on systems that forbid
  writable-and-executable memory.
  ([#4066](https://github.com/Uninett/nav/issues/4066))
- `pping` no longer misclassifies hosts whose ICMP echo reply round-trip time
  measures as exactly 0s (a logic error that would only occur during system
  clock adjustments) ([#4071](https://github.com/Uninett/nav/issues/4071))
- Fixed outdated list of available API endpoints in the documentation
  ([#4085](https://github.com/Uninett/nav/issues/4085))
- Stopped the room image views from returning spurious server errors (and
  emailing admins) when deleting already-deleted images or on malformed
  requests. ([#4103](https://github.com/Uninett/nav/issues/4103))
- Stopped allowing the `navuser` `unlock` and `passwd` commands to work for the
  `default` user
- `AuthorizationMiddleware` now raises an error if `HtmxMiddleware` has not run
  before it ([#3713](https://github.com/Uninett/nav/issues/3713))


## [5.18.1] - 2026-05-13

### Fixed

- Fixed post-login redirect not returning users to the page they originally
  requested ([#3954](https://github.com/Uninett/nav/issues/3954))
- Fix unclickable edit button for widget titles on the dashboard.
  ([#3980](https://github.com/Uninett/nav/issues/3980))
- Fixed removal of all aliases from rooms/locations in SeedDB not being
  persisted on save. ([#4002](https://github.com/Uninett/nav/issues/4002))
- Fixed LDAP authentication unconditionally rehashing the password on every
  login, which invalidated the Django session auth hash and broke MFA/TOTP
  setup for LDAP users. ([#4003](https://github.com/Uninett/nav/issues/4003))


## [5.18.0] - 2026-03-30

### Security

- The CSRF cookie is now marked as secure when `needs_tls` is enabled in
  `webfront.conf`, matching the existing behavior of the session cookie.
  ([#3829](https://github.com/Uninett/nav/issues/3829))
- Passwords are no longer leaked in cleartext in Django error emails when LDAP
  authentication crashes. ([#3870](https://github.com/Uninett/nav/issues/3870))

### Removed (developer-centric)

- Removed obsolete Docker-based test environment. Replaced by test suite
  changes that can run in 'normal' development environments.
  ([#3849](https://github.com/Uninett/nav/issues/3849))

### Added

- Rooms and locations can now have multiple names (aliases). Aliases are
  searchable throughout NAV -- in the navbar, global search, device history,
  maintenance, netmap, network explorer, status widgets, and the REST API.
  Aliases can be managed in *SeedDB* and via bulk import/export. They are
  displayed on room/location detail pages, in search results, and in SeedDB
  list views.
  ([#3314](https://github.com/Uninett/nav/issues/3314),
  [#3315](https://github.com/Uninett/nav/issues/3315),
  [#3815](https://github.com/Uninett/nav/issues/3815),
  [#3818](https://github.com/Uninett/nav/issues/3818),
  [#3819](https://github.com/Uninett/nav/issues/3819),
  [#3820](https://github.com/Uninett/nav/issues/3820),
  [#3821](https://github.com/Uninett/nav/issues/3821),
  [#3822](https://github.com/Uninett/nav/issues/3822),
  [#3823](https://github.com/Uninett/nav/issues/3823),
  [#3836](https://github.com/Uninett/nav/issues/3836),
  [#3840](https://github.com/Uninett/nav/issues/3840),
  [#3841](https://github.com/Uninett/nav/issues/3841),
  [#3844](https://github.com/Uninett/nav/issues/3844),
  [#3851](https://github.com/Uninett/nav/issues/3851),
  [#3852](https://github.com/Uninett/nav/issues/3852),
  [#3868](https://github.com/Uninett/nav/issues/3868),
  [#3880](https://github.com/Uninett/nav/issues/3880),
  [#3895](https://github.com/Uninett/nav/issues/3895))
- Added support for two-factor authentication (TOTP), OAuth2, OIDC, and SAML
  login via `django-allauth`. Authentication can be configured through the new
  TOML config file `webfront/authentication.toml`.
  ([#3622](https://github.com/Uninett/nav/issues/3622),
  [#3676](https://github.com/Uninett/nav/issues/3676),
  [#3834](https://github.com/Uninett/nav/issues/3834),
  [#3862](https://github.com/Uninett/nav/issues/3862),
  [#3873](https://github.com/Uninett/nav/issues/3873),
  [#3889](https://github.com/Uninett/nav/issues/3889),
  [#3934](https://github.com/Uninett/nav/issues/3934),
  [#3936](https://github.com/Uninett/nav/issues/3936))
- Added a report of devices without a known uplink in the topology.
- Debug log runtimes of individual NAVbar search providers.

### Changed

- Auditlog entries can now be sorted by individual columns. Hyperlinks to more
  details are now provided for actors, objects and targets that still exist in
  the NAV database. ([#3776](https://github.com/Uninett/nav/pull/3776))
- Updated markdown dependency to 3.8.1.
  ([#3812](https://github.com/Uninett/nav/issues/3812))
- Downgraded spammy `WARNING` log about alerts referencing deleted objects to
  `DEBUG` level. ([#3927](https://github.com/Uninett/nav/issues/3927))

### Changed (developer-centric)

- Standardize vendored JavaScript library management.

  Vendored JS files now follow a consistent `<name>-<version>.min.js` naming
  convention and are tracked as npm dependencies for easier version management.
  A `vendor.py` tool is included to automate installing and copying vendored
  files. ([#2470](https://github.com/Uninett/nav/issues/2470))
- Tox environments and GitHub workflows switched over to uv for dependency
  management. ([#3859](https://github.com/Uninett/nav/issues/3859))

### Fixed

- Fix network explorer search not working after the first search per page load.
  ([#3853](https://github.com/Uninett/nav/issues/3853))
- Fixed l2trace crash when tracing through a netbox with no associated prefix.
  ([#3866](https://github.com/Uninett/nav/issues/3866))
- LDAP login no longer crashes with a 500 error when a user cannot be found
  during group membership verification.
  ([#3871](https://github.com/Uninett/nav/issues/3871))
- Fix report column tooltips (`$explain_`) not showing when the column also has
  a `$name_` override. ([#3876](https://github.com/Uninett/nav/issues/3876))
- Fixed a crash in SeedDB bulk import when IP addresses contain trailing
  whitespace. ([#3884](https://github.com/Uninett/nav/issues/3884))


## [5.17.1] - 2026-02-27

### Fixed

- Fix collapsed multiselects in status tool filters
  ([#3797](https://github.com/Uninett/nav/issues/3797))
- Event engine now yields to overdue scheduler callbacks between processing
  queued events, preventing long event batches from blocking time-critical
  tasks. ([#3798](https://github.com/Uninett/nav/issues/3798))
  - Added missing index on `netboxentity.deviceid` to speed up lookups by
    device. ([#3794](https://github.com/Uninett/nav/pull/3794))
- Fix crash when rendering navlet error responses due to missing navlet ID
  ([#3802](https://github.com/Uninett/nav/issues/3802))
- Fixed a session crash (`UpdateError`) on the login page that could leak
  cleartext passwords in Django error emails.
  ([#3803](https://github.com/Uninett/nav/issues/3803))
- Fix chart widget failing to load images from URLs without query parameters
  ([#3805](https://github.com/Uninett/nav/issues/3805))
- Fixed `sc.05.16.0001.sql` migration failure on PostgreSQL 14 caused by
  ambiguous `||` operator when concatenating an integer without an explicit
  `::TEXT` cast. ([#3806](https://github.com/Uninett/nav/issues/3806))
- Fixed a crash in Netmap when the topology graph exceeds memcached's max item
  size. The graph is now returned successfully even when it cannot be cached.
  ([#3795](https://github.com/Uninett/nav/pull/3795))
- Improved active IP collector query performance (~10x) by utilizing partial
  database indexes on the `arp` table more effectively.
  ([#3793](https://github.com/Uninett/nav/pull/3793))
- PortAdmin's "commit configuration" endpoint now returns 503 instead of 500
  when the device is unreachable or does not support configuration commits, and
  no longer triggers spurious admin error emails for these expected operational
  failures. ([#3801](https://github.com/Uninett/nav/pull/3801))
- Turned support for `REMOTE_USER` back on. Regression caused by the new
  auth-system and its complicated route to the finish line.


## [5.17.0] - 2026-02-13

### Security

- Enable CSRF protection in entire NAV web UI
  ([#3395](https://github.com/Uninett/nav/issues/3395))

### Added

- DHCP usage statistics graphs are now shown on VLAN and prefix pages when
  found in Graphite ([#2373](https://github.com/Uninett/nav/issues/2373))
- Added "more than" / "less than" option to the "Last Seen" filter on the Room
  view interface list ([#3313](https://github.com/Uninett/nav/issues/3313))
- Added hyperlink to management profile options in SeedDB netbox form
  ([#3643](https://github.com/Uninett/nav/issues/3643))
- Added browse tree and description search for easier maintenance task
  component selection ([#3778](https://github.com/Uninett/nav/issues/3778))
- Added support for SNMP v3-based CAM data collection on Cisco switches (Adds
  support for SNMP v3 context switching for logical MIB instances)
  ([#2811](https://github.com/Uninett/nav/issues/2811))
- Added script to generate GitHub, blog and e-mail release announcements from
  `CHANGELOG.md`

### Changed

- Finally switched from NAV's homegrown authentication system to Django's own.
  This makes NAV compatible with a lot of 3rd party libraries, and is a
  necessary step to support MFA.

  This is a big change. Test thoroughly before putting this version into
  production. This is especially important if you have configured `REMOTE_USER`
  authentication.  NAV's classic `REMOTE_USER` support has a lot of bells and
  whistles that Django's support lacks. We have added support for NAV's config
  options but it is a little used feature. There should be no need to update
  the confg file.  ([#3626](https://github.com/Uninett/nav/issues/3626))
- Allow users to set a subscribed dashboard as their default
  ([#3572](https://github.com/Uninett/nav/issues/3572))
- Refactored `dhcpstats` backend. Users beware: option
  `user_context_poolname_key` in `dhcpstats.conf` renamed to
  `user_context_groupname_key` and its default value changed from `name` to
  `group`.  ([#3766](https://github.com/Uninett/nav/issues/3766))
- Upgraded jQuery library to version 4
  ([#3730](https://github.com/Uninett/nav/issues/3730))
- Upgraded Marionette to V4 in the IPAM tool
  ([#1873](https://github.com/Uninett/nav/issues/1873))
- Refactored dashboard navlets to use HTMX for rendering and updates
  ([#3635](https://github.com/Uninett/nav/issues/3635))
- Stopped CI testing on Python 3.12 by default
  ([#3741](https://github.com/Uninett/nav/issues/3741))

### Fixed

- Re-enabled sorting by actor in auditlog table, now actually working robustly!
  ([#3581](https://github.com/Uninett/nav/issues/3581))
- Fixed breadcrumbs missing from JWT Create and Edit frontend pages
  ([#3682](https://github.com/Uninett/nav/issues/3682))
- Fixed bug where Netmap views could not be created or updated
  ([#3737](https://github.com/Uninett/nav/pull/3737))
- Ensure that the auditlog entries for deleting accounts behave like other
  entries. ([#3738](https://github.com/Uninett/nav/issues/3738))
- Fixed IP Device select in Add New Service form
  ([#3749](https://github.com/Uninett/nav/issues/3749))
- Filtering on SeedDB Patch and Cable pages now searches all visible columns
  instead of only the `jack` field
  ([#3760](https://github.com/Uninett/nav/issues/3760))
- Popover arrow is now correctly positioned when aligned to the end
  ([#3770](https://github.com/Uninett/nav/issues/3770))
- Fix bug where Getting Started tour does not highlight the correct element
  ([#3771](https://github.com/Uninett/nav/issues/3771))
- PortAdmin's save feedback modal now appears instantly instead of being
  delayed by a network round-trip
  ([#3772](https://github.com/Uninett/nav/issues/3772))
- Add global CSRF token handlers for all HTMX and jQuery AJAX POST requests, to
  ensure things do not break unintentionally when CSRF validation is enabled
- Fixed a crash in `nav config where` when no config file directory could be
  found


## [5.16.1] - 2026-01-09

### Fixed

- Fixed location search for locations with slashes in names
  ([#3717](https://github.com/Uninett/nav/issues/3717))
- Fixed `pping` and `snmptrapd` crashes when attempting to look for config files
  in inaccessible directories
  ([#3720](https://github.com/Uninett/nav/issues/3720))
- Support RFC3339/ISO8601-formatted timestamps when parsing syslog messages in
  `logengine` ([#3722](https://github.com/Uninett/nav/issues/3722))
- Fixed GeoMap display of rooms/locations with slashes in their IDs
  ([#3724](https://github.com/Uninett/nav/issues/3724))


## [5.16.0] - 2025-12-19

### Security

- Upgrade jQuery library and dependencies
  ([#3582](https://github.com/Uninett/nav/issues/3582))
- Stop revealing actual API tokens in any type of log
  ([#3686](https://github.com/Uninett/nav/issues/3686))
- Escape column text in audit log table to mitigate potential XSS
  vulnerabilities ([#2803](https://github.com/Uninett/nav/issues/2803))

### Added

- Added support for searching for inactive devices by serial number in Device
  History tool ([#1996](https://github.com/Uninett/nav/issues/1996))
- Added OS version and NAV version to exception debug view
  ([#2082](https://github.com/Uninett/nav/issues/2082))
- Add proper audit log entries for API token manipulations (legacy and JWT)
  ([#3405](https://github.com/Uninett/nav/issues/3405))
- Added a Django authentication backend to do NAV legacy style LDAP
  authentication, in preparation for authentication system rewrite
  ([#3498](https://github.com/Uninett/nav/issues/3498))
- Added confirmation modal when deleting dashboards
  ([#3648](https://github.com/Uninett/nav/issues/3648))
- Added test/research program `nav_cisco_auth_sessions` to retrieve information
  about authentication framework sessions from Cisco switches
  ([#3711](https://github.com/Uninett/nav/issues/3711))
- Added support for searching by description in main info search
  ([#3149](https://github.com/Uninett/nav/issues/3149))
- Allow `NAV_CONFIG_DIR` environment variable to override where NAV looks for
  configuration files ([#3697](https://github.com/Uninett/nav/issues/3697))

### Changed

- Added new dependency `distro` for identifying Linux distributions
  ([#2082](https://github.com/Uninett/nav/issues/2082))
- Load info page search results with HTMX
  ([#3618](https://github.com/Uninett/nav/issues/3618))
- Load filtered device history with HTMX
  ([#3663](https://github.com/Uninett/nav/issues/3663))
- Disabled broken audit log actor sorting
  ([#3581](https://github.com/Uninett/nav/issues/3581))

### Fixed

- Fixed room urls for rooms with slashes in name
  ([#3661](https://github.com/Uninett/nav/issues/3661))
- Upgrade select2 dependency to latest version
  ([#1873](https://github.com/Uninett/nav/issues/1873))
- Strip null bytes from LLDP local chassis IDs to avoid `topo` job abort errors
  (ValueErrors) ([#2479](https://github.com/Uninett/nav/issues/2479))
- Fixed ipdevpoll inventory job crash when including Comet T3611 MIB for
  collecting information for other Comet sensors
  ([#3566](https://github.com/Uninett/nav/issues/3566))
- Properly redirect entire browser to login page when a background HTMX request
  is received on an unauthenticated session (e.g. after session times out)
  ([#3656](https://github.com/Uninett/nav/issues/3656))
- Fixed accessing seeddb/room URLs for rooms with '/' in names
  ([#3659](https://github.com/Uninett/nav/issues/3659))
- Fixed broken event search URL
  ([#3677](https://github.com/Uninett/nav/issues/3677))
- Fixed accessing SeedDB urls for locations, usages, organizations and device
  groups with '/' in names
  ([#3712](https://github.com/Uninett/nav/pull/3712))
- Fixed bug where subnets were not selectable in the IPAM subnet allocator
  ([#3692](https://github.com/Uninett/nav/issues/3692))
- Fixed bug in SeedDB IP Device form where enter in a text field triggered an
  unwanted connectivity check
  ([#3694](https://github.com/Uninett/nav/issues/3694))
- Added success messages for JWT Token Create and Edit views


## [5.15.1] - 2025-11-17

### Fixed

- Fixed crash reports being sent by unauthenticated clients accessing the API
  ([#3650](https://github.com/Uninett/nav/issues/3650))
- Fixed non-working port overviews for devices that contain modules with
  slashes in their name. A broken interfaces API endpoint caused both
  *ipdevinfo* and *interface browser* port lists to malfunction.
  ([#3652](https://github.com/Uninett/nav/issues/3652))


## [5.15.0] - 2025-10-30

### Security

- In preparation for properly protecting against CSRF attacks throughout NAV:
  - Added CSRF tokens to AJAX POST requests
    ([#3465](https://github.com/Uninett/nav/issues/3465))
  - Removed CSRF tokens from GET requests
    ([#3472](https://github.com/Uninett/nav/issues/3472))

### Removed

- Removed unused vendored Foundation CSS stylesheets
  ([#3479](https://github.com/Uninett/nav/issues/3479))
- Removed vendored Foundation JavaScript library from codebase
  ([#3542](https://github.com/Uninett/nav/issues/3542))

### Added

- Show VLAN netident in ipdevinfo port list
  ([#2160](https://github.com/Uninett/nav/issues/2160))
- Dashboards are now shareable between users
  ([#2344](https://github.com/Uninett/nav/issues/2344))
- Show device MAC address in the Device Info tab of ipdevinfo
  ([#3222](https://github.com/Uninett/nav/issues/3222))
- Added Django 5.2 and Python 3.13 to default test matrix
  ([#3467](https://github.com/Uninett/nav/issues/3467))
- Improved user feedback in PortAdmin by loading live port details in
  background, after initial page load
  ([#3544](https://github.com/Uninett/nav/issues/3544))
- Added search results preview in navbar
  ([#3577](https://github.com/Uninett/nav/issues/3577))
- Documented how to enable IPv6 connectivity inside devcontainer (Docker)

### Changed

- Updated NAPALM dependency to 5.1.0
  ([#3495](https://github.com/Uninett/nav/issues/3495))
- Replaced SeedDB IP Device "check connectivity" JavaScript with HTMX,
  including improved user feedback
  ([#3560](https://github.com/Uninett/nav/issues/3560))

#### Non-visible and developer-centric changes

- The dated Foundation JavaScript libraries and CSS stylesheets are being
  replaced by a combination of HTMX-based features, new internal libraries and
  newer alternative libraries. The goal is to keep the outward user interface
  more or less unchanged:

  - Use HTMX modals in SeedDB Patch tool
    ([#3461](https://github.com/Uninett/nav/issues/3461))
  - Replaced tooltip in status actions with accessible help text toggle
    ([#3463](https://github.com/Uninett/nav/issues/3463))
  - Replaced Foundation Joyride with `Driver.js` implementation
    ([#3468](https://github.com/Uninett/nav/issues/3468))
  - Replaced Foundation Topbar JS with JQuery
    ([#3476](https://github.com/Uninett/nav/issues/3476))
  - Replaced Foundation Equalizer with JQuery
    ([#3477](https://github.com/Uninett/nav/issues/3477))
  - Replaced foundation alert plugin with custom JavaScript
    ([#3481](https://github.com/Uninett/nav/issues/3481))
  - Replaced native tooltips with NAV tooltips
    ([#3482](https://github.com/Uninett/nav/issues/3482))
  - Replaced navlet modals with HTMX implementation
    ([#3487](https://github.com/Uninett/nav/issues/3487))
  - Replaced search hint modals in Radius tool with HTMX
    ([#3494](https://github.com/Uninett/nav/issues/3494))
  - Replaced radius detail modals with HTMX
    ([#3514](https://github.com/Uninett/nav/issues/3514))
  - Added fit-content size to modals to support large content
  - Replace IPAM subnet diagram help modal with HTMX
  - Replaced "about logging" modal with HTMX
  - Replaced Foundation dropdowns with custom implementation
  - Replaced "import dashboard" modal with HTMX
  - Replaced Machine Tracker modals with HTMX
  - Replaced modals in ipdevinfo tool with HTMX
  - Replaced threshold form help modal with HTMX
  - Added custom NAV tooltip as replacement for Foundation JS
    ([#3449](https://github.com/Uninett/nav/issues/3449))
  - Added reusable HTMX modal utilities and styles
    ([#3461](https://github.com/Uninett/nav/issues/3461))
  - Added modal closing behaviour controls for close button visibility and
    outside click handling
    ([#3537](https://github.com/Uninett/nav/issues/3537))
  - Added support for positioning popover on multiple sides
    ([#3550](https://github.com/Uninett/nav/issues/3550))
  - Replaced feedback modal in Portadmin with HTMX
    ([#3540](https://github.com/Uninett/nav/issues/3540))
  - Replaced Foundation dropdowns with popovers
    ([#3531](https://github.com/Uninett/nav/issues/3531))
  - Upgraded tinysort dependency
    ([#3580](https://github.com/Uninett/nav/issues/3580))
  - Replaced Foundation Clearing Lightbox with custom Lightbox plugin for
    room/location picture gallery
    ([#3530](https://github.com/Uninett/nav/issues/3530))
  - Use fixed position tooltips in status widgets and SeedDB list tree
    ([#3576](https://github.com/Uninett/nav/issues/3576))
  - Added support for controlling popovers with client side events
    ([#3578](https://github.com/Uninett/nav/issues/3578))
  - Replaced outdated timepicker library with flatpickr
    ([#3587](https://github.com/Uninett/nav/issues/3587))

- Modernized Django URL config, mostly by replacing usage of `re_path()` with
  `path()` ([#3515](https://github.com/Uninett/nav/issues/3515),
  ([#3548](https://github.com/Uninett/nav/issues/3548),
  ([#3631](https://github.com/Uninett/nav/issues/3631))

### Fixed

- Protect against unexpected NUL bytes in SNMP strings by stripping them
  ([#2479](https://github.com/Uninett/nav/issues/2479))
- Fixed bug where status widget tooltip gets stuck
  ([#3301](https://github.com/Uninett/nav/issues/3301))
- Show friendly error message in Arnold when attempting to block ports on
  switches that do not feature a writeable management profile
  ([#3383](https://github.com/Uninett/nav/issues/3383))
- Fixed bug where ipdevinfo job refresh does not display error messages properly
  ([#3385](https://github.com/Uninett/nav/issues/3385))
- Made it possible to un-revoke JWT refresh token by recreating the token
  ([#3457](https://github.com/Uninett/nav/issues/3457))
- Fixed broken all-time searches in Radius tool
  ([#3500](https://github.com/Uninett/nav/issues/3500))
- Removed "no racks" alert after adding a new rack to a room
  ([#3506](https://github.com/Uninett/nav/issues/3506))
- Show distinct filter groups in Groups and Permissions modal in Alert Profiles
  ([#3523](https://github.com/Uninett/nav/issues/3523))
- Show errors on invalid IP in Network Explorer search
  ([#3534](https://github.com/Uninett/nav/issues/3534))
- Fixed saving rooms/locations with active alerts widgets after editing
  ([#3561](https://github.com/Uninett/nav/issues/3561))
- Fixed sudo-ing to the default (anonymous) account
  ([#3571](https://github.com/Uninett/nav/issues/3571))
- Fixed PortAdmin bug where restarting interfaces fails
  ([#3589](https://github.com/Uninett/nav/issues/3589))
- Fixed tooltips in Device History and Subnet Matrix tools
  ([#3591](https://github.com/Uninett/nav/issues/3591))
- Enabled GetBulk / bulkwalk operations under synchronous SNMP v3
  communication (enormously speeding up PortAdmin SNMPv3 queries)
  ([#3594](https://github.com/Uninett/nav/issues/3594))
- Adjusted size and position of "close modal" icon to avoid overlap with text
- Fixed bug where QR Code button is not clickable


## [5.14.1] - 2025-09-01

### Fixed

- Correctly display current chosen filter in Status tool
  ([#3442](https://github.com/Uninett/nav/issues/3442))
- Fixed showing activity graphs in port details in ipdevinfo
  ([#3484](https://github.com/Uninett/nav/issues/3484))


## [5.14.0] - 2025-08-21

### Added

#### User-visible additions

- New SQL reports in the *Report* tool:
  - Added an `operational entities` SQL report.
    ([#1947](https://github.com/Uninett/nav/issues/1947))
  - Added an `Events detected last 24 hours` SQL report.
    ([#3305](https://github.com/Uninett/nav/issues/3305))
- Collection job refreshing from web UI:
  - Added button to refresh `ipdevpoll` background jobs directly from *IP
    Device Info* tool. ([#3350](https://github.com/Uninett/nav/issues/3350))
  - `ipdevpoll` can now immediately reschedule jobs on incoming refresh events
    on the NAV event queue. Refreshes can be ordered from the command line
    using the `navrefresh` program.
    ([#2626](https://github.com/Uninett/nav/issues/2626))
- Added QR code link features:
  - Added link to "My Stuff" menu to generate QR code link to current page.
    ([#2897](https://github.com/Uninett/nav/issues/2897))
  - Added button to SeedDB that downloads a ZIP file with QR Codes linking to the
    selected netboxes/rooms. ([#2899](https://github.com/Uninett/nav/issues/2899))
  - Added config option to switch between generating SVG or PNG QR codes.
    ([#2916](https://github.com/Uninett/nav/issues/2916))
- API additions:
  - Added API endpoint for looking up vendor of MAC address.
    ([#3337](https://github.com/Uninett/nav/issues/3337))
  - Added API endpoint for the `NetboxEntity` model.
    ([#3378](https://github.com/Uninett/nav/issues/3378))
  - JWT token signing features:
    - Added API endpoint for JWT refresh tokens.
      ([#3270](https://github.com/Uninett/nav/issues/3270))
    - Added new tab to *User and API administration* tool for managing JWT refresh tokens.
      ([#3273](https://github.com/Uninett/nav/issues/3273))
    - Expiration times for issued JWT refresh tokens can be configured via
      `jwt.conf`. ([#3016](https://github.com/Uninett/nav/issues/3016))
    - Added support for including API endpoint read/write permission claims to
      JWT tokens.
- Added password security warnings:
  - Show a banner if the logged in user's password is insecure or old and it
    should be changed. ([#3345](https://github.com/Uninett/nav/issues/3345))
  - Show a banner to admins if other users' passwords are insecure or old.
    ([#3346](https://github.com/Uninett/nav/issues/3346))
- Added support for the *T3611* sensor from Comet.
  ([#3307](https://github.com/Uninett/nav/issues/3307))
- Added support for fetching DHCP pool statistics from Kea DHCP API.
  ([#2931](https://github.com/Uninett/nav/issues/2931))


#### Developer-centric additions

- Added HTMX as new front-end library.
  ([#3386](https://github.com/Uninett/nav/issues/3386))
- Document practical usage of devcontainer for developers.
  ([#3398](https://github.com/Uninett/nav/issues/3398))
- Added developer utilities for easily dumping/loading production data into
  devcontainer.

### Changed

#### User-visible changes

- Replaced QuickSelect component picker with dynamic HTMX-based search in
  Maintenance tool.  ([#3425](https://github.com/Uninett/nav/issues/3425))
- Replaced QuickSelect component picker with dynamic HTMX-based search in
  Device history tool.  ([#3434](https://github.com/Uninett/nav/issues/3434))
- Dependency changes:
  - Updated NAPALM dependency to 5.0
    ([#2358](https://github.com/Uninett/nav/issues/2358))
  - Updated `django-rest-framework` to version 3.14+, for proper compatibility
    Django 4.2 ([#3403](https://github.com/Uninett/nav/issues/3403))

#### Developer-centric changes

- Replaced usage of `twisted.internet.defer.returnValue` with regular Python
  `return`, due to deprecation in newest Twisted version.
  ([#2955](https://github.com/Uninett/nav/issues/2955))
- Redefined NAV account model to be usable as a Django user model.
  ([#3332](https://github.com/Uninett/nav/issues/3332))
- Remove unused `ColumnsForm`
  ([#3243](https://github.com/Uninett/nav/issues/3243))


### Fixed

- Fixed missing ARP API endpoint documentation for IP address filtering.
  ([#3215](https://github.com/Uninett/nav/issues/3215))
- Fixed broken location *history* searches from location view page.
  ([#3360](https://github.com/Uninett/nav/issues/3360))
- Restored ISO timestamps in the web UI (as they were before NAV 5.13)
  ([#3369](https://github.com/Uninett/nav/issues/3369))
- Fixed broken `Add to dashboard` functionality for boolean value sensors
  ([#3394](https://github.com/Uninett/nav/issues/3394))
- Fixed sorting by timestamp columns in threshold rule table and Useradmin
  API-token table. ([#3410](https://github.com/Uninett/nav/pull/3410))
- Take advantage of auxiliary `end_time` indexes on ARP table to improve prefix
  usage lookups in API. ([#3413](https://github.com/Uninett/nav/pull/3413))
- Made Docker test environment usable for devs on Apple silicon Macs.


## [5.13.2] - 2025-05-16

### Fixed

- Relax API permissions for endpoints used by NAV web GUI tools intended for
  non-admin users.  Several tools stopped working for non-admin users as a
  result of the permissions lockdown in the 5.13.1 security fix.
  - Relax permissions for API interface view endpoint
    ([#3373](https://github.com/Uninett/nav/issues/3373))
  - Relax permissions for API prefix usage view endpoint
    ([#3374](https://github.com/Uninett/nav/issues/3374))
  - Relax permissions for API list room endpoint
    ([#3375](https://github.com/Uninett/nav/issues/3375))


## [5.13.1] - 2025-05-12

### Security

- Lock down API access for unprivileged users

  By default, NAV granted full API access to logged-in users, regardless of
  their configured privilege level.  This would give unprivileged users access
  to manipulate NAV configuration and even elevate their own user privileges to
  administrator level.  [Read the full security advisory
  here.](https://github.com/Uninett/nav/security/advisories/GHSA-gprr-5vvf-582g)

### Changed

- Update NAPALM dependency to 5.0 to keep NAV web GUI working
  ([#2358](https://github.com/Uninett/nav/issues/2358))

### Fixed

- Fix filtering of 'Last seen' and sorting by 'Last active' in netbox
  interfaces view in room info
  ([#3329](https://github.com/Uninett/nav/issues/3329))


## [5.13.0] - 2025-03-07

### Security

- Omit Palo Alto API keys from ARP plugin log output
  ([#3251](https://github.com/Uninett/nav/issues/3251))

### Added

- Add option for showing OUI vendor name in Machine Tracker searches
  ([#3292](https://github.com/Uninett/nav/issues/3292))
- Add cronjob for populating database with OUI data nightly
  ([#3320](https://github.com/Uninett/nav/issues/3320))
- Run test suite by default on Python 3.11 and Django 4.2
  ([#2850](https://github.com/Uninett/nav/issues/2850))
- Added tests for device history search
  ([#3261](https://github.com/Uninett/nav/issues/3261))

### Changed

- Upgraded Django requirement to 4.2
  ([#2789](https://github.com/Uninett/nav/issues/2789))
- Upgraded and cleaned up various Docker environments used for development and
  testing to Debian Bookworm / Python 3.11
  ([#3284](https://github.com/Uninett/nav/issues/3284))

### Fixed

- Fix minor incompatibilities with Django 4.2
  ([#2850](https://github.com/Uninett/nav/issues/2850))
- Fixed non-responsive search function in room map widget
  ([#3207](https://github.com/Uninett/nav/issues/3207))
- Validate interval inputs in several search forms to avoid unhandled overflow
  errors (switch port activity, radius top talkers report, radius error log
  search, radius account log search)
  ([#3242](https://github.com/Uninett/nav/issues/3242),
  [#3245](https://github.com/Uninett/nav/issues/3245),
  [#3246](https://github.com/Uninett/nav/issues/3246),
  [#3247](https://github.com/Uninett/nav/issues/3247))
- Verify that multiple quarantine rules cannot be added with identical VLANs in
  Arnold ([#3244](https://github.com/Uninett/nav/issues/3244))
- Fixed broken module history view in device history
  ([#3258](https://github.com/Uninett/nav/issues/3258))
- Stop sending error mails to site admins from graphite-web proxy endpoint when
  graphite response code is in the 5XX range
  ([#3259](https://github.com/Uninett/nav/issues/3259))
- Ignore case of sysname in IP device info
  ([#3262](https://github.com/Uninett/nav/issues/3262))
- Add user-agent header when downloading OUI text file
  ([#3291](https://github.com/Uninett/nav/issues/3291))


## [5.12.0] - 2024-12-16

### Removed

- Removed dependencies django-crispy-forms and crispy-forms-foundation
  ([#2794](https://github.com/Uninett/nav/issues/2794))

### Added

- Active maintenance tasks that only reference deleted components will be
  automatically cancelled ([#3229](https://github.com/Uninett/nav/issues/3229))
- Alert profiles filter match value dropdowns now support interactive value
  searches ([#3238](https://github.com/Uninett/nav/issues/3238))
- Added support for setting access port VLANs for Cisco Small Business switches
  in PortAdmin (by reverting to non-Cisco-specific handler routines for this
  subgroup of products) ([#3249](https://github.com/Uninett/nav/issues/3249))

### Changed

- Switched to building CSS from Sass using webpack instead of deprecated
  `libsass`. ([#2849](https://github.com/Uninett/nav/issues/2849))
- Run tests using tox version 4
  ([#2973](https://github.com/Uninett/nav/issues/2973))
- The ipdevpoll plugin to fetch ARP cache data from a netbox's Palo Alto
  firewall API is now configured through a new management profile type assigned
  to that netbox ([#3147](https://github.com/Uninett/nav/issues/3147))
- The old-style `setup.py` script was removed and installation docs were
  updated ([#3176](https://github.com/Uninett/nav/issues/3176))
- Ensure that CSRF token info is included in all forms that have been
  refactored to remove the `django-crispy-forms` dependency
  ([#3157](https://github.com/Uninett/nav/issues/3157))

### Fixed

- Alert profiles filter match value dropdowns now support more than the old
  hard limit of 1000 choices
  ([#2908](https://github.com/Uninett/nav/issues/2908))
- Disable deletion of the default dashboard
  ([#3150](https://github.com/Uninett/nav/issues/3150))
- Rooms and locations with periods in their IDs can now be properly retrieved
  from the corresponding API endpoints
  ([#3186](https://github.com/Uninett/nav/issues/3186))
- Fix spurious crashing when loading some Netmap layer 3 views
  ([#3225](https://github.com/Uninett/nav/issues/3225))
- Improve description of deleted maintenance components
  ([#3228](https://github.com/Uninett/nav/issues/3228))
- Stop SNMP-based `arp` plugin from stepping on the `paloaltoarp` plugins toes.
  Note that this **requires** updating the plugin order in the `ip2mac` job in
  `ipdevpoll.conf` ([#3252](https://github.com/Uninett/nav/issues/3252))
- Ensure that each account has exactly one default dashboard


## [5.11.0] - 2024-10-03

### Removed

- Dropped support for Python 3.7
  ([#2790](https://github.com/Uninett/nav/issues/2790))

### Added

- Post lifecycle event when power supplies or fans are removed
  ([#2982](https://github.com/Uninett/nav/issues/2982))
- Post lifecycle event when a module or chassis is deleted via the status or
  device history tools ([#2983](https://github.com/Uninett/nav/issues/2983))
- Database model for representing Organizationally Unique Identifiers (OUI) to
  identify vendors for MAC addresses
- Script for populating database with OUIs and corresponding vendors from IEEE
  ([#2945](https://github.com/Uninett/nav/issues/2945))
- Module for generating JWTs
  ([#2948](https://github.com/Uninett/nav/issues/2948))
- Documentation for configuring and using JWT tokens in NAV API
  ([#2618](https://github.com/Uninett/nav/issues/2618))

### Changed

- Upgraded dependencies after dropping support for Python 3.7
  ([#2790](https://github.com/Uninett/nav/issues/2790))
- Changed Sphinx version to 7.4.7
  ([#2826](https://github.com/Uninett/nav/issues/2826))
- Changed required PostgreSQL version to 13
  ([#2892](https://github.com/Uninett/nav/issues/2892))
- Moved the test suite's web crawler complexity away from the test discovery
  phase to the test phase itself.  This reduces the number of generated test
  cases from `N` to 2 (where `N` is the number of reachable NAV pages)
  ([#2966](https://github.com/Uninett/nav/issues/2966))
- Link to the doc for using docker for development from the README and
  mention what ports are used when using docker for development
  ([#2978](https://github.com/Uninett/nav/issues/2978))
- Many user-facing forms of the web user interface have been refactored in
  order to remove a dependency that keeps NAV incompatible with Python 3.11.
  This should not affect looks or functionality.  This work is still ongoing in
  the master branch and we hope it will be complete by NAV version 5.12.

### Fixed

- Correctly delete an IP Device's existing `function` value when empty field
  value is submitted in the IP Device IP Device edit form
  ([#2269](https://github.com/Uninett/nav/issues/2269))
- Fixed crash bug when reordering filters within a filter group in Alert Profiles
  ([#2979](https://github.com/Uninett/nav/issues/2979))
- Fixed IPAM API crash bug that caused unnecessary error reports sent as e-mail
  to site admins ([#2989](https://github.com/Uninett/nav/issues/2989))
- Fixed bad tooltip grammar in ipdevinfo "degraded aggregate link" badge
- Make the test suite easier to run under MacOS
- Skip tests when 3rd party requirements are missing, instead of outright
  failing

### Security

- Ensure that CSRF token info is preserved when refactoring crispy forms to
  non-crispy equivalents. This means that `flat_form.html` and
  `_form_content.html` templates will include CSRF token info if form method is
  set to `POST`. ([#3056](https://github.com/Uninett/nav/issues/3056))


## [5.10.2] - 2024-06-03


### Changed

- `snmptrapd` renamed to `navtrapd` to avoid naming conflicts with Net-SNMP
  programs ([#2926](https://github.com/Uninett/nav/issues/2926))

### Fixed

- Replace incorrect fix for premature ARP record closure introduced in 5.10.1
  ([#2910](https://github.com/Uninett/nav/issues/2910))


## [5.10.1] - 2024-05-27


### Fixed

- Fix Machine Tracker DNS search crashing from exhausting all available file
  descriptors ([#2669](https://github.com/Uninett/nav/issues/2669))
- ARP records of unreachable devices are now closed by `navclean` cron job at
  configurable expiry intervals, rather than immediately as a response to a
  short ICMP packet loss ([#2913](https://github.com/Uninett/nav/issues/2913))
- Palo Alto API XML responses are now parsed based on keys instead of indexes
  ([#2924](https://github.com/Uninett/nav/issues/2924))


## [5.10.0] - 2024-05-16


### Removed

- Removed references to IRC support channel from documentation, as the channel
  is closing down ([#2907](https://github.com/Uninett/nav/issues/2907))

### Deprecated

- Support for Python versions older than 3.9 will be dropped in NAV 5.11.

### Added

- New ipdevpoll plugin to fetch ARP cache data from Palo Alto firewall APIs
  ([#2613](https://github.com/Uninett/nav/issues/2613))
- Introduced `towncrier` to aid in collaborative NAV changelog authoring
  ([#2869](https://github.com/Uninett/nav/issues/2869))
- Add library utilities to produce QR codes to arbitrary URLs, for use in
  upcoming features ([#2887](https://github.com/Uninett/nav/issues/2887))
- Added towncrier to automatically produce changelog

### Changed

- Change the Docker Compose-based development environment to use more build
  caching and avoid running too many things as root
  ([#2859](https://github.com/Uninett/nav/issues/2859))
- Changed required PostgreSQL version to 11

### Fixed

- Avoid running command line scripts twice on every invocation
  ([#2877](https://github.com/Uninett/nav/issues/2877),
  [#2878](https://github.com/Uninett/nav/pull/2878))
- Fixed `full-nav-restore.sh` developer helper script that broke after Docker
  Compose development was reorganized
  ([#2888](https://github.com/Uninett/nav/issues/2888))
- Fix missing delete icon in form selector labels
  ([#2898](https://github.com/Uninett/nav/issues/2898))



## [5.9.1] - 2024-03-15

### Fixed

- Fixed broken `navclean` and `navsynctypes`  scripts ([#2875](https://github.com/Uninett/nav/pull/2875), [#2874](https://github.com/Uninett/nav/issues/2874))

## [5.9.0] - 2024-03-08

### Added

- Added option to enable secure cookies in new web security section of `webfront.conf` ([#2194](https://github.com/Uninett/nav/issue/2194), [#2815](https://github.com/Uninett/nav/pull/2815))
- Made `mod_auth_mellon` (SAML) work for logins ([#2740](https://github.com/Uninett/nav/pull/2740))
  - Also added howto for setting up `mod_auth_mellon` for Feide authentication.

### Fixed

- Cycle session IDs on login/logout to protect against potential session fixation attacks ([#2804](https://github.com/Uninett/nav/issues/2804), [#2813](https://github.com/Uninett/nav/pull/2813), [#2836](https://github.com/Uninett/nav/pull/2836), [#2835](https://github.com/Uninett/nav/pull/2835))
- Flush sessions on logout ([#2828](https://github.com/Uninett/nav/pull/2828))
- Prevent clickjacking attacks on NAV by disallowing putting NAV site in document frames ([#2816](https://github.com/Uninett/nav/pull/2816), [#2817](https://github.com/Uninett/nav/pull/2817))
- Cleaned up overview/intro docs ([#2827](https://github.com/Uninett/nav/pull/2827))
- Various cleanups of the test suites:
  - Remove `FakeSession` redundancy ([#2841](https://github.com/Uninett/nav/issues/2841), [#2842](https://github.com/Uninett/nav/pull/2842))
  - Fixed activeipcollector `get_timestamp` function implementation and its broken timezone-naive test ([#2831](https://github.com/Uninett/nav/pull/2831))
  - Fixed broken statemon tests ([#2832](https://github.com/Uninett/nav/pull/2832))
  - Fixed warnings during integration tests ([#2847](https://github.com/Uninett/nav/issues/2847), [#2858](https://github.com/Uninett/nav/pull/2858))
  - Preserve 500-errors in webcrawler tests ([#2861](https://github.com/Uninett/nav/pull/2861))
- Removed nonsensical pydantic requirement ([#2867](https://github.com/Uninett/nav/pull/2867))
- Removed warnings when building docs ([#2856](https://github.com/Uninett/nav/pull/2856))

### Changed

- Modernize installation of NAV scripts/binaries using `pyproject.toml` ([#2676](https://github.com/Uninett/nav/issues/2676), [#2679](https://github.com/Uninett/nav/pull/2679))
- Changed the documentation theme from "Bootstrap" to "Read The Docs", as the Bootstrap theme was no longer being maintained.  This also avoids unnecessary JavaScript libraries in the docs ([#2805](https://github.com/Uninett/nav/issues/2805), [#2825](https://github.com/Uninett/nav/pull/2825), [#2824](https://github.com/Uninett/nav/pull/2824), [#2834](https://github.com/Uninett/nav/issues/2834), [#2837](https://github.com/Uninett/nav/pull/2837), [#2833](https://github.com/Uninett/nav/issues/2833), [#2853](https://github.com/Uninett/nav/pull/2853), [#2868](https://github.com/Uninett/nav/pull/2868))
- Various changes needed to move NAV closer to being fully compatible with Python 3.11:
  - Replaced all uses of `pkg_resources` with `importlib` ([#2791](https://github.com/Uninett/nav/issues/2791), [#2798](https://github.com/Uninett/nav/pull/2798), [#2799](https://github.com/Uninett/nav/pull/2799))
  - Upgraded Twisted to a version that supports Python 3.11 ([#2792](https://github.com/Uninett/nav/issues/2792), [#2796](https://github.com/Uninett/nav/pull/2796))
  - Upgraded psycopg to 2.9.9 ([#2793](https://github.com/Uninett/nav/issues/2793), [#2795](https://github.com/Uninett/nav/pull/2795))
  - Dropped code that was there to support Django's older than 3.2 ([#2823](https://github.com/Uninett/nav/pull/2823))
  - Upgraded `python-ldap` from 3.4.0->3.4.4 ([#2830](https://github.com/Uninett/nav/pull/2830))
  - Enabled running test suite on Python 3.10 by default ([#2838](https://github.com/Uninett/nav/pull/2838))
  - Stopped running test suite on Python 3.8 by default ([#2851](https://github.com/Uninett/nav/pull/2851))
  - Fixed invalid/deprecated backslash escapes in MIB dump files, as warned about in newer Python versions ([#2846](https://github.com/Uninett/nav/pull/2846), [#2848](https://github.com/Uninett/nav/pull/2848))
  - Fixed deprecation warning for Django 4.0 in test suite ([#2844](https://github.com/Uninett/nav/pull/2844))
  - Removed an adaption to Pythons older than 3.7 ([#2840](https://github.com/Uninett/nav/pull/2840))
  - Install Node/NPM in docker dev environment ([#2855](https://github.com/Uninett/nav/pull/2855))
  - Vendor the PickleSerializer ([#2866](https://github.com/Uninett/nav/pull/2866))

## [5.8.4] - 2023-12-14

### Fixed

- Allow admins to configure ports with invalid or unset native VLANs in PortAdmin ([#2477](https://github.com/Uninett/nav/issues/2477), [#2786](https://github.com/Uninett/nav/pull/2786))
- Fix bug that caused PoE config to be completely disabled for Cisco devices where at least one port did not support PoE ([#2781](https://github.com/Uninett/nav/pull/2781))
- Fix PortAdmin save button moving around for ports without PoE support ([#2782](https://github.com/Uninett/nav/pull/2782))
- Fix PortAdmin bug that prevented switching PoE state back and forth without reloading entire page ([#2785](https://github.com/Uninett/nav/pull/2785))
- Fix regression that caused maintenance tasks to be un-editable ([#2783](https://github.com/Uninett/nav/issues/2783), [#2784](https://github.com/Uninett/nav/pull/2784))

## [5.8.3] - 2023-12-01

### Fixed

- Fix non-working SNMPv1 communication ([#2772](https://github.com/Uninett/nav/issues/2772), [#2779](https://github.com/Uninett/nav/issues/2779), [#2780](https://github.com/Uninett/nav/pull/2780))

## [5.8.2] - 2023-11-30

### Fixed

- Fix broken "operate as user" function in User and API Administration tool ([#2766](https://github.com/Uninett/nav/issues/2766), [#2777](https://github.com/Uninett/nav/pull/2777))
- Fix crashing PDU widget ([#2776](https://github.com/Uninett/nav/pull/2776))
- Fix bug that caused PortAdmin to stop working for Cisco switches ([#2773](https://github.com/Uninett/nav/issues/2773), [#2774](https://github.com/Uninett/nav/pull/2774))


## [5.8.1] - 2023-11-29

### Fixed

- Constrain version of 3rd party module `ciscoconfparse`, in order to avoid NAV not working under Python 3.7 ([#2770](https://github.com/Uninett/nav/issues/2770), [#2771](https://github.com/Uninett/nav/pull/2771))
- Fix ipdevpoll crash error from using SNMP v2c profile example that came with NAV ([#2767](https://github.com/Uninett/nav/issues/2767), [#2768](https://github.com/Uninett/nav/pull/2768))
- Gracefully handle encoding errors in invalid sysname/IP input in SeedDB IP Device form ([#2764](https://github.com/Uninett/nav/pull/2764))
- Gracefully handle errors from invalid profiles list input in SeedDB IP Device form ([#2765](https://github.com/Uninett/nav/pull/2765))

## [5.8.0] - 2023-11-24

### Added

- Initial SNMPv3 support added to most parts of NAV
  - Add an SNMPv3 management profile type ([#2693](https://github.com/Uninett/nav/issues/2693), [#2699](https://github.com/Uninett/nav/pull/2699))
  - Add SNMPv3 session support to the synchronous SNMP libraries used by most parts of NAV except ipdevpoll ([#2700](https://github.com/Uninett/nav/issues/2700), [#2710](https://github.com/Uninett/nav/pull/2710))
  - Add SNMPv3 reachability tests in SeedDB IP Device registration forms ([#2704](https://github.com/Uninett/nav/issues/2704), [#2734](https://github.com/Uninett/nav/pull/2734), [#2727](https://github.com/Uninett/nav/issues/2727), [#2730](https://github.com/Uninett/nav/pull/2730))
  - Add SNMPv3 support to Portadmin ([#2712](https://github.com/Uninett/nav/issues/2712), [#2731](https://github.com/Uninett/nav/pull/2731))
  - Add SNMPv3 support to `navsnmp` command line program ([#2724](https://github.com/Uninett/nav/issues/2724), [#2725](https://github.com/Uninett/nav/pull/2725))
  - Add SNMPv3 support to Arnold ([#2726](https://github.com/Uninett/nav/issues/2726), [#2733](https://github.com/Uninett/nav/pull/2733))
  - Add SNMPv3 session support to ipdevpoll's asynchronous SNMP libraries ([#2736](https://github.com/Uninett/nav/issues/2736), [#2743](https://github.com/Uninett/nav/pull/2743))
  - Add SNMPv3 support to`navoidverify` and `naventity` command line programs ([#2747](https://github.com/Uninett/nav/issues/2747), [#2748](https://github.com/Uninett/nav/pull/2748))
- Power-over-Ethernet configuration support for Cisco and Juniper equipment in PortAdmin ([#2632](https://github.com/Uninett/nav/issues/2632), [#2633](https://github.com/Uninett/nav/issues/2633), [#2666](https://github.com/Uninett/nav/pull/2666), [#2635](https://github.com/Uninett/nav/pull/2635), [#2759](https://github.com/Uninett/nav/pull/2759))
- Extract VLAN association from router port names on Checkpoint firewalls ([#2684](https://github.com/Uninett/nav/issues/2684), [#2701](https://github.com/Uninett/nav/pull/2701))
- Add link to our GitHub discussion forums in "Getting help" documentation ([#2746](https://github.com/Uninett/nav/pull/2746))
- Add subcommand to `navuser` command line program for deleting users ([#2705](https://github.com/Uninett/nav/pull/2705))
- Add toggle in `webfront.conf` for automatic creation of remote users ([#2698](https://github.com/Uninett/nav/issue/2698), [#2707](https://github.com/Uninett/nav/pull/2707))
- Add proper documentation index page for all howto guides ([#2716](https://github.com/Uninett/nav/pull/2716))
- Add description to threshold alarms ([#2691](https://github.com/Uninett/nav/issue/2691), [#2709](https://github.com/Uninett/nav/pull/2709))


#### Developer-centric additions

- Add tests for overview of alert profiles page  ([#2741](https://github.com/Uninett/nav/pull/2741))
- Add make rule for cleaning `doc` directory ([#2717](https://github.com/Uninett/nav/pull/2717))
- Add an snmpd service container for SNMPv3 comms testing ([#2697](https://github.com/Uninett/nav/pull/2697))

### Fixed

- Improve validation of maintenance form input in order to avoid unintentional crash reports ([#2757](https://github.com/Uninett/nav/pull/2757))
- Handle invalid alert profile ID form input without crashing ([#2756](https://github.com/Uninett/nav/pull/2756))
- Prevent crash errors in esoteric situations where multiple dashboards have been erroneously marked as a user's default dashboard ([#2680](https://github.com/Uninett/nav/pull/2680))
- Fix broken `navoidverify` command on Linux ([#2737](https://github.com/Uninett/nav/pull/2737))
- Several regressions related to input validation in Alert Profiles were fixed:
  - Fix regression that prevented filter groups from being deleted from an alert profile ([#2729](https://github.com/Uninett/nav/pull/2729))
  - Fix regression that prevented activation/deactivation of alert profiles ([#2732](https://github.com/Uninett/nav/pull/2732))
  - Fix form validation with "equal" and "in" operators for adding expression with group to filter ([#2750](https://github.com/Uninett/nav/pull/2750))
  - Add more expression operator tests for alert profiles and fix cleaning in `ExpressionForm` ([#2752](https://github.com/Uninett/nav/pull/2752))

#### Developer-centric fixes

- Restructure alert profile tests ([#2739](https://github.com/Uninett/nav/pull/2739))

### Changed

- Allow write-enabled SNMP profiles to be used for reading when device has no read-only SNMP profiles ([#2735](https://github.com/Uninett/nav/issues/2735), [#2751](https://github.com/Uninett/nav/pull/2751))
- Improved howto guide for setting up remote user authentication using `mod_auth_oidc` ([#2708](https://github.com/Uninett/nav/pull/2708))

#### Developer-centric changes

- Refactored web authentication code in preparation for future changes to authentication flow ([#2706](https://github.com/Uninett/nav/pull/2706))

### Removed

#### Developer-centric removals

- Remove remaining uses of `Netbox.snmp_version` ([#2522](https://github.com/Uninett/nav/issues/2522))
- Remove unused function `snmp_parameter_factory` ([#2753](https://github.com/Uninett/nav/pull/2753))
- Remove deprecated Netbox SNMP properties ([#2754](https://github.com/Uninett/nav/pull/2754), [#2761](https://github.com/Uninett/nav/pull/2761))



## [5.7.1] - 2023-09-18

### Fixed

- Fixed regression that caused Netmap to be unusable in 5.7.0 ([#2681](https://github.com/Uninett/nav/issues/2681), [#2683](https://github.com/Uninett/nav/pull/2683))

## [5.7.0] - 2023-09-07

### Added

- Even more complex and flexible configuration of NAV logging is now supported through `logging.yml` ([#2659](https://github.com/Uninett/nav/pull/2659))
- Added howto guide for log configuration ([#2660](https://github.com/Uninett/nav/pull/2660))
- Currently non-functional (aka. "blacklisted") alert sender mechanisms are now flagged in the Alert Profiles tool wherever an affected alert address is displayed ([#2653](https://github.com/Uninett/nav/issues/2653), [#2664](https://github.com/Uninett/nav/issues/2664), [#2677](https://github.com/Uninett/nav/pull/2677), [#2678](https://github.com/Uninett/nav/pull/2678))
- Added support for polling and alerting on Juniper chassis and system alerts ([#2358](https://github.com/Uninett/nav/issues/2358), [#2388](https://github.com/Uninett/nav/pull/2388))
  - Juniper only provides alert counters via SNMP, no alert details, unfortunately.
  - Since NAV doesn't support alert state updates, a new eventengine plugin handles alert count transitions by resolving old alerts and creating new ones ([#2432](https://github.com/Uninett/nav/issues/2432), [#2519](https://github.com/Uninett/nav/pull/2519))
- Added a new `contains_address` filter to the `prefix` API endpoint, to enable lookup of matching prefix/vlan details from a single IP or subnet address ([#2577](https://github.com/Uninett/nav/issues/2577), [#2578](https://github.com/Uninett/nav/pull/2578))
- Defined and added abstract methods for Power-over-Ethernet configuration to PortAdmin management handler classes ([#2636](https://github.com/Uninett/nav/pull/2636))
  - These are needed for the upcoming vendor specific implementations of PoE config in PortAdmin.
- Implemented configuration file parsing for upcoming local JWT token feature ([#2568](https://github.com/Uninett/nav/pull/2568))

### Fixed

#### User-visible fixes

- Properly dispose of outgoing alert notifications to invalid alert addresses ([#2661](https://github.com/Uninett/nav/pull/2661))
- Fixed crash when attempting to log device errors with an empty comment in the Device History tool ([#2579](https://github.com/Uninett/nav/issues/2579), [#2580](https://github.com/Uninett/nav/pull/2580))
- Fixed bad styling and missing linebreaks in traceback section of the 500 error page ([#2607](https://github.com/Uninett/nav/issues/2607), [#2628](https://github.com/Uninett/nav/pull/2628))
- Show help text instead of error when running `nav` command without arguments ([#2601](https://github.com/Uninett/nav/issues/2601), [#2603](https://github.com/Uninett/nav/pull/2603))
- Prevent users from entering invalid `sysObjectID` values when editing Netbox types in SeedDB ([#2584](https://github.com/Uninett/nav/pull/2584), [#2566](https://github.com/Uninett/nav/issues/2566))
- Removed upper version bound for *Pillow* image manipulation library, to fix security warnings ([#2567](https://github.com/Uninett/nav/pull/2567))
- Alerts that cannot be sent due to blacklisted media plugins will no longer fill up `alertengine.log` every 30 seconds, unless DEBUG level logging is enabled ([#1787](https://github.com/Uninett/nav/issues/1787), [#2652](https://github.com/Uninett/nav/pull/2652))
- DNS lookups in ipdevinfo are now properly case insensitive ([#2615](https://github.com/Uninett/nav/issues/2615), [#2650](https://github.com/Uninett/nav/pull/2650))
- Alert Profiles will now properly require Slack alert addresses to be valid URLs ([#2657](https://github.com/Uninett/nav/pull/2657))
- 5 minute and 15 minute load average values will now be collected correctly for Juniper devices ([#2671](https://github.com/Uninett/nav/issues/2671), [#2672](https://github.com/Uninett/nav/pull/2672))
- Fix cabling API, which broke due to internal refactorings ([#2621](https://github.com/Uninett/nav/pull/2621))
- Only install NAV's custom `epollreactor2` in ipdevpoll if running on Linux ([#2503](https://github.com/Uninett/nav/issues/2503), [#2604](https://github.com/Uninett/nav/pull/2604))
  - Stops ipdevpoll from crashing on BSDs.

#### Developer-centric fixes

- Moved more of NAV's packaging definition to `pyproject.toml` ([#2655](https://github.com/Uninett/nav/pull/2655))
- Pin pip to version 23.1.0 for CI pipelines to continue working ([#2647](https://github.com/Uninett/nav/pull/2647))
- Improve ipdevpoll logging of SQL queries and from Twisted library ([#2640](https://github.com/Uninett/nav/pull/2640))
- Stop making skipped validation tests for non HTML content ([#2623](https://github.com/Uninett/nav/pull/2623))
- Version-locked indirect dependencies of test suites ([#2622](https://github.com/Uninett/nav/pull/2622), [#2617](https://github.com/Uninett/nav/issues/2617))
- Improve SNMP forwarding/proxying container setup, including adding IPv6 support ([#2637](https://github.com/Uninett/nav/pull/2637), [#2516](https://github.com/Uninett/nav/pull/2516))
- Documented a recipe for establishing SNMP tunnels when testing devices on otherwise unreachable networks ([#2426](https://github.com/Uninett/nav/issues/2426), [#2435](https://github.com/Uninett/nav/pull/2435))
- Run Django development web server in "insecure" mode to improve simulation of a production environment when debug flag is turned off ([#2625](https://github.com/Uninett/nav/pull/2625))
- Added a proper docstring to `bootstrap_django()` function ([#2619](https://github.com/Uninett/nav/pull/2619), [#2168](https://github.com/Uninett/nav/issues/2168))
- Stop restoring stale tox environment caches in GitHub workflows ([#2605](https://github.com/Uninett/nav/pull/2605))
- Added tests for ipdevpoll worker euthanization ([#2599](https://github.com/Uninett/nav/pull/2599), [#2548](https://github.com/Uninett/nav/issues/2548))
- Added tests to ensure snmptrapd can properly look up a NAV router that sends traps from one of its non-management IP addresses ([#2500](https://github.com/Uninett/nav/issues/2500), [#2510](https://github.com/Uninett/nav/pull/2510))
- Avoid redundant graphite time formatting strings by re-using constant ([#2588](https://github.com/Uninett/nav/pull/2588), [#2543](https://github.com/Uninett/nav/issues/2543))
- Make detection of running in a virtualenv more compatible with modern toolchain ([#2573](https://github.com/Uninett/nav/pull/2573))
- Revert to having tox run its own dependency installer ([#2572](https://github.com/Uninett/nav/pull/2572))
- Added explicit back-relation names for several Django ORM models ([#2544](https://github.com/Uninett/nav/pull/2544), [#2546](https://github.com/Uninett/nav/pull/2546), [#2547](https://github.com/Uninett/nav/pull/2547), [#2549](https://github.com/Uninett/nav/pull/2549), [#2550](https://github.com/Uninett/nav/pull/2550), [#2551](https://github.com/Uninett/nav/pull/2551))

## [5.6.1] - 2023-03-23

### Added

#### Developer-centric features
- Document a recipe for establishing SNMP tunnels using socat/SSH ([#2426](https://github.com/Uninett/nav/issues/2426), [#2435](https://github.com/Uninett/nav/pulls/2435))
- Updated/added explicit relation names to various ORM models ([#2544](https://github.com/Uninett/nav/pull/2544), [#2546](https://github.com/Uninett/nav/pull/2546), [#2547](https://github.com/Uninett/nav/pull/2547), [#2549](https://github.com/Uninett/nav/pull/2549), [#2550](https://github.com/Uninett/nav/pull/2550), [#2551](https://github.com/Uninett/nav/pull/2551), [#2595](https://github.com/Uninett/nav/pull/2595), [#2596](https://github.com/Uninett/nav/pull/2596))
- Added tests for simple searches ([#2597](https://github.com/Uninett/nav/pull/2597))

### Fixed

#### User-visible fixes
- Ensure event variables are always posted in transactions, so the event engine does not accidentally end up processing incomplete event information ([#2594](https://github.com/Uninett/nav/pull/2594))
- Report broken cache configuration as an error in Ranked Statistics tool, rather than taking down the whole NAV site ([#2561](https://github.com/Uninett/nav/issues/2561), [#2563](https://github.com/Uninett/nav/pull/2563))
- Show error message on invalid ip address in ipdevinfo ([#2590](https://github.com/Uninett/nav/pull/2590), [#2589](https://github.com/Uninett/nav/issues/2589))
- Link to correct room in room report if room has a space in its name ([#2593](https://github.com/Uninett/nav/pull/2593), [#2592](https://github.com/Uninett/nav/issues/2592))
- Work around duplicate internal serial numbers in Juniper equipment by trusting data only from the device with the lowest entity index ([#2583](https://github.com/Uninett/nav/pull/2583), [#2493](https://github.com/Uninett/nav/issues/2493))
- Make save function in AlertHistory, EventHistory and AlertQueue atomic  ([#2594](https://github.com/Uninett/nav/pull/2594))
- Ignore LDAP server referral responses, rather then erroring out during the login process ([#2576](https://github.com/Uninett/nav/pull/2576), [#1166](https://github.com/Uninett/nav/issues/1166))
- Include the `new_version` variable in alert message templates for device hw/fw/sw upgrades ([#2565](https://github.com/Uninett/nav/pull/2565))
- Update NAV blog widget to use the new blog URL ([#2585](https://github.com/Uninett/nav/pull/2585))
- Handle invalid IP address input in ipdevinfo device searches gracefully, rather then crashing with a 500 error ([#2589](https://github.com/Uninett/nav/issues/2589), [#2590](https://github.com/Uninett/nav/pull/2590))
- Fix broken links to room details from room report for rooms with spaces in their names ([#2592](https://github.com/Uninett/nav/issues/2592), [#2593](https://github.com/Uninett/nav/pull/2593))
- Catch Validation error in filtering of prefixes in API ([#2606](https://github.com/Uninett/nav/issues/2606), [#2608](https://github.com/Uninett/nav/pull/2608))
- Redesign the 500 Error page so that the exception traceback if formatted as one


## [5.6.0] - 2023-01-20

### Added

#### User-visible features

- NAPALM/NETCONF management profiles can now be configured with custom timeout values ([#2460](https://github.com/Uninett/nav/pull/2460), [#2390](https://github.com/Uninett/nav/issues/2390))
- Post lifecycle events the first time new chassis/module/PSU/fan devices are seen ([#2391](https://github.com/Uninett/nav/issues/2391), [#2414](https://github.com/Uninett/nav/pull/2414))
- Accept JSON Web Tokens signed by third-parties as valid API authentication/authorization tokens ([#2483](https://github.com/Uninett/nav/issues/2483), [#2511](https://github.com/Uninett/nav/pull/2511))
- Collect "chassis" serial numbers from Aruba wireless controllers ([#2514](https://github.com/Uninett/nav/pull/2514))
- Added an API endpoint for module information ([#2517](https://github.com/Uninett/nav/issues/2517), [#2520](https://github.com/Uninett/nav/pull/2520))
- Result caching added to ranked statistics - including the ability to populate the cache regularly behind-the-scenes in a cronjob (([#1504](https://github.com/Uninett/nav/issues/1504), [#2398](https://github.com/Uninett/nav/pull/2398))

#### Developer-centric features

- Added `buglog.py` option to fetch issue numbers from git reflog ([#2474](https://github.com/Uninett/nav/pull/2474))
- Added tests for  `get_memory_usage` for all memory MIBs ([#2376](https://github.com/Uninett/nav/issues/2376), [#2441](https://github.com/Uninett/nav/pull/2441))
- Added tests to discover invalid MIB dumps from smidump ([#2501](https://github.com/Uninett/nav/issues/2501), ([#2521](https://github.com/Uninett/nav/pull/2521))
- Updated/added explicit relation names to various ORM models ([#2539](https://github.com/Uninett/nav/pull/2539), [#2540](https://github.com/Uninett/nav/pull/2540), [#2541](https://github.com/Uninett/nav/pull/2541), [#2542](https://github.com/Uninett/nav/pull/2542))

### Fixed

#### User-visible fixes

- Empty alert messages are no longer sent when device software upgrades are detected ([#2533](https://github.com/Uninett/nav/issues/2533))
- Merged two fixes from the 5.4.x stable series that never actually made it into the 5.5 series:
  - Metric values of *0.0* are evaluated correctly by threshold rules ([#2447](https://github.com/Uninett/nav/issues/2447))
  - Validate maintenance calendar input form to avoid e-mail spam from bots scanning for vulnerabilities ([#2420](https://github.com/Uninett/nav/issues/2420), [#2431](https://github.com/Uninett/nav/pull/2431))
- Properly log (for posterity) old and new revision numbers with every software/hardware/firmware upgrade event NAV posts ([#2515](https://github.com/Uninett/nav/pull/2515), [#2545](https://github.com/Uninett/nav/pull/2545), [#2560](https://github.com/Uninett/nav/pull/2560))
- snmpwalk routine for synchronous NAV code now correctly handles end-of-mib-view errors ([#1925](https://github.com/Uninett/nav/issues/1925), [#2489](https://github.com/Uninett/nav/pull/2489))
- Removed deprecation warnings from command line programs `navsnmp`, `naventity` and `navoidverify` ([#2389](https://github.com/Uninett/nav/issues/2389), [#2429](https://github.com/Uninett/nav/pull/2429))

#### Developer-centric fixes

- Use pip-compile's backtracking dependency resolver to fix failing CI pipelines ([#2509](https://github.com/Uninett/nav/pull/2509))
- Updated libsnmp dependency for newer Ubuntu runners in GitHub pipelines ([#2532](https://github.com/Uninett/nav/pull/2532))
- Use same version of Django for pylint runs as the latest stable release ([#2536](https://github.com/Uninett/nav/pull/2536))
- Fixed a slew of new CI pipeline / test suite problems that appear after new years ([#2537](https://github.com/Uninett/nav/pull/2537))

## [5.5.2] - 2022-11-10

### Fixed

- Fix serious collection breakdown in ipdevpoll by re-generating a valid Python representation of CISCO-ENHANCED-MEMPOOL-MIB ([#2494](https://github.com/Uninett/nav/issues/2494), [#2495](https://github.com/Uninett/nav/pull/2495))
- Fix broken trap processing in snmptrapd ([#2497](https://github.com/Uninett/nav/issues/2497), [#2498](https://github.com/Uninett/nav/pull/2498))


## [5.5.1] - 2022-11-09

### Fixed

- Delete and ignore module devices with fake serial number `BUILTIN`, as reported by Juniper equipment, in order to avoid spamming with `device[SFH]wUpgrade` alerts ([#2491](https://github.com/Uninett/nav/issues/2491), [#2492](https://github.com/Uninett/nav/pull/2492))

## [5.5.0] - 2022-11-04

### Changed

- Bump `lxml` from 4.6.5 to 4.9.1 in /tests ([#2443](https://github.com/Uninett/nav/pull/2443))
- Links and documented references to the NAV mailing lists have changed to the `lister.sikt.no` domain.

### Added

- Add link to #nav irc channel on Libera.Chat to README file ([#2475](https://github.com/Uninett/nav/pull/2475))
- Add `mac_addresses` attribute to `/netbox/` API endpoint ([#2487](https://github.com/Uninett/nav/pull/2487), [#2490](https://github.com/Uninett/nav/pull/2490))
- Add ability to filter by alert severity in the status tool ([#2467](https://github.com/Uninett/nav/pull/2467))
- Support for fetching ARP cache entries from all Arista VRF instances ([#2262](https://github.com/Uninett/nav/issues/2262), [#2454](https://github.com/Uninett/nav/pull/2454)))
- Link aggregation information added to NAV API ([#1765](https://github.com/Uninett/nav/issues/1765), [#2440](https://github.com/Uninett/nav/pull/2440))
- Support fetching memory stats from `CISCO-ENHANCED-MEMPOOL-MIB` ([#2236](https://github.com/Uninett/nav/issues/2236), [#2439](https://github.com/Uninett/nav/pull/2439))
- Added a flag to `navcheckservice` that shows all available handler plugins ([#2378](https://github.com/Uninett/nav/issues/2378), [#2437](https://github.com/Uninett/nav/pull/2437))
- Post `deviceHwUpgrade`/`deviceSwUpgrade`/`deviceFwUpgrade` events when changes are detected to devices' hardware, software or firmware revisions ([#2393](https://github.com/Uninett/nav/issues/2393), [#2413](https://github.com/Uninett/nav/pull/2413))
- Call a `cleanup()` method for individual container objects after ipdevpoll save stage ([#2421](https://github.com/Uninett/nav/pull/2421))
- Added `Device` methods to resolve and return related objects/entities (chassis, modules, fans, power supplied) and extended device descriptions ([#2428](https://github.com/Uninett/nav/pull/2428))

### Fixed

- Avoid potential resource leaks by properly closing configuration files after reading them ([#2451](https://github.com/Uninett/nav/pull/2451))
- Geomap "link to this configuration" now actually opens the correct location at the correct zoom level ([#2412](https://github.com/Uninett/nav/issues/2412), [#2488](https://github.com/Uninett/nav/pull/2488))
- snmptrapd can now identify an SNMP agent from any of its interface addresses ([#2387](https://github.com/Uninett/nav/issues/2387), [#2461](https://github.com/Uninett/nav/pull/2461))
- PortAdmin now ignores incorrectly configured VLAN tags (tagged as `NA`) on Juniper switches, instead of crashing ([#2452](https://github.com/Uninett/nav/issues/2452), [#2453](https://github.com/Uninett/nav/pull/2453))
- Fix potential ipdevpoll crashes due to database fetches in wrong thread ([#2478](https://github.com/Uninett/nav/issues/2478), [#2480](https://github.com/Uninett/nav/pull/2480))
- Handle Graphite connection issues gracefully in ranked statistics page ([#2459](https://github.com/Uninett/nav/pull/2459))
- Handle Graphite connection issues gracefully in device group detail page ([#2345](https://github.com/Uninett/nav/issues/2345), [#2434](https://github.com/Uninett/nav/pull/2434))
- Removed needless carbon data chunking from `activeipcollector` ([#1696](https://github.com/Uninett/nav/issues/1696), [#2462](https://github.com/Uninett/nav/pull/2462))
- Evaluate `0.0` as a valid numeric metric value during threshold rule evaluations ([#2447](https://github.com/Uninett/nav/issues/2447)
- Updated dead links in Geomap documentation ([#2419](https://github.com/Uninett/nav/pull/2419))
- Link from IPAM to reserve prefixed in SeedDB now works again ([#2410](https://github.com/Uninett/nav/issues/2410), [#2422](https://github.com/Uninett/nav/pull/2422))
- Improved inefficient database queries in Arnold ([#2425](https://github.com/Uninett/nav/pull/2425))
- Updated tox examples in hacking documentation ([#2427](https://github.com/Uninett/nav/issues/2427), [#2430](https://github.com/Uninett/nav/pull/2430))
- Fixed an `AttributeError` crash bug in the `naventity` command line program ([#2433](https://github.com/Uninett/nav/issues/2433), [#2444](https://github.com/Uninett/nav/pull/2444))

## [5.4.0] - 2022-05-19

### Changed

- The changelog format has changed from the legacy format into one based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
- Transceivers are no longer classed as modules ([#1154](https://github.com/Uninett/nav/issues/1154))
- Generate more secure API tokens ([#2366](https://github.com/Uninett/nav/issues/2366))
- Remaining instances of "Uninett" in footer FAQ have changed to Sikt ([#2367](https://github.com/Uninett/nav/pull/2367))
- Upgrade to napalm 3.4.1 ([#2403](https://github.com/Uninett/nav/pull/2403))

### Added

- Support more recent AKCP environment probes ([#2107](https://github.com/Uninett/nav/issues/2107)
- Collect and graph temperature readings from JUNIPER-MIB ([#2342](https://github.com/Uninett/nav/issues/2342))
- Add support for wildcards in report IN operator (a.k.a. `(,,)`) ([#2347](https://github.com/Uninett/nav/issues/2347))
- Get VLAN tag from Juniper chassis cluster redundant ethernet interface ("RETH") names ([#2357](https://github.com/Uninett/nav/issues/2357))
- Collect and graph memory usage from JUNIPER-MIB ([#2359](https://github.com/Uninett/nav/issues/2359))
- Document NAV's various command line utilities ([#2368](https://github.com/Uninett/nav/pull/2368))
- Add a contrib script to ship ISC DHCP server lease stats to NAV's Graphite instance ([#2371](https://github.com/Uninett/nav/issues/2371))

### Fixed

- Don't display JavaScript alert dialog box when generating links to the current Geomap configuration ([#1016](https://github.com/Uninett/nav/issues/1016))
- Optimize SeedDB prefix listing queries ([#2156](https://github.com/Uninett/nav/issues/2156))
- Fix broken deletion of quick links from "My stuff"-menu ([#2334](https://github.com/Uninett/nav/issues/2334))
- Display friendlier Juniper RPC error reports in Portadmin ([#2362](https://github.com/Uninett/nav/issues/2362))
- Get rid of warning: `CacheKeyWarning: Cache key contains characters that will cause errors if used with memcached` ([#2379](https://github.com/Uninett/nav/issues/2379))
- Get rid of warning: `DeprecationWarning: Using or importing the ABCs from 'collections' instead of from 'collections.abc' is deprecated` ([#2381](https://github.com/Uninett/nav/issues/2381))
-  Get rid of warning: `django.contrib.postgres.fields.JSONField is deprecated. Support for it (except in historical migrations) will be removed in Django 4.0.` ([#2382](https://github.com/Uninett/nav/issues/2382))
- Rotate room image thumbnails correctly based on EXIF orientation tag ([#2385](https://github.com/Uninett/nav/issues/2385))
- Fix Django JSONField import deprecation warnings ([#2396](https://github.com/Uninett/nav/pull/2396))
- Fix broken documentation build environment in Read The Docs ([#2399](https://github.com/Uninett/nav/pull/2399))
- Optimize SeedDB room listing queries ([#2400](https://github.com/Uninett/nav/pull/2400))
- Optimize SeedDB netboxtype listing queries ([#2401](https://github.com/Uninett/nav/pull/2401))
- Optimize SeedDB vlan listing queries ([#2402](https://github.com/Uninett/nav/pull/2402))
- Fix broken deserialization of Rack data ([#2407](https://github.com/Uninett/nav/pull/2407))
- Remove unnecessary quotation marks in SeedDB ([#2416](https://github.com/Uninett/nav/pull/2416))
- Fix incorrect handling of stateless event posting in internal APIs ([#2417](https://github.com/Uninett/nav/pull/2417))

### Removed

- Remaining Python 2 compatibility code ([#2319](https://github.com/Uninett/nav/issues/2319))
- Dependency on the `six` Python module
