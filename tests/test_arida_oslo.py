from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.humidifier import HumidifierDeviceClass
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import PERCENTAGE, UnitOfTemperature

from .base_device_tests import TuyaDeviceTestCase
from .const import (
    ANION_DP,
    CHILDLOCK_DP,
    CURRENTHUMID_DP,
    CURRENTTEMP_DP,
    ERROR_DP,
    HUMIDITY_DP,
    LIGHT_DP,
    MODE_DP,
    SWITCH_DP,
    TIMER_DP,
)
from .helpers import assert_device_properties_set
from .mixins.binary_sensor import MultiBinarySensorTests
from .mixins.light import BasicLightTests
from .mixins.lock import BasicLockTests
from .mixins.select import MultiSelectTests
from .mixins.sensor import BasicSensorTests
from .mixins.switch import BasicSwitchTests

DAMPER_DP = "102"
BRIGHTNESS_DP = "104"


class TestAridaOslo(
    MultiBinarySensorTests,
    BasicLightTests,
    BasicLockTests,
    MultiSelectTests,
    BasicSensorTests,
    BasicSwitchTests,
    TuyaDeviceTestCase,
):
    def setUp(self):
        self.setUpForConfig("arida_oslo.yaml", {
            SWITCH_DP: True,
            MODE_DP: "AUTO",
            CURRENTHUMID_DP: 52,
            CURRENTTEMP_DP: 12,
            ANION_DP: True,
            TIMER_DP: "CANCEL",
            ERROR_DP: 0,
            LIGHT_DP: True,
            DAMPER_DP: "FRONT",
            HUMIDITY_DP: "50",
            BRIGHTNESS_DP: "L1",
            CHILDLOCK_DP: False,
        })
        self.subject = self.entities.get("humidifier")
        self.setUpBasicSwitch(ANION_DP, self.entities.get("switch_ionizer"))
        self.setUpBasicLight(LIGHT_DP, self.entities.get("light_tank_light"))
        self.setUpBasicLock(CHILDLOCK_DP, self.entities.get("lock_child_lock"))
        self.setUpBasicSensor(
            CURRENTTEMP_DP,
            self.entities.get("sensor_temperature"),
            unit=UnitOfTemperature.CELSIUS,
            device_class=SensorDeviceClass.TEMPERATURE,
        )
        self.setUpMultiBinarySensors([
            {
                "dps": ERROR_DP,
                "name": "binary_sensor_tank_full",
                "device_class": BinarySensorDeviceClass.PROBLEM,
                "testdata": (4, 0),
            },
            {
                "dps": ERROR_DP,
                "name": "binary_sensor_tilted",
                "device_class": BinarySensorDeviceClass.PROBLEM,
                "testdata": (1, 0),
            },
            {
                "dps": ERROR_DP,
                "name": "binary_sensor_check_unit",
                "device_class": BinarySensorDeviceClass.PROBLEM,
                "testdata": (2, 0),
            },
            {
                "dps": ERROR_DP,
                "name": "binary_sensor_energy_saving",
                "testdata": (8, 0),
            },
        ])
        self.setUpMultiSelect([
            {
                "dps": HUMIDITY_DP,
                "name": "select_target_humidity_preset",
                "options": {
                    "CONTINUOUS": "continuous",
                    "40": "40%",
                    "45": "45%",
                    "50": "50%",
                    "55": "55%",
                    "60": "60%",
                    "65": "65%",
                    "70": "70%",
                    "75": "75%",
                    "80": "80%",
                },
            },
            {
                "dps": TIMER_DP,
                "name": "select_timer",
                "options": {
                    "CANCEL": "cancel",
                    "1hr": "1h",
                    "2hr": "2h",
                    "3hr": "3h",
                    "4hr": "4h",
                    "5hr": "5h",
                    "6hr": "6h",
                    "7hr": "7h",
                    "8hr": "8h",
                    "9hr": "9h",
                    "10hr": "10h",
                    "11hr": "11h",
                    "12hr": "12h",
                },
            },
            {
                "dps": DAMPER_DP,
                "name": "select_damper",
                "options": {
                    "HOLD": "hold",
                    "UP": "up",
                    "FRONT": "front",
                    "WIDE": "wide",
                },
            },
            {
                "dps": BRIGHTNESS_DP,
                "name": "select_display_brightness",
                "options": {
                    "L0": "l0",
                    "L1": "l1",
                    "L2": "l2",
                    "L3": "l3",
                    "L4": "l4",
                    "L5": "l5",
                    "H": "high",
                },
            },
        ])
        self.mark_secondary([
            "binary_sensor_tank_full",
            "binary_sensor_tilted",
            "binary_sensor_check_unit",
            "binary_sensor_energy_saving",
            "select_target_humidity_preset",
            "select_timer",
            "select_damper",
            "select_display_brightness",
            "light_tank_light",
            "lock_child_lock",
        ])

    def test_supported_features(self):
        self.assertEqual(self.subject.supported_features, 1)

    def test_device_class(self):
        self.assertEqual(
            self.subject.device_class, HumidifierDeviceClass.DEHUMIDIFIER
        )

    def test_current_humidity(self):
        self.assertEqual(self.subject.current_humidity, 52)
        self.assertEqual(self.subject.unit_of_measurement, PERCENTAGE)

    def test_target_humidity(self):
        self.assertEqual(self.subject.target_humidity, 50)

    async def test_set_target_humidity(self):
        async with assert_device_properties_set(
            self.subject._device, {HUMIDITY_DP: "60"}
        ):
            await self.subject.async_set_humidity(60)

    def test_available_modes(self):
        self.assertCountEqual(
            self.subject.available_modes,
            ["auto", "low", "high", "sleep"],
        )

    async def test_set_mode(self):
        async with assert_device_properties_set(
            self.subject._device, {MODE_DP: "SLEEP"}
        ):
            await self.subject.async_set_mode("sleep")
