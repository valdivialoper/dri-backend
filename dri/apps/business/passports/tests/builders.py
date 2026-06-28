from datetime import date

from apps.business.entity.models import Country, Entity, Municipality, Province
from apps.business.passports.models import PassportType
from apps.business.persons.models import Person


def build_country(suffix: str = "01") -> Country:
    return Country.objects.create(
        code_global=f"CG-{suffix}",
        code_region=f"CR-{suffix}",
        name_region=f"Region {suffix}",
        code_subregion=f"CSR-{suffix}",
        name_subregion=f"Subregion {suffix}",
        code_intermediate_region=f"CIR-{suffix}",
        name_intermediate_region=f"Interregion {suffix}",
        country_or_area=f"Pais {suffix}",
        code_M49=f"M49-{suffix}",
        code_ISO_alpha3=f"ISO-{suffix}",
    )


def build_province(suffix: str = "01") -> Province:
    return Province.objects.create(
        dpa=f"DPA-P-{suffix}",
        name=f"Provincia {suffix}",
        codename=f"PROV-{suffix}",
    )


def build_municipality(province: Province, suffix: str = "01") -> Municipality:
    return Municipality.objects.create(
        province=province,
        name=f"Municipio {suffix}",
        dpa=f"DPA-M-{suffix}",
    )


def build_entity(
    country: Country,
    province: Province,
    municipality: Municipality,
    suffix: str = "01",
) -> Entity:
    return Entity.objects.create(
        email=f"entity{suffix}@test.dev",
        contact_phone=f"5355512{suffix}",
        type=Entity.EntityTypesChoice.NATIONAL_COMPANY,
        code=f"E-{suffix}",
        name=f"Entidad {suffix}",
        short_name=f"Ent{suffix}",
        abbreviated_name=f"E{suffix}",
        legal_domicile=f"Direccion {suffix}",
        dpa=f"DPA-E-{suffix}",
        country=country,
        province=province,
        municipality=municipality,
    )


def build_person(identity_card_number: str, suffix: str = "01") -> Person:
    return Person.objects.create(
        name=f"Nombre {suffix}",
        last_name=f"Apellido {suffix}",
        identity_card_number=identity_card_number,
        email=f"person{suffix}@test.dev",
        phone=f"5355513{suffix}",
    )


def build_passport_type(name: str = "Corriente") -> PassportType:
    return PassportType.objects.create(name=name, description=f"Tipo {name}")


def passport_payload(person: Person, passport_type: PassportType, number: str = "P-001"):
    return {
        "person": person,
        "passport_number": number,
        "passport_type": passport_type,
        "issue_date": date(2025, 1, 1),
        "expiration_date": date(2030, 1, 1),
        "status": "VIGENTE",
        "observations": "OK",
    }


def passport_request_payload(person: Person, passport_type: PassportType):
    return {
        "person": person,
        "passport_type": passport_type,
        "transact_type": "CONFECCION",
        "request_type": "REGULAR",
        "journey_motivations": "Mision oficial",
    }


def visa_payload(person: Person, passport, country):
    return {
        "holder": person,
        "passport": passport,
        "country": country,
        "issue_date": date(2025, 1, 10),
        "validity_start_date": date(2025, 1, 15),
        "expiration_date": date(2026, 1, 15),
        "status": "ACTIVE",
    }


def visa_request_payload(person: Person, passport, destination_country):
    return {
        "person": person,
        "passport": passport,
        "destination_country": destination_country,
        "start_date": date(2026, 1, 10),
        "end_date": date(2026, 1, 20),
        "travel_motives": "Mision oficial",
        "status": "PENDING",
    }
