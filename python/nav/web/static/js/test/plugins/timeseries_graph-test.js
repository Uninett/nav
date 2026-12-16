define(['plugins/timeseries_graph'], function (TimeSeriesGraph) {

    /* Graphite render data: [value, timestamp in seconds] pairs */
    const DATA = [
        {target: 'in', datapoints: [[1, 100], [2, 160], [3, 220]]},
        {target: 'out', datapoints: [[4, 100], [5, 160], [6, 220]]}
    ];
    const URL = '/graphite/render/?title=Traffic&vtitle=bits%2Fs';

    describe("TimeSeriesGraph", function () {
        let container;
        let graph;

        beforeEach(function () {
            container = document.createElement('div');
            container.style.width = '600px';
            document.body.appendChild(container);
        });

        afterEach(function () {
            graph?.destroy();
            graph = undefined;
            container.remove();
        });

        it("should draw a canvas with a text alternative", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            const canvas = container.querySelector('canvas');
            assert.equal(canvas.getAttribute('role'), 'img');
            assert.equal(canvas.getAttribute('aria-label'),
                'Time series graph of Traffic: in, out (bits/s)');
        });

        it("should draw one legend button per series", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            const buttons = container.querySelectorAll('.nav-graph-legend button');
            assert.deepEqual([...buttons].map(button => button.textContent), ['in', 'out']);
        });

        it("should hide a series when its legend button is clicked", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            const button = container.querySelector('.nav-graph-legend button');
            button.click();
            assert.isFalse(graph.chart.isDatasetVisible(0));
            assert.equal(button.getAttribute('aria-pressed'), 'false');
        });

        it("should not draw a legend in a compact graph", function () {
            graph = new TimeSeriesGraph(container, DATA, URL, 'auto', {compact: true});
            assert.isNull(container.querySelector('.nav-graph-legend'));
        });

        it("should show a zoom hint below a compact graph", function () {
            graph = new TimeSeriesGraph(container, DATA, URL, 'auto', {compact: true});
            const hint = container.lastElementChild;
            assert.equal(hint.className, 'nav-graph-hint');
            assert.equal(hint.textContent, 'Drag the graph to zoom');
        });

        it("should show the zoom hint above the legend", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            const hint = container.querySelector('.nav-graph-hint');
            assert.equal(hint.nextElementSibling.className, 'nav-graph-legend');
        });

        it("should use whole-number ticks for integer values", function () {
            graph = new TimeSeriesGraph(container, DATA, URL + '&valueformat=integer');
            assert.strictEqual(graph.chart.options.scales.y.ticks.precision, 0);
        });

        it("should replace the data on update", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            graph.update([
                {target: 'in', datapoints: [[7, 100]]},
                {target: 'out', datapoints: [[8, 100]]}
            ]);
            assert.deepEqual(graph.chart.data.datasets[1].data, [{x: 100000, y: 8}]);
        });

        it("should keep the zoom on update", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            graph.chart.zoom(2);
            graph.update(DATA);
            assert.isTrue(graph.chart.isZoomedOrPanned());
        });

        it("should empty the container when destroyed", function () {
            graph = new TimeSeriesGraph(container, DATA, URL);
            graph.destroy();
            graph = undefined;
            assert.equal(container.childNodes.length, 0);
            assert.isUndefined(container._navGraph);
        });

        it("should replace a graph that is drawn in the same container", function () {
            const first = new TimeSeriesGraph(container, DATA, URL);
            graph = new TimeSeriesGraph(container, DATA, URL);
            assert.equal(container.querySelectorAll('canvas').length, 1);
            assert.isNull(first.chart.canvas);
        });
    });
});
