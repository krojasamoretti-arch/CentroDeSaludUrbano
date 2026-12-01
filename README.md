# Centro de Salud Urbano – Sistema de gestión

Aplicación en **Python** para gestionar pacientes, citas y atenciones de un centro de salud. Incluye una interfaz gráfica (**Tkinter**) con una ventana principal y una versión alternativa por consola. Los datos se guardan en un archivo JSON, sin necesidad de instalar una base de datos.

> Proyecto académico (UPN) – módulo funcional operativo de SistemaRural-PE.

---

## Funcionalidades

| **Pacientes** | Registrar pacientes, buscar por DNI y listarlos ordenados por nombre. |
| **Citas** | Programar citas, consultar las citas de una fecha y ver todas las citas. |
| **Atenciones** | Registrar síntomas, diagnóstico y tratamiento, y ver el historial de un paciente. |
| **Reporte** | Resumen general: total de pacientes, edad promedio, citas (totales y pendientes), atenciones y citas por fecha. |

Además:

- El **DNI se muestra enmascarado** en pantalla (`****1234`).
- No se permiten **pacientes con DNI repetido** ni **dos citas pendientes en la misma fecha y hora**.
- Todos los datos ingresados se **validan** antes de guardarse y los errores se muestran con mensajes claros.

---

## Requisitos

- **Python 3.10 o superior** (el proyecto se probó con Python 3.14).
- **Tkinter**, que viene incluido con Python en Windows y macOS. En Linux puede requerir instalarlo (`sudo apt install python3-tk`).
- No hay dependencias externas: solo se usa la biblioteca estándar.

---

## Cómo ejecutarlo

Desde la carpeta del proyecto:

```bash
# Interfaz gráfica (ventana principal con acceso a cada módulo)
python interfaz.py

# Versión por consola (menú numerado)
python menu.py
```

Al abrir la interfaz gráfica aparece la ventana principal **Centro de Salud Urbano** con cuatro botones (Pacientes, Citas, Atenciones y Reporte). Cada botón abre su propia ventana; si ya está abierta, se trae al frente.

Los datos se leen y se guardan en `datos.json`, que debe estar en la carpeta desde donde se ejecuta el programa. Si el archivo no existe, se empieza con datos vacíos y se crea al registrar el primer dato.

---

## Estructura del proyecto

```
CentroSalud/
├── interfaz.py        # Interfaz gráfica: ventana principal y ventanas de cada módulo
├── menu.py            # Versión por consola
├── servicios.py       # Lógica de negocio: pacientes, citas, atenciones y reporte
├── repositorios.py    # Acceso a datos (interfaces abstractas + implementación en JSON)
├── clases.py          # Entidades: Paciente, Cita y Atencion
├── validadores.py     # Reglas de validación (DNI, edad, sexo, fecha, hora, texto)
├── privacidad.py      # Enmascarado de DNI y formato de textos para mostrar
├── excepciones.py     # Excepciones propias del sistema
└── datos.json         # Almacenamiento de los datos
```

---

## Reglas de validación

| DNI | Exactamente 8 dígitos numéricos. |
| Edad | Número entero entre 0 y 120. |
| Sexo | `M` o `F`. |
| Fecha | Formato `DD/MM/AAAA` y fecha real. |
| Hora | Formato `HH:MM`. |
| Nombres, comunidad, motivo, síntomas, diagnóstico, tratamiento | Obligatorios (no pueden estar vacíos). |
| Estado de la cita | `PENDIENTE`, `ATENDIDA` o `CANCELADA`. |


## Formato de `datos.json`

```json
{
  "pacientes": [
    { "dni": "12345678", "nombres": "Nombre Apellido", "edad": 30, "sexo": "F", "comunidad": "Urbana" }
  ],
  "citas": [
    { "id_cita": 1, "dni_paciente": "12345678", "fecha": "01/12/2026",
      "hora": "09:30", "motivo": "Control", "estado": "PENDIENTE" }
  ],
  "atenciones": [
    { "id_atencion": 1, "dni_paciente": "12345678", "fecha": "01/12/2026",
      "sintomas": "Fiebre", "diagnostico": "Resfrío común", "tratamiento": "Reposo e hidratación" }
  ]
}
```


## Diseño

El código está organizado en capas para que cada parte tenga una sola responsabilidad:

- **Interfaz** (`interfaz.py`, `menu.py`): solo muestra datos y recoge lo que escribe el usuario.
- **Servicios** (`servicios.py`): contienen las reglas del negocio y no saben nada de Tkinter ni de JSON.
- **Repositorios** (`repositorios.py`): clases abstractas por tipo de dato e implementación concreta `RepositorioJson`. Para cambiar el almacenamiento (por ejemplo, a una base de datos) basta con crear otra implementación.
- **Entidades** (`clases.py`): usan propiedades (`@property`) para validar los datos cada vez que se asignan.


## Limitaciones

- Los datos de `datos.json` se guardan en **texto plano**; solo se enmascara el DNI al mostrarlo en pantalla.
- Para buscar un paciente se debe escribir el **DNI completo**, aunque en las tablas aparezca enmascarado.
- Las citas no se pueden cancelar ni marcar como atendidas desde la interfaz (el estado existe en el modelo, pero solo se crea como `PENDIENTE`).
- El sistema es de un solo usuario y sin inicio de sesión.

---

## Autores

- GRUPO 3
- LENGUANJES DE PROGRAMACIÓN / Universidad Privada del Norte / Ciclo 2
