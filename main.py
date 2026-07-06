import logging
from abc import ABC, abstractmethod

# =================================================================
# 1. CONFIGURACIÓN DE LOGS Y EXCEPCIONES PERSONALIZADAS
# =================================================================

# Configuración del sistema de registro de eventos y errores (Logs)
logging.basicConfig(
    filename='app.log',
    filemode='a',
    format='%(asctime)s - %(levelname)s - [%(process)d] - %(message)s',
    level=logging.INFO
)

class SoftwareFJException(Exception):
    """Clase base para todas las excepciones del sistema Software FJ."""
    pass

class ValidationError(SoftwareFJException):
    """Excepción lanzada cuando los datos de entrada fallan las validaciones."""
    pass

class ServiceUnavailableError(SoftwareFJException):
    """Excepción lanzada cuando un servicio específico no está disponible."""
    pass

class InvalidReservationError(SoftwareFJException):
    """Excepción lanzada cuando ocurre una inconsistencia al procesar una reserva."""
    pass

# =================================================================
# 2. MODELOS DE DATOS Y LÓGICA DE NEGOCIO (POO)
# =================================================================

class EntidadSistema(ABC):
    """Clase abstracta pura que representa cualquier entidad general con un identificador."""
    def __init__(self, id_entidad: str):
        self._id_entidad = id_entidad

    @property
    def id_entidad(self) -> str:
        return self._id_entidad

    @abstractmethod
    def obtener_detalles(self) -> str:
        """Fuerza a las clases hijas a implementar una representación textual."""
        pass


class Cliente(EntidadSistema):
    """Clase que representa un Cliente con encapsulación estricta y validaciones."""
    def __init__(self, id_cliente: str, nombre: str, correo: str):
        super().__init__(id_cliente)
        self.nombre = nombre  
        self.correo = correo  

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not valor or not valor.strip():
            raise ValidationError("El nombre del cliente no puede estar vacío.")
        self.__nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self.__correo

    @correo.setter
    def correo(self, valor: str):
        if "@" not in valor or "." not in valor:
            raise ValidationError(f"El correo electrónico '{valor}' no tiene un formato válido.")
        self.__correo = valor.strip()

    def obtener_detalles(self) -> str:
        return f"Cliente ID: {self.id_entidad} | Nombre: {self.nombre} | Correo: {self.correo}"


class Servicio(ABC):
    """Clase abstracta base para los servicios ofrecidos por Software FJ."""
    def __init__(self, id_servicio: str, nombre_servicio: str, costo_base: float, disponible: bool = True):
        self.id_servicio = id_servicio
        self.nombre_servicio = nombre_servicio
        if costo_base < 0:
            raise ValidationError("El costo base del servicio no puede ser negativo.")
        self.costo_base = costo_base
        self.disponible = disponible

    @abstractmethod
    def calcular_costo(self, unidades: int, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        """Método abstracto polimórfico y sobrecargado mediante argumentos opcionales."""
        pass

    @abstractmethod
    def obtener_descripcion(self) -> str:
        pass


class ReservaSala(Servicio):
    """Servicio especializado: Reserva de Salas."""
    def calcular_costo(self, unidades: int, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        if unidades <= 0:
            raise ValidationError("Las horas de reserva de sala deben ser mayores a cero.")
        
        costo_total = self.costo_base * unidades
        if descuento > 0:
            costo_total -= (costo_total * descuento)
        if impuesto > 0:
            costo_total += (costo_total * impuesto)
        return costo_total

    def obtener_descripcion(self) -> str:
        return f"[Sala] {self.nombre_servicio} (Costo por hora: ${self.costo_base:.2f})"


class AlquilerEquipo(Servicio):
    """Servicio especializado: Alquiler de Equipos Tecnológicos."""
    def calcular_costo(self, unidades: int, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        if unidades <= 0:
            raise ValidationError("Los días de alquiler de equipos deben ser mayores a cero.")
        
        costo_total = self.costo_base * unidades
        if unidades > 5:
            costo_total *= 0.90 
            
        if descuento > 0:
            costo_total -= (costo_total * descuento)
        if impuesto > 0:
            costo_total += (costo_total * impuesto)
        return costo_total

    def obtener_descripcion(self) -> str:
        return f"[Equipo] {self.nombre_servicio} (Costo por día: ${self.costo_base:.2f})"


class AsesoriaEspecializada(Servicio):
    """Servicio especializado: Asesorías Técnicas."""
    def calcular_costo(self, unidades: int, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        if unidades <= 0:
            raise ValidationError("El número de sesiones de asesoría debe ser mayor a cero.")
        
        costo_total = self.costo_base * unidades
        if descuento > 0:
            costo_total -= (costo_total * descuento)
        if impuesto > 0:
            costo_total += (costo_total * impuesto)
        return costo_total

    def obtener_descripcion(self) -> str:
        return f"[Asesoría] {self.nombre_servicio} (Costo por sesión: ${self.costo_base:.2f})"


class Reserva:
    """Clase que orquesta la interacción entre Clientes y Servicios."""
    def __init__(self, id_reserva: str, cliente: Cliente, servicio: Servicio, duracion: int):
        self.id_reserva = id_reserva
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.estado = "Pendiente"
        self.costo_final = 0.0

    def procesar_confirmacion(self, desc_opcional: float = 0.0, imp_opcional: float = 0.0):
        """Confirma la reserva aplicando manejo robusto de excepciones estructurado."""
        print(f"\n--- Procesando Confirmación de Reserva {self.id_reserva} ---")
        try:
            if not self.servicio.disponible:
                raise ServiceUnavailableError(f"El servicio '{self.servicio.nombre_servicio}' está inactivo.")
            
            self.costo_final = self.servicio.calcular_costo(self.duracion, desc_opcional, imp_opcional)
            
        except (ServiceUnavailableError, ValidationError) as e:
            self.estado = "Fallida"
            logging.error(f"Error en Reserva {self.id_reserva}: {str(e)}")
            raise InvalidReservationError("No se pudo procesar la reserva debido a inconsistencias en los datos.") from e
        
        else:
            self.estado = "Confirmada"
            mensaje_exito = f"Reserva {self.id_reserva} EXITOSA. Total: ${self.costo_final:.2f}"
            print(mensaje_exito)
            logging.info(mensaje_exito)
            
        finally:
            print(f"[Auditoría] Finalizó ciclo de procesamiento para Reserva {self.id_reserva}. Estado actual: {self.estado}")

# =================================================================
# 3. SIMULADOR DE OPERACIONES (MÉTODO PRINCIPAL)
# =================================================================

def ejecutar_simulador():
    print("=========================================================")
    print(" INICIANDO SIMULACIÓN DE 10 OPERACIONES - SOFTWARE FJ")
    print("=========================================================\n")
    
    clientes_registrados = []
    servicios_disponibles = []
    reservas_sistema = []

    # CASO 1: Registro Válido de Cliente
    try:
        c1 = Cliente("C001", "Nelson Contreras", "nelson@contreras.com")
        clientes_registrados.append(c1)
        print(f"[OP 1 - OK] {c1.obtener_detalles()}")
    except ValidationError as e:
        print(f"[OP 1 - ERROR ENCONTRADO]: {e}")

    # CASO 2: Registro Inválido de Cliente (Email Erróneo)
    try:
        c2 = Cliente("C002", "Pedro Pérez", "correo_invalido.com")
        clientes_registrados.append(c2)
    except ValidationError as e:
        logging.warning(f"OP 2 Esperada - Registro de cliente fallido de forma controlada: {e}")
        print(f"[OP 2 - CONTROLADO] Error de validación al crear cliente: {e}")

    # CASO 3: Creación Correcta de Servicio (Sala de Juntas)
    try:
        s1 = ReservaSala("S001", "Sala de Audiovisuales A", 45000.0)
        servicios_disponibles.append(s1)
        print(f"[OP 3 - OK] Servicio creado: {s1.obtener_descripcion()}")
    except ValidationError as e:
        print(f"[OP 3 - ERROR]: {e}")

    # CASO 4: Creación Incorrecta de Servicio (Precio Negativo)
    try:
        s2 = AlquilerEquipo("S002", "Portátil Corporativo Core i7", -15000.0)
        servicios_disponibles.append(s2)
    except ValidationError as e:
        logging.warning(f"OP 4 Esperada - Configuración de servicio inválida: {e}")
        print(f"[OP 4 - CONTROLADO] Error detectado al crear servicio: {e}")

    # CASO 5: Creación Correcta de Servicio Adicional (Alquiler válido)
    try:
        s3 = AlquilerEquipo("S003", "Videoproyector 4K", 30000.0)
        servicios_disponibles.append(s3)
        print(f"[OP 5 - OK] Servicio creado: {s3.obtener_descripcion()}")
    except ValidationError as e:
        print(f"[OP 5 - ERROR]: {e}")

    # CASO 6: Creación de un Servicio Inactivo/No Disponible
    try:
        s4 = AsesoriaEspecializada("S004", "Asesoría de Redes Complejas", 120000.0, disponible=False)
        servicios_disponibles.append(s4)
        print(f"[OP 6 - OK] Servicio (Inactivo) registrado en catálogo: {s4.obtener_descripcion()}")
    except ValidationError as e:
        print(f"[OP 6 - ERROR]: {e}")

    # CASO 7: Reserva Exitosa con Parámetros Estándar (Sobrecarga vacía)
    try:
        res1 = Reserva("R001", clientes_registrados[0], servicios_disponibles[0], duracion=4)
        res1.procesar_confirmacion()
        reservas_sistema.append(res1)
    except InvalidReservationError as e:
        print(f"[OP 7 - ERROR CRÍTICO]: {e}")

    # CASO 8: Reserva Exitosa aplicando Descuento e Impuesto (Sobrecarga Completa)
    try:
        res2 = Reserva("R002", clientes_registrados[0], servicios_disponibles[1], duracion=6)
        res2.procesar_confirmacion(desc_opcional=0.05, imp_opcional=0.19)
        reservas_sistema.append(res2)
    except InvalidReservationError as e:
        print(f"[OP 8 - ERROR CRÍTICO]: {e}")

    # CASO 9: Reserva Fallida debido a Parámetros de Duración Inválidos
    try:
        res3 = Reserva("R003", clientes_registrados[0], servicios_disponibles[0], duracion=-2)
        res3.procesar_confirmacion()
        reservas_sistema.append(res3)
    except InvalidReservationError as e:
        logging.warning(f"OP 9 Esperada - Intento de reserva fallido con causa: {e}")
        print(f"[OP 9 - CONTROLADO] La aplicación se defendió correctamente del error: {e}")
        if e.__cause__:
            print(f"    -> Causa original encadenada: {e.__cause__}")

    # CASO 10: Reserva Fallida por Servicio No Disponible (Inactivo)
    try:
        # s4 está en el índice 2 de la lista de servicios que sí se guardaron con éxito
        res4 = Reserva("R004", clientes_registrados[0], servicios_disponibles[2], duracion=2) 
        res4.procesar_confirmacion()
        reservas_sistema.append(res4)
    except InvalidReservationError as e:
        logging.warning(f"OP 10 Esperada - Intento de usar servicio descontinuado: {e}")
        print(f"[OP 10 - CONTROLADO] La aplicación se defendió correctamente del error: {e}")
        if e.__cause__:
            print(f"    -> Causa original encadenada: {e.__cause__}")

    print("\n=========================================================")
    print(" SIMULACIÓN FINALIZADA SIN CAÍDAS DEL SISTEMA")
    print(" Revise el archivo 'app.log' generado en el directorio.")
    print("=========================================================")

if __name__ == "__main__":
    ejecutar_simulador()