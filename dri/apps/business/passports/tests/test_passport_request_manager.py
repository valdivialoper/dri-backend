import uuid

from django.test import TestCase
from rest_framework.exceptions import ValidationError

from apps.business.passports.managers import PassportRequestManager
from apps.business.passports.tests.builders import (
    build_passport_type,
    build_person,
    passport_request_payload,
)


class PassportRequestManagerTests(TestCase):
    def setUp(self):
        self.manager = PassportRequestManager
        self.person = build_person("90010132340", "pr1")
        self.passport_type = build_passport_type("Oficial")

    def test_create_rejects_non_existing_person(self):
        data = passport_request_payload(self.person, self.passport_type)
        data["person"] = uuid.uuid4()

        with self.assertRaises(ValidationError) as exc:
            self.manager.create(data)

        self.assertIn("person", exc.exception.detail)

    def test_create_rejects_invalid_transact_type(self):
        data = passport_request_payload(self.person, self.passport_type)
        data["transact_type"] = "INVALIDO"

        with self.assertRaises(ValidationError) as exc:
            self.manager.create(data)

        self.assertIn("transact_type", exc.exception.detail)

    def test_update_rejects_person_change(self):
        instance = self.manager.create(
            passport_request_payload(self.person, self.passport_type)
        )

        with self.assertRaises(ValidationError) as exc:
            self.manager.update(instance, {"person": uuid.uuid4()})

        self.assertIn("person", exc.exception.detail)

    def test_update_rejects_invalid_request_type(self):
        instance = self.manager.create(
            passport_request_payload(self.person, self.passport_type)
        )

        with self.assertRaises(ValidationError) as exc:
            self.manager.update(instance, {"request_type": "INVALIDA"})

        self.assertIn("request_type", exc.exception.detail)
