import json
from abc import ABC, abstractmethod
from excepciones import ErrorSistema
from clases import Paciente, Cita, Atencion


class RepositorioPacientes(ABC):
    @abstractmethod
    def listar_pacientes(self):
        pass

    @abstractmethod
    def guardar_pacientes(self, pacientes):
        pass


class RepositorioCitas(ABC):
    @abstractmethod
    def listar_citas(self):
        pass

    @abstractmethod
    def guardar_citas(self, citas):
        pass


class RepositorioAtenciones(ABC):
    @abstractmethod
    def listar_atenciones(self):
        pass

    @abstractmethod
    def guardar_atenciones(self, atenciones):
        pass


class RepositorioJson(RepositorioPacientes, RepositorioCitas, RepositorioAtenciones):
    """Implementación concreta en archivo JSON (cumple LSP respecto a las interfaces base)."""

    def __init__(self, ruta_archivo="datos.json"):
        self.ruta_archivo = ruta_archivo

    def _leer_todo(self):
        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except FileNotFoundError:
            return [], [], []
        except (OSError, json.JSONDecodeError):
            raise ErrorSistema("No se pudo leer el archivo de datos")

        try:
            pacientes = [Paciente(**d) for d in datos.get("pacientes", [])]
            citas = [Cita(**d) for d in datos.get("citas", [])]
            atenciones = [Atencion(**d) for d in datos.get("atenciones", [])]
        except (KeyError, TypeError, ValueError):
            raise ErrorSistema("El archivo de datos tiene información inválida")

        return pacientes, citas, atenciones

    def _escribir_todo(self, pacientes, citas, atenciones):
        datos = {
            "pacientes": [p.a_diccionario() for p in pacientes],
            "citas": [c.a_diccionario() for c in citas],
            "atenciones": [a.a_diccionario() for a in atenciones],
        }
        try:
            with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
        except OSError:
            raise ErrorSistema("No se pudo guardar el archivo de datos")

    def listar_pacientes(self):
        pacientes, _, _ = self._leer_todo()
        return pacientes

    def guardar_pacientes(self, pacientes):
        _, citas, atenciones = self._leer_todo()
        self._escribir_todo(pacientes, citas, atenciones)

    def listar_citas(self):
        _, citas, _ = self._leer_todo()
        return citas

    def guardar_citas(self, citas):
        pacientes, _, atenciones = self._leer_todo()
        self._escribir_todo(pacientes, citas, atenciones)

    def listar_atenciones(self):
        _, _, atenciones = self._leer_todo()
        return atenciones

    def guardar_atenciones(self, atenciones):
        pacientes, citas, _ = self._leer_todo()
        self._escribir_todo(pacientes, citas, atenciones)
