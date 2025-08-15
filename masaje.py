

from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, Date, Time, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime, date, time
import math
import json
import logging

# Declaramos la base para los modelos de la base de datos
Base = declarative_base()

# Tabla de usuarios para login y gestión
class Usuario(Base):
    __tablename__ = 'usuarios'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    es_admin = Column(Integer, default=0)  # 1=admin, 0=usuario normal

logging.basicConfig(
    filename='masajes.log',           # Archivo donde se guardarán los logs
    level=logging.DEBUG,               # Nivel mínimo de mensajes a registrar
    format='%(asctime)s - %(levelname)s - %(message)s',  # Formato del mensaje
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Tabla para la papelera (almacena registros eliminados)
class Papelera(Base):
    __tablename__ = 'papelera'
    id = Column(Integer, primary_key=True)
    tabla_origen = Column(String)
    datos = Column(String)
    fecha_eliminacion = Column(DateTime)
    datos_completos = Column(String)
    
def gestionar_papelera():
    while True:
        print("\n=== Gestión de Papelera ===")
        print("Seleccione una opción:")
        print(" 1. Mostrar elementos en papelera")
        print(" 2. Restaurar elemento")
        print(" 3. Eliminar elemento permanentemente")
        print(" 4. Vaciar papelera")
        print(" 0. Volver al menú principal")
        
        opcion = input("Opción: ").strip()
        
        if opcion == '0':
            break
        elif opcion == '1':
            mostrar_papelera()
        elif opcion == '2':
            restaurar_de_papelera()
        elif opcion == '3':
            eliminar_de_papelera()
        elif opcion == '4':
            vaciar_papelera()
        else:
            logging.warning("Opción inválida ingresada en gestionar_papelera: %s", opcion)
            print("Opción inválida. Intente nuevamente.")


def mostrar_papelera():
    elementos = session.query(Papelera).order_by(Papelera.fecha_eliminacion.desc()).all()
    if not elementos:
        logging.info("Mostrar papelera: papelera vacía")
        print("La papelera está vacía.")
        return
    
    print("\nElementos en papelera:")
    for i, e in enumerate(elementos, 1):
        print(f"{i}. [{e.tabla_origen}] {e.datos} - Eliminado: {e.fecha_eliminacion}")

def restaurar_de_papelera():
    elementos = session.query(Papelera).all()
    if not elementos:
        logging.info("Intento de restaurar elemento id %s de tabla %s", elemento.id, elemento.tabla_origen)
        return
    
    mostrar_papelera()
    try:
        num = int(input("Número del elemento a restaurar (0 para cancelar): "))
        if num == 0:
            return
        elemento = elementos[num-1]

        modelos = {
            'salarios': Salario,
            'masajistas_especiales': MasajistaEspecial,
            'masajistas': Masajista,
            'managers': Manager,
            'tiempo_masajes': TiempoMasaje,
            'precio_masajes': PrecioMasaje,
            'faciales': Facial,
            'domicilios': Domicilio,
            'masajes': Masaje,
        }

        modelo = modelos.get(elemento.tabla_origen)
        if not modelo:
            logging.error("Restaurar papelera: tabla no reconocida %s", elemento.tabla_origen)
            return

        datos_dict = json.loads(elemento.datos_completos)

        # Opcional: eliminar id para que se genere uno nuevo
        if 'id' in datos_dict:
            del datos_dict['id']

        nuevo_obj = modelo(**datos_dict)
        session.add(nuevo_obj)
        session.delete(elemento)
        session.commit()
        print(f"Elemento restaurado correctamente en la tabla '{elemento.tabla_origen}'.")
    except (ValueError, IndexError):
        print("Selección inválida.")
    except Exception as e:
        session.rollback()
        logging.error("Error al restaurar elemento id %s: %s", elemento.id if 'elemento' in locals() else 'N/A', e, exc_info=True)
        print(f"Error al restaurar: {e}")

def eliminar_de_papelera():
    elementos = session.query(Papelera).all()
    if not elementos:
        print("La papelera está vacía.")
        return
    
    mostrar_papelera()
    try:
        num = int(input("Número del elemento a eliminar permanentemente (0 para cancelar): "))
        if num == 0:
            return
        elemento = elementos[num-1]
        
        confirmacion = input(f"¿Está seguro de eliminar permanentemente {elemento.datos}? (s/n): ").lower()
        if confirmacion == 's':
            session.delete(elemento)
            session.commit()
            logging.info("Elemento id %s eliminado permanentemente de papelera", elemento.id)
    except (ValueError, IndexError):
        print("Selección inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def vaciar_papelera():
    confirmacion = input("¿Está seguro de vaciar toda la papelera? Esta acción no se puede deshacer. (s/n): ").lower()
    if confirmacion == 's':
        try:
            session.query(Papelera).delete()
            session.commit()
            print("Papelera vaciada correctamente.")
        except Exception as e:
            session.rollback()
            print(f"Error al vaciar papelera: {e}")
            
# Tabla para los porcentajes de salario (ejemplo 40% = 0.4)
class Salario(Base):
    __tablename__ = 'salarios'
    id = Column(Integer, primary_key=True)
    porcentaje = Column(Float)

class MasajistaEspecial(Base):
    __tablename__ = 'masajistas_especiales'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, unique=True, nullable=False)


# Tabla para los masajistas

class Masajista(Base):
    __tablename__ = 'masajistas'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, unique=True)
    salario_id = Column(Integer, ForeignKey('salarios.id'))
    salario = relationship('Salario')
    
# Tabla para los managers
class Manager(Base):
    __tablename__ = 'managers'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, unique=True)
    porcentaje = Column(Float)  # porcentaje decimal (ejemplo 0.2 para 20%)

# Tabla para los tiempos de masaje (30, 45, 60, 90 minutos)
class TiempoMasaje(Base):
    __tablename__ = 'tiempo_masajes'
    id = Column(Integer, primary_key=True)
    minutos = Column(Integer, unique=True)  # tiempo único en minutos

# Tabla para los precios de masajes según el tiempo
class PrecioMasaje(Base):
    __tablename__ = 'precio_masajes'
    id = Column(Integer, primary_key=True)
    tiempo_id = Column(Integer, ForeignKey('tiempo_masajes.id'))  # FK a tiempo
    precio = Column(Float)  # precio para ese tiempo
    tiempo = relationship('TiempoMasaje')  # relación para facilitar consultas

# Tabla para los faciales (tiempo y precio)
class Facial(Base):
    __tablename__ = 'faciales'
    id = Column(Integer, primary_key=True)
    nombre = Column(String)  # <-- Esta línea debe existir
    minutos = Column(Integer, unique=True)
    precio = Column(Float)

# Tabla para domicilios (tipo y precio)
class Domicilio(Base):
    __tablename__ = 'domicilios'
    id = Column(Integer, primary_key=True)
    descripcion = Column(String)  # descripción del tipo de domicilio
    precio = Column(Float)  # precio fijo o base para domicilio

# Tabla para registrar cada servicio (masaje o facial)
class Masaje(Base):
    __tablename__ = 'masajes'
    id = Column(Integer, primary_key=True)
    fecha = Column(Date)
    hora = Column(Time)
    tipo_servicio = Column(String)

    tiempo_id = Column(Integer, ForeignKey('tiempo_masajes.id'), nullable=True)
    facial_id = Column(Integer, ForeignKey('faciales.id'), nullable=True)

    masajista_id = Column(Integer, ForeignKey('masajistas.id'), nullable=True)
    nombre_masajista_especial = Column(String, nullable=True)  # Nuevo campo para masajista especial

    manager_id = Column(Integer, ForeignKey('managers.id'))
    domicilio_id = Column(Integer, ForeignKey('domicilios.id'))

    precio_domicilio = Column(Float)

    tiempo = relationship('TiempoMasaje')
    facial = relationship('Facial')
    masajista = relationship('Masajista')
    manager = relationship('Manager')
    domicilio = relationship('Domicilio')

engine = create_engine('sqlite:///masajes.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()




# Función para iniciar la base de datos y crear tablas si no existen
def init_db():
    engine = create_engine('sqlite:///masajes.db')  # crea archivo SQLite llamado masajes.db
    Base.metadata.create_all(engine)  # crea todas las tablas definidas arriba
    return engine

# Inicializamos la base y creamos sesión para consultas
engine = init_db()
Session = sessionmaker(bind=engine)
session = Session()

def es_masajista_especial(nombre_masajista):
    return session.query(MasajistaEspecial).filter(MasajistaEspecial.nombre.ilike(nombre_masajista)).first() is not None

# Función para calcular comisiones y salarios según reglas dadas
def calcular_salarios(precio_servicio, porcentaje_manager, porcentaje_masajista, tiempo_minutos, precio_domicilio, tipo_servicio, nombre_masajista, nombre_manager):
    especial = es_masajista_especial(nombre_masajista)
    if tipo_servicio == 'masaje' and tiempo_minutos == 30 and nombre_manager.lower() == 'claudia':
        porcentaje_manager = 0.3

    comision_manager = math.ceil(precio_servicio * porcentaje_manager)
    restante = precio_servicio - comision_manager

    if especial:
        comision_masajista = 0
        salario_geder = math.ceil(restante / 2)
        salario_casa = round(restante - salario_geder, 2)
    else:
        comision_masajista = math.ceil(restante * porcentaje_masajista)
        restante -= comision_masajista

        if tipo_servicio == 'masaje':
            if tiempo_minutos in [60, 90]:
                salario_geder = round(restante / 2, 2)
                salario_casa = round(restante / 2, 2)
            else:
                salario_geder = 0
                salario_casa = round(restante, 2)
        else:
            salario_geder = 0
            salario_casa = round(restante, 2)

    return {
        'comision_manager': comision_manager,
        'comision_masajista': comision_masajista,
        'salario_geder': salario_geder,
        'salario_casa': salario_casa,
        'precio_domicilio': precio_domicilio
    }
# Interfaz greafica

import json
from datetime import datetime

def eliminar_masajista_gui(masajista_id):
    try:
        masajista = session.query(Masajista).filter_by(id=masajista_id).first()
        if not masajista:
            return "Masajista no encontrado."
        # Serializa los datos del masajista
        datos = {
            "id": masajista.id,
            "nombre": masajista.nombre,
            "salario_id": masajista.salario_id
        }
        papelera = Papelera(
            tabla_origen="masajista",
            datos=json.dumps(datos),
            fecha_eliminacion=datetime.now(),
            datos_completos=str(masajista)
        )
        session.add(papelera)
        session.delete(masajista)
        session.commit()
        return "Masajista movido a la papelera correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"

def restaurar_masajista_desde_papelera_gui(papelera_id):
    try:
        elemento = session.query(Papelera).filter_by(id=papelera_id, tabla_origen="masajista").first()
        if not elemento:
            return "Elemento no encontrado en la papelera."
        datos = json.loads(elemento.datos)
        masajista = Masajista(id=datos["id"], nombre=datos["nombre"], salario_id=datos["salario_id"])
        session.add(masajista)
        session.delete(elemento)
        session.commit()
        return "Masajista restaurado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"

    
    
def editar_masajista_gui(masajista_id, nuevo_nombre, nuevo_salario_id):
    try:
        masajista = session.query(Masajista).filter_by(id=masajista_id).first()
        if not masajista:
            return "Masajista no encontrado."
        masajista.nombre = nuevo_nombre
        masajista.salario_id = nuevo_salario_id
        session.commit()
        return "Masajista editado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"

def reporte_ganancias_masajista_gui():
    masajistas = session.query(Masajista).all()
    lines = []
    for m in masajistas:
        total = sum([mas.precio for mas in m.masajes])  # Ajusta según tu modelo
        lines.append(f"{m.nombre}: ${total:.2f}")
    return "\n".join(lines) if lines else "No hay datos."

def eliminar_masajista_gui(masajista_id):
    try:
        masajista = session.query(Masajista).filter_by(id=masajista_id).first()
        if not masajista:
            return "Masajista no encontrado."
        session.delete(masajista)
        session.commit()
        return "Masajista eliminado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"
        
def registrar_servicio_gui(
    tipo_servicio, masajista_id, manager_id, tiempo_id, facial_id, domicilio_id, precio_domicilio, fecha, hora
):
    try:
        # Determinar datos de servicio y cálculo de precios
        if tipo_servicio == 'masaje':
            tiempo = session.query(TiempoMasaje).filter_by(id=tiempo_id).first()
            if not tiempo:
                return "Error: Tiempo de masaje no encontrado."
            precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=tiempo.id).first()
            if not precio_obj:
                return "Error: Precio para este tiempo no encontrado."
            precio_servicio = precio_obj.precio
            tiempo_minutos = tiempo.minutos
            facial = None
        else:
            facial = session.query(Facial).filter_by(id=facial_id).first()
            if not facial:
                return "Error: Facial no encontrado."
            precio_servicio = facial.precio
            tiempo_minutos = facial.minutos
            tiempo = None

        # Masajista normal o especial
        masajista = session.query(Masajista).filter_by(id=masajista_id).first() if masajista_id else None
        nombre_masajista = masajista.nombre if masajista else ""
        es_especial = False
        porcentaje_masajista = masajista.salario.porcentaje if masajista and masajista.salario else 0

        # Manager
        manager = session.query(Manager).filter_by(id=manager_id).first()
        if not manager:
            return "Error: Manager no encontrado."

        # Domicilio
        domicilio = session.query(Domicilio).filter_by(id=domicilio_id).first()
        if not domicilio:
            return "Error: Domicilio no encontrado."

        # Cálculo de salarios y comisiones
        resultado = calcular_salarios(
            precio_servicio=precio_servicio,
            porcentaje_manager=manager.porcentaje,
            porcentaje_masajista=porcentaje_masajista,
            tiempo_minutos=tiempo_minutos,
            precio_domicilio=precio_domicilio,
            tipo_servicio=tipo_servicio,
            nombre_masajista=nombre_masajista,
            nombre_manager=manager.nombre
        )

        # Registrar el servicio
        nuevo = Masaje(
            fecha=fecha,
            hora=hora,
            tipo_servicio=tipo_servicio,
            tiempo_id=tiempo.id if tiempo else None,
            facial_id=facial.id if facial else None,
            masajista_id=masajista.id if masajista else None,
            nombre_masajista_especial=None,  # Si implementas especiales, ajusta aquí
            manager_id=manager.id,
            domicilio_id=domicilio.id,
            precio_domicilio=precio_domicilio
        )
        session.add(nuevo)
        session.commit()

        # Mensaje de desglose
        mensaje = (
            f"Servicio registrado exitosamente.\n"
            f"Fecha: {fecha} {hora}\n"
            f"Tipo: {tipo_servicio.capitalize()} de {tiempo_minutos} minutos\n"
            f"Precio servicio: ${precio_servicio}\n"
            f"Masajista: {nombre_masajista} ({porcentaje_masajista*100:.0f}%)\n"
            f"Manager: {manager.nombre} ({manager.porcentaje*100:.0f}%)\n"
            f"Domicilio: {domicilio.descripcion} (${precio_domicilio})\n"
            f"\n--- Desglose de pagos ---\n"
            f"Comisión manager: ${resultado['comision_manager']}\n"
            f"Comisión masajista: ${resultado['comision_masajista']}\n"
            f"Salario geder: ${resultado['salario_geder']}\n"
            f"Salario casa: ${resultado['salario_casa']}\n"
        )
        return mensaje

    except Exception as e:
        session.rollback()
        return f"Error: {e}"
    
def agregar_domicilio_gui(descripcion, precio):
    try:
        nuevo = Domicilio(descripcion=descripcion, precio=precio)
        session.add(nuevo)
        session.commit()
        return f"Domicilio '{descripcion}' agregado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"
    
    
def agregar_facial_gui(nombre, minutos, precio):
    try:
        nuevo = Facial(nombre=nombre, minutos=minutos, precio=precio)
        session.add(nuevo)
        session.commit()
        return f"Facial '{nombre}' agregado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"
    
def agregar_precio_masaje_gui(tiempo_id, precio):
    try:
        tiempo = session.query(TiempoMasaje).filter_by(id=tiempo_id).first()
        if not tiempo:
            return "Error: Tiempo de masaje no encontrado."
        nuevo = PrecioMasaje(tiempo_id=tiempo_id, precio=precio)
        session.add(nuevo)
        session.commit()
        return f"Precio de masaje para {tiempo.minutos} minutos agregado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"
    
def agregar_masajista_gui(nombre, salario_id):
    try:
        salario = session.query(Salario).filter_by(id=salario_id).first()
        if not salario:
            return "Error: Salario no encontrado."
        nuevo = Masajista(nombre=nombre, salario=salario)
        session.add(nuevo)
        session.commit()
        return f"Masajista '{nombre}' agregado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"

def agregar_tiempo_masaje_gui(minutos):
    try:
        nuevo = TiempoMasaje(minutos=minutos)
        session.add(nuevo)
        session.commit()
        return f"Tiempo de masaje de {minutos} minutos agregado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"

def agregar_manager_gui(nombre, porcentaje):
    try:
        nuevo = Manager(nombre=nombre, porcentaje=porcentaje)
        session.add(nuevo)
        session.commit()
        return f"Manager '{nombre}' agregado correctamente."
    except Exception as e:
        session.rollback()
        return f"Error: {e}"
        
# Funciones para manejar masajistas especiales (CRUD)
def agregar_masajista_especial():
    try:
        nombre = input("Nombre del masajista especial a agregar: ").strip()
        if session.query(MasajistaEspecial).filter(MasajistaEspecial.nombre.ilike(nombre)).first():
            print("Este masajista especial ya existe.")
            return
        nuevo = MasajistaEspecial(nombre=nombre)
        session.add(nuevo)
        session.commit()
        print(f"Masajista especial '{nombre}' agregado.")
    except Exception as e:
        session.rollback()
        print(f"Error al agregar masajista especial: {e}")

def editar_masajista_especial():
    masajes_esp = session.query(MasajistaEspecial).all()
    if not masajes_esp:
        print("No hay masajistas especiales registrados.")
        return
    print("Masajistas especiales:")
    for m in masajes_esp:
        print(f"{m.id}: {m.nombre}")
    try:
        id_me = int(input("ID del masajista especial a editar: "))
        me = session.query(MasajistaEspecial).filter_by(id=id_me).first()
        if not me:
            print("No encontrado.")
            return
        nuevo_nombre = input(f"Nombre actual: {me.nombre}. Nuevo nombre: ").strip()
        if nuevo_nombre:
            me.nombre = nuevo_nombre
            session.commit()
            print("Masajista especial actualizado.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

def eliminar_masajista_especial():
    masajes_esp = session.query(MasajistaEspecial).all()
    if not masajes_esp:
        print("No hay masajistas especiales registrados.")
        return
    print("Masajistas especiales:")
    for m in masajes_esp:
        print(f"{m.id}: {m.nombre}")
    try:
        id_me = int(input("ID del masajista especial a eliminar: "))
        me = session.query(MasajistaEspecial).filter_by(id=id_me).first()
        if not me:
            print("No encontrado.")
            return
        # Opcional: verificar si hay servicios con ese masajista especial (si deseas)
        # Simplemente eliminar
        session.delete(me)
        session.commit()
        print("Masajista especial eliminado.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def listar_masajistas_especiales():
    masajes_esp = session.query(MasajistaEspecial).all()
    if not masajes_esp:
        print("No hay masajistas especiales registrados.")
        return
    print("Masajistas especiales:")
    for m in masajes_esp:
        print(f"{m.id}: {m.nombre}")

# Función para mover un registro a la papelera
def mover_a_papelera(tabla_origen, registro):
    try:
        datos = f"{registro.__class__.__name__} ID: {registro.id}"
        if hasattr(registro, 'nombre'):
            datos += f" - Nombre: {registro.nombre}"
        elif hasattr(registro, 'minutos'):
            datos += f" - Minutos: {registro.minutos}"
        elif hasattr(registro, 'porcentaje'):
            datos += f" - Porcentaje: {registro.porcentaje}"

        datos_dict = {}
        for c in registro.__table__.columns:
            valor = getattr(registro, c.name)
            if isinstance(valor, (datetime, date, time)):
                valor = valor.isoformat()
            datos_dict[c.name] = valor

        datos_completos = json.dumps(datos_dict)

        print(f"[DEBUG] Guardando datos_completos en papelera (tabla {tabla_origen}):")
        print(datos_completos)

        papelera = Papelera(
            tabla_origen=tabla_origen,
            datos=datos,
            fecha_eliminacion=datetime.now(),
            datos_completos=datos_completos
        )
        session.add(papelera)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        print(f"Error al mover a papelera: {e}")
        return False

# Funciones para editar registros

def editar_salario():
    salarios = session.query(Salario).all()
    if not salarios:
        print("No hay salarios registrados.")
        return
    
    print("Salarios disponibles:")
    for s in salarios:
        print(f"{s.id}: {s.porcentaje*100}%")
    
    try:
        id_salario = int(input("ID del salario a editar: "))
        salario = session.query(Salario).filter_by(id=id_salario).first()
        if not salario:
            print("Salario no encontrado.")
            return
        
        nuevo_porcentaje = float(input(f"Porcentaje actual: {salario.porcentaje*100}%. Nuevo porcentaje (ej. 40 para 40%): ")) / 100
        salario.porcentaje = nuevo_porcentaje
        session.commit()
        print("Salario actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

def editar_masajista():
    masajistas = session.query(Masajista).all()
    if not masajistas:
        print("No hay masajistas registrados.")
        return
    
    print("Masajistas disponibles:")
    for m in masajistas:
        print(f"{m.id}: {m.nombre} - {m.salario.porcentaje*100}%")
    
    try:
        id_masajista = int(input("ID del masajista a editar: "))
        masajista = session.query(Masajista).filter_by(id=id_masajista).first()
        if not masajista:
            print("Masajista no encontrado.")
            return
        
        nuevo_nombre = input(f"Nombre actual: {masajista.nombre}. Nuevo nombre (dejar vacío para no cambiar): ").strip()
        if nuevo_nombre:
            masajista.nombre = nuevo_nombre
        
        salarios = session.query(Salario).all()
        print("Salarios disponibles:")
        for s in salarios:
            print(f"{s.id}: {s.porcentaje*100}%")
        
        nuevo_salario = input(f"Salario actual ID: {masajista.salario_id}. Nuevo ID (dejar vacío para no cambiar): ").strip()
        if nuevo_salario:
            salario = session.query(Salario).filter_by(id=int(nuevo_salario)).first()
            if salario:
                masajista.salario = salario
        
        session.commit()
        print("Masajista actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

def editar_manager():
    managers = session.query(Manager).all()
    if not managers:
        print("No hay managers registrados.")
        return
    
    print("Managers disponibles:")
    for m in managers:
        print(f"{m.id}: {m.nombre} - {m.porcentaje*100}%")
    
    try:
        id_manager = int(input("ID del manager a editar: "))
        manager = session.query(Manager).filter_by(id=id_manager).first()
        if not manager:
            print("Manager no encontrado.")
            return
        
        nuevo_nombre = input(f"Nombre actual: {manager.nombre}. Nuevo nombre (dejar vacío para no cambiar): ").strip()
        if nuevo_nombre:
            manager.nombre = nuevo_nombre
        
        nuevo_porcentaje = input(f"Porcentaje actual: {manager.porcentaje*100}%. Nuevo porcentaje (dejar vacío para no cambiar): ").strip()
        if nuevo_porcentaje:
            manager.porcentaje = float(nuevo_porcentaje) / 100
        
        session.commit()
        print("Manager actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

def editar_tiempo_masaje():
    tiempos = session.query(TiempoMasaje).all()
    if not tiempos:
        print("No hay tiempos de masaje registrados.")
        return
    
    print("Tiempos disponibles:")
    for t in tiempos:
        print(f"{t.id}: {t.minutos} min")
    
    try:
        id_tiempo = int(input("ID del tiempo a editar: "))
        tiempo = session.query(TiempoMasaje).filter_by(id=id_tiempo).first()
        if not tiempo:
            print("Tiempo no encontrado.")
            return
        
        nuevo_minutos = input(f"Minutos actuales: {tiempo.minutos}. Nuevos minutos (dejar vacío para no cambiar): ").strip()
        if nuevo_minutos:
            tiempo.minutos = int(nuevo_minutos)
        
        session.commit()
        print("Tiempo de masaje actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

def editar_precio_masaje():
    precios = session.query(PrecioMasaje).all()
    if not precios:
        print("No hay precios de masaje registrados.")
        return
    
    print("Precios disponibles:")
    for p in precios:
        print(f"{p.id}: {p.tiempo.minutos} min - ${p.precio}")
    
    try:
        id_precio = int(input("ID del precio a editar: "))
        precio = session.query(PrecioMasaje).filter_by(id=id_precio).first()
        if not precio:
            print("Precio no encontrado.")
            return
        
        nuevo_precio = input(f"Precio actual: ${precio.precio}. Nuevo precio (dejar vacío para no cambiar): ").strip()
        if nuevo_precio:
            precio.precio = float(nuevo_precio)
        
        session.commit()
        print("Precio de masaje actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

def editar_facial():
    faciales = session.query(Facial).all()
    if not faciales:
        print("No hay faciales registrados.")
        return
    
    print("Faciales disponibles:")
    for f in faciales:
        print(f"{f.id}: {f.minutos} min - ${f.precio}")
    
    try:
        id_facial = int(input("ID del facial a editar: "))
        facial = session.query(Facial).filter_by(id=id_facial).first()
        if not facial:
            print("Facial no encontrado.")
            return
        
        nuevo_minutos = input(f"Minutos actuales: {facial.minutos}. Nuevos minutos (dejar vacío para no cambiar): ").strip()
        if nuevo_minutos:
            facial.minutos = int(nuevo_minutos)
        
        nuevo_precio = input(f"Precio actual: ${facial.precio}. Nuevo precio (dejar vacío para no cambiar): ").strip()
        if nuevo_precio:
            facial.precio = float(nuevo_precio)
        
        session.commit()
        print("Facial actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")


def seleccionar_masajista():
    while True:
        tipo = input("¿El masajista es normal o especial? (N/E): ").strip().upper()
        if tipo == 'N':
            masajistas = session.query(Masajista).all()
            if not masajistas:
                print("No hay masajistas normales registrados.")
                continue
            print("Masajistas normales:")
            for m in masajistas:
                print(f"{m.id}: {m.nombre}")
            try:
                id_m = int(input("Ingrese el ID del masajista: ").strip())
            except ValueError:
                print("ID inválido.")
                continue
            masajista = session.query(Masajista).filter_by(id=id_m).first()
            if masajista:
                return masajista.nombre, False, masajista.salario.porcentaje if masajista.salario else 0
            else:
                print("Masajista no encontrado.")
        elif tipo == 'E':
            masajistas_esp = session.query(MasajistaEspecial).all()
            if not masajistas_esp:
                print("No hay masajistas especiales registrados.")
                continue
            print("Masajistas especiales:")
            for m in masajistas_esp:
                print(f"{m.id}: {m.nombre}")
            try:
                id_me = int(input("Ingrese el ID del masajista especial: ").strip())
            except ValueError:
                print("ID inválido.")
                continue
            masajista_esp = session.query(MasajistaEspecial).filter_by(id=id_me).first()
            if masajista_esp:
                return masajista_esp.nombre, True, 0
            else:
                print("Masajista especial no encontrado.")
        else:
            print("Opción inválida. Ingrese 'N' o 'E'.")



def editar_domicilio():
    domicilios = session.query(Domicilio).all()
    if not domicilios:
        print("No hay domicilios registrados.")
        return
    
    print("Domicilios disponibles:")
    for d in domicilios:
        print(f"{d.id}: {d.descripcion} - ${d.precio}")
    
    try:
        id_domicilio = int(input("ID del domicilio a editar: "))
        domicilio = session.query(Domicilio).filter_by(id=id_domicilio).first()
        if not domicilio:
            print("Domicilio no encontrado.")
            return
        
        nueva_descripcion = input(f"Descripción actual: {domicilio.descripcion}. Nueva descripción (dejar vacío para no cambiar): ").strip()
        if nueva_descripcion:
            domicilio.descripcion = nueva_descripcion
        
        nuevo_precio = input(f"Precio actual: ${domicilio.precio}. Nuevo precio (dejar vacío para no cambiar): ").strip()
        if nuevo_precio:
            domicilio.precio = float(nuevo_precio)
        
        session.commit()
        print("Domicilio actualizado correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al editar: {e}")

# Funciones para eliminar registros (mover a papelera)
def eliminar_salario():
    salarios = session.query(Salario).all()
    if not salarios:
        print("No hay salarios registrados.")
        return
    
    print("Salarios disponibles:")
    for s in salarios:
        print(f"{s.id}: {s.porcentaje*100}%")
    
    try:
        id_salario = int(input("ID del salario a eliminar: "))
        salario = session.query(Salario).filter_by(id=id_salario).first()
        if not salario:
            print("Salario no encontrado.")
            return
        
        # Verificar si hay masajistas usando este salario
        masajistas = session.query(Masajista).filter_by(salario_id=id_salario).count()
        if masajistas > 0:
            print(f"No se puede eliminar: {masajistas} masajista(s) usan este salario.")
            return
        
        if mover_a_papelera('salarios', salario):
            session.delete(salario)
            session.commit()
            print("Salario movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def eliminar_masajista():
    masajistas = session.query(Masajista).all()
    if not masajistas:
        print("No hay masajistas registrados.")
        return
    
    print("Masajistas disponibles:")
    for m in masajistas:
        print(f"{m.id}: {m.nombre} - {m.salario.porcentaje*100}%")
    
    try:
        id_masajista = int(input("ID del masajista a eliminar: "))
        masajista = session.query(Masajista).filter_by(id=id_masajista).first()
        if not masajista:
            print("Masajista no encontrado.")
            return
        
        # Verificar si hay servicios asociados a este masajista
        servicios = session.query(Masaje).filter_by(masajista_id=id_masajista).count()
        if servicios > 0:
            print(f"No se puede eliminar: {servicios} servicio(s) están asociados a este masajista.")
            return
        
        if mover_a_papelera('masajistas', masajista):
            session.delete(masajista)
            session.commit()
            print("Masajista movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def eliminar_manager():
    managers = session.query(Manager).all()
    if not managers:
        print("No hay managers registrados.")
        return
    
    print("Managers disponibles:")
    for m in managers:
        print(f"{m.id}: {m.nombre} - {m.porcentaje*100}%")
    
    try:
        id_manager = int(input("ID del manager a eliminar: "))
        manager = session.query(Manager).filter_by(id=id_manager).first()
        if not manager:
            print("Manager no encontrado.")
            return
        
        # Verificar si hay servicios asociados a este manager
        servicios = session.query(Masaje).filter_by(manager_id=id_manager).count()
        if servicios > 0:
            print(f"No se puede eliminar: {servicios} servicio(s) están asociados a este manager.")
            return
        
        if mover_a_papelera('managers', manager):
            session.delete(manager)
            session.commit()
            print("Manager movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def eliminar_tiempo_masaje():
    tiempos = session.query(TiempoMasaje).all()
    if not tiempos:
        print("No hay tiempos de masaje registrados.")
        return
    
    print("Tiempos disponibles:")
    for t in tiempos:
        print(f"{t.id}: {t.minutos} min")
    
    try:
        id_tiempo = int(input("ID del tiempo a eliminar: "))
        tiempo = session.query(TiempoMasaje).filter_by(id=id_tiempo).first()
        if not tiempo:
            print("Tiempo no encontrado.")
            return
        
        # Verificar si hay precios o servicios asociados a este tiempo
        precios = session.query(PrecioMasaje).filter_by(tiempo_id=id_tiempo).count()
        servicios = session.query(Masaje).filter_by(tiempo_id=id_tiempo).count()
        
        if precios > 0 or servicios > 0:
            print(f"No se puede eliminar: {precios} precio(s) y {servicios} servicio(s) están asociados a este tiempo.")
            return
        
        if mover_a_papelera('tiempo_masajes', tiempo):
            session.delete(tiempo)
            session.commit()
            print("Tiempo de masaje movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def eliminar_precio_masaje():
    precios = session.query(PrecioMasaje).all()
    if not precios:
        print("No hay precios de masaje registrados.")
        return
    
    print("Precios disponibles:")
    for p in precios:
        print(f"{p.id}: {p.tiempo.minutos} min - ${p.precio}")
    
    try:
        id_precio = int(input("ID del precio a eliminar: "))
        precio = session.query(PrecioMasaje).filter_by(id=id_precio).first()
        if not precio:
            print("Precio no encontrado.")
            return
        
        # Verificar si hay servicios asociados a este precio (a través del tiempo)
        servicios = session.query(Masaje).filter_by(tiempo_id=precio.tiempo_id).count()
        if servicios > 0:
            print(f"No se puede eliminar: {servicios} servicio(s) están asociados a este precio.")
            return
        
        if mover_a_papelera('precio_masajes', precio):
            session.delete(precio)
            session.commit()
            print("Precio de masaje movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def eliminar_facial():
    faciales = session.query(Facial).all()
    if not faciales:
        print("No hay faciales registrados.")
        return
    
    print("Faciales disponibles:")
    for f in faciales:
        print(f"{f.id}: {f.minutos} min - ${f.precio}")
    
    try:
        id_facial = int(input("ID del facial a eliminar: "))
        facial = session.query(Facial).filter_by(id=id_facial).first()
        if not facial:
            print("Facial no encontrado.")
            return
        
        # Verificar si hay servicios asociados a este facial
        servicios = session.query(Masaje).filter_by(facial_id=id_facial).count()
        if servicios > 0:
            print(f"No se puede eliminar: {servicios} servicio(s) están asociados a este facial.")
            return
        
        if mover_a_papelera('faciales', facial):
            session.delete(facial)
            session.commit()
            print("Facial movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

def eliminar_domicilio():
    domicilios = session.query(Domicilio).all()
    if not domicilios:
        print("No hay domicilios registrados.")
        return
    
    print("Domicilios disponibles:")
    for d in domicilios:
        print(f"{d.id}: {d.descripcion} - ${d.precio}")
    
    try:
        id_domicilio = int(input("ID del domicilio a eliminar: "))
        domicilio = session.query(Domicilio).filter_by(id=id_domicilio).first()
        if not domicilio:
            print("Domicilio no encontrado.")
            return
        
        # Verificar si hay servicios asociados a este domicilio
        servicios = session.query(Masaje).filter_by(domicilio_id=id_domicilio).count()
        if servicios > 0:
            print(f"No se puede eliminar: {servicios} servicio(s) están asociados a este domicilio.")
            return
        
        if mover_a_papelera('domicilios', domicilio):
            session.delete(domicilio)
            session.commit()
            print("Domicilio movido a la papelera correctamente.")
    except ValueError:
        print("Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error al eliminar: {e}")

# Función para validar fecha
def validar_fecha(fecha_str):
    try:
        return datetime.strptime(fecha_str, "%Y-%m-%d").date()
    except ValueError:
        print("Formato de fecha inválido. Use YYYY-MM-DD.")
        return None

# Función para validar hora
def validar_hora(hora_str):
    try:
        return datetime.strptime(hora_str, "%H:%M").time()
    except ValueError:
        print("Formato de hora inválido. Use HH:MM.")
        return None

# Función para agregar datos básicos a cada tabla
def agregar_salario():
    try:
        porcentaje = float(input("Ingrese porcentaje de salario (ejemplo 40 para 40%): ")) / 100
        nuevo = Salario(porcentaje=porcentaje)
        session.add(nuevo)
        session.commit()
        print(f"Salario agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

def agregar_salario_gui(porcentaje):
    try:
        nuevo = Salario(porcentaje=porcentaje)
        session.add(nuevo)
        session.commit()
        return f"Salario agregado con id {nuevo.id}"
    except Exception as e:
        session.rollback()
        return f"Error: {e}"
    
def agregar_masajista():
    try:
        nombre = input("Nombre del masajista: ").strip()
        print("Seleccione porcentaje de salario para este masajista:")
        salarios = session.query(Salario).all()
        if not salarios:
            print("No hay salarios registrados. Debe crear uno primero.")
            return
        
        for s in salarios:
            print(f"{s.id}: {s.porcentaje*100}%")
        id_salario = int(input("Id del salario: "))
        salario = session.query(Salario).filter_by(id=id_salario).first()
        if not salario:
            print("Salario no encontrado.")
            return
        
        nuevo = Masajista(nombre=nombre, salario=salario)
        session.add(nuevo)
        session.commit()
        print(f"Masajista {nombre} agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

def agregar_manager():
    try:
        nombre = input("Nombre del manager: ").strip()
        porcentaje = float(input("Porcentaje manager (ejemplo 20 para 20%): ")) / 100
        nuevo = Manager(nombre=nombre, porcentaje=porcentaje)
        session.add(nuevo)
        session.commit()
        print(f"Manager {nombre} agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

def agregar_tiempo_masaje():
    try:
        minutos = int(input("Ingrese tiempo en minutos (ejemplo 30, 45, 60, 90): "))
        nuevo = TiempoMasaje(minutos=minutos)
        session.add(nuevo)
        session.commit()
        print(f"Tiempo de masaje {minutos} min agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

def agregar_precio_masaje():
    try:
        tiempos = session.query(TiempoMasaje).all()
        if not tiempos:
            print("No hay tiempos de masaje registrados. Debe crear uno primero.")
            return
        
        print("Tiempos disponibles:")
        for t in tiempos:
            print(f"{t.id}: {t.minutos} min")
        id_tiempo = int(input("Seleccione id de tiempo para asignar precio: "))
        tiempo = session.query(TiempoMasaje).filter_by(id=id_tiempo).first()
        if not tiempo:
            print("Tiempo no encontrado.")
            return
        
        precio = float(input(f"Ingrese precio para masaje de {tiempo.minutos} minutos: "))
        nuevo = PrecioMasaje(tiempo=tiempo, precio=precio)
        session.add(nuevo)
        session.commit()
        print(f"Precio agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

def agregar_facial():
    try:
        minutos = int(input("Ingrese tiempo en minutos para facial (ejemplo 30, 60): "))
        precio = float(input("Ingrese precio para facial: "))
        nuevo = Facial(minutos=minutos, precio=precio)
        session.add(nuevo)
        session.commit()
        print(f"Facial {minutos} min agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

def agregar_domicilio():
    try:
        descripcion = input("Descripción del domicilio (ejemplo: Normal, Especial): ").strip()
        precio = float(input("Precio del domicilio: "))
        nuevo = Domicilio(descripcion=descripcion, precio=precio)
        session.add(nuevo)
        session.commit()
        print(f"Domicilio agregado con id {nuevo.id}")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

# Función para registrar un nuevo servicio (masaje o facial) con validación de fecha/hora
def registrar_servicio():
    try:
        print("\nTipo de servicio:")
        print("1. Masaje")
        print("2. Facial")
        tipo_opcion = input("Seleccione opción (1-2): ").strip()

        if tipo_opcion == '1':
            tipo = 'masaje'
        elif tipo_opcion == '2':
            tipo = 'facial'
        else:
            print("Opción inválida.")
            return

        while True:
            fecha_str = input("Fecha del servicio (YYYY-MM-DD): ").strip()
            fecha = validar_fecha(fecha_str)
            if fecha:
                break

        while True:
            hora_str = input("Hora del servicio (HH:MM): ").strip()
            hora = validar_hora(hora_str)
            if hora:
                break

        if tipo == 'masaje':
            tiempos = session.query(TiempoMasaje).all()
            if not tiempos:
                print("No hay tiempos de masaje registrados.")
                return

            print("\nTiempos disponibles:")
            for t in tiempos:
                print(f"{t.id}: {t.minutos} min")

            try:
                id_tiempo = int(input("Seleccione id de tiempo: "))
            except ValueError:
                print("ID inválido.")
                return
            tiempo = session.query(TiempoMasaje).filter_by(id=id_tiempo).first()
            if not tiempo:
                print("Tiempo no encontrado")
                return

            precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=tiempo.id).first()
            if not precio_obj:
                print("Precio para este tiempo no encontrado")
                return

            precio_servicio = precio_obj.precio
            tiempo_minutos = tiempo.minutos
        else:
            faciales = session.query(Facial).all()
            if not faciales:
                print("No hay faciales registrados.")
                return

            print("\nFaciales disponibles:")
            for f in faciales:
                print(f"{f.id}: {f.minutos} min - ${f.precio}")

            try:
                id_facial = int(input("Seleccione id de facial: "))
            except ValueError:
                print("ID inválido.")
                return
            facial = session.query(Facial).filter_by(id=id_facial).first()
            if not facial:
                print("Facial no encontrado")
                return

            precio_servicio = facial.precio
            tiempo_minutos = facial.minutos

        nombre_masajista, es_especial, porcentaje_masajista = seleccionar_masajista()
        if not nombre_masajista:
            print("No se seleccionó un masajista válido.")
            return

        if es_especial:
            masajista_obj = None
        else:
            masajista_obj = session.query(Masajista).filter_by(nombre=nombre_masajista).first()
            if not masajista_obj:
                print("Masajista no encontrado en la base de datos.")
                return

        managers = session.query(Manager).all()
        if not managers:
            print("No hay managers registrados.")
            return

        print("\nManagers disponibles:")
        for mg in managers:
            print(f"{mg.id}: {mg.nombre} - {mg.porcentaje*100}%")

        try:
            id_manager = int(input("Seleccione id de manager: "))
        except ValueError:
            print("ID inválido.")
            return
        manager = session.query(Manager).filter_by(id=id_manager).first()
        if not manager:
            print("Manager no encontrado")
            return

        domicilios = session.query(Domicilio).all()
        if not domicilios:
            print("No hay domicilios registrados.")
            return

        print("\nDomicilios disponibles:")
        for d in domicilios:
            print(f"{d.id}: {d.descripcion} - ${d.precio}")

        try:
            id_domicilio = int(input("Seleccione id de domicilio: "))
        except ValueError:
            print("ID inválido.")
            return
        domicilio = session.query(Domicilio).filter_by(id=id_domicilio).first()
        if not domicilio:
            print("Domicilio no encontrado")
            return

        precio_domicilio_input = input(f"\nIngrese precio cobrado por domicilio (valor default es {domicilio.precio}): ").strip()
        precio_domicilio = float(precio_domicilio_input) if precio_domicilio_input else domicilio.precio

        resultado = calcular_salarios(
            precio_servicio=precio_servicio,
            porcentaje_manager=manager.porcentaje,
            porcentaje_masajista=porcentaje_masajista,
            tiempo_minutos=tiempo_minutos,
            precio_domicilio=precio_domicilio,
            tipo_servicio=tipo,
            nombre_masajista=nombre_masajista,
            nombre_manager=manager.nombre
        )

        nuevo = Masaje(
            fecha=fecha,
            hora=hora,
            tipo_servicio=tipo,
            tiempo_id=tiempo.id if tipo == 'masaje' else None,
            facial_id=facial.id if tipo == 'facial' else None,
            masajista_id=masajista_obj.id if masajista_obj else None,
            nombre_masajista_especial=nombre_masajista if es_especial else None,
            manager_id=manager.id,
            domicilio_id=domicilio.id,
            precio_domicilio=precio_domicilio
        )
        session.add(nuevo)
        session.commit()

        print("\n--- Servicio registrado exitosamente ---")
        print(f"Fecha: {fecha} {hora}")
        print(f"Tipo: {tipo.capitalize()} de {tiempo_minutos} minutos")
        print(f"Precio servicio: ${precio_servicio}")
        if es_especial:
            print(f"Masajista especial: {nombre_masajista} (sin porcentaje)")
        else:
            print(f"Masajista: {masajista_obj.nombre} ({masajista_obj.salario.porcentaje * 100}%)")
        print(f"Manager: {manager.nombre} ({manager.porcentaje * 100}%)")
        print(f"Domicilio: {domicilio.descripcion} (${precio_domicilio})")
        print("\n--- Desglose de pagos ---")
        print(f"Comisión manager: ${resultado['comision_manager']}")
        print(f"Comisión masajista: ${resultado['comision_masajista']}")
        print(f"Salario geder: ${resultado['salario_geder']}")
        print(f"Salario casa: ${resultado['salario_casa']}\n")

    except ValueError:
        session.rollback()
        print("Error: Entrada inválida.")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")

# Función para mostrar el historial de servicios registrados
def mostrar_historial_str():
    masajes = session.query(Masaje).order_by(Masaje.fecha.desc(), Masaje.hora.desc()).all()
    if not masajes:
        return "No hay registros."

    lines = []
    lines.append("--- Historial de Servicios Detallado ---")
    for m in masajes:
        fecha = m.fecha.strftime("%Y-%m-%d")
        hora = m.hora.strftime("%H:%M")
        tipo = m.tipo_servicio
        manager = m.manager.nombre if m.manager else "Desconocido"
        porcentaje_manager = m.manager.porcentaje if m.manager else 0
        domicilio = m.domicilio.descripcion if m.domicilio else "Desconocido"
        precio_domicilio = m.precio_domicilio if m.precio_domicilio else 0

        if tipo == 'masaje':
            tiempo = m.tiempo.minutos if m.tiempo else "N/A"
            precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=m.tiempo_id).first()
            precio_servicio = precio_obj.precio if precio_obj else 0
        else:
            tiempo = m.facial.minutos if m.facial else "N/A"
            precio_servicio = m.facial.precio if m.facial else 0

        if m.masajista_id:
            masajista = m.masajista
            masajista_nombre = masajista.nombre
            porcentaje_masajista = masajista.salario.porcentaje if masajista.salario else 0
        elif m.nombre_masajista_especial:
            masajista_nombre = m.nombre_masajista_especial + " (Especial)"
            porcentaje_masajista = 0
        else:
            masajista_nombre = "Desconocido"
            porcentaje_masajista = 0

        # Calcula desglose de pagos usando tu función
        resultado = calcular_salarios(
            precio_servicio=precio_servicio,
            porcentaje_manager=porcentaje_manager,
            porcentaje_masajista=porcentaje_masajista,
            tiempo_minutos=tiempo if tiempo != "N/A" else 0,
            precio_domicilio=precio_domicilio,
            tipo_servicio=tipo,
            nombre_masajista=masajista_nombre,
            nombre_manager=manager
        )

        lines.append(
            f"Fecha: {fecha} {hora}\n"
            f"Tipo: {tipo.capitalize()} de {tiempo} minutos\n"
            f"Precio servicio: ${precio_servicio}\n"
            f"Masajista: {masajista_nombre} ({porcentaje_masajista*100:.0f}%)\n"
            f"Manager: {manager} ({porcentaje_manager*100:.0f}%)\n"
            f"Domicilio: {domicilio} (${precio_domicilio})\n"
            f"--- Desglose de pagos ---\n"
            f"Comisión manager: ${resultado['comision_manager']}\n"
            f"Comisión masajista: ${resultado['comision_masajista']}\n"
            f"Salario geder: ${resultado['salario_geder']}\n"
            f"Salario casa: ${resultado['salario_casa']}\n"
            f"{'-'*40}"
        )

    return "\n".join(lines)

# Función para calcular y mostrar ganancias acumuladas por masajista
def ganancias_por_masajista():
    masajistas = session.query(Masajista).all()
    if not masajistas:
        print("No hay masajistas registrados.")
        return

    print("\n--- Ganancias por Masajista ---")
    for m in masajistas:
        total = 0
        registros = session.query(Masaje).filter_by(masajista_id=m.id).all()

        for r in registros:
            if r.tipo_servicio == 'masaje':
                precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=r.tiempo_id).first()
                precio_servicio = precio_obj.precio if precio_obj else 0
            else:
                precio_servicio = r.facial.precio if r.facial else 0

            resultado = calcular_salarios(
                precio_servicio=precio_servicio,
                porcentaje_manager=r.manager.porcentaje if r.manager else 0,
                porcentaje_masajista=m.salario.porcentaje if m.salario else 0,
                tiempo_minutos=r.tiempo.minutos if r.tiempo else (r.facial.minutos if r.facial else 0),
                precio_domicilio=r.precio_domicilio,
                tipo_servicio=r.tipo_servicio,
                nombre_masajista=m.nombre,
                nombre_manager=r.manager.nombre if r.manager else ""
            )
            total += resultado['comision_masajista']

        print(f"{m.nombre}: ${round(total, 2)}")

# Función para calcular y mostrar ganancias acumuladas por manager
def ganancias_por_manager():
    managers = session.query(Manager).all()
    if not managers:
        print("No hay managers registrados.")
        return

    print("\n--- Ganancias por Manager ---")
    for mg in managers:
        total = 0
        registros = session.query(Masaje).filter_by(manager_id=mg.id).all()

        for r in registros:
            if r.tipo_servicio == 'masaje':
                precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=r.tiempo_id).first()
                precio_servicio = precio_obj.precio if precio_obj else 0
            else:
                precio_servicio = r.facial.precio if r.facial else 0

            porcentaje_masajista = 0
            if r.masajista:
                porcentaje_masajista = r.masajista.salario.porcentaje if r.masajista.salario else 0
            # Si es especial, porcentaje_masajista queda 0

            resultado = calcular_salarios(
                precio_servicio=precio_servicio,
                porcentaje_manager=mg.porcentaje,
                porcentaje_masajista=porcentaje_masajista,
                tiempo_minutos=r.tiempo.minutos if r.tiempo else (r.facial.minutos if r.facial else 0),
                precio_domicilio=r.precio_domicilio,
                tipo_servicio=r.tipo_servicio,
                nombre_masajista=r.masajista.nombre if r.masajista else (r.nombre_masajista_especial or ""),
                nombre_manager=mg.nombre
            )
            total += resultado['comision_manager']

        print(f"{mg.nombre}: ${round(total, 2)}")
