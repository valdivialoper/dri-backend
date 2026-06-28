from datetime import date


class CubanIdentityCardParser:
    """
    Clase de utilidad para parsear el número de carnet de identidad de un ciudadano cubano.

    Info
        El número de identidad se genera a partir de un algoritmo matemático por un sistema informático y es único, por cada ciudadano.

    Está compuesto por 11 dígitos:
        * Los 6 primeros dígitos corresponden a la fecha de nacimiento (año/mes/día).
        * El séptimo dígito define el siglo de nacimiento del ciudadano. (El dígito 9 señala que el ciudadano nació en el siglo XIX; del 0 al 5 que nació en el siglo XX; y los dígitos 6, 7 y 8 indican que nació en el siglo XXI).
        * El octavo y el noveno dígito son números aleatorios.
        * El décimo y el onceno dígito corresponden al sexo. (Los dígitos impares para el sexo femenino y los pares para el sexo masculino).
    """

    def __init__(self, value: str):
        assert value
        assert len(value) == 11
        assert all(char.isdigit() for char in value)

        self.value = value

    def parse_date_of_birth(self) -> date:
        """
        Obtiene la fecha de nacimiento de la persona

        * Los 6 primeros dígitos corresponden a la fecha de nacimiento (año/mes/día).
        * El séptimo dígito define el siglo de nacimiento del ciudadano. (El dígito 9 señala que el ciudadano nació en el siglo XIX; del 0 al 5 que nació en el siglo XX; y los dígitos 6, 7 y 8 indican que nació en el siglo XXI).
        :return: fecha de nacimiento
        """

        year = int(self.value[:2])
        month = int(self.value[2:4])
        day = int(self.value[4:6])

        seventh_digit = int(self.value[6])
        if 6 <= seventh_digit <= 8:
            year += 2000
        else:
            year += 1900

        return date(year, month, day)

    def parse_sex(self) -> str:
        """
        Obtiene el sexo de la persona

        * El décimo y el onceno dígito corresponden al sexo. (Los dígitos impares para el sexo femenino y los pares para el sexo masculino).

        :return: 'M' masculino 'F' femenino
        """

        tenth_digit: int = int(self.value[9])

        if tenth_digit % 2 == 0:
            return "MALE"

        return "FEMALE"
