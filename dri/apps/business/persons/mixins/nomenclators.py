from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.business.persons.models import Person
from shared.serializers import KeyLabelSerializer


class PersonNomenclatorsMixin(object):

    @extend_schema(
        tags=["Nomencladores"],
        summary="Nomencladores de persona",
        description="""
        Devuelve los nomencladores de persona, incluye:

            * Categoría científica: scientificCategory
            * Categoría docente: educationalCategory
            * Categoría tecnológica: technologyCategory
            * Grado científico: scientificDegree
            * Grado académico: academicDegree
        """,
    )
    @action(
        detail=False,
        methods=["GET"],
        url_path="nomenclators",
        url_name="nomenclators",
    )
    def get_nomenclators(self, request, *args, **kwargs):
        data = {
            "scientific_category": [
                {"key": i[0], "label": i[1]}
                for i in Person.ScientificCategoriesChoice.choices
            ],
            "educational_category": [
                {"key": i[0], "label": i[1]}
                for i in Person.EducationalCategoriesChoice.choices
            ],
            "scientific_degree": [
                {"key": i[0], "label": i[1]}
                for i in Person.ScientificDegreeChoice.choices
            ],
            "academic_degree": [
                {"key": i[0], "label": i[1]} for i in Person.AcademicDegree.choices
            ],
            "technology_category": [
                {"key": i[0], "label": i[1]}
                for i in Person.TechnologyCategories.choices
            ],
        }

        serializer = self.get_serializer(data)
        return Response(serializer.data)

    @extend_schema(
        tags=["Nomencladores"],
        summary="Grados científicos",
        description="Lista los grados científicos de la persona",
        responses=KeyLabelSerializer,
    )
    @action(
        detail=False,
        methods=["GET"],
        url_path="scientific-degrees",
        url_name="scientific-degrees",
    )
    def get_scientific_degrees(self, request, *args, **kwargs):
        data = [
            {"key": sd[0], "label": sd[1]}
            for sd in Person.ScientificDegreeChoice.choices
        ]

        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Nomencladores"],
        summary="Grados académicos",
        description="Lista los grados académicos de la persona",
        responses=KeyLabelSerializer,
    )
    @action(
        detail=False,
        methods=["GET"],
        url_path="academic-degrees",
        url_name="academic-degrees",
    )
    def get_academic_degrees(self, request, *args, **kwargs):
        data = [{"key": sd[0], "label": sd[1]} for sd in Person.AcademicDegree.choices]

        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Nomencladores"],
        summary="Categorías científicas",
        description="Lista las categorías científicas de la persona",
        responses=KeyLabelSerializer,
    )
    @action(
        detail=False,
        methods=["GET"],
        url_path="scientific-categories",
        url_name="scientific-categories",
    )
    def get_scientific_categories(self, request, *args, **kwargs):
        data = [
            {"key": sd[0], "label": sd[1]}
            for sd in Person.ScientificCategoriesChoice.choices
        ]

        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Nomencladores"],
        summary="Categorías docentes",
        description="Lista las categorías docentes de la persona",
        responses=KeyLabelSerializer,
    )
    @action(
        detail=False,
        methods=["GET"],
        url_path="educational-categories",
        url_name="educational-categories",
    )
    def get_educational_categories(self, request, *args, **kwargs):
        data = [
            {"key": sd[0], "label": sd[1]}
            for sd in Person.EducationalCategoriesChoice.choices
        ]

        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Nomencladores"],
        summary="Categorías tecnológicas",
        description="Lista las categorías tecnológicas de la persona",
        responses=KeyLabelSerializer,
    )
    @action(
        detail=False,
        methods=["GET"],
        url_path="technology-categories",
        url_name="technology-categories",
    )
    def get_technology_categories(self, request, *args, **kwargs):
        data = [
            {"key": sd[0], "label": sd[1]} for sd in Person.TechnologyCategories.choices
        ]

        return Response(data, status=status.HTTP_200_OK)
