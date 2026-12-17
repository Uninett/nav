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
"""How fresh the data collected by an ipdevpoll plugin is for a device"""

from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from nav.ipdevpoll.config import get_jobs
from nav.models.manage import IpdevpollJobLog, Netbox


@dataclass(frozen=True, kw_only=True)
class CollectionStatus:
    last_collected: Optional[datetime] = None
    is_overdue: bool = False


def get_collection_status(netbox: Netbox, plugins: Collection[str]) -> CollectionStatus:
    """Returns when any of the named plugins last collected data from a device, and
    whether newer data should have been collected by now.

    Plugins don't record when they ran, so this is inferred from the log of every
    job that is configured to run them. It therefore can't tell whether a plugin
    actually supports the device if it shares a job with other plugins. Callers
    should only rely on the returned status, so that this can be replaced once
    plugins record their own timestamps.
    """
    last_runs = _get_last_successful_run_per_job(netbox, _get_jobs_running(plugins))
    if not last_runs:
        return CollectionStatus()
    return CollectionStatus(
        last_collected=max(run.end_time for run in last_runs),
        # The data is as fresh as it should be if any one of the jobs is on time
        is_overdue=all(run.is_overdue() for run in last_runs),
    )


def _get_jobs_running(plugins: Collection[str]) -> list[str]:
    return [job.name for job in get_jobs() if not set(plugins).isdisjoint(job.plugins)]


def _get_last_successful_run_per_job(
    netbox: Netbox, job_names: list[str]
) -> list[IpdevpollJobLog]:
    """Returns a single run for each job: the last one that succeeded.

    Failed runs are skipped, since they leave the data from the last successful run
    in place. A job that has never succeeded on this device is left out.
    """
    return list(
        netbox.job_log.filter(job_name__in=job_names, success=True)
        .order_by("job_name", "-end_time")
        .distinct("job_name")
    )
