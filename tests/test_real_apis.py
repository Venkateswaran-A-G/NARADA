import os
import unittest

from src.tools import real_apis as ra


class FakeResponse:
    def __init__(self, status_code, payload=None):
        self.status_code = status_code
        self.payload = payload

    def json(self):
        if self.payload is None:
            raise ValueError("not json")
        return self.payload


class FakeClient:
    def __init__(self, geo_response, weather_response=None):
        self.geo_response = geo_response
        self.weather_response = weather_response
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, dict(params or {}), timeout))
        if url == ra.GEOCODE_URL:
            return self.geo_response
        if url == ra.WEATHER_URL:
            return self.weather_response
        raise RuntimeError(f"unexpected URL: {url}")


def _geo_ok():
    return FakeResponse(
        200,
        {"results": [{"latitude": 12.97, "longitude": 77.59, "country": "India"}]},
    )


def _weather_ok():
    return FakeResponse(
        200,
        {
            "current": {
                "temperature_2m": 28.5,
                "wind_speed_10m": 9.2,
                "time": "2026-11-30T08:30",
            }
        },
    )


class TestRealApis(unittest.TestCase):
    def test_success_from_recorded_responses(self) -> None:
        client = FakeClient(_geo_ok(), _weather_ok())
        result = ra.get_weather(" Bengaluru ", client=client)

        self.assertEqual(
            result,
            "Bengaluru, India: 28.5C, wind 9.2 km/h at 2026-11-30T08:30",
        )
        self.assertEqual(len(client.calls), 2)
        self.assertEqual([call[2] for call in client.calls], [10, 10])
        self.assertEqual(ra.LIVE_TOOLS[0].name, "get_current_weather")

    def test_unknown_city_has_no_temperature(self) -> None:
        client = FakeClient(FakeResponse(200, {"results": []}))
        result = ra.get_weather("Nowhere", client=client)

        self.assertEqual(result, "error: city not found")
        self.assertNotIn("C", result)
        self.assertEqual(len(client.calls), 1)

    def test_http_500_returns_http_error(self) -> None:
        client = FakeClient(FakeResponse(500))
        result = ra.get_weather("Bengaluru", client=client)

        self.assertEqual(result, "error: http error 500")
        self.assertEqual(len(client.calls), 1)

    def test_non_json_body_returns_bad_response(self) -> None:
        client = FakeClient(FakeResponse(200))
        result = ra.get_weather("Bengaluru", client=client)

        self.assertEqual(result, "error: bad response")
        self.assertEqual(len(client.calls), 1)

    def test_blank_city_never_calls_http_client(self) -> None:
        client = FakeClient(_geo_ok(), _weather_ok())
        result = ra.get_weather("   ", client=client)

        self.assertEqual(result, "error: invalid input")
        self.assertEqual(len(client.calls), 0)

    @unittest.skipUnless(
        os.environ.get("NARADA_LIVE_WEATHER") == "1",
        "set NARADA_LIVE_WEATHER=1 to enable the live network test",
    )
    def test_live_bengaluru(self) -> None:
        result = ra.get_weather("Bengaluru")
        self.assertFalse(result.startswith("error:"))
        self.assertIn("Bengaluru,", result)


if __name__ == "__main__":
    unittest.main()
