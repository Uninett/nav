#
# Copyright (C) 2026 Sikt
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under the
# terms of the GNU General Public License version 3 as published by the Free
# Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License along with
# NAV. If not, see <http://www.gnu.org/licenses/>.
#
import subprocess
import sys

# Hides any NAV config installed on this host, then runs navtrapd the way its
# installed command does. Without a db.conf, there is no database either.
_RUN_HELP_WITHOUT_CONFIG = """
import os
import sys
from nav import config

os.environ.pop("NAV_CONFIG_DIR", None)
config.CONFIG_LOCATIONS.clear()
config.NAV_CONFIG.clear()

from nav.cli_dispatch import main

sys.argv = ["navtrapd", "--help"]
main()
"""


def test_given_no_config_or_database_then_navtrapd_help_should_print_usage():
    """Covers what `test_script_runs` in tests/integration/bin_test.py can't.

    That test also runs `navtrapd -h`, but always with a config and a database
    available. This test can be removed once the bin tests also run without them.
    """
    result = _run_in_child_interpreter(_RUN_HELP_WITHOUT_CONFIG)

    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("usage: navtrapd")


def _run_in_child_interpreter(script):
    """Runs script in a new interpreter, as importing snmptrapd is part of the test"""
    return subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True
    )
