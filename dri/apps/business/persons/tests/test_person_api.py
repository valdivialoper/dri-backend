from django.urls import NoReverseMatch, reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.business.entity.models import Entity, Municipality, Province
from apps.business.persons.models import Person


class PersonAPITestCase(APITestCase):
    def setUp(self):
        self.province = Province.objects.first()
        self.municipality = Municipality.objects.filter(province=self.province).first()
        self.entity = Entity.objects.filter(province=self.province).first()

        self.assertIsNotNone(self.province)
        self.assertIsNotNone(self.municipality)
        self.assertIsNotNone(self.entity)

        self.person_list_url = self._url("person-list")
        self.person_validation_url = self._url("person-validation")

    def _url(self, name: str, **kwargs):
        try:
            return reverse(name, kwargs=kwargs or None)
        except NoReverseMatch:
            return reverse(f"v1:{name}", kwargs=kwargs or None)

    def _person_payload(self, identity_card_number: str):
        return {
            "name": "Ana",
            "last_name": "Perez",
            "email": "ana.perez@test.dev",
            "identity_card_number": identity_card_number,
            "phone": "5355512345",
            "current_province": str(self.province.id),
            "current_municipality": str(self.municipality.id),
        }

    def _complete_person(self, ci: str = "90010112345"):
        province = Province.objects.filter(id=self.province.id).first()
        municipality = Municipality.objects.filter(id=self.municipality.id).first()
        entity = Entity.objects.filter(id=self.entity.id).first()

        return Person.objects.create(
            name="Carlos",
            last_name="Suarez",
            identity_card_number=ci,
            email="carlos.suarez@test.dev",
            phone="5355512346",
            current_province=province,
            current_municipality=municipality,
            current_street="Calle A",
            current_house_number="12",
            current_between_streets="B y C",
            current_neighborhood="Centro",
            origin_province=province,
            origin_municipality=municipality,
            entity=entity,
            position="Especialista",
            photo="people/test.jpg",
            skin_color="Trigueño",
            hair_color="Negro",
            eyes_color="Marrones",
            height=1.75,
            mother_full_name="Madre Demo",
            father_full_name="Padre Demo",
        )

    def test_create_person_returns_201_and_persists(self):
        payload = self._person_payload("90010112348")

        response = self.client.post(self.person_list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Person.objects.filter(identity_card_number="90010112348").exists())

    def test_create_person_with_invalid_identity_returns_400_and_no_persist(self):
        payload = self._person_payload("123")

        response = self.client.post(self.person_list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Person.objects.filter(identity_card_number="123").exists())

    def test_validation_action_returns_200_for_complete_person(self):
        person = self._complete_person()

        response = self.client.patch(
            self.person_validation_url,
            {"id": str(person.id), "tramite_type": "SOLICITUD_PASAPORTE"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patch_rejects_identity_change_and_keeps_original(self):
        person = self._complete_person(ci="90010112349")
        detail_url = self._url("person-detail", pk=person.pk)

        response = self.client.patch(
            detail_url,
            {"identity_card_number": "90010112348"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        person.refresh_from_db()
        self.assertEqual(person.identity_card_number, "90010112349")
