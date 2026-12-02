from mock import patch
import pytest

from nav.metrics.graphs import extract_series_name, translate_serieslist_to_regex
from nav.metrics.graphs import get_sensor_meta
from nav.metrics.graphs import Graph
from nav.metrics.graphs import json_graph_url
from nav.metrics.graphs import merge_subtitle_into_title
from nav.models.manage import Sensor


def test_get_sensor_meta_should_not_crash_on_missing_human_readable():
    sensor = Sensor(human_readable=None)

    with patch('nav.metrics.lookup.lookup') as lookup:
        lookup.return_value = sensor
        meta = get_sensor_meta('bogus')
        assert meta, "result is empty"


series_name_data = (
    (
        'scaleToSeconds(nonNegativeDerivative(scale(nav.devices.example-sw_example_org.ports.Po3.ifOutOctets,8)),1)',
        'nav.devices.example-sw_example_org.ports.Po3.ifOutOctets',
    ),
    ('scale(nav.something.*.{in,out}data, 8)', 'nav.something.*.{in,out}data'),
)


@pytest.mark.parametrize("series, expected", series_name_data)
def test_extract_series_name(series, expected):
    assert extract_series_name(series) == expected


translate_data = (
    ('plain.jane', ['plain.jane'], ['plain.joe']),
    (
        'far.out.in.the.*.western.spiral.{arm,leg}',
        [
            'far.out.in.the.uncharted.western.spiral.arm',
            'far.out.in.the.charted.western.spiral.leg',
        ],
        ['far.out.in.the.forgotten.western.spiral.neck'],
    ),
    ('one.two.thre?', ['one.two.three', 'one.two.threx'], ['one.two.throws']),
)


@pytest.mark.parametrize("series,matches,nonmatches", translate_data)
def test_translate_serieslist_to_regex(series, matches, nonmatches):
    pattern = translate_serieslist_to_regex(series)
    for string in matches:
        assert pattern.match(string), "%s doesn't match %s" % (string, series)

    for string in nonmatches:
        assert not pattern.match(string), "%s matches %s" % (string, series)


def test_given_subtitle_when_creating_graph_then_it_should_be_a_url_argument():
    graph = Graph(title='VLAN 1', subtitle='Total IPv4 addresses')
    assert graph.args['subtitle'] == 'Total IPv4 addresses'


def test_given_no_subtitle_when_creating_graph_then_it_should_not_be_a_url_argument():
    graph = Graph(title='VLAN 1')
    assert 'subtitle' not in graph.args


def test_given_extra_arguments_when_creating_json_graph_url_then_it_should_add_them():
    url = json_graph_url('a.b', title='Title', valueformat='integer')
    assert 'valueformat=integer' in url
    assert 'format=json' in url


def test_given_title_and_subtitle_when_merging_then_title_should_hold_both():
    url = merge_subtitle_into_title(
        '/graphite/render/?target=a.b&target=c.d&title=VLAN+1&subtitle=Total+IPv4'
    )
    assert url == '/graphite/render/?target=a.b&target=c.d&title=VLAN+1+-+Total+IPv4'


def test_given_only_subtitle_when_merging_then_it_should_be_the_title():
    url = merge_subtitle_into_title('/graphite/render/?target=a.b&subtitle=VLAN+5')
    assert url == '/graphite/render/?target=a.b&title=VLAN+5'


def test_given_no_subtitle_when_merging_then_url_should_be_unchanged():
    url = '/graphite/render/?target=a.b&title=Uptime'
    assert merge_subtitle_into_title(url) == url
