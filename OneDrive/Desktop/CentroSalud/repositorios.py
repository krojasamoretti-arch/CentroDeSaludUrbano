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


def _codificar(valor):
    """Prepara un valor para guardarlo: protege el separador '|' y los saltos de línea."""
    texto = str(valor).replace("\\", "\\\\").replace("|", "\\p")
    return texto.replace("\r", "").replace("\n", "\\n")


def _decodificar(texto):
    """Revierte lo que hizo _codificar al leer el archivo."""
    equivalencias = {"p": "|", "n": "\n", "\\": "\\"}
    resultado = []
    i = 0
    while i < len(texto):
        caracter = texto[i]
        if caracter == "\\" and i + 1 < len(texto):
            resultado.append(equivalencias.get(texto[i + 1], texto[i + 1]))
            i += 2
        else:
            resultado.append(caracter)
            i += 1
    return "".join(resultado)


class RepositorioTxt(RepositorioPacientes, RepositorioCitas, RepositorioAtenciones):
    """Implementación concreta en archivo de texto (cumple LSP respecto a las interfaces base).

    Formato de datos.txt: una sección por tipo de dato y un registro por línea,
    con los campos separados por '|'. Las líneas que empiezan con '#' son comentarios.

        [PACIENTES]
        dni|nombres|edad|sexo|comunidad
        [CITAS]
        id_cita|dni_paciente|fecha|hora|motivo|estado
        [ATENCIONES]
        id_atencion|dni_paciente|fecha|sintomas|diagnostico|tratamiento
    """

    SECCIONES = ("PACIENTES", "CITAS", "ATENCIONES")

    def __init__(self, ruta_archivo="datos.txt"):
        self.ruta_archivo = ruta_archivo

    def _leer_registros(self):
        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as archivo:
                lineas = archivo.read().splitlines()
        except FileNotFoundError:
            return {seccion: [] for seccion in self.SECCIONES}
        except (OSError, UnicodeDecodeError):
            raise ErrorSistema("No se pudo leer el archivo de datos")

        registros = {seccion: [] for seccion in self.SECCIONES}
        actual = None
        for linea in lineas:
            linea = linea.strip()
            if linea == "" or linea.startswith("#"):
                continue
            if linea.startswith("[") and linea.endswith("]"):
                actual = linea[1:-1].strip().upper()
                if actual not in registros:
                    raise ErrorSistema("El archivo de datos tiene información inválida")
                continue
            if actual is None:
                raise ErrorSistema("El archivo de datos tiene información inválida")
            registros[actual].append([_decodificar(c) for c in linea.split("|")])
        return registros

    def _leer_todo(self):
        registros = self._leer_registros()
        try:
            pacientes = [Paciente(*campos) for campos in registros["PACIENTES"]]
            citas = [Cita(int(campos[0]), *campos[1:]) for campos in registros["CITAS"]]
            atenciones = [
                Atencion(int(campos[0]), *campos[1:]) for campos in registros["ATENCIONES"]
            ]
        except (IndexError, TypeError, ValueError):
            raise ErrorSistema("El archivo de datos tiene información inválida")
        return pacientes, citas, atenciones

    @staticmethod
    def _linea(entidad):
        # a_diccionario() devuelve los campos en el mismo orden del formato del archivo
        return "|".join(_codificar(valor) for valor in entidad.a_diccionario().values())

    def _escribir_todo(self, pacientes, citas, atenciones):
        lineas = [
            "# Datos del Centro de Salud Urbano",
            "# Un registro por línea, campos separados por |",
            "",
            "[PACIENTES]",
            "# dni|nombres|edad|sexo|comunidad",
        ]
        lineas += [self._linea(p) for p in pacientes]
        lineas += [
            "",
            "[CITAS]",
            "# id_cita|dni_paciente|fecha|hora|motivo|estado",
        ]
        lineas += [self._linea(c) for c in citas]
        lineas += [
            "",
            "[ATENCIONES]",
            "# id_atencion|dni_paciente|fecha|sintomas|diagnostico|tratamiento",
        ]
        lineas += [self._linea(a) for a in atenciones]
        try:
            with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:
                archivo.write("\n".join(lineas) + "\n")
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
