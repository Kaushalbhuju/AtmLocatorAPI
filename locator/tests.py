from django.test import TestCase
from django.urls import reverse

from .models import ATM


class ReadOnlyEndpointTests(TestCase):
    def setUp(self) -> None:
        self.atm = ATM.objects.create(
            bank_name="Example Bank",
            location="Main Street",
            latitude=40.0,
            longitude=-73.0,
        )
        self.endpoint_names = (
            "atm_list",
            "atm_detail",
            "atm_api_list",
            "atm_api_detail",
        )

    def test_endpoints_allow_get(self) -> None:
        for name in self.endpoint_names:
            with self.subTest(endpoint=name):
                kwargs = {"atm_id": self.atm.id} if name.endswith("detail") else {}
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 200)

    def test_endpoints_reject_post(self) -> None:
        for name in self.endpoint_names:
            with self.subTest(endpoint=name):
                kwargs = {"atm_id": self.atm.id} if name.endswith("detail") else {}
                response = self.client.post(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 405)

    def test_atm_list_has_mobile_map_toggle(self) -> None:
        response = self.client.get(reverse("atm_list"))
        self.assertContains(response, "Cash when")
        self.assertContains(response, "Find your ATM")
        self.assertContains(response, 'id="toggle-map"')
        self.assertContains(response, 'aria-controls="map-panel"')
