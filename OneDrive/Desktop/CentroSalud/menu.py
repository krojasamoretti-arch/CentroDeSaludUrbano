from excepciones import ErrorSistema
from validadores import validar_fecha
from repositorios import RepositorioJson
from servicios import (
    ServicioPacientes,
    ServicioCitas,
    ServicioAtenciones,
    GeneradorReporte,
)   
from privacidad import texto_paciente, texto_cita, texto_atencion

MENU = """
===== SistemaRural-PE =====
1. Registrar paciente
2. Buscar paciente por DNI
3. Listar pacientes
4. Programar cita
5. Consultar citas por fecha
6. Registrar atención
7. Ver atenciones de un paciente
8. Reporte general
0. Salir
"""


def main(ruta_datos="datos.json"):
    try:
        repositorio = RepositorioJson(ruta_datos)
        srv_pacientes = ServicioPacientes(repositorio)
        srv_citas = ServicioCitas(repositorio, srv_pacientes)
        srv_atenciones = ServicioAtenciones(repositorio, srv_pacientes)
        reporte = GeneradorReporte(srv_pacientes, srv_citas, srv_atenciones)
    except ErrorSistema as error:
        print("No se pudo iniciar el sistema:", error)
        return

    while True:
        print(MENU)
        opcion = input("Elija una opción: ").strip()
        if opcion == "0":
            print("Hasta luego")
            break

        try:
            if opcion == "1":
                p = srv_pacientes.registrar(
                    input("DNI (8 dígitos): ").strip(),
                    input("Nombres y apellidos: "),
                    input("Edad: "),
                    input("Sexo (M/F): "),
                    input("Comunidad: "),
                )
                print("Paciente registrado:", texto_paciente(p))

            elif opcion == "2":
                p = srv_pacientes.buscar_por_dni(input("DNI: ").strip())
                print(texto_paciente(p))

            elif opcion == "3":
                pacientes = srv_pacientes.listar_ordenados_por_nombre()
                if not pacientes:
                    print("No hay pacientes registrados")
                for p in pacientes:
                    print(texto_paciente(p))

            elif opcion == "4":
                c = srv_citas.programar(
                    input("DNI del paciente: ").strip(),
                    input("Fecha (DD/MM/AAAA): ").strip(),
                    input("Hora (HH:MM): ").strip(),
                    input("Motivo: "),
                )
                print("Cita programada:", texto_cita(c))

            elif opcion == "5":
                fecha = validar_fecha(input("Fecha (DD/MM/AAAA): ").strip())
                lista = srv_citas.filtrar_por_fecha(fecha)
                if not lista:
                    print("No hay citas en esa fecha")
                for c in sorted(lista, key=lambda c: c.hora):
                    print(texto_cita(c))

            elif opcion == "6":
                a = srv_atenciones.registrar(
                    input("DNI del paciente: ").strip(),
                    input("Fecha (DD/MM/AAAA): ").strip(),
                    input("Síntomas: "),
                    input("Diagnóstico: "),
                    input("Tratamiento: "),
                )
                print("Atención registrada:", texto_atencion(a))

            elif opcion == "7":
                dni = input("DNI del paciente: ").strip()
                lista = srv_atenciones.listar_por_paciente(dni)
                if not lista:
                    print("El paciente no tiene atenciones")
                for a in lista:
                    print(texto_atencion(a))

            elif opcion == "8":
                print("\n--- " + reporte.generar_texto())

            else:
                print("Opción no válida")

        except (ValueError, ErrorSistema) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
