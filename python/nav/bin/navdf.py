#!/usr/bin/env python
#
# Copyright (C) 2014, 2016 Uninett AS
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License version 3 as published by
# the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.  You should have received a copy of the GNU General Public
# License along with NAV. If not, see <http://www.gnu.org/licenses/>.
#
"""
A command line interface to list and filter IP devices monitored by NAV
"""

import argparse

from nav.models.manage import Netbox

# Output rows are joined as strings, so only NOT NULL text columns will work
SUPPORTED_FIELDS = ("sysname", "ip")


def main(argv=None):
    """Main program"""
    args = parse_args(argv)
    if args.filter:
        qs = eval('Netbox.objects.' + args.filter)
    else:
        qs = Netbox.objects.all()

    for row in qs.order_by(*args.output).values_list(*args.output):
        print(",".join(row))


def parse_args(argv=None):
    """Builds an ArgumentParser and returns parsed program arguments"""
    parser = argparse.ArgumentParser(
        description="Lists and filters IP devices monitored by NAV",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=parse_field_list,
        default="sysname",
        metavar="FIELD[,FIELD...]",
        help="Comma-separated list of fields to print for each device. Devices "
        "are sorted by the same fields, in the same order. Supported fields: "
        f"{', '.join(SUPPORTED_FIELDS)} (default: %(default)s)",
    )
    parser.add_argument(
        'filter',
        nargs='?',
        help="The filter expression must be a method call "
        "applicable to the Django-based Netbox model's "
        "manager class. Example: "
        "\"filter(category__id='GSW')\"",
    )
    return parser.parse_args(argv)


def parse_field_list(value):
    """Parses a comma-separated list of output field names"""
    fields = [field.strip() for field in value.split(",")]
    for field in fields:
        if field not in SUPPORTED_FIELDS:
            raise argparse.ArgumentTypeError(
                f"unsupported field {field!r} "
                f"(choose from {', '.join(SUPPORTED_FIELDS)})"
            )
    return fields


if __name__ == '__main__':
    main()
