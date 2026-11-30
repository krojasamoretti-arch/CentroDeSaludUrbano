class ErrorSistema(Exception):
    """Excepción base para errores del sistema de salud."""
    pass


class PacienteDuplicadoError(ErrorSistema):
    pass


class PacienteNoEncontradoError(ErrorSistema):
    pass


class CitaDuplicadaError(ErrorSistema):
    pass