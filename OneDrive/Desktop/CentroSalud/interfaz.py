import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from excepciones import ErrorSistema, PacienteNoEncontradoError
from validadores import validar_fecha
from repositorios import RepositorioTxt
from servicios import (
    ServicioPacientes, ServicioCitas, ServicioAtenciones, GeneradorReporte
)
from privacidad import enmascarar_dni, etiqueta_paciente


# Paleta visual
AZUL_OSCURO = "#123B4A"
AZUL = "#176B78"
TURQUESA = "#1CA58D"
FONDO = "#F3F7F8"
BLANCO = "#FFFFFF"
TEXTO = "#233640"
SECUNDARIO = "#71838B"
BORDE = "#DCE6E9"
ROJO = "#C94B4B"


def fecha_hoy():
    return datetime.now().strftime("%d/%m/%Y")


class CentroSaludApp:
    """Interfaz principal. Cada sección se muestra como una pantalla independiente."""

    def __init__(self, ventana, pacientes, citas, atenciones, reporte):
        self.ventana = ventana
        self.srv_pacientes = pacientes
        self.srv_citas = citas
        self.srv_atenciones = atenciones
        self.reporte = reporte
        self.pantalla_actual = None

        ventana.title("Salud Rural | Gestión del Centro de Salud")
        ventana.geometry("1180x760")
        ventana.minsize(1020, 680)
        ventana.configure(bg=FONDO)

        self._configurar_estilos()
        self._crear_estructura()
        self.mostrar_inicio()

    def _configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("Treeview", background=BLANCO, foreground=TEXTO,
                         rowheight=32, fieldbackground=BLANCO,
                         bordercolor=BORDE, borderwidth=0, font=("Segoe UI", 10))
        estilo.configure("Treeview.Heading", background="#EAF1F3",
                         foreground=AZUL_OSCURO, font=("Segoe UI", 9, "bold"),
                         relief="flat", padding=9)
        estilo.map("Treeview", background=[("selected", "#D8EFEB")],
                   foreground=[("selected", AZUL_OSCURO)])
        estilo.configure("TCombobox", padding=7, font=("Segoe UI", 10))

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
        tk.Label(nombre, text="SALUD RURAL", fg=BLANCO, bg=AZUL_OSCURO,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(nombre, text="CENTRO MÉDICO", fg="#A9C4CC", bg=AZUL_OSCURO,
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
                padx=17, pady=13
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[texto] = btn

        tk.Frame(self.sidebar, bg="#315664", height=1).pack(
            fill="x", padx=18, pady=(25, 14))
        tk.Label(self.sidebar, text="Centro de Salud Rural\nSanta Rosa",
                 bg=AZUL_OSCURO, fg="#A9C4CC", justify="left",
                 font=("Segoe UI", 9), padx=22).pack(anchor="w")
        tk.Button(self.sidebar, text="  ⏻    Salir del sistema",
                  command=self.salir, anchor="w", relief="flat", bd=0,
                  cursor="hand2", bg=AZUL_OSCURO, fg="#F0B8B8",
                  activebackground="#6D3940", activeforeground=BLANCO,
                  font=("Segoe UI", 10), padx=17, pady=13).pack(
                      side="bottom", fill="x", padx=12, pady=18)

        self.area = tk.Frame(self.contenedor, bg=FONDO)
        self.area.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(self.area, bg=BLANCO, height=72,
                               highlightbackground=BORDE, highlightthickness=1)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.titulo_header = tk.Label(self.header, text="Inicio",
                                      bg=BLANCO, fg=AZUL_OSCURO,
                                      font=("Segoe UI", 16, "bold"))
        self.titulo_header.pack(side="left", padx=30)
        tk.Label(self.header, text="●  Sistema de gestión",
                 bg=BLANCO, fg=TURQUESA, font=("Segoe UI", 9, "bold")).pack(
                     side="right", padx=28)

        self.contenido = tk.Frame(self.area, bg=FONDO)
        self.contenido.pack(fill="both", expand=True, padx=28, pady=24)

    def _limpiar_contenido(self, titulo, opcion):
        for widget in self.contenido.winfo_children():
            widget.destroy()
        self.titulo_header.config(text=titulo)
        for nombre, boton in self.nav_buttons.items():
            boton.configure(bg=AZUL if nombre == opcion else AZUL_OSCURO,
                            fg=BLANCO if nombre == opcion else "#D8E7EA")
        self.pantalla_actual = opcion

    def _titulo_pagina(self, titulo, descripcion):
        tk.Label(self.contenido, text=titulo, bg=FONDO, fg=AZUL_OSCURO,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(self.contenido, text=descripcion, bg=FONDO, fg=SECUNDARIO,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 18))

    def _tarjeta(self, padre, titulo, valor, detalle, color):
        card = tk.Frame(padre, bg=BLANCO, highlightbackground=BORDE,
                        highlightthickness=1)
        tk.Frame(card, bg=color, height=5).pack(fill="x")
        interior = tk.Frame(card, bg=BLANCO, padx=18, pady=15)
        interior.pack(fill="both", expand=True)
        tk.Label(interior, text=titulo.upper(), bg=BLANCO, fg=SECUNDARIO,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(interior, text=str(valor), bg=BLANCO, fg=AZUL_OSCURO,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=5)
        tk.Label(interior, text=detalle, bg=BLANCO, fg=SECUNDARIO,
                 font=("Segoe UI", 9)).pack(anchor="w")
        return card

    def _boton(self, padre, texto, comando, color=AZUL):
        return tk.Button(padre, text=texto, command=comando, bg=color,
                         fg=BLANCO, activebackground=AZUL_OSCURO,
                         activeforeground=BLANCO, relief="flat", bd=0,
                         cursor="hand2", font=("Segoe UI", 9, "bold"),
                         padx=16, pady=10)

    def _panel(self, padre, titulo):
        panel = tk.Frame(padre, bg=BLANCO, highlightbackground=BORDE,
                         highlightthickness=1, padx=18, pady=15)
        tk.Label(panel, text=titulo, bg=BLANCO, fg=AZUL_OSCURO,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        return panel

    def _tabla(self, padre, columnas, alturas=9):
        wrap = tk.Frame(padre, bg=BLANCO)
        wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrap, columns=[c[0] for c in columnas],
                            show="headings", height=alturas)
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

    def mostrar_inicio(self):
        self._limpiar_contenido("Panel principal", "Inicio")
        self._titulo_pagina("Bienvenido al sistema", 
            "Administra la información del Centro de Salud Rural Santa Rosa desde un solo lugar.")
        pacientes = self.srv_pacientes.listar()
        citas = self.srv_citas.listar()
        atenciones = self.srv_atenciones.listar()
        pendientes = len(self.srv_citas.pendientes())

        fila = tk.Frame(self.contenido, bg=FONDO)
        fila.pack(fill="x", pady=(0, 20))
        tarjetas = [
            ("Pacientes registrados", len(pacientes), "Personas en el sistema", AZUL),
            ("Citas programadas", len(citas), "Total de citas registradas", TURQUESA),
            ("Citas pendientes", pendientes, "Pendientes de atención", "#D69A35"),
            ("Atenciones", len(atenciones), "Registros médicos realizados", "#6686C4"),
        ]
        for i, datos in enumerate(tarjetas):
            card = self._tarjeta(fila, *datos)
            card.grid(row=0, column=i, sticky="nsew",
                      padx=(0 if i == 0 else 10, 0))
            fila.grid_columnconfigure(i, weight=1, uniform="cards")

        inferior = tk.Frame(self.contenido, bg=FONDO)
        inferior.pack(fill="both", expand=True)
        bienvenida = self._panel(inferior, "Accesos rápidos")
        bienvenida.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(bienvenida, text="¿Qué deseas realizar hoy?", bg=BLANCO,
                 fg=TEXTO, font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 14))
        accesos = [
            ("＋  Registrar paciente", self.mostrar_pacientes),
            ("▦  Programar una cita", self.mostrar_citas),
            ("✚  Registrar atención", self.mostrar_atenciones),
            ("▤  Consultar reportes", self.mostrar_reportes),
        ]
        for texto, accion in accesos:
            self._boton(bienvenida, texto, accion).pack(fill="x", pady=5)

        resumen = self._panel(inferior, "Próximas citas registradas")
        resumen.pack(side="left", fill="both", expand=True)
        recientes = sorted(self.srv_citas.listar(), key=lambda c: (c.fecha, c.hora))[:5]
        if recientes:
            for cita in recientes:
                try:
                    nombre = self.srv_pacientes.buscar_por_dni(cita.dni_paciente).nombres
                except ErrorSistema:
                    nombre = "Paciente no disponible"
                linea = tk.Frame(resumen, bg=BLANCO)
                linea.pack(fill="x", pady=7)
                tk.Label(linea, text=f"{cita.fecha}  •  {cita.hora}",
                         bg=BLANCO, fg=AZUL, font=("Segoe UI", 9, "bold"),
                         width=18, anchor="w").pack(side="left")
                tk.Label(linea, text=nombre, bg=BLANCO, fg=TEXTO,
                         font=("Segoe UI", 9)).pack(side="left")
                tk.Frame(resumen, bg=BORDE, height=1).pack(fill="x", pady=2)
        else:
            tk.Label(resumen, text="Todavía no hay citas registradas.",
                     bg=BLANCO, fg=SECUNDARIO, font=("Segoe UI", 10)).pack(
                         anchor="w", pady=10)

    def mostrar_pacientes(self):
        self._limpiar_contenido("Gestión de pacientes", "Pacientes")
        self._titulo_pagina("Pacientes", "Registra, busca y consulta los datos de los pacientes.")
        cuerpo = tk.Frame(self.contenido, bg=FONDO)
        cuerpo.pack(fill="both", expand=True)
        formulario = self._panel(cuerpo, "Registrar nuevo paciente")
        formulario.pack(fill="x", pady=(0, 15))
        campos = tk.Frame(formulario, bg=BLANCO)
        campos.pack(fill="x")
        variables = {}
        especificaciones = [("DNI (8 dígitos)", "dni"), ("Nombres y apellidos", "nombres"),
                            ("Edad", "edad"), ("Comunidad", "comunidad")]
        for i, (etiqueta, clave) in enumerate(especificaciones):
            col = i % 2
            row = i // 2
            celda = tk.Frame(campos, bg=BLANCO)
            celda.grid(row=row, column=col, sticky="ew", padx=(0, 15), pady=5)
            tk.Label(celda, text=etiqueta, bg=BLANCO, fg=SECUNDARIO,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            var = tk.StringVar()
            tk.Entry(celda, textvariable=var, font=("Segoe UI", 10),
                     relief="solid", bd=1).pack(fill="x", ipady=7, pady=4)
            variables[clave] = var
        campos.grid_columnconfigure(0, weight=1)
        campos.grid_columnconfigure(1, weight=1)

        celda = tk.Frame(campos, bg=BLANCO)
        celda.grid(row=2, column=0, sticky="ew", padx=(0, 15), pady=5)
        tk.Label(celda, text="Sexo", bg=BLANCO, fg=SECUNDARIO,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        sexo = tk.StringVar()
        ttk.Combobox(celda, textvariable=sexo, values=["M", "F"],
                     state="readonly").pack(fill="x", ipady=5, pady=4)

        def registrar():
            try:
                self.srv_pacientes.registrar(
                    variables["dni"].get().strip(), variables["nombres"].get(),
                    variables["edad"].get().strip(), sexo.get(),
                    variables["comunidad"].get()
                )
                messagebox.showinfo("Registro exitoso", "El paciente fue registrado correctamente.")
                for v in variables.values():
                    v.set("")
                sexo.set("")
                actualizar()
                self.mostrar_inicio_datos()
            except (ValueError, ErrorSistema) as e:
                messagebox.showerror("No se pudo registrar", str(e))

        self._boton(formulario, "＋  Registrar paciente", registrar, TURQUESA).pack(anchor="e", pady=(10, 0))

        listado = self._panel(cuerpo, "Directorio de pacientes")
        listado.pack(fill="both", expand=True)
        barra = tk.Frame(listado, bg=BLANCO)
        barra.pack(fill="x", pady=(0, 10))
        buscar = tk.StringVar()
        tk.Label(barra, text="Buscar DNI:", bg=BLANCO, fg=SECUNDARIO).pack(side="left")
        tk.Entry(barra, textvariable=buscar, width=22, relief="solid", bd=1).pack(side="left", padx=8, ipady=5)
        tabla = self._tabla(listado, [
            ("dni", "DNI", 100), ("nombres", "Nombres y apellidos", 280),
            ("edad", "Edad", 70), ("sexo", "Sexo", 70), ("comunidad", "Comunidad", 180)
        ])

        def actualizar(lista=None):
            lista = self.srv_pacientes.listar_ordenados_por_nombre() if lista is None else lista
            self._llenar(tabla, [(enmascarar_dni(p.dni), p.nombres, p.edad, p.sexo, p.comunidad) for p in lista])

        def buscar_paciente():
            dni = buscar.get().strip()
            if not dni:
                actualizar()
                return
            try:
                p = self.srv_pacientes.buscar_por_dni(dni)
                actualizar([p])
            except ErrorSistema as e:
                messagebox.showwarning("Búsqueda", str(e))
                actualizar([])

        self._boton(barra, "Buscar", buscar_paciente).pack(side="left")
        self._boton(barra, "Ver todos", actualizar, "#71838B").pack(side="left", padx=6)
        actualizar()

    def mostrar_inicio_datos(self):
        # Los contadores se actualizan al volver al panel principal.
        pass

    def _mapa_pacientes(self):
        return {etiqueta_paciente(p): p.dni for p in self.srv_pacientes.listar()}

    def mostrar_citas(self):
        self._limpiar_contenido("Gestión de citas", "Citas médicas")
        self._titulo_pagina("Citas médicas", "Programa nuevas citas y consulta la agenda del centro de salud.")
        panel = self._panel(self.contenido, "Programar una cita")
        panel.pack(fill="x", pady=(0, 15))
        mapa = self._mapa_pacientes()
        campos = tk.Frame(panel, bg=BLANCO)
        campos.pack(fill="x")
        paciente = tk.StringVar()
        fecha = tk.StringVar(value=fecha_hoy())
        hora = tk.StringVar()
        motivo = tk.StringVar()
        for i, (texto, var) in enumerate([("Paciente", paciente), ("Fecha (DD/MM/AAAA)", fecha),
                                          ("Hora (HH:MM)", hora), ("Motivo", motivo)]):
            celda = tk.Frame(campos, bg=BLANCO)
            celda.grid(row=0, column=i, sticky="ew", padx=(0, 12))
            tk.Label(celda, text=texto, bg=BLANCO, fg=SECUNDARIO,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            if i == 0:
                ttk.Combobox(celda, textvariable=var, values=list(mapa),
                             state="readonly", width=27).pack(fill="x", ipady=5, pady=4)
            else:
                tk.Entry(celda, textvariable=var, relief="solid", bd=1,
                         font=("Segoe UI", 10)).pack(fill="x", ipady=7, pady=4)
            campos.grid_columnconfigure(i, weight=1)

        def programar():
            dni = mapa.get(paciente.get())
            if not dni:
                messagebox.showwarning("Falta información", "Primero selecciona un paciente.")
                return
            try:
                self.srv_citas.programar(dni, fecha.get().strip(), hora.get().strip(), motivo.get())
                messagebox.showinfo("Cita programada", "La cita se registró correctamente.")
                hora.set(""); motivo.set("")
                actualizar()
            except (ValueError, ErrorSistema) as e:
                messagebox.showerror("No se pudo programar", str(e))

        self._boton(panel, "＋  Programar cita", programar, TURQUESA).pack(anchor="e", pady=(10, 0))

        listado = self._panel(self.contenido, "Agenda de citas")
        listado.pack(fill="both", expand=True)
        barra = tk.Frame(listado, bg=BLANCO); barra.pack(fill="x", pady=(0, 10))
        filtro = tk.StringVar()
        tk.Label(barra, text="Filtrar por fecha:", bg=BLANCO, fg=SECUNDARIO).pack(side="left")
        tk.Entry(barra, textvariable=filtro, width=15, relief="solid", bd=1).pack(side="left", padx=8, ipady=5)
        tabla = self._tabla(listado, [
            ("id", "N.º", 45), ("fecha", "Fecha", 100), ("hora", "Hora", 80),
            ("paciente", "Paciente", 230), ("motivo", "Motivo", 230), ("estado", "Estado", 110)
        ])

        def actualizar(lista=None):
            lista = self.srv_citas.listar() if lista is None else lista
            filas = []
            for c in sorted(lista, key=lambda x: (x.fecha, x.hora)):
                try: nombre = self.srv_pacientes.buscar_por_dni(c.dni_paciente).nombres
                except ErrorSistema: nombre = "No disponible"
                filas.append((c.id_cita, c.fecha, c.hora, nombre, c.motivo, c.estado))
            self._llenar(tabla, filas)

        def filtrar():
            try:
                f = validar_fecha(filtro.get().strip())
                actualizar(self.srv_citas.filtrar_por_fecha(f))
            except ValueError as e:
                messagebox.showerror("Fecha incorrecta", str(e))

        self._boton(barra, "Consultar", filtrar).pack(side="left")
        self._boton(barra, "Ver todas", actualizar, "#71838B").pack(side="left", padx=6)
        actualizar()

    def mostrar_atenciones(self):
        self._limpiar_contenido("Registro de atenciones", "Atenciones")
        self._titulo_pagina("Atenciones médicas", "Registra síntomas, diagnóstico y tratamiento de cada paciente.")
        mapa = self._mapa_pacientes()
        panel = self._panel(self.contenido, "Nueva atención")
        panel.pack(fill="x", pady=(0, 15))
        vars_ = {k: tk.StringVar() for k in ("paciente", "fecha", "sintomas", "diagnostico", "tratamiento")}
        vars_["fecha"].set(fecha_hoy())
        campos = tk.Frame(panel, bg=BLANCO); campos.pack(fill="x")
        definiciones = [
            ("Paciente", "paciente"), ("Fecha (DD/MM/AAAA)", "fecha"),
            ("Síntomas", "sintomas"), ("Diagnóstico", "diagnostico"),
            ("Tratamiento", "tratamiento")
        ]
        for i, (texto, clave) in enumerate(definiciones):
            celda = tk.Frame(campos, bg=BLANCO)
            celda.grid(row=i//2, column=i%2, sticky="ew", padx=(0, 15), pady=5)
            tk.Label(celda, text=texto, bg=BLANCO, fg=SECUNDARIO,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            if clave == "paciente":
                ttk.Combobox(celda, textvariable=vars_[clave], values=list(mapa),
                             state="readonly").pack(fill="x", ipady=5, pady=4)
            else:
                tk.Entry(celda, textvariable=vars_[clave], relief="solid",
                         bd=1, font=("Segoe UI", 10)).pack(fill="x", ipady=7, pady=4)
        campos.grid_columnconfigure(0, weight=1); campos.grid_columnconfigure(1, weight=1)

        listado = self._panel(self.contenido, "Historial de atenciones del paciente")
        listado.pack(fill="both", expand=True)
        tabla = self._tabla(listado, [
            ("id", "N.º", 45), ("fecha", "Fecha", 100), ("sintomas", "Síntomas", 190),
            ("diagnostico", "Diagnóstico", 190), ("tratamiento", "Tratamiento", 220)
        ])

        def actualizar():
            dni = mapa.get(vars_["paciente"].get())
            if not dni:
                self._llenar(tabla, [])
                return
            lista = self.srv_atenciones.listar_por_paciente(dni)
            self._llenar(tabla, [(a.id_atencion, a.fecha, a.sintomas, a.diagnostico, a.tratamiento) for a in lista])

        def guardar():
            dni = mapa.get(vars_["paciente"].get())
            if not dni:
                messagebox.showwarning("Falta información", "Selecciona un paciente.")
                return
            try:
                self.srv_atenciones.registrar(
                    dni, vars_["fecha"].get().strip(), vars_["sintomas"].get(),
                    vars_["diagnostico"].get(), vars_["tratamiento"].get()
                )
                messagebox.showinfo("Atención registrada", "La atención se guardó correctamente.")
                for k in ("sintomas", "diagnostico", "tratamiento"): vars_[k].set("")
                actualizar()
            except (ValueError, ErrorSistema) as e:
                messagebox.showerror("No se pudo guardar", str(e))

        vars_["paciente"].trace_add("write", lambda *_: actualizar())
        self._boton(panel, "＋  Guardar atención", guardar, TURQUESA).pack(anchor="e", pady=(10, 0))
        actualizar()

    def mostrar_reportes(self):
        self._limpiar_contenido("Reportes del centro", "Reportes")
        self._titulo_pagina("Reportes y estadísticas", "Consulta un resumen actualizado de la actividad del centro de salud.")
        pacientes = self.srv_pacientes.listar()
        citas = self.srv_citas.listar()
        atenciones = self.srv_atenciones.listar()
        fila = tk.Frame(self.contenido, bg=FONDO); fila.pack(fill="x", pady=(0, 18))
        for i, datos in enumerate([
            ("Pacientes", len(pacientes), "Registrados", AZUL),
            ("Citas", len(citas), "En agenda", TURQUESA),
            ("Atenciones", len(atenciones), "Historial médico", "#6686C4"),
        ]):
            self._tarjeta(fila, *datos).grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            fila.grid_columnconfigure(i, weight=1, uniform="reportes")
        panel = self._panel(self.contenido, "Reporte general")
        panel.pack(fill="both", expand=True)
        texto = tk.Text(panel, bg="#F8FBFC", fg=TEXTO, relief="flat",
                        font=("Consolas", 10), padx=15, pady=15, wrap="word")
        texto.pack(fill="both", expand=True)
        texto.insert("1.0", self.reporte.generar_texto())
        texto.configure(state="disabled")
        self._boton(panel, "↻  Actualizar reporte", self.mostrar_reportes).pack(anchor="e", pady=(10, 0))

    def salir(self):
        if messagebox.askyesno("Salir", "¿Deseas cerrar el sistema?"):
            self.ventana.destroy()


def iniciar_aplicacion(ruta_datos="datos.json"):
    ventana = tk.Tk()
    try:
<<<<<<< HEAD
        repositorio = RepositorioTxt(ruta_datos)
=======
        repositorio = RepositorioJson(ruta_datos)
>>>>>>> 7e52ec540151c1db2d26cd965b6c2fb20e44e5b8
        pacientes = ServicioPacientes(repositorio)
        citas = ServicioCitas(repositorio, pacientes)
        atenciones = ServicioAtenciones(repositorio, pacientes)
        reporte = GeneradorReporte(pacientes, citas, atenciones)
    except ErrorSistema as error:
        messagebox.showerror("Error de inicio", f"No se pudo iniciar el sistema:\n{error}")
        ventana.destroy()
        return
    CentroSaludApp(ventana, pacientes, citas, atenciones, reporte)
    ventana.mainloop()


if __name__ == "__main__":
<<<<<<< HEAD
    iniciar_aplicacion()
=======
    iniciar_aplicacion()
>>>>>>> 7e52ec540151c1db2d26cd965b6c2fb20e44e5b8
