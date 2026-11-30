import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from excepciones import ErrorSistema, PacienteNoEncontradoError
from validadores import validar_fecha
from repositorios import RepositorioJson
from servicios import (
    ServicioPacientes,
    ServicioCitas,
    ServicioAtenciones,
    GeneradorReporte,
)
from privacidad import enmascarar_dni, etiqueta_paciente


def fecha_hoy():
    return datetime.now().strftime("%d/%m/%Y")


def crear_campo_texto(marco, texto, fila):
    ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="e", padx=5, pady=3)
    variable = tk.StringVar()
    campo = ttk.Entry(marco, textvariable=variable, width=40)
    campo.grid(row=fila, column=1, sticky="w", padx=5, pady=3)
    return variable, campo


def crear_campo_combo(marco, texto, fila, valores=()):
    ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="e", padx=5, pady=3)
    variable = tk.StringVar()
    campo = ttk.Combobox(marco, textvariable=variable, values=list(valores),
                         state="readonly", width=37)
    campo.grid(row=fila, column=1, sticky="w", padx=5, pady=3)
    return variable, campo


def crear_tabla(marco, columnas):
    tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas],
                         show="headings", height=8)
    for clave, titulo, ancho in columnas:
        tabla.heading(clave, text=titulo)
        tabla.column(clave, width=ancho)
    tabla.pack(fill="both", expand=True, pady=8)
    return tabla


def llenar_tabla(tabla, filas):
    for fila in tabla.get_children():
        tabla.delete(fila)
    for fila in filas:
        tabla.insert("", "end", values=fila)


class PestanaPacientes:
    def __init__(self, notebook, srv_pacientes: ServicioPacientes, al_actualizar_pacientes):
        self.srv_pacientes = srv_pacientes
        self.al_actualizar_pacientes = al_actualizar_pacientes

        marco = ttk.Frame(notebook, padding=10)
        notebook.add(marco, text="Pacientes")

        datos = ttk.LabelFrame(marco, text="Datos del paciente", padding=8)
        datos.pack(fill="x")
        self.p_dni, _ = crear_campo_texto(datos, "DNI (8 dígitos):", 0)
        self.p_nombres, _ = crear_campo_texto(datos, "Nombres y apellidos:", 1)
        self.p_edad, _ = crear_campo_texto(datos, "Edad:", 2)
        self.p_sexo, _ = crear_campo_combo(datos, "Sexo:", 3, ["M", "F"])
        self.p_comunidad, _ = crear_campo_texto(datos, "Comunidad:", 4)

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=6)
        ttk.Button(botones, text="Registrar paciente",
                   command=self.clic_registrar).pack(side="left", padx=4)
        ttk.Button(botones, text="Limpiar",
                   command=self.limpiar).pack(side="left", padx=4)

        busqueda = ttk.Frame(marco)
        busqueda.pack(fill="x")
        ttk.Label(busqueda, text="Buscar por DNI:").pack(side="left", padx=4)
        self.p_buscar = tk.StringVar()
        ttk.Entry(busqueda, textvariable=self.p_buscar, width=15).pack(side="left")
        ttk.Button(busqueda, text="Buscar",
                   command=self.clic_buscar).pack(side="left", padx=4)
        ttk.Button(busqueda, text="Ver todos",
                   command=self.mostrar_todos).pack(side="left")

        self.tabla = crear_tabla(marco, [
            ("dni", "DNI", 90), ("nombres", "Nombres", 250), ("edad", "Edad", 60),
            ("sexo", "Sexo", 60), ("comunidad", "Comunidad", 200),
        ])
        self.mostrar_todos()

    def limpiar(self):
        self.p_dni.set("")
        self.p_nombres.set("")
        self.p_edad.set("")
        self.p_sexo.set("")
        self.p_comunidad.set("")

    def _fila(self, p):
        return (enmascarar_dni(p.dni), p.nombres, p.edad, p.sexo, p.comunidad)

    def mostrar_todos(self):
        self.p_buscar.set("")
        ordenados = self.srv_pacientes.listar_ordenados_por_nombre()
        llenar_tabla(self.tabla, [self._fila(p) for p in ordenados])

    def clic_registrar(self):
        try:
            p = self.srv_pacientes.registrar(
                self.p_dni.get().strip(),
                self.p_nombres.get(),
                self.p_edad.get(),
                self.p_sexo.get(),
                self.p_comunidad.get(),
            )
        except (ValueError, ErrorSistema) as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", "Paciente registrado: " + p.nombres)
        self.limpiar()
        self.mostrar_todos()
        self.al_actualizar_pacientes()

    def clic_buscar(self):
        try:
            p = self.srv_pacientes.buscar_por_dni(self.p_buscar.get().strip())
        except ErrorSistema as error:
            messagebox.showerror("Error", str(error))
            return
        llenar_tabla(self.tabla, [self._fila(p)])


class PestanaCitas:
    def __init__(self, notebook, srv_pacientes: ServicioPacientes, srv_citas: ServicioCitas):
        self.srv_pacientes = srv_pacientes
        self.srv_citas = srv_citas
        self.mapa_pacientes = {}

        marco = ttk.Frame(notebook, padding=10)
        notebook.add(marco, text="Citas")

        datos = ttk.LabelFrame(marco, text="Programar cita", padding=8)
        datos.pack(fill="x")
        self.c_paciente, self.combo_paciente = crear_campo_combo(datos, "Paciente:", 0)
        self.c_fecha, _ = crear_campo_texto(datos, "Fecha (DD/MM/AAAA):", 1)
        self.c_hora, _ = crear_campo_texto(datos, "Hora (HH:MM):", 2)
        self.c_motivo, _ = crear_campo_texto(datos, "Motivo:", 3)
        self.c_fecha.set(fecha_hoy())

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=6)
        ttk.Button(botones, text="Programar cita",
                   command=self.clic_programar).pack(side="left", padx=4)

        consulta = ttk.Frame(marco)
        consulta.pack(fill="x")
        ttk.Label(consulta, text="Consultar citas de la fecha:").pack(side="left", padx=4)
        self.c_filtro = tk.StringVar()
        ttk.Entry(consulta, textvariable=self.c_filtro, width=14).pack(side="left")
        ttk.Button(consulta, text="Consultar",
                   command=self.clic_consultar).pack(side="left", padx=4)
        ttk.Button(consulta, text="Ver todas",
                   command=self.mostrar).pack(side="left")

        self.tabla = crear_tabla(marco, [
            ("id", "N.º", 40), ("fecha", "Fecha", 90), ("hora", "Hora", 60),
            ("paciente", "Paciente", 230), ("motivo", "Motivo", 200),
            ("estado", "Estado", 90),
        ])
        self.actualizar_pacientes()
        self.mostrar()

    def actualizar_pacientes(self):
        self.mapa_pacientes = {
            etiqueta_paciente(p): p.dni for p in self.srv_pacientes.listar()
        }
        self.combo_paciente["values"] = list(self.mapa_pacientes.keys())

    def _nombre_paciente(self, dni):
        try:
            return etiqueta_paciente(self.srv_pacientes.buscar_por_dni(dni))
        except PacienteNoEncontradoError:
            return "Desconocido"

    def mostrar(self, lista=None):
        if lista is None:
            lista = self.srv_citas.listar()
        filas = [
            (c.id_cita, c.fecha, c.hora, self._nombre_paciente(c.dni_paciente),
             c.motivo, c.estado)
            for c in lista
        ]
        llenar_tabla(self.tabla, filas)

    def clic_programar(self):
        dni = self.mapa_pacientes.get(self.c_paciente.get())
        if dni is None:
            messagebox.showwarning("Falta dato", "Seleccione un paciente de la lista")
            return
        try:
            self.srv_citas.programar(
                dni,
                self.c_fecha.get().strip(),
                self.c_hora.get().strip(),
                self.c_motivo.get(),
            )
        except (ValueError, ErrorSistema) as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", "Cita programada correctamente")
        self.c_hora.set("")
        self.c_motivo.set("")
        self.mostrar()

    def clic_consultar(self):
        try:
            fecha = validar_fecha(self.c_filtro.get().strip())
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return
        self.mostrar(self.srv_citas.filtrar_por_fecha(fecha))


class PestanaAtenciones:
    def __init__(self, notebook, srv_pacientes: ServicioPacientes,
                 srv_atenciones: ServicioAtenciones):
        self.srv_pacientes = srv_pacientes
        self.srv_atenciones = srv_atenciones
        self.mapa_pacientes = {}

        marco = ttk.Frame(notebook, padding=10)
        notebook.add(marco, text="Atenciones")

        datos = ttk.LabelFrame(marco, text="Registrar atención", padding=8)
        datos.pack(fill="x")
        self.a_paciente, self.combo_paciente = crear_campo_combo(datos, "Paciente:", 0)
        self.a_fecha, _ = crear_campo_texto(datos, "Fecha (DD/MM/AAAA):", 1)
        self.a_sintomas, _ = crear_campo_texto(datos, "Síntomas:", 2)
        self.a_diagnostico, _ = crear_campo_texto(datos, "Diagnóstico:", 3)
        self.a_tratamiento, _ = crear_campo_texto(datos, "Tratamiento:", 4)
        self.a_fecha.set(fecha_hoy())

        self.combo_paciente.bind("<<ComboboxSelected>>", lambda _e: self.mostrar())

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=6)
        ttk.Button(botones, text="Guardar atención",
                   command=self.clic_guardar).pack(side="left", padx=4)

        self.tabla = crear_tabla(marco, [
            ("id", "N.º", 40), ("fecha", "Fecha", 90), ("sintomas", "Síntomas", 200),
            ("diagnostico", "Diagnóstico", 180), ("tratamiento", "Tratamiento", 200),
        ])
        self.actualizar_pacientes()

    def actualizar_pacientes(self):
        self.mapa_pacientes = {
            etiqueta_paciente(p): p.dni for p in self.srv_pacientes.listar()
        }
        self.combo_paciente["values"] = list(self.mapa_pacientes.keys())

    def mostrar(self):
        dni = self.mapa_pacientes.get(self.a_paciente.get())
        if not dni:
            llenar_tabla(self.tabla, [])
            return
        lista = self.srv_atenciones.listar_por_paciente(dni)
        filas = [
            (a.id_atencion, a.fecha, a.sintomas, a.diagnostico, a.tratamiento)
            for a in lista
        ]
        llenar_tabla(self.tabla, filas)

    def clic_guardar(self):
        dni = self.mapa_pacientes.get(self.a_paciente.get())
        if dni is None:
            messagebox.showwarning("Falta dato", "Seleccione un paciente de la lista")
            return
        try:
            self.srv_atenciones.registrar(
                dni,
                self.a_fecha.get().strip(),
                self.a_sintomas.get(),
                self.a_diagnostico.get(),
                self.a_tratamiento.get(),
            )
        except (ValueError, ErrorSistema) as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Listo", "Atención registrada correctamente")
        self.a_sintomas.set("")
        self.a_diagnostico.set("")
        self.a_tratamiento.set("")
        self.mostrar()


class PestanaReporte:
    def __init__(self, notebook, generador_reporte: GeneradorReporte):
        self.generador_reporte = generador_reporte

        marco = ttk.Frame(notebook, padding=10)
        notebook.add(marco, text="Reporte")
        ttk.Button(marco, text="Generar reporte",
                   command=self.clic_reporte).pack(anchor="w")
        self.texto_reporte = tk.Text(marco, height=18, state="disabled")
        self.texto_reporte.pack(fill="both", expand=True, pady=8)

    def clic_reporte(self):
        contenido = self.generador_reporte.generar_texto()
        self.texto_reporte.configure(state="normal")
        self.texto_reporte.delete("1.0", "end")
        self.texto_reporte.insert("1.0", contenido)
        self.texto_reporte.configure(state="disabled")


class Aplicacion:
    def __init__(self, ventana, srv_pacientes: ServicioPacientes,
                 srv_citas: ServicioCitas, srv_atenciones: ServicioAtenciones,
                 generador_reporte: GeneradorReporte):
        self.ventana = ventana
        ventana.title("SistemaRural-PE - Centro de Salud Rural Santa Rosa")
        ventana.geometry("820x600")

        self.pestanas = ttk.Notebook(ventana)
        self.pestanas.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_pacientes = PestanaPacientes(
            self.pestanas, srv_pacientes, self._sincronizar_pacientes
        )
        self.tab_citas = PestanaCitas(self.pestanas, srv_pacientes, srv_citas)
        self.tab_atenciones = PestanaAtenciones(
            self.pestanas, srv_pacientes, srv_atenciones
        )
        self.tab_reporte = PestanaReporte(self.pestanas, generador_reporte)

    def _sincronizar_pacientes(self):
        self.tab_citas.actualizar_pacientes()
        self.tab_atenciones.actualizar_pacientes()


def main(ruta_datos="datos.json"):
    ventana = tk.Tk()
    try:
        repositorio = RepositorioJson(ruta_datos)
        srv_pacientes = ServicioPacientes(repositorio)
        srv_citas = ServicioCitas(repositorio, srv_pacientes)
        srv_atenciones = ServicioAtenciones(repositorio, srv_pacientes)
        generador_reporte = GeneradorReporte(srv_pacientes, srv_citas, srv_atenciones)
    except ErrorSistema as error:
        messagebox.showerror("Error", "No se pudo iniciar el sistema: " + str(error))
        ventana.destroy()
        return

    Aplicacion(ventana, srv_pacientes, srv_citas, srv_atenciones, generador_reporte)
    ventana.mainloop()


if __name__ == "__main__":
    main()
