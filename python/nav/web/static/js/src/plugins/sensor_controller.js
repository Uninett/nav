define(function(require) {

    var CounterDisplay = require("plugins/counterdisplay");
    var JohnGauge = require("plugins/gauge");
    var TimeSeriesGraph = require("plugins/timeseries_graph");

    function SensorController($node, templates) {
        this.$node = $node;
        this.url = this.$node.attr('data-url') + '&format=json';
        this.unit = this.$node.attr('data-unit');
        this.sensorid = this.$node.attr('data-sensorid');
        this.sensorname = this.$node.attr('data-sensorname');
        this.displayRange = this.$node.data('displayRange');
        this.dashboardUrl = this.$node.attr('data-dashboard_url') || '';
        this.showGraph = ! [false, 'False', 'false', 0, '0'].includes(this.$node.data('showGraph'));
        this.thresholds = this.parseThresholds();

        this.displayGauge = true;
        this.minValue = null;
        this.maxValue = null;
        if (this.displayRange) {
            this.minValue = this.displayRange[0];
            this.maxValue = this.displayRange[1];
        } else {
            if (this.unit.toLowerCase() === 'percent' || this.unit.substr(0, 1) === '%') {
                this.maxValue = 100;  // Max value for graphs and gauges
                this.sensorsymbol = '%';
            } else if (['celsius', 'degrees'].indexOf(this.unit.toLowerCase()) >= 0) {
                this.maxValue = 50;  // Max value for graphs and gauges
                this.sensorsymbol = '\u00B0';
            } else {
                this.displayGauge = false;
            }

        }

        var $html = this.render(templates.sensorTemplate);
        this.graphNode = $html.find('.room-sensor-graph');
        this.currentNode = $html.find('.current');

        this.addDashboardListener($html);

        this.counterTemplate = templates.counterTemplate;

        this.update();
        var self = this;
        setInterval(function () {
            self.update();
        }, 60000);
    }

    SensorController.prototype = {
        render: function (template) {
            var $html = $(template({
                legend: this.sensorname,
                dashboardUrl: this.dashboardUrl,
                sensorid: this.sensorid,
                showGraph: this.showGraph
            }));
            $html.appendTo(this.$node);
            if (this.displayGauge) {
                $html.find('.current').addClass('gauge');
            } else {
                $html.find('.current').addClass('counter');
            }
            return $html;
        },
        addDashboardListener: function ($html) {
            var self = this;
            $html.find('.add-to-dashboard').one('click', function(event) {
                var $element = $(this);
                event.preventDefault();
                var request = $.post(this.dataset.url);
                request.done(function() {
                    $element.removeClass('secondary').addClass('success');
                });
                request.fail(function() {
                    $element.removeClass('secondary').addClass('failure');
                });
            });
        },
        parseThresholds: function () {
            var input = this.$node.attr('data-thresholds');
            return input ? input.split(',') : null;
        },
        update: function () {
            this.loadData();
        },
        loadData: function () {
            var self = this;
            $.getJSON(this.url, function (data) {
                if (data && data.length) {
                    // Graphite gives [value, timestamp] pairs
                    var datapoints = data[0].datapoints;
                    var last = datapoints[datapoints.length - 1][0] || datapoints[datapoints.length - 2][0];

                    self.updateCurrent(last);
                    if (self.showGraph) {
                        self.updateGraph(data);
                    }
                }
            });
        },
        updateCurrent: function (value) {
            if (!this.current) {
                this.current = this.createCurrent(value);
            }
            this.current.refresh(value);
        },
        createCurrent: function (value) {
            if (this.displayGauge) {
                return new JohnGauge({
                    node: this.currentNode.get(0),
                    min: this.minValue === null ? 0 : this.minValue,
                    value: value,
                    max: this.maxValue,
                    thresholds: this.thresholds,
                    unit: this.unit,
                    symbol: this.sensorsymbol,
                    radius: 110
                });
            } else {
                return new CounterDisplay(this.counterTemplate, this.currentNode.prop('id'), 9999, this.unit);
            }
        },
        /**
         * Draws the graph the first time. After that, it only replaces the
         * data, so that the zoom and an open tooltip are kept.
         */
        updateGraph: function (data) {
            if (this.graph) {
                this.graph.update(data);
                return;
            }
            // The alias in the Graphite URL cannot hold characters such as
            // "ø", so the series gets the sensor name from the page instead
            data[0].target = this.sensorname;
            this.graph = new TimeSeriesGraph(this.graphNode.get(0), data, this.url, 'auto', {compact: true});
        }
    };

    return SensorController;

});
