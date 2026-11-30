def enmascarar_dni(dni):
    return "****" + str(dni)[-4:]


def etiqueta_paciente(p):
    return f"{p.nombres} ({enmascarar_dni(p.dni)})"


def texto_paciente(p):
    return (
        f"{enmascarar_dni(p.dni)} | {p.nombres} | {p.edad} años | "
        f"{p.sexo} | {p.comunidad}"
    )


def texto_cita(c):
    return (
        f"Cita {c.id_cita} | {c.fecha} {c.hora} | Paciente "
        f"{enmascarar_dni(c.dni_paciente)} | {c.motivo} | {c.estado}"
    )


def texto_atencion(a):
    return (
        f"Atención {a.id_atencion} | {a.fecha} | Síntomas: {a.sintomas} | "
        f"Diagnóstico: {a.diagnostico} | Tratamiento: {a.tratamiento}"
    )
