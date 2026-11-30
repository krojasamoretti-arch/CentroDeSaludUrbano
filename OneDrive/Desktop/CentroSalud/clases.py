from validadores import (
    texto_obligatorio,
    validar_fecha,
    validar_hora,
    ReglaDniPeru,
    ReglaRangoEdad,
    ReglaValoresPermitidos,
)


class Paciente:
    REGLA_DNI = ReglaDniPeru()
    REGLA_EDAD = ReglaRangoEdad(0, 120)
    REGLA_SEXO = ReglaValoresPermitidos("Sexo", ("M", "F"))

    def __init__(self, dni, nombres, edad, sexo, comunidad,
                 regla_dni=None, regla_edad=None, regla_sexo=None):
        self._regla_dni = regla_dni or self.REGLA_DNI
        self._regla_edad = regla_edad or self.REGLA_EDAD
        self._regla_sexo = regla_sexo or self.REGLA_SEXO

        self.dni = dni
        self.nombres = nombres
        self.edad = edad
        self.sexo = sexo
        self.comunidad = comunidad

    @property
    def dni(self):
        return self._dni

    @dni.setter
    def dni(self, valor):
        self._dni = self._regla_dni.validar(valor)

    @property
    def nombres(self):
        return self._nombres

    @nombres.setter
    def nombres(self, valor):
        self._nombres = texto_obligatorio(valor, "Nombres")

    @property
    def edad(self):
        return self._edad

    @edad.setter
    def edad(self, valor):
        self._edad = self._regla_edad.validar(valor)

    @property
    def sexo(self):
        return self._sexo

    @sexo.setter
    def sexo(self, valor):
        self._sexo = self._regla_sexo.validar(valor)

    @property
    def comunidad(self):
        return self._comunidad

    @comunidad.setter
    def comunidad(self, valor):
        self._comunidad = texto_obligatorio(valor, "Comunidad")

    def a_diccionario(self):
        return {
            "dni": self._dni,
            "nombres": self._nombres,
            "edad": self._edad,
            "sexo": self._sexo,
            "comunidad": self._comunidad,
        }


class Cita:
    ESTADOS_PERMITIDOS = ("PENDIENTE", "ATENDIDA", "CANCELADA")

    def __init__(self, id_cita, dni_paciente, fecha, hora, motivo, estado="PENDIENTE",
                 estados_permitidos=None):
        self._regla_estado = ReglaValoresPermitidos(
            "Estado", estados_permitidos or self.ESTADOS_PERMITIDOS
        )
        self._id_cita = id_cita
        self._dni_paciente = dni_paciente
        self.fecha = fecha
        self.hora = hora
        self.motivo = motivo
        self.estado = estado

    @property
    def id_cita(self):
        return self._id_cita

    @property
    def dni_paciente(self):
        return self._dni_paciente

    @property
    def fecha(self):
        return self._fecha

    @fecha.setter
    def fecha(self, valor):
        self._fecha = validar_fecha(valor)

    @property
    def hora(self):
        return self._hora

    @hora.setter
    def hora(self, valor):
        self._hora = validar_hora(valor)

    @property
    def motivo(self):
        return self._motivo

    @motivo.setter
    def motivo(self, valor):
        self._motivo = texto_obligatorio(valor, "Motivo")

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        self._estado = self._regla_estado.validar(valor)

    def a_diccionario(self):
        return {
            "id_cita": self._id_cita,
            "dni_paciente": self._dni_paciente,
            "fecha": self._fecha,
            "hora": self._hora,
            "motivo": self._motivo,
            "estado": self._estado,
        }


class Atencion:
    def __init__(self, id_atencion, dni_paciente, fecha, sintomas, diagnostico, tratamiento):
        self._id_atencion = id_atencion
        self._dni_paciente = dni_paciente
        self._fecha = validar_fecha(fecha)
        self._sintomas = texto_obligatorio(sintomas, "Síntomas")
        self._diagnostico = texto_obligatorio(diagnostico, "Diagnóstico")
        self._tratamiento = texto_obligatorio(tratamiento, "Tratamiento")

    @property
    def id_atencion(self):
        return self._id_atencion

    @property
    def dni_paciente(self):
        return self._dni_paciente

    @property
    def fecha(self):
        return self._fecha

    @property
    def sintomas(self):
        return self._sintomas

    @property
    def diagnostico(self):
        return self._diagnostico

    @property
    def tratamiento(self):
        return self._tratamiento

    def a_diccionario(self):
        return {
            "id_atencion": self._id_atencion,
            "dni_paciente": self._dni_paciente,
            "fecha": self._fecha,
            "sintomas": self._sintomas,
            "diagnostico": self._diagnostico,
            "tratamiento": self._tratamiento,
        }
