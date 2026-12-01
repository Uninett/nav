/*
 * A time series graph of Graphite render data, drawn with Chart.js.
 *
 *   new TimeSeriesGraph(container, data, url, minValue, options)
 *
 * - container: the element to draw in. A graph that is already there is
 *   destroyed first, so the same container can be drawn into again.
 * - data: Graphite render JSON, [{target, datapoints: [[value, ts], ...]}].
 * - url: the URL the data came from. Its "title" and "vtitle" (unit)
 *   parameters are used unless the container has data-title or data-unit.
 *   "valueformat=integer" (or data-valueformat) shows values as whole numbers.
 * - minValue: undefined to start the Y axis at 0, or 'auto' to fit the data.
 * - options: {compact: true} for a small graph, such as a sensor graph
 *
 * Returns {chart, destroy()}.
 */
define(function (require) {

    const Chart = require('chartjs');
    const URI = require('libs/urijs/URI');
    const GraphUtils = require('graph-utils');
    const moment = require('moment');
    require('chartjs-adapter-moment');  // Lets the time scale use moment
    require('chartjs-plugin-zoom');     // Registers the zoom plugin

    // The legend is drawn inside the canvas, so this height includes it
    const HEIGHT = 250;
    const COMPACT_HEIGHT = 150;
    const DAY = 24 * 60 * 60 * 1000;


    function createDataset(series, index) {
        const {name, meta} = GraphUtils.parseSeriesMeta(series.target);
        const color = meta.color || GraphUtils.palette[index % GraphUtils.palette.length];
        const isArea = meta.renderer === 'area';
        const fillColor = isArea ? GraphUtils.withAlpha(color, 0.3) : color;
        return {
            label: GraphUtils.displayName(name),
            data: series.datapoints.map(([value, timestamp]) => ({x: timestamp * 1000, y: value})),
            borderColor: color,
            backgroundColor: fillColor,
            stack: isArea ? 'areas' : `line ${index}`,
            fill: isArea ? 'stack' : false,
            borderWidth: 1.5,
            pointRadius: 0,
            pointHoverRadius: 3,
            spanGaps: false,
            // The original colours, for highlightDataset
            navColors: {border: color, background: fillColor},
        };
    }


    /** Fades all datasets except the one at index. A null index shows all. */
    function highlightDataset(chart, index) {
        chart.data.datasets.forEach((dataset, i) => {
            const faded = index !== null && i !== index;
            const {border, background} = dataset.navColors;
            dataset.borderColor = faded ? GraphUtils.withAlpha(border, 0.3) : border;
            dataset.backgroundColor = faded ? GraphUtils.withAlpha(background, 0.1) : background;
        });
        chart.update('none');
    }


    /**
     * Formats a label on the time axis. When the graph shows more than a
     * day and the ticks are less than a day apart, the date goes under the
     * time, so that each label says which day it belongs to. Called with the
     * time scale as "this", so that the visible range follows the zoom.
     */
    function formatTimeTick(value, index, ticks) {
        const time = moment(value);
        const step = ticks.length > 1 ? ticks[1].value - ticks[0].value : 0;
        if (step >= 28 * DAY) {
            return time.format('MMM YYYY');
        }
        if (step >= DAY) {
            return time.format('D MMM');
        }
        if (this.max - this.min <= 1.5 * DAY) {
            return time.format('HH:mm');
        }
        return [time.format('HH:mm'), time.format('D MMM')];
    }


    /** Gives the canvas a text alternative for screen readers */
    function labelCanvas(canvas, title, unit, datasets) {
        const names = datasets.map(d => d.label).join(', ');
        const label = `${title ? title + ': ' : ''}${names}${unit ? ` (${unit})` : ''}`;
        canvas.setAttribute('role', 'img');
        canvas.setAttribute('aria-label', `Time series graph of ${label}`);
    }


    function TimeSeriesGraph(container, data, url, minValue, options = {}) {
        container._navGraph?.destroy();
        container.replaceChildren();

        const params = new URI(url).query(true);
        const title = container.dataset.title || params.title || '';
        const subtitle = container.dataset.subtitle || params.subtitle || '';
        const unit = container.dataset.unit || params.vtitle || '';
        const valueFormat = container.dataset.valueformat || params.valueformat || '';
        const datasets = data.map(createDataset);
        const compact = Boolean(options.compact);

        // Chart.js sizes the canvas to its parent, which must have its own size
        const wrapper = document.createElement('div');
        wrapper.style.position = 'relative';
        wrapper.style.height = `${compact ? COMPACT_HEIGHT : HEIGHT}px`;
        // Fills the container without making it wider. Without this, a graph
        // in a table cell keeps the cell as wide as the canvas, so the graph
        // never shrinks when the window gets narrower.
        wrapper.style.width = '0';
        wrapper.style.minWidth = '100%';
        const canvas = document.createElement('canvas');
        wrapper.appendChild(canvas);
        container.appendChild(wrapper);

        const chart = new Chart(canvas, {
            type: 'line',
            data: {datasets: datasets},
            options: {
                animation: false,
                maintainAspectRatio: false,
                interaction: {mode: 'index', intersect: false},
                scales: {
                    x: {
                        type: 'time',
                        time: {tooltipFormat: 'YYYY-MM-DD HH:mm'},
                        ticks: {
                            callback: formatTimeTick,
                            maxRotation: 0,
                            // Leaves room between the labels, which can touch in narrow graphs
                            autoSkipPadding: 20,
                        },
                    },
                    y: {
                        stacked: true,
                        min: minValue === 'auto' ? undefined : 0,
                        grace: '5%',
                        title: {display: Boolean(unit) && !compact, text: unit},
                        ticks: {
                            callback: GraphUtils.formatKMGT,
                            // Whole numbers get no ticks between them, such as 0.5
                            precision: valueFormat === 'integer' ? 0 : undefined,
                        },
                    },
                },
                plugins: {
                    title: {display: Boolean(title), text: title, font: {size: 16}},
                    subtitle: {display: Boolean(subtitle), text: subtitle, font: {size: 14}},
                    legend: {
                        display: !compact,
                        position: 'bottom',
                        labels: {font: {size: 14}},
                        onHover: (event, item, legend) => highlightDataset(legend.chart, item.datasetIndex),
                        onLeave: (event, item, legend) => highlightDataset(legend.chart, null),
                    },
                    tooltip: {
                        callbacks: {
                            label: item => `${item.dataset.label}: ${GraphUtils.formatValue(item.parsed.y, unit, valueFormat)}`,
                        },
                    },
                    zoom: {
                        zoom: {drag: {enabled: true}, mode: 'x'},
                        // Shift-drag pans, because a plain drag zooms. Panning needs Hammer.js.
                        pan: {enabled: true, mode: 'x', modifierKey: 'shift'},
                        // Stops panning outside the data
                        limits: {x: {min: 'original', max: 'original'}},
                    },
                },
            },
        });

        const resetZoom = () => chart.resetZoom();
        canvas.addEventListener('dblclick', resetZoom);
        labelCanvas(canvas, title, unit, datasets);

        const graph = {
            chart: chart,
            destroy() {
                canvas.removeEventListener('dblclick', resetZoom);
                chart.destroy();
                delete container._navGraph;
            },
        };
        container._navGraph = graph;
        return graph;
    }

    return TimeSeriesGraph;

});
