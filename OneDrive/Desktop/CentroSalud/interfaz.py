import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from excepciones import ErrorSistema
from validadores import validar_fecha
from repositorios import RepositorioTxt
from servicios import (
    ServicioPacientes, ServicioCitas, ServicioAtenciones, GeneradorReporte
)
from privacidad import enmascarar_dni, etiqueta_paciente

NOMBRE_CENTRO = "Centro de Salud Urbano"

# Paleta visual
AZUL_OSCURO = "#123B4A"
AZUL = "#176B78"
TURQUESA = "#1CA58D"
FONDO = "#F3F7F8"
BLANCO = "#FFFFFF"
TEXTO = "#233640"
SECUNDARIO = "#71838B"
BORDE = "#DCE6E9"


def fecha_hoy():
    return datetime.now().strftime("%d/%m/%Y")


def momento_cita(cita):
    """Fecha y hora de la cita como datetime, para ordenarlas cronológicamente."""
    return datetime.strptime(f"{cita.fecha} {cita.hora}", "%d/%m/%Y %H:%M")


class CentroSaludApp:
    """Interfaz principal. Cada sección se muestra como una pantalla independiente."""

    def __init__(self, ventana, pacientes, citas, atenciones, reporte):
        self.ventana = ventana
        self.srv_pacientes = pacientes
        self.srv_citas = citas
        self.srv_atenciones = atenciones
        self.reporte = reporte

        ventana.title(NOMBRE_CENTRO + " | Gestión del Centro de Salud")
        ventana.geometry("1100x700")
        ventana.minsize(960, 620)
        ventana.configure(bg=FONDO)
        ventana.protocol("WM_DELETE_WINDOW", self.salir)

        self._configurar_estilos()
        self._crear_estructura()
        self.mostrar_inicio()

    # ---------- estructura general ----------

    def _configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("Treeview", background=BLANCO, foreground=TEXTO,
                         rowheight=30, fieldbackground=BLANCO,
                         bordercolor=BORDE, borderwidth=0, font=("Segoe UI", 10))
        estilo.configure("Treeview.Heading", background="#EAF1F3",
                         foreground=AZUL_OSCURO, font=("Segoe UI", 9, "bold"),
                         relief="flat", padding=8)
        estilo.map("Treeview", background=[("selected", "#D8EFEB")],
                   foreground=[("selected", AZUL_OSCURO)])
        estilo.configure("TCombobox", padding=6)

    def _crear_estructura(self):
        self.contenedor = tk.Frame(self.ventana, bg=FONDO)
        self.contenedor.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.contenedor, bg=AZUL_OSCURO, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        marca = tk.Frame(self.sidebar, bg=AZUL_OSCURO)
        marca.pack(fill="x", padx=22, pady=(25, 30))
        tk.Label(marca, text="✚", font=("Segoe UI", 25, "bold"),
                 fg="#65D9C0", bg=AZUL_OSCURO).pack(side="left")
        nombre = tk.Frame(marca, bg=AZUL_OSCURO)
        nombre.pack(side="left", padx=9)
        tk.Label(nombre, text="SALUD URBANO", fg=BLANCO, bg=AZUL_OSCURO,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(nombre, text="CENTRO DE SALUD", fg="#A9C4CC", bg=AZUL_OSCURO,
                 font=("Segoe UI", 8)).pack(anchor="w")

        tk.Label(self.sidebar, text="MENÚ PRINCIPAL", bg=AZUL_OSCURO,
                 fg="#83A6B0", font=("Segoe UI", 8, "bold")).pack(
                     anchor="w", padx=22, pady=(0, 10))

        self.nav_buttons = {}
        opciones = [
            ("Inicio", "⌂", self.mostrar_inicio),
            ("Pacientes", "♙", self.mostrar_pacientes),
            ("Citas médicas", "▦", self.mostrar_citas),
            ("Atenciones", "✚", self.mostrar_atenciones),
            ("Reportes", "▤", self.mostrar_reportes),
        ]
        for texto, icono, comando in opciones:
            btn = tk.Button(
                self.sidebar, text=f"  {icono}    {texto}", command=comando,
                anchor="w", relief="flat", bd=0, cursor="hand2",
                bg=AZUL_OSCURO, fg="#D8E7EA", activebackground=AZUL,
                activeforeground=BLANCO, font=("Segoe UI", 10),
                padx=17, pady=12
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[texto] = btn

        tk.Frame(self.sidebar, bg="#315664", height=1).pack(
            fill="x", padx=18, pady=(25, 14))
        tk.Label(self.sidebar, text="Centro de Salud\nUrbano",
                 bg=AZUL_OSCURO, fg="#A9C4CC", justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=22)
        tk.Button(self.sidebar, text="  ✕    Salir del sistema",
                  command=self.salir, anchor="w", relief="flat", bd=0,
                  cursor="hand2", bg=AZUL_OSCURO, fg="#F0B8B8",
                  activebackground="#6D3940", activeforeground=BLANCO,
                  font=("Segoe UI", 10), padx=17, pady=12).pack(
                      side="bottom", fill="x", padx=12, pady=18)

        self.area = tk.Frame(self.contenedor, bg=FONDO)
        self.area.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(self.area, bg=BLANCO, height=68,
                               highlightbackground=BORDE, highlightthickness=1)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.titulo_header = tk.Label(self.header, text="Inicio", bg=BLANCO,
                                      fg=AZUL_OSCURO, font=("Segoe UI", 16, "bold"))
        self.titulo_header.pack(side="left", padx=30)
        tk.Label(self.header, text="●  Sistema de gestión", bg=BLANCO,
                 fg=TURQUESA, font=("Segoe UI", 9, "bold")).pack(side="right", padx=28)

        self.contenido = tk.Frame(self.area, bg=FONDO)
        self.contenido.pack(fill="both", expand=True, padx=28, pady=18)

    def _limpiar_contenido(self, titulo, opcion):
        for widget in self.contenido.winfo_children():
            widget.destroy()
        self.titulo_header.config(text=titulo)
        for nombre, boton in self.nav_buttons.items():
            activo = nombre == opcion
            boton.configure(bg=AZUL if activo else AZUL_OSCURO,
                            fg=BLANCO if activo else "#D8E7EA")

    # ---------- componentes reutilizables ----------

    def _titulo_pagina(self, titulo, descripcion):
        tk.Label(self.contenido, text=titulo, bg=FONDO, fg=AZUL_OSCURO,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(self.contenido, text=descripcion, bg=FONDO, fg=SECUNDARIO,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 14))

    def _tarjeta(self, padre, titulo, valor, detalle, color):
        card = tk.Frame(padre, bg=BLANCO, highlightbackground=BORDE,
                        highlightthickness=1)
        tk.Frame(card, bg=color, height=5).pack(fill="x")
        interior = tk.Frame(card, bg=BLANCO, padx=18, pady=12)
        interior.pack(fill="both", expand=True)
        tk.Label(interior, text=titulo.upper(), bg=BLANCO, fg=SECUNDARIO,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(interior, text=str(valor), bg=BLANCO, fg=AZUL_OSCURO,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=4)
        tk.Label(interior, text=detalle, bg=BLANCO, fg=SECUNDARIO,
                 font=("Segoe UI", 9)).pack(anchor="w")
        return card

    def _boton(self, padre, texto, comando, color=AZUL):
        return tk.Button(padre, text=texto, command=comando, bg=color,
                         fg=BLANCO, activebackground=AZUL_OSCURO,
                         activeforeground=BLANCO, relief="flat", bd=0,
                         cursor="hand2", font=("Segoe UI", 9, "bold"),
                         padx=16, pady=9)

    def _panel(self, padre, titulo):
        panel = tk.Frame(padre, bg=BLANCO, highlightbackground=BORDE,
                         highlightthickness=1, padx=18, pady=14)
        tk.Label(panel, text=titulo, bg=BLANCO, fg=AZUL_OSCURO,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))
        return panel

    def _formulario(self, padre, campos, columnas=3):
        """Cuadrícula de campos. Cada campo es (clave, etiqueta, valores):
        con valores es una lista desplegable; con None, un cuadro de texto.
        Devuelve un diccionario clave -> StringVar."""
        cuadricula = tk.Frame(padre, bg=BLANCO)
        cuadricula.pack(fill="x")
        variables = {}
        for i, (clave, etiqueta, valores) in enumerate(campos):
            celda = tk.Frame(cuadricula, bg=BLANCO)
            celda.grid(row=i // columnas, column=i % columnas,
                       sticky="ew", padx=(0, 14), pady=3)
            tk.Label(celda, text=etiqueta, bg=BLANCO, fg=SECUNDARIO,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            variables[clave] = tk.StringVar()
            if valores is None:
                tk.Entry(celda, textvariable=variables[clave], relief="solid",
                         bd=1, font=("Segoe UI", 10)).pack(fill="x", ipady=6, pady=3)
            else:
                ttk.Combobox(celda, textvariable=variables[clave], values=valores,
                             state="readonly").pack(fill="x", pady=3)
        for c in range(columnas):
            cuadricula.grid_columnconfigure(c, weight=1, uniform="campos")
        return variables

    def _tabla(self, padre, columnas, filas_visibles=5):
        wrap = tk.Frame(padre, bg=BLANCO)
        wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrap, columns=[c[0] for c in columnas],
                            show="headings", height=filas_visibles)
        for clave, texto, ancho in columnas:
            tree.heading(clave, text=texto)
            tree.column(clave, width=ancho, anchor="w")
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    @staticmethod
    def _llenar(tabla, filas):
        tabla.delete(*tabla.get_children())
        for fila in filas:
            tabla.insert("", "end", values=fila)

    def _mapa_pacientes(self):
        return {etiqueta_paciente(p): p.dni for p in self.srv_pacientes.listar()}

    def _nombre_paciente(self, dni):
        try:
            return self.srv_pacientes.buscar_por_dni(dni).nombres
        except ErrorSistema:
            return "No disponible"

    # ---------- pantalla: inicio ----------

    def mostrar_inicio(self):
        self._limpiar_contenido("Panel principal", "Inicio")
        self._titulo_pagina(
            "Bienvenido al sistema",
            "Administra la información del " + NOMBRE_CENTRO + " desde un solo lugar.")
        pacientes = self.srv_pacientes.listar()
        citas = self.srv_citas.listar()
        atenciones = self.srv_atenciones.listar()

        fila = tk.Frame(self.contenido, bg=FONDO)
        fila.pack(fill="x", pady=(0, 16))
        tarjetas = [
            ("Pacientes registrados", len(pacientes), "Personas en el sistema", AZUL),
            ("Citas programadas", len(citas), "Total de citas registradas", TURQUESA),
            ("Citas pendientes", len(self.srv_citas.pendientes()),
             "Pendientes de atención", "#D69A35"),
            ("Atenciones", len(atenciones), "Registros médicos realizados", "#6686C4"),
        ]
        for i, datos in enumerate(tarjetas):
            self._tarjeta(fila, *datos).grid(
                row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            fila.grid_columnconfigure(i, weight=1, uniform="cards")

        inferior = tk.Frame(self.contenido, bg=FONDO)
        inferior.pack(fill="both", expand=True)
        accesos = self._panel(inferior, "Accesos rápidos")
        accesos.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(accesos, text="¿Qué deseas realizar hoy?", bg=BLANCO,
                 fg=TEXTO, font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 10))
        for texto, accion in [
            ("＋  Registrar paciente", self.mostrar_pacientes),
            ("▦  Programar una cita", self.mostrar_citas),
            ("✚  Registrar atención", self.mostrar_atenciones),
            ("▤  Consultar reportes", self.mostrar_reportes),
        ]:
            self._boton(accesos, texto, accion).pack(fill="x", pady=4)

        resumen = self._panel(inferior, "Próximas citas pendientes")
        resumen.pack(side="left", fill="both", expand=True)
        hoy = datetime.now().date()
        proximas = sorted(
            (c for c in self.srv_citas.pendientes() if momento_cita(c).date() >= hoy),
            key=momento_cita)[:5]
        if not proximas:
            tk.Label(resumen, text="No hay citas pendientes próximas.", bg=BLANCO,
                     fg=SECUNDARIO, font=("Segoe UI", 10)).pack(anchor="w", pady=10)
        for cita in proximas:
            linea = tk.Frame(resumen, bg=BLANCO)
            linea.pack(fill="x", pady=6)
            tk.Label(linea, text=f"{cita.fecha}  •  {cita.hora}", bg=BLANCO, fg=AZUL,
                     font=("Segoe UI", 9, "bold"), width=18, anchor="w").pack(side="left")
            tk.Label(linea, text=self._nombre_paciente(cita.dni_paciente), bg=BLANCO,
                     fg=TEXTO, font=("Segoe UI", 9)).pack(side="left")
            tk.Frame(resumen, bg=BORDE, height=1).pack(fill="x")

    # ---------- pantalla: pacientes ----------

    def mostrar_pacientes(self):
        self._limpiar_contenido("Gestión de pacientes", "Pacientes")
        self._titulo_pagina("Pacientes", "Registra, busca y consulta los datos de los pacientes.")

        formulario = self._panel(self.contenido, "Registrar nuevo paciente")
        formulario.pack(fill="x", pady=(0, 14))
        campos = self._formulario(formulario, [
            ("dni", "DNI (8 dígitos)", None),
            ("nombres", "Nombres y apellidos", None),
            ("edad", "Edad", None),
            ("sexo", "Sexo", ["M", "F"]),
            ("comunidad", "Comunidad", None),
        ])

        def registrar():
            try:
                self.srv_pacientes.registrar(
                    campos["dni"].get().strip(), campos["nombres"].get(),
                    campos["edad"].get().strip(), campos["sexo"].get(),
                    campos["comunidad"].get())
            except (ValueError, ErrorSistema) as e:
                messagebox.showerror("No se pudo registrar", str(e))
                return
            messagebox.showinfo("Registro exitoso", "El paciente fue registrado correctamente.")
            for variable in campos.values():
                variable.set("")
            ver_todos()

        self._boton(formulario, "＋  Registrar paciente", registrar, TURQUESA).pack(
            anchor="e", pady=(8, 0))

        listado = self._panel(self.contenido, "Directorio de pacientes")
        listado.pack(fill="both", expand=True)
        barra = tk.Frame(listado, bg=BLANCO)
        barra.pack(fill="x", pady=(0, 8))
        buscar = tk.StringVar()
        tk.Label(barra, text="Buscar DNI:", bg=BLANCO, fg=SECUNDARIO).pack(side="left")
        tk.Entry(barra, textvariable=buscar, width=22, relief="solid", bd=1).pack(
            side="left", padx=8, ipady=5)
        tabla = self._tabla(listado, [
            ("dni", "DNI", 100), ("nombres", "Nombres y apellidos", 280),
            ("edad", "Edad", 70), ("sexo", "Sexo", 70), ("comunidad", "Comunidad", 180),
        ])

        def mostrar(lista=None):
            if lista is None:
                lista = self.srv_pacientes.listar_ordenados_por_nombre()
            self._llenar(tabla, [
                (enmascarar_dni(p.dni), p.nombres, p.edad, p.sexo, p.comunidad)
                for p in lista])

        def buscar_paciente():
            dni = buscar.get().strip()
            if not dni:
                mostrar()
                return
            try:
                mostrar([self.srv_pacientes.buscar_por_dni(dni)])
            except ErrorSistema as e:
                messagebox.showwarning("Búsqueda", str(e))
                mostrar([])

        def ver_todos():
            buscar.set("")
            mostrar()

        self._boton(barra, "Buscar", buscar_paciente).pack(side="left")
        self._boton(barra, "Ver todos", ver_todos, SECUNDARIO).pack(side="left", padx=6)
        mostrar()

    # ---------- pantalla: citas ----------

    def mostrar_citas(self):
        self._limpiar_contenido("Gestión de citas", "Citas médicas")
        self._titulo_pagina("Citas médicas", "Programa nuevas citas y consulta la agenda del centro de salud.")

        mapa = self._mapa_pacientes()
        panel = self._panel(self.contenido, "Programar una cita")
        panel.pack(fill="x", pady=(0, 14))
        campos = self._formulario(panel, [
            ("paciente", "Paciente", list(mapa)),
            ("fecha", "Fecha (DD/MM/AAAA)", None),
            ("hora", "Hora (HH:MM)", None),
            ("motivo", "Motivo", None),
        ], columnas=4)
        campos["fecha"].set(fecha_hoy())

        def programar():
            dni = mapa.get(campos["paciente"].get())
            if not dni:
                messagebox.showwarning("Falta información", "Primero selecciona un paciente.")
                return
            try:
                self.srv_citas.programar(dni, campos["fecha"].get().strip(),
                                         campos["hora"].get().strip(), campos["motivo"].get())
            except (ValueError, ErrorSistema) as e:
                messagebox.showerror("No se pudo programar", str(e))
                return
            messagebox.showinfo("Cita programada", "La cita se registró correctamente.")
            campos["hora"].set("")
            campos["motivo"].set("")
            ver_todas()

        self._boton(panel, "＋  Programar cita", programar, TURQUESA).pack(
            anchor="e", pady=(8, 0))

        listado = self._panel(self.contenido, "Agenda de citas")
        listado.pack(fill="both", expand=True)
        barra = tk.Frame(listado, bg=BLANCO)
        barra.pack(fill="x", pady=(0, 8))
        filtro = tk.StringVar()
        tk.Label(barra, text="Filtrar por fecha:", bg=BLANCO, fg=SECUNDARIO).pack(side="left")
        tk.Entry(barra, textvariable=filtro, width=15, relief="solid", bd=1).pack(
            side="left", padx=8, ipady=5)
        tabla = self._tabla(listado, [
            ("id", "N.º", 45), ("fecha", "Fecha", 100), ("hora", "Hora", 80),
            ("paciente", "Paciente", 230), ("motivo", "Motivo", 230), ("estado", "Estado", 110),
        ])

        def mostrar(lista=None):
            if lista is None:
                lista = self.srv_citas.listar()
            self._llenar(tabla, [
                (c.id_cita, c.fecha, c.hora, self._nombre_paciente(c.dni_paciente),
                 c.motivo, c.estado)
                for c in sorted(lista, key=momento_cita)])

        def filtrar():
            try:
                fecha = validar_fecha(filtro.get().strip())
            except ValueError as e:
                messagebox.showerror("Fecha incorrecta", str(e))
                return
            mostrar(self.srv_citas.filtrar_por_fecha(fecha))

        def ver_todas():
            filtro.set("")
            mostrar()

        self._boton(barra, "Consultar", filtrar).pack(side="left")
        self._boton(barra, "Ver todas", ver_todas, SECUNDARIO).pack(side="left", padx=6)
        mostrar()

    # ---------- pantalla: atenciones ----------

    def mostrar_atenciones(self):
        self._limpiar_contenido("Registro de atenciones", "Atenciones")
        self._titulo_pagina("Atenciones médicas", "Registra síntomas, diagnóstico y tratamiento de cada paciente.")

        mapa = self._mapa_pacientes()
        panel = self._panel(self.contenido, "Nueva atención")
        panel.pack(fill="x", pady=(0, 14))
        campos = self._formulario(panel, [
            ("paciente", "Paciente", list(mapa)),
            ("fecha", "Fecha (DD/MM/AAAA)", None),
            ("sintomas", "Síntomas", None),
            ("diagnostico", "Diagnóstico", None),
            ("tratamiento", "Tratamiento", None),
        ])
        campos["fecha"].set(fecha_hoy())

        listado = self._panel(self.contenido, "Historial de atenciones del paciente")
        listado.pack(fill="both", expand=True)
        tabla = self._tabla(listado, [
            ("id", "N.º", 45), ("fecha", "Fecha", 100), ("sintomas", "Síntomas", 190),
            ("diagnostico", "Diagnóstico", 190), ("tratamiento", "Tratamiento", 220),
        ])

        def mostrar():
            dni = mapa.get(campos["paciente"].get())
            lista = self.srv_atenciones.listar_por_paciente(dni) if dni else []
            self._llenar(tabla, [
                (a.id_atencion, a.fecha, a.sintomas, a.diagnostico, a.tratamiento)
                for a in lista])

        def guardar():
            dni = mapa.get(campos["paciente"].get())
            if not dni:
                messagebox.showwarning("Falta información", "Selecciona un paciente.")
                return
            try:
                self.srv_atenciones.registrar(
                    dni, campos["fecha"].get().strip(), campos["sintomas"].get(),
                    campos["diagnostico"].get(), campos["tratamiento"].get())
            except (ValueError, ErrorSistema) as e:
                messagebox.showerror("No se pudo guardar", str(e))
                return
            messagebox.showinfo("Atención registrada", "La atención se guardó correctamente.")
            for clave in ("sintomas", "diagnostico", "tratamiento"):
                campos[clave].set("")
            mostrar()

        campos["paciente"].trace_add("write", lambda *_: mostrar())
        self._boton(panel, "＋  Guardar atención", guardar, TURQUESA).pack(
            anchor="e", pady=(8, 0))
        mostrar()

    # ---------- pantalla: reportes ----------

    def mostrar_reportes(self):
        self._limpiar_contenido("Reportes del centro", "Reportes")
        self._titulo_pagina("Reportes y estadísticas", "Consulta un resumen actualizado de la actividad del centro de salud.")
        fila = tk.Frame(self.contenido, bg=FONDO)
        fila.pack(fill="x", pady=(0, 14))
        for i, datos in enumerate([
            ("Pacientes", len(self.srv_pacientes.listar()), "Registrados", AZUL),
            ("Citas", len(self.srv_citas.listar()), "En agenda", TURQUESA),
            ("Atenciones", len(self.srv_atenciones.listar()), "Historial médico", "#6686C4"),
        ]):
            self._tarjeta(fila, *datos).grid(
                row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            fila.grid_columnconfigure(i, weight=1, uniform="reportes")

        panel = self._panel(self.contenido, "Reporte general")
        panel.pack(fill="both", expand=True)
        self._boton(panel, "↻  Actualizar reporte", self.mostrar_reportes).pack(
            side="bottom", anchor="e", pady=(8, 0))
        texto = tk.Text(panel, bg="#F8FBFC", fg=TEXTO, relief="flat", height=6,
                        font=("Consolas", 10), padx=15, pady=12, wrap="word")
        texto.pack(fill="both", expand=True)
        texto.insert("1.0", self.reporte.generar_texto())
        texto.configure(state="disabled")

    def salir(self):
        if messagebox.askyesno("Salir", "¿Deseas cerrar el sistema?"):
            self.ventana.destroy()


def iniciar_aplicacion(ruta_datos="datos.txt"):
    ventana = tk.Tk()
    ventana.withdraw()
    try:
        repositorio = RepositorioTxt(ruta_datos)
        pacientes = ServicioPacientes(repositorio)
        citas = ServicioCitas(repositorio, pacientes)
        atenciones = ServicioAtenciones(repositorio, pacientes)
        reporte = GeneradorReporte(pacientes, citas, atenciones)
    except ErrorSistema as error:
        messagebox.showerror("Error de inicio", f"No se pudo iniciar el sistema:\n{error}")
        ventana.destroy()
        return
    CentroSaludApp(ventana, pacientes, citas, atenciones, reporte)
    ventana.deiconify()
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()
