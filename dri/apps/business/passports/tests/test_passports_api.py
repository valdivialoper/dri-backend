from datetime import date
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.urls import NoReverseMatch, reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.business.passports.models import Passport, PassportRequest
from apps.business.passports.models.visa import Visa
from apps.business.passports.models.visa_request import VisaRequest
from apps.business.passports.tests.builders import (
    build_country,
    build_passport_type,
    build_person,
    passport_payload,
    passport_request_payload,
    visa_payload,
    visa_request_payload,
)


class PassportsAPITestCase(APITestCase):
    def setUp(self):
        token = uuid4().hex[:8]
        self.user = get_user_model().objects.create_superuser(
            email=f"passports-api-{token}@test.dev",
            username=f"passports-api-{token}",
            password="test123",
        )
        self.client.force_authenticate(user=self.user)

        self.person = build_person("90010112340", "21")
        self.another_person = build_person("90010112341", "22")
        self.passport_type = build_passport_type("Oficial")

        self.passport_list_url = self._url("passport-list")
        self.passport_request_list_url = self._url("passportrequest-list")
        self.visa_list_url = self._url("visa-list")
        self.visa_request_list_url = self._url("visarequest-list")

    def _url(self, name: str, **kwargs):
        try:
            return reverse(name, kwargs=kwargs or None)
        except NoReverseMatch:
            return reverse(f"v1:{name}", kwargs=kwargs or None)

    def _passport_create_payload(self, number: str = "P-API-001"):
        payload = passport_payload(self.person, self.passport_type, number)
        payload["person"] = str(self.person.id)
        payload["passport_type"] = str(self.passport_type.id)
        payload["issue_date"] = payload["issue_date"].isoformat()
        payload["expiration_date"] = payload["expiration_date"].isoformat()
        return payload

    def _passport_request_create_payload(self):
        payload = passport_request_payload(self.person, self.passport_type)
        payload["person"] = str(self.person.id)
        payload["passport_type"] = str(self.passport_type.id)
        return payload

    def _build_passport_for_visa_request(self, number: str = "P-VISA-001", person=None):
        passport_person = person or self.person
        return Passport.objects.create(
            person=passport_person,
            passport_number=number,
            passport_type=self.passport_type,
            issue_date=date(2025, 1, 1),
            expiration_date=date(2030, 1, 1),
            status="VIGENTE",
            observations="OK",
        )

    def _visa_request_create_payload(self, passport: Passport, country_suffix: str = "31"):
        country = build_country(country_suffix)
        payload = visa_request_payload(self.person, passport, country)
        payload["person"] = str(self.person.id)
        payload["passport"] = str(passport.id)
        payload["destination_country"] = str(country.id)
        payload["start_date"] = payload["start_date"].isoformat()
        payload["end_date"] = payload["end_date"].isoformat()
        return payload

    def _visa_create_payload(self, passport: Passport, country_suffix: str = "41"):
        country = build_country(country_suffix)
        payload = visa_payload(self.person, passport, country)
        payload["holder"] = str(self.person.id)
        payload["passport"] = str(passport.id)
        payload["country"] = str(country.id)
        payload["issue_date"] = payload["issue_date"].isoformat()
        payload["validity_start_date"] = payload["validity_start_date"].isoformat()
        payload["expiration_date"] = payload["expiration_date"].isoformat()
        return payload

    def _assert_same_top_level_keys(self, response_a, response_b):
        self.assertEqual(
            set(response_a.json().keys()),
            set(response_b.json().keys()),
        )

    def test_create_passport_returns_201_and_persists(self):
        payload = self._passport_create_payload("P-API-100")

        response = self.client.post(self.passport_list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Passport.objects.filter(passport_number="P-API-100").exists())

    def test_create_passport_with_invalid_dates_returns_400_and_no_persist(self):
        payload = self._passport_create_payload("P-API-101")
        payload["issue_date"] = "2031-01-01"
        payload["expiration_date"] = "2030-01-01"

        response = self.client.post(self.passport_list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Passport.objects.filter(passport_number="P-API-101").exists())

    def test_create_passport_request_returns_201_and_persists(self):
        payload = self._passport_request_create_payload()

        response = self.client.post(self.passport_request_list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PassportRequest.objects.count(), 1)

    def test_patch_rejects_person_change_on_passport_request(self):
        created = self.client.post(
            self.passport_request_list_url,
            self._passport_request_create_payload(),
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        request_obj = PassportRequest.objects.first()
        detail_url = self._url("passportrequest-detail", pk=request_obj.pk)

        response = self.client.patch(
            detail_url,
            {"person": str(self.another_person.id)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        request_obj.refresh_from_db()
        self.assertEqual(request_obj.person_id, self.person.id)

    def test_passport_post_and_patch_match_detail_response_keys(self):
        create_response = self.client.post(
            self.passport_list_url,
            self._passport_create_payload("P-API-200"),
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        created_passport = Passport.objects.get(passport_number="P-API-200")
        detail_url = self._url("passport-detail", pk=created_passport.pk)
        detail_after_create = self.client.get(detail_url, format="json")

        self.assertEqual(detail_after_create.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(create_response, detail_after_create)

        patch_response = self.client.patch(
            detail_url,
            {"observations": "Observación actualizada"},
            format="json",
        )
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)

        detail_after_patch = self.client.get(detail_url, format="json")
        self.assertEqual(detail_after_patch.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(patch_response, detail_after_patch)

    def test_passport_request_post_and_patch_match_detail_response_keys(self):
        create_response = self.client.post(
            self.passport_request_list_url,
            self._passport_request_create_payload(),
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        request_obj = PassportRequest.objects.first()
        detail_url = self._url("passportrequest-detail", pk=request_obj.pk)
        detail_after_create = self.client.get(detail_url, format="json")

        self.assertEqual(detail_after_create.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(create_response, detail_after_create)

        patch_response = self.client.patch(
            detail_url,
            {"journey_motivations": "Turismo"},
            format="json",
        )
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)

        detail_after_patch = self.client.get(detail_url, format="json")
        self.assertEqual(detail_after_patch.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(patch_response, detail_after_patch)

    def test_passport_invalid_create_and_patch_keep_400_error_contract(self):
        invalid_create_payload = self._passport_create_payload("P-API-201")
        invalid_create_payload["passport_type"] = "not-a-uuid"

        create_invalid = self.client.post(
            self.passport_list_url,
            invalid_create_payload,
            format="json",
        )
        self.assertEqual(create_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("passport_type", create_invalid.json())

        created = self.client.post(
            self.passport_list_url,
            self._passport_create_payload("P-API-202"),
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        created_passport = Passport.objects.get(passport_number="P-API-202")
        detail_url = self._url("passport-detail", pk=created_passport.pk)
        patch_invalid = self.client.patch(
            detail_url,
            {"passport_type": "not-a-uuid"},
            format="json",
        )

        self.assertEqual(patch_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("passport_type", patch_invalid.json())

    def test_passport_request_invalid_create_and_patch_keep_400_error_contract(self):
        invalid_create_payload = self._passport_request_create_payload()
        invalid_create_payload["passport_type"] = "not-a-uuid"

        create_invalid = self.client.post(
            self.passport_request_list_url,
            invalid_create_payload,
            format="json",
        )
        self.assertEqual(create_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("passport_type", create_invalid.json())

        created = self.client.post(
            self.passport_request_list_url,
            self._passport_request_create_payload(),
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        request_obj = PassportRequest.objects.first()
        detail_url = self._url("passportrequest-detail", pk=request_obj.pk)
        patch_invalid = self.client.patch(
            detail_url,
            {"passport_type": "not-a-uuid"},
            format="json",
        )

        self.assertEqual(patch_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("passport_type", patch_invalid.json())

    def test_visa_request_post_and_patch_match_detail_response_keys(self):
        passport = self._build_passport_for_visa_request("P-VISA-200")
        create_response = self.client.post(
            self.visa_request_list_url,
            self._visa_request_create_payload(passport, "32"),
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        request_obj = VisaRequest.objects.first()
        detail_url = self._url("visarequest-detail", pk=request_obj.pk)
        detail_after_create = self.client.get(detail_url, format="json")

        self.assertEqual(detail_after_create.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(create_response, detail_after_create)

        patch_response = self.client.patch(
            detail_url,
            {"travel_motives": "Turismo"},
            format="json",
        )
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)

        detail_after_patch = self.client.get(detail_url, format="json")
        self.assertEqual(detail_after_patch.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(patch_response, detail_after_patch)

    def test_visa_request_invalid_create_and_patch_keep_400_error_contract(self):
        passport = self._build_passport_for_visa_request("P-VISA-201")
        invalid_create_payload = self._visa_request_create_payload(passport, "33")
        invalid_create_payload["destination_country"] = "not-a-uuid"

        create_invalid = self.client.post(
            self.visa_request_list_url,
            invalid_create_payload,
            format="json",
        )
        self.assertEqual(create_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("destination_country", create_invalid.json())

        created = self.client.post(
            self.visa_request_list_url,
            self._visa_request_create_payload(passport, "34"),
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        request_obj = VisaRequest.objects.first()
        detail_url = self._url("visarequest-detail", pk=request_obj.pk)
        patch_invalid = self.client.patch(
            detail_url,
            {"destination_country": "not-a-uuid"},
            format="json",
        )

        self.assertEqual(patch_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("destination_country", patch_invalid.json())

    def test_visa_request_patch_keeps_person_and_passport_immutable(self):
        passport = self._build_passport_for_visa_request("P-VISA-300")
        another_passport = self._build_passport_for_visa_request(
            "P-VISA-301",
            person=self.another_person,
        )
        created = self.client.post(
            self.visa_request_list_url,
            self._visa_request_create_payload(passport, "35"),
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        request_obj = VisaRequest.objects.first()
        detail_url = self._url("visarequest-detail", pk=request_obj.pk)
        response = self.client.patch(
            detail_url,
            {
                "person": str(self.another_person.id),
                "passport": str(another_passport.id),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        request_obj.refresh_from_db()
        self.assertEqual(request_obj.person_id, self.person.id)
        self.assertEqual(request_obj.passport_id, passport.id)

    def test_visa_post_and_patch_match_detail_response_keys(self):
        passport = self._build_passport_for_visa_request("P-VISA-400")
        create_response = self.client.post(
            self.visa_list_url,
            self._visa_create_payload(passport, "42"),
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        visa_obj = Visa.objects.first()
        detail_url = self._url("visa-detail", pk=visa_obj.pk)
        detail_after_create = self.client.get(detail_url, format="json")

        self.assertEqual(detail_after_create.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(create_response, detail_after_create)

        patch_response = self.client.patch(
            detail_url,
            {"status": "SUSPENDED"},
            format="json",
        )
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)

        detail_after_patch = self.client.get(detail_url, format="json")
        self.assertEqual(detail_after_patch.status_code, status.HTTP_200_OK)
        self._assert_same_top_level_keys(patch_response, detail_after_patch)

    def test_visa_invalid_create_and_patch_keep_400_error_contract(self):
        passport = self._build_passport_for_visa_request("P-VISA-401")
        invalid_create_payload = self._visa_create_payload(passport, "43")
        invalid_create_payload["country"] = "not-a-uuid"

        create_invalid = self.client.post(
            self.visa_list_url,
            invalid_create_payload,
            format="json",
        )
        self.assertEqual(create_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("country", create_invalid.json())

        created = self.client.post(
            self.visa_list_url,
            self._visa_create_payload(passport, "44"),
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        visa_obj = Visa.objects.get(passport_id=passport.id, status="ACTIVE")
        detail_url = self._url("visa-detail", pk=visa_obj.pk)
        patch_invalid = self.client.patch(
            detail_url,
            {"country": "not-a-uuid"},
            format="json",
        )

        self.assertEqual(patch_invalid.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("country", patch_invalid.json())
