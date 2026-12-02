"""Playwright tests for ipdevinfo"""

import json
import time

from playwright.sync_api import expect


def test_when_loading_port_details_activity_graphs_should_load(authenticated_page):
    """Verify that Activity Graphs load on the port details page."""

    page, base_url = authenticated_page
    # The tests have no Graphite server, so the graphs get their data from here
    page.route("**/graphite/render**", _fulfill_with_graphite_data)
    page.goto(
        f"{base_url}/ipdevinfo/test-gsw.example.org/interface=1/#port-details-activity-graphs"
    )

    activity_tab = page.locator("#port-details-activity-graphs")
    expect(activity_tab).to_be_visible()

    graphite_graphs = activity_tab.locator(".graphitegraph[data-url]")
    expect(graphite_graphs).to_have_count(6)

    graph_containers = activity_tab.locator(".graphitegraph .nav-graph-container")
    expect(graph_containers).to_have_count(6)

    # A graph is drawn on a canvas. An empty container has a size too, while
    # it waits for the data, so its size does not show that a graph was drawn.
    for i in range(graph_containers.count()):
        expect(graph_containers.nth(i).locator("canvas")).to_be_visible()


def _fulfill_with_graphite_data(route):
    """Answers a Graphite render request with a short time series"""
    now = int(time.time())
    datapoints = [[float(i), now - (10 - i) * 60] for i in range(10)]
    data = [{"target": "test.series", "datapoints": datapoints}]
    route.fulfill(content_type="application/json", body=json.dumps(data))
