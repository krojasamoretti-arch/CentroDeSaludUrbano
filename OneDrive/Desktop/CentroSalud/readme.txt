# Sistema de Gestión - Centro de Salud Rural Santa Rosa

## Inicio del programa
El único punto de inicio es `menu.py`. Ya no existe un menú por consola.

Desde la pantalla principal se puede entrar a:
- Pacientes
- Citas médicas
- Atenciones
- Reportes

## Requisitos
- Python 3
- Tkinter (normalmente incluido en la instalación estándar de Python)

## Ejecución
Abre una terminal en esta carpeta y ejecuta:

    python menu.py

Los datos se guardan en `datos.json`, en la misma carpeta.

## Organización
- `menu.py`: punto único de entrada.
- `interfaz.py`: interfaz gráfica y navegación entre pantallas.
- `clases.py`: entidades Paciente, Cita y Atencion.
- `servicios.py`: reglas y operaciones del sistema.
- `repositorios.py`: contratos de almacenamiento e implementación JSON.
- `validadores.py`: reglas de validación.
- `excepciones.py`: errores propios del sistema.
- `privacidad.py`: presentación protegida de datos personales.

La arquitectura conserva la separación de responsabilidades y los contratos de repositorio usados para aplicar SOLID.
