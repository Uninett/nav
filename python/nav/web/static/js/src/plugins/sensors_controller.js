define([
    "libs-amd/text!resources/room/sensor.html",
    "libs-amd/text!resources/room/counter.html",
    "handlebars",
    "plugins/sensor_controller"],
function (sensorTemplate, counterTemplate, Handlebars, SensorController) {

    function SensorsController($sensors) {
        var templates = {
            'sensorTemplate': Handlebars.compile(sensorTemplate),
            'counterTemplate': Handlebars.compile(counterTemplate)
        };

        $sensors.each(function (index, element) {
            var _controller = new SensorController($(element), templates);
        });
    }

    return SensorsController;

});
