from datetime import date

from django.test import TestCase
from rest_framework.exceptions import ValidationError

from apps.business.passports.managers import PassportManager
from apps.business.passports.tests.builders import (
    build_passport_type,
    build_person,
    passport_payload,
)


class PassportManagerTests(TestCase):
    def setUp(self):
        self.manager = PassportManager()
        self.person = build_person("90010122340", "pm1")
        self.passport_type = build_passport_type("Corriente")

    def test_create_rejects_invalid_dates(self):
        data = passport_payload(self.person, self.passport_type, "P-INV-DATE")
        data["issue_date"] = date(2030, 1, 1)
        data["expiration_date"] = date(2025, 1, 1)

        with self.assertRaises(ValidationError) as exc:
            self.manager.create(data)

        self.assertIn("dates", exc.exception.detail)

    def test_create_rejects_duplicate_passport_number(self):
        first_data = passport_payload(self.person, self.passport_type, "P-UNIQ-001")
        self.manager.create(first_data)

        second_data = passport_payload(self.person, self.passport_type, "P-UNIQ-001")

        with self.assertRaises(ValidationError) as exc:
            self.manager.create(second_data)

        self.assertIn("passport_number", exc.exception.detail)

    def test_update_rejects_status_change(self):
        instance = self.manager.create(
            passport_payload(self.person, self.passport_type, "P-IMM-STATUS")
        )

        with self.assertRaises(ValidationError) as exc:
            self.manager.update(instance, {"status": "ANULADO"})

        self.assertIn("status", exc.exception.detail)

    def test_update_accepts_expiration_date_change(self):
        instance = self.manager.create(
            passport_payload(self.person, self.passport_type, "P-UPD-EXP")
        )

        updated = self.manager.update(
            instance,
            {"expiration_date": date(2031, 1, 1), "observations": "Renovado"},
        )

        self.assertEqual(updated.expiration_date, date(2031, 1, 1))
        self.assertEqual(updated.observations, "Renovado")
