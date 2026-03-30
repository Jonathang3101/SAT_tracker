"""
Business logic services for SAT Tracker application.
"""


class RiskCalculatorService:
    """
    Servicio para calcular el nivel de riesgo y puntajes SAT.
    """

    @staticmethod
    def calculate_risk_level(total_score: int) -> str:
        """
        Calcula el nivel de riesgo basado en el puntaje total SAT.

        Args:
            total_score: Puntaje total SAT (suma de las tres secciones)

        Returns:
            str: 'HIGH', 'MEDIUM', o 'LOW'
        """
        if total_score < 1000:
            return 'HIGH'
        elif 1000 <= total_score <= 1200:
            return 'MEDIUM'
        else:
            return 'LOW'

    @staticmethod
    def calculate_total_score(reading: int, writing: int, math: int) -> int:
        """
        Calcula el puntaje total SAT sumando las tres secciones.

        Args:
            reading: Puntaje de lectura (200-800)
            writing: Puntaje de escritura (200-800)
            math: Puntaje de matemáticas (200-800)

        Returns:
            int: Puntaje total (suma de las tres secciones)
        """
        return reading + writing + math
