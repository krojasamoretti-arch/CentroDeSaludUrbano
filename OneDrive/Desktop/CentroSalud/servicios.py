from abc import ABC, abstractmethod
from functools import reduce
from excepciones import (
    PacienteDuplicadoError,
    PacienteNoEncontradoError,
    CitaDuplicadaError,
)
from clases import Paciente, Cita, Atencion
from repositorios import RepositorioPacientes, RepositorioCitas, RepositorioAtenciones


class ServicioPacientes:
    def __init__(self, repo_pacientes: RepositorioPacientes):
        self._repo = repo_pacientes
        self._pacientes = self._repo.listar_pacientes()

    def listar(self):
        return list(self._pacientes)

    def listar_ordenados_por_nombre(self):
        return sorted(self._pacientes, key=lambda p: p.nombres)

    def registrar(self, dni, nombres, edad, sexo, comunidad):
        nuevo = Paciente(dni, nombres, edad, sexo, comunidad)
        if any(p.dni == nuevo.dni for p in self._pacientes):
            raise PacienteDuplicadoError("Ya existe un paciente con ese DNI")
        self._pacientes.append(nuevo)
        self._repo.guardar_pacientes(self._pacientes)
        return nuevo

    def buscar_por_dni(self, dni):
        for p in self._pacientes:
            if p.dni == dni:
                return p
        raise PacienteNoEncontradoError("No existe un paciente con ese DNI")

    def edad_promedio(self):
        if not self._pacientes:
            return 0
        edades = map(lambda p: p.edad, self._pacientes)
        total = reduce(lambda a, b: a + b, edades)
        return round(total / len(self._pacientes), 1)


class ServicioCitas:
    def __init__(self, repo_citas: RepositorioCitas, servicio_pacientes: ServicioPacientes):
        self._repo = repo_citas
        self._servicio_pacientes = servicio_pacientes
        self._citas = self._repo.listar_citas()

    def _siguiente_id(self):
        return max((c.id_cita for c in self._citas), default=0) + 1

    def listar(self):
        return list(self._citas)

    def programar(self, dni, fecha, hora, motivo):
        paciente = self._servicio_pacientes.buscar_por_dni(dni)
        cita = Cita(self._siguiente_id(), paciente.dni, fecha, hora, motivo)
        for c in self._citas:
            if c.fecha == cita.fecha and c.hora == cita.hora and c.estado == "PENDIENTE":
                raise CitaDuplicadaError("Ya hay una cita pendiente en esa fecha y hora")
        self._citas.append(cita)
        self._repo.guardar_citas(self._citas)
        return cita

    def filtrar_por_fecha(self, fecha):
        return list(filter(lambda c: c.fecha == fecha, self._citas))

    def pendientes(self):
        return list(filter(lambda c: c.estado == "PENDIENTE", self._citas))

    def conteo_por_fecha(self):
        resultado = {}
        for c in self._citas:
            resultado[c.fecha] = resultado.get(c.fecha, 0) + 1
        return resultado


class ServicioAtenciones:
    def __init__(self, repo_atenciones: RepositorioAtenciones, servicio_pacientes: ServicioPacientes):
        self._repo = repo_atenciones
        self._servicio_pacientes = servicio_pacientes
        self._atenciones = self._repo.listar_atenciones()

    def _siguiente_id(self):
        return max((a.id_atencion for a in self._atenciones), default=0) + 1

    def listar(self):
        return list(self._atenciones)

    def registrar(self, dni, fecha, sintomas, diagnostico, tratamiento):
        paciente = self._servicio_pacientes.buscar_por_dni(dni)
        atencion = Atencion(
            self._siguiente_id(), paciente.dni, fecha, sintomas, diagnostico, tratamiento
        )
        self._atenciones.append(atencion)
        self._repo.guardar_atenciones(self._atenciones)
        return atencion

    def listar_por_paciente(self, dni):
        self._servicio_pacientes.buscar_por_dni(dni)
        return list(filter(lambda a: a.dni_paciente == dni, self._atenciones))


# --- Reportes extensibles (OCP) ---

class SeccionReporte(ABC):
    """Permite añadir nuevas secciones al reporte sin modificar el generador."""

    @abstractmethod
    def generar_lineas(self, srv_pacientes: ServicioPacientes,
                       srv_citas: ServicioCitas,
                       srv_atenciones: ServicioAtenciones):
        pass


class SeccionResumenGeneral(SeccionReporte):
    def generar_lineas(self, srv_pacientes, srv_citas, srv_atenciones):
        pacientes = srv_pacientes.listar()
        citas = srv_citas.listar()
        atenciones = srv_atenciones.listar()
        return [
            f"Pacientes registrados: {len(pacientes)}",
            f"Edad promedio: {srv_pacientes.edad_promedio()}",
            f"Citas registradas: {len(citas)}",
            f"Citas pendientes: {len(srv_citas.pendientes())}",
            f"Atenciones registradas: {len(atenciones)}",
        ]


class SeccionCitasPorFecha(SeccionReporte):
    def generar_lineas(self, srv_pacientes, srv_citas, srv_atenciones):
        lineas = ["", "Citas por fecha:"]
        for fecha, cantidad in srv_citas.conteo_por_fecha().items():
            lineas.append(f"   {fecha}: {cantidad}")
        return lineas


class GeneradorReporte:
    def __init__(self, srv_pacientes: ServicioPacientes,
                 srv_citas: ServicioCitas,
                 srv_atenciones: ServicioAtenciones,
                 secciones=None):
        self._srv_pacientes = srv_pacientes
        self._srv_citas = srv_citas
        self._srv_atenciones = srv_atenciones
        self._secciones = secciones or [
            SeccionResumenGeneral(),
            SeccionCitasPorFecha(),
        ]

    def agregar_seccion(self, seccion: SeccionReporte):
        self._secciones.append(seccion)

    def generar_texto(self):
        lineas = ["REPORTE GENERAL", ""]
        for seccion in self._secciones:
            lineas.extend(
                seccion.generar_lineas(
                    self._srv_pacientes, self._srv_citas, self._srv_atenciones
                )
            )
        return "\n".join(lineas)