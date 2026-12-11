"""Modelo de una tarea del sistema de productividad."""

from dataclasses import dataclass
from datetime import date

# Valor numérico de cada prioridad: mayor número = más urgente.
PRIORIDADES = {"Alta": 3, "Media": 2, "Baja": 1}


@dataclass
class Tarea:
    id: int
    descripcion: str
    prioridad: str          # "Alta", "Media" o "Baja"
    vencimiento: date       # fecha de vencimiento

    def __post_init__(self):
        if self.prioridad not in PRIORIDADES:
            raise ValueError("La prioridad debe ser Alta, Media o Baja.")

    def clave_prioridad(self):
        """Clave para comparar tareas en el montículo.

        Primero gana la prioridad más alta; si empatan, la que vence antes;
        si también empatan, la de ID menor (así el orden siempre es único).
        Se devuelve una tupla que es MAYOR cuanto más urgente es la tarea.
        """
        return (PRIORIDADES[self.prioridad], -self.vencimiento.toordinal(), -self.id)

    def es_mas_urgente_que(self, otra):
        return self.clave_prioridad() > otra.clave_prioridad()

    def __str__(self):
        return (f"[{self.id}] {self.descripcion} "
                f"(Prioridad: {self.prioridad}, vence: {self.vencimiento.isoformat()})")
