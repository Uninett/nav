define(['plugins/graphfetcher', 'jquery'], function (GraphFetcher) {

    const URL = '/graphite/render/?target=traffic&format=json';
    /* Graphite render data: [value, timestamp in seconds] pairs */
    const DATA = [{target: 'traffic', datapoints: [[1, 100], [2, 160], [3, 220]]}];
    const EMPTY_DATA = [{target: 'traffic', datapoints: [[null, 100], [null, 160]]}];
    // A little longer than the delay before the loading message
    const AFTER_LOADING_DELAY = 500;

    function wait(milliseconds) {
        return new Promise(resolve => setTimeout(resolve, milliseconds));
    }

    describe("GraphFetcher", function () {
        let originalGet;
        let requests;
        let node;
        let fetcher;

        /*
         * Replaces $.get with requests that the tests answer by hand. Like a
         * real request, abort() makes it fail with the status 'abort'.
         */
        beforeEach(function () {
            originalGet = $.get;
            requests = [];
            $.get = function () {
                const deferred = $.Deferred();
                const request = deferred.promise();
                request.abort = () => deferred.reject(request, 'abort');
                requests.push(deferred);
                return request;
            };
            node = $('<div class="graphitegraph"><div class="nav-graph-container"></div></div>');
            node.css('width', '600px').appendTo(document.body);
        });

        afterEach(function () {
            $.get = originalGet;
            fetcher.clearStatus();
            fetcher.graph?.destroy();
            node.remove();
        });

        function createFetcher() {
            fetcher = new GraphFetcher(node, URL, {hideAddGraphButton: true});
            return fetcher;
        }

        function statusText() {
            return node.find('.nav-graph-status').text();
        }

        function lastRequest() {
            return requests[requests.length - 1];
        }

        it("should draw the graph when the data arrives", function () {
            createFetcher();
            lastRequest().resolve(DATA);
            assert.lengthOf(node.find('canvas'), 1);
            assert.equal(statusText(), '');
        });

        it("should show a loading message when the data is slow", async function () {
            createFetcher();
            await wait(AFTER_LOADING_DELAY);
            assert.include(statusText(), 'Loading graph');
            assert.equal(node.find('.nav-graph-container').attr('aria-busy'), 'true');
        });

        it("should not show a loading message when the data arrives quickly", async function () {
            createFetcher();
            lastRequest().resolve(DATA);
            await wait(AFTER_LOADING_DELAY);
            assert.equal(statusText(), '');
        });

        it("should say when there is no data for the period", function () {
            createFetcher();
            lastRequest().resolve(EMPTY_DATA);
            assert.equal(statusText(), 'No data for this period');
        });

        it("should show an error when the request fails", function () {
            createFetcher();
            lastRequest().reject({}, 'error');
            assert.include(statusText(), 'Could not load graph data');
            assert.lengthOf(node.find('.nav-graph-retry'), 1);
        });

        it("should not show an error when a newer request replaces an older one", function () {
            createFetcher();
            fetcher.loadGraph();
            assert.lengthOf(requests, 2);
            assert.equal(requests[0].state(), 'rejected');
            assert.notInclude(statusText(), 'Could not load graph data');
            lastRequest().resolve(DATA);
            assert.lengthOf(node.find('canvas'), 1);
        });

        it("should load the data again when Try again is clicked", function () {
            createFetcher();
            lastRequest().reject({}, 'error');
            node.find('.nav-graph-retry').trigger('click');
            assert.lengthOf(requests, 2);
            lastRequest().resolve(DATA);
            assert.lengthOf(node.find('canvas'), 1);
            assert.equal(statusText(), '');
        });

        it("should show an error instead of loading when the data cannot be drawn", async function () {
            const originalError = console.error;
            console.error = () => {};
            try {
                createFetcher();
                // Not the list of series that Graphite sends
                lastRequest().resolve({});
            } finally {
                console.error = originalError;
            }
            await wait(AFTER_LOADING_DELAY);
            assert.include(statusText(), 'Could not load graph data');
        });
    });
});
