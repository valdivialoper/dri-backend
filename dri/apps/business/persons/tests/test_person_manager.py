from rest_framework.exceptions import ValidationError
from django.test import TestCase

from apps.business.entity.models import Entity, Municipality, Province
from apps.business.persons.managers import PersonManager
from apps.business.persons.models import Person


class PersonManagerTests(TestCase):
    def setUp(self):
        self.manager = PersonManager()

    def test_update_person_rejects_identity_card_change(self):
        person = Person.objects.create(
            name="Marco",
            last_name="Vazquez",
            identity_card_number="90010112345",
            email="marco@test.dev",
            phone="5355511111",
        )

        with self.assertRaises(ValidationError) as exc:
            self.manager.update_person(
                person,
                identity_card_number="90010154321",
            )

        self.assertIn("identity_card_number", exc.exception.detail)

    def test_validate_person_for_tramite_returns_false_with_missing_fields(self):
        person = Person.objects.create(
            name="Ana",
            last_name="Perez",
            identity_card_number="90010112346",
        )

        result = self.manager.validate_person_for_tramite(
            person_id=person.id,
            tramite_type="SOLICITUD_PASAPORTE",
        )

        self.assertFalse(result)

    def test_validate_person_for_tramite_returns_true_when_all_required_fields_present(self):
        province = Province.objects.first()
        self.assertIsNotNone(province)

        municipality = Municipality.objects.filter(province=province).first()
        self.assertIsNotNone(municipality)

        entity = Entity.objects.filter(province=province, municipality=municipality).first()
        self.assertIsNotNone(entity)

        person = Person.objects.create(
            name="Laura",
            last_name="Gomez",
            identity_card_number="90010112348",
            email="laura@test.dev",
            phone="5355599999",
            current_province=province,
            current_municipality=municipality,
            current_street="Calle 1",
            current_house_number="10",
            current_between_streets="A y B",
            current_neighborhood="Centro",
            origin_province=province,
            origin_municipality=municipality,
            entity=entity,
            position="Especialista",
            photo="persons/photos/laura.png",
            skin_color=Person.SkinColorChoice.WHITE,
            hair_color=Person.HairColorChoice.BLACK,
            eyes_color=Person.EyesColorChoice.LIGHT,
            height=1.70,
            mother_full_name="Maria Gomez",
            father_full_name="Jose Gomez",
        )

        result = self.manager.validate_person_for_tramite(
            person_id=person.id,
            tramite_type="SOLICITUD_PASAPORTE",
        )

        self.assertTrue(result)

    def test_validate_person_for_tramite_raises_for_invalid_type(self):
        person = Person.objects.create(
            name="Luis",
            last_name="Diaz",
            identity_card_number="90010112347",
        )

        with self.assertRaises(ValidationError) as exc:
            self.manager.validate_person_for_tramite(
                person_id=person.id,
                tramite_type="TRAMITE_INEXISTENTE",
            )

        self.assertIn("tramite_type", exc.exception.detail)
