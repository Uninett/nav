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
"""Tests for nav.web.ipdevinfo.collection_status"""

from datetime import datetime, timedelta

import pytest

from nav.ipdevpoll.config import JobDescriptor
from nav.models.manage import IpdevpollJobLog
from nav.web.ipdevinfo.collection_status import (
    CollectionStatus,
    get_collection_status,
)

INTERVAL = timedelta(minutes=15)
ON_TIME = timedelta(minutes=5)
LATE = timedelta(hours=1)


class TestGetCollectionStatus:
    def test_when_no_job_has_run_then_it_should_return_empty_status(
        self, box, configure_jobs
    ):
        configure_jobs(fast=["wanted"])

        assert get_collection_status(box, ["wanted"]) == CollectionStatus()

    def test_when_no_configured_job_runs_the_plugin_then_it_should_ignore_old_logs(
        self, box, configure_jobs, log_run
    ):
        configure_jobs(fast=["other"])
        log_run("fast", LATE)

        assert get_collection_status(box, ["wanted"]) == CollectionStatus()

    def test_when_job_did_not_apply_to_device_then_it_should_return_empty_status(
        self, box, configure_jobs, log_run
    ):
        configure_jobs(fast=["wanted"])
        log_run("fast", ON_TIME, success=None)

        assert get_collection_status(box, ["wanted"]) == CollectionStatus()

    def test_when_only_job_is_on_time_then_it_should_not_be_overdue(
        self, box, configure_jobs, log_run
    ):
        configure_jobs(fast=["other", "wanted"])
        run = log_run("fast", ON_TIME)

        assert get_collection_status(box, ["wanted"]) == CollectionStatus(
            last_collected=run.end_time, is_overdue=False
        )

    def test_when_one_of_two_jobs_is_on_time_then_it_should_not_be_overdue(
        self, box, configure_jobs, log_run
    ):
        configure_jobs(fast=["wanted"], slow=["wanted"])
        log_run("fast", LATE)
        newest = log_run("slow", ON_TIME)

        assert get_collection_status(box, ["wanted"]) == CollectionStatus(
            last_collected=newest.end_time, is_overdue=False
        )

    def test_when_all_jobs_are_late_then_it_should_be_overdue(
        self, box, configure_jobs, log_run
    ):
        configure_jobs(fast=["wanted"], slow=["wanted"])
        newest = log_run("fast", LATE)
        log_run("slow", LATE * 2)

        assert get_collection_status(box, ["wanted"]) == CollectionStatus(
            last_collected=newest.end_time, is_overdue=True
        )

    def test_when_last_run_failed_then_it_should_use_last_successful_run(
        self, box, configure_jobs, log_run
    ):
        configure_jobs(fast=["wanted"])
        succeeded = log_run("fast", LATE)
        log_run("fast", ON_TIME, success=False)

        assert get_collection_status(box, ["wanted"]) == CollectionStatus(
            last_collected=succeeded.end_time, is_overdue=True
        )


@pytest.fixture()
def box(netbox_factory):
    return netbox_factory("access-sw.example.org", "10.6.0.1")


@pytest.fixture()
def configure_jobs(monkeypatch):
    """Replaces the jobs in ipdevpoll.conf: job names mapped to lists of plugins"""

    def _configure(**jobs):
        descriptors = [
            JobDescriptor(name, INTERVAL.total_seconds(), 0, plugins)
            for name, plugins in jobs.items()
        ]
        monkeypatch.setattr(
            "nav.web.ipdevinfo.collection_status.get_jobs", lambda: descriptors
        )

    return _configure


@pytest.fixture()
def log_run(box):
    def _log(job_name, age, success=True):
        run = IpdevpollJobLog.objects.create(
            netbox=box,
            job_name=job_name,
            duration=1.0,
            success=success,
            interval=INTERVAL.total_seconds(),
        )
        # end_time is set automatically on creation, so it must be changed later
        run.end_time = datetime.now() - age
        run.save()
        return run

    return _log
