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
 * Returns {chart, update(data), destroy()}. update() replaces the data of
 * each series and keeps the zoom. destroy() also empties the container.
 */
define(function (require) {

    const Chart = require('chartjs');
    const URI = require('libs/urijs/URI');
    const GraphUtils = require('graph-utils');
    const moment = require('moment');
    require('chartjs-adapter-moment');  // Lets the time scale use moment
    require('chartjs-plugin-zoom');     // Registers the zoom plugin

    // The canvas holds the title, the plot and the axes. The legend is an
    // HTML list below it, so it can wrap without shrinking the plot.
    const HEIGHT = 215;
    const COMPACT_HEIGHT = 150;
    const DAY = 24 * 60 * 60 * 1000;
    const SELECTION_COLOR = '#595959';
    const SELECTION_FILL = 'rgba(89, 89, 89, 0.15)';


    /** Converts Graphite's [value, seconds] pairs to Chart.js points */
    function toPoints(series) {
        return series.datapoints.map(([value, timestamp]) => ({x: timestamp * 1000, y: value}));
    }


    function createDataset(series, index) {
        const {name, meta} = GraphUtils.parseSeriesMeta(series.target);
        const color = meta.color || GraphUtils.palette[index % GraphUtils.palette.length];
        const isArea = meta.renderer === 'area';
        const fillColor = isArea ? GraphUtils.withAlpha(color, 0.3) : color;
        return {
            label: GraphUtils.displayName(name),
            data: toPoints(series),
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


    /**
     * Creates the legend as an HTML list, so that it wraps like text and
     * screen readers can use it. Each entry is a toggle button that shows or
     * hides its series. Hovering over or focusing an entry highlights it.
     */
    function createLegend(chart) {
        const list = document.createElement('ul');
        list.className = 'nav-graph-legend';
        chart.data.datasets.forEach((dataset, index) => {
            const swatch = document.createElement('span');
            swatch.className = 'nav-graph-legend-swatch';
            swatch.setAttribute('aria-hidden', 'true');
            swatch.style.borderColor = dataset.navColors.border;
            swatch.style.backgroundColor = dataset.navColors.background;

            const button = document.createElement('button');
            button.type = 'button';
            button.setAttribute('aria-pressed', 'true');
            button.append(swatch, dataset.label);
            button.addEventListener('click', () => {
                const visible = !chart.isDatasetVisible(index);
                chart.setDatasetVisibility(index, visible);
                button.setAttribute('aria-pressed', String(visible));
                chart.update();
            });
            const highlight = () => highlightDataset(chart, index);
            const unhighlight = () => highlightDataset(chart, null);
            button.addEventListener('mouseenter', highlight);
            button.addEventListener('mouseleave', unhighlight);
            button.addEventListener('focus', highlight);
            button.addEventListener('blur', unhighlight);

            const item = document.createElement('li');
            item.appendChild(button);
            list.appendChild(item);
        });
        return list;
    }


    /** Creates a button that resets the zoom. It is hidden until the graph is zoomed. */
    function createResetButton() {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'tiny secondary nav-graph-reset-zoom';
        button.textContent = 'Reset zoom';
        button.hidden = true;
        return button;
    }

    /** Creates a short line of text below the graph, so that people find the zoom */
    function createZoomHint() {
        const hint = document.createElement('p');
        hint.className = 'nav-graph-hint';
        hint.textContent = 'Drag the graph to zoom';
        return hint;
    }


    /**
     * Shows a crosshair cursor over the plot, as a hint that you can drag
     * there to zoom, and a left-right arrow while you drag. With Shift held
     * on a zoomed graph, it shows a hand, as a hint that you can drag to pan.
     */
    const cursorPlugin = {
        id: 'navCursor',
        afterEvent(chart, {event}) {
            const canvas = chart.canvas;
            const area = chart.chartArea;
            const pressed = Boolean(event.native?.buttons);
            const inPlot = event.x >= area.left && event.x <= area.right &&
                event.y >= area.top && event.y <= area.bottom;
            // A drag that starts in the plot keeps its cursor outside it
            const active = inPlot || (pressed && canvas.style.cursor !== '');
            let cursor = '';
            if (active && event.native?.shiftKey && chart.isZoomedOrPanned()) {
                cursor = pressed ? 'grabbing' : 'grab';
            } else if (active) {
                cursor = pressed ? 'ew-resize' : 'crosshair';
            }
            canvas.style.cursor = cursor;
        },
    };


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
        // Lets the reset button move focus to the graph when it hides itself
        canvas.tabIndex = -1;
        const resetButton = createResetButton();
        wrapper.append(canvas, resetButton);
        container.appendChild(wrapper);
        // Called by the zoom plugin with {chart}
        const updateResetButton = ({chart}) => {
            resetButton.hidden = !chart.isZoomedOrPanned();
        };

        const chart = new Chart(canvas, {
            type: 'line',
            plugins: [cursorPlugin],
            data: {datasets: datasets},
            options: {
                animation: false,
                // Chart.js's default events, and the mouse button for cursorPlugin
                events: ['mousemove', 'mouseout', 'click', 'touchstart', 'touchmove', 'mousedown', 'mouseup'],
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
                    // createLegend draws the legend as HTML instead
                    legend: {display: false},
                    tooltip: {
                        callbacks: {
                            label: item => `${item.dataset.label}: ${GraphUtils.formatValue(item.parsed.y, unit, valueFormat)}`,
                        },
                    },
                    zoom: {
                        zoom: {
                            drag: {
                                enabled: true,
                                backgroundColor: SELECTION_FILL,
                                borderColor: SELECTION_COLOR,
                                borderWidth: 1,
                                // A shorter drag, such as the small movement
                                // in a double-click, does not zoom
                                threshold: 10,
                            },
                            mode: 'x',
                            onZoomComplete: updateResetButton,
                        },
                        // Shift-drag pans, because a plain drag zooms. Panning needs Hammer.js.
                        pan: {enabled: true, mode: 'x', modifierKey: 'shift', onPanComplete: updateResetButton},
                        // Stops panning outside the data
                        limits: {x: {min: 'original', max: 'original'}},
                    },
                },
            },
        });

        const resetZoom = () => {
            chart.resetZoom();
            updateResetButton({chart});
        };
        canvas.addEventListener('dblclick', resetZoom);
        resetButton.addEventListener('click', () => {
            resetZoom();
            canvas.focus();
        });
        labelCanvas(canvas, title, unit, datasets);
        container.appendChild(createZoomHint());
        if (!compact) {
            container.appendChild(createLegend(chart));
        }

        const graph = {
            chart: chart,
            /**
             * Replaces the data without drawing the graph again, so that the
             * zoom, an open tooltip and a drag in progress are kept. The data
             * must have the same series, in the same order, as before.
             */
            update(newData) {
                newData.forEach((series, index) => {
                    chart.data.datasets[index].data = toPoints(series);
                });
                chart.update('none');
            },
            destroy() {
                canvas.removeEventListener('dblclick', resetZoom);
                chart.destroy();
                // Removes the canvas, the hint, and the legend with its listeners
                container.replaceChildren();
                delete container._navGraph;
            },
        };
        container._navGraph = graph;
        return graph;
    }

    return TimeSeriesGraph;

});
