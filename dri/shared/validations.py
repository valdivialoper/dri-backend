from datetime import datetime

from django.utils import timezone

from shared import utils
from shared.exceptions import BadRequest
from shared.utils import truncate_to_x_decimals


class DateTimeValidations:
    """
    Clase que contiene validaciones para valores de fecha (datetime).
    """

    @staticmethod
    def validate_until_now(date: datetime, detail: str | None = None) -> None:
        """
        Verifica que la fecha dada no sea mayor que la fecha actual, lanza una excepción (400) en caso contrario.

        :param date: fecha a validar
        :param detail: descripción del error (opcional)
        :exception BadRequest: "La fecha especificada {date} es mayor que la fecha actual"
        :return: None
        """

        default_error = f"La fecha especificada {date} es mayor que la fecha actual"

        if date > timezone.now():
            raise BadRequest(
                detail={
                    "code": "invalid_date",
                    "detail": detail if detail else default_error,
                }
            )

    @staticmethod
    def validate_date_range(
        start_date: datetime, end_date: datetime, detail: str | None = None
    ) -> None:
        """
        Valida un rango de fecha y lanza una excepción (400) en caso contrario.

        :param start_date: fecha de inicio
        :param end_date: fecha de fin
        :param detail: descripción del error (opcional)
        :exception BadRequest: "La fecha de inicio {start_date} debe ser menor que la fecha de fin {end_date}"
        :return: None
        """

        default_error = (
            f"Start date ({start_date}) must be lesser than end date ({end_date})"
        )

        if start_date >= end_date:
            raise BadRequest(
                {
                    "code": "invalid_date_range",
                    "detail": detail if detail else default_error,
                }
            )

    @staticmethod
    def validate_dates_in_range(
        dates: list[datetime],
        start_date: datetime,
        end_date: datetime,
        detail: str | None = None,
    ) -> None:
        """
        Verifica que un listado de fechas se encuentre entre un rango determinado,
        lanza una excepción (400) en caso contrario.

        :param dates: listado de fechas a validar
        :param start_date: fecha de inicio
        :param end_date: fecha de fin
        :param detail: descripción del error (opcional)
        :exception BadRequest: "Todas las fechas del listado no se encuentran dentro del rango de fecha especificado (de {start_date} hasta {end_date})"
        :return: None
        """

        default_error = f"Todas las fechas del listado no se encuentran dentro del rango de fecha especificado (de {start_date} hasta {end_date})"

        for date in dates:
            if date < start_date or date > end_date:
                raise BadRequest(
                    {
                        "code": "invalid_dates_in_range",
                        "detail": detail if detail else default_error,
                    }
                )


class FloatValidation:

    @staticmethod
    def truncate(value: float) -> float:
        """
        Validate float value and truncate it to two decimal places

        :param value: Float value
        :return: Float value truncated to two decimal places
        """

        return utils.truncate_to_x_decimals(value)


def parse_money_char_value(value: str, decimal_places: int = 2) -> float:
    comma_less_value = value.replace(",", "")
    parsed = float(comma_less_value)
    parsed = truncate_to_x_decimals(number=parsed, decimal_places=decimal_places)
    return parsed
