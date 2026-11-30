from abc import ABC, abstractmethod
from datetime import datetime


def texto_obligatorio(valor, campo):
    valor = str(valor).strip()
    if valor == "":
        raise ValueError(f"El campo {campo} es obligatorio")
    return valor


def validar_fecha(valor):
    try:
        datetime.strptime(valor, "%d/%m/%Y")
    except ValueError:
        raise ValueError("Fecha inválida, use el formato DD/MM/AAAA")
    return valor


def validar_hora(valor):
    try:
        datetime.strptime(valor, "%H:%M")
    except ValueError:
        raise ValueError("Hora inválida, use el formato HH:MM")
    return valor


class ReglaValidacion(ABC):
    """Interfaz base para reglas de validación extensibles (OCP)."""

    @abstractmethod
    def validar(self, valor):
        pass


class ReglaDniPeru(ReglaValidacion):
    def validar(self, valor):
        valor = texto_obligatorio(valor, "DNI")
        if not (valor.isdigit() and len(valor) == 8):
            raise ValueError("El DNI debe tener exactamente 8 dígitos")
        return valor


class ReglaRangoEdad(ReglaValidacion):
    def __init__(self, minimo=0, maximo=120):
        self.minimo = minimo
        self.maximo = maximo

    def validar(self, valor):
        try:
            edad = int(valor)
        except (ValueError, TypeError):
            raise ValueError("La edad debe ser un número entero")
        if edad < self.minimo or edad > self.maximo:
            raise ValueError(f"La edad debe estar entre {self.minimo} y {self.maximo}")
        return edad


class ReglaValoresPermitidos(ReglaValidacion):
    def __init__(self, campo, permitidos):
        self.campo = campo
        self.permitidos = tuple(v.upper() for v in permitidos)

    def validar(self, valor):
        val = texto_obligatorio(valor, self.campo).upper()
        if val not in self.permitidos:
            raise ValueError(f"{self.campo} inválido. Valores permitidos: {', '.join(self.permitidos)}")
        return val
