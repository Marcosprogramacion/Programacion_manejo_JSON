import json
from typing import Any
from pathlib import Path


def validar_datos(datos: object) -> bool:
    """Comprueba la estructura que necesita el programa.

    Args:
        datos (object): Valor raíz obtenido al analizar el documento JSON.

    Returns:
        bool: `True` si contiene una lista de usuarios con los campos esperados.
    """
    if not isinstance(datos, dict):
        return False

    usuarios = datos.get("usuarios")
    if not isinstance(usuarios, list):
        return False

    for usuario in usuarios:
        if not isinstance(usuario, dict):
            return False
        if not {"id", "nombre", "edad"}.issubset(usuario):
            return False
        if type(usuario["id"]) is not int:
            return False
        if not isinstance(usuario["nombre"], str):
            return False
        if type(usuario["edad"]) is not int:
            return False

    return True


def cargar_json(nombre_fichero: str) -> dict[str, Any] | None:
    """Carga y valida el contenido de un fichero JSON de usuarios.

    Args:
        nombre_fichero (str): Ruta del fichero JSON que se va a leer.

    Returns:
        dict[str, Any] | None: Datos validados o `None` si no se pudieron cargar.
    """
    try:
        ruta = Path(__file__).resolve().parent.parent / "assets" / nombre_fichero
        with open(ruta, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        print(f"*ERROR* El archivo '{nombre_fichero}' no existe.")
        return None
    except json.JSONDecodeError:
        print("*ERROR* El archivo JSON tiene un formato incorrecto.")
        return None
    except UnicodeDecodeError:
        print("*ERROR* El archivo no está codificado como UTF-8.")
        return None
    except OSError as error:
        print(f"*ERROR* No se puede leer el archivo: {error}")
        return None

    if not validar_datos(datos):
        print("*ERROR* El JSON no tiene la estructura de usuarios esperada.")
        return None

    return datos


def guardar_json(nombre_fichero: str, datos: dict[str, Any]) -> bool:
    """Guarda los datos de usuarios como JSON legible.

    Args:
        nombre_fichero (str): Ruta del fichero de salida.
        datos (dict[str, Any]): Datos que se van a serializar.

    Returns:
        bool: `True` si se guardan los datos; `False` si ocurre un error.
    """
    try:
        contenido_json = json.dumps(
            datos,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as error:
        print(f"*ERROR* Hay datos que no se pueden serializar: {error}")
        return False

    try:
        ruta = Path(__file__).resolve().parent.parent / "assets" / nombre_fichero
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(contenido_json)
    except PermissionError:
        print(f"*ERROR* No tienes permisos para escribir en '{nombre_fichero}'.")
        return False
    except OSError as error:
        print(f"*ERROR* No se puede guardar el archivo: {error}")
        return False

    return True


def actualizar_usuario(
    datos: dict[str, Any],
    id_usuario: int,
    nueva_edad: int,
) -> bool:
    """Actualiza la edad de una persona usuaria identificada por su ID.

    Args:
        datos (dict[str, Any]): Estructura de datos que se va a modificar.
        id_usuario (int): Identificador del usuario que se buscará.
        nueva_edad (int): Nueva edad que se asignará.

    Returns:
        bool: `True` si se encontró y actualizó el usuario.
    """
    for usuario in datos["usuarios"]:
        if usuario["id"] == id_usuario:
            usuario["edad"] = nueva_edad
            return True

    return False


def insertar_usuario(
    datos: dict[str, Any],
    nuevo_usuario: dict[str, Any],
) -> bool:
    """Inserta un usuario si su identificador todavía no está utilizado.

    Args:
        datos (dict[str, Any]): Estructura de datos que se va a modificar.
        nuevo_usuario (dict[str, Any]): Usuario que se añadirá.

    Returns:
        bool: `True` si se añade; `False` si ya existe el identificador.
    """
    if any(
        usuario["id"] == nuevo_usuario["id"]
        for usuario in datos["usuarios"]
    ):
        return False

    datos["usuarios"].append(nuevo_usuario)
    return True


def eliminar_usuario(datos: dict[str, Any], id_usuario: int) -> bool:
    """Elimina el primer usuario que tenga el identificador indicado.

    Args:
        datos (dict[str, Any]): Estructura de datos que se va a modificar.
        id_usuario (int): Identificador del usuario que se eliminará.

    Returns:
        bool: `True` si se encontró y eliminó el usuario.
    """
    for indice, usuario in enumerate(datos["usuarios"]):
        if usuario["id"] == id_usuario:
            del datos["usuarios"][indice]
            return True

    return False

def mostrar_datos(datos: dict[str, Any]):
    """Muestra por consola el listado de usuarios contenido en "datos"."""
    usuarios = datos.get("usuarios", [])
    
    if not usuarios:
        print("No hay usuarios para mostrar.")
        return
    
    print("\n--- Listado de usuarios ---")
    for usuario in usuarios:
        print(
            f"ID: {usuario['id']} | "
            f"Nombre: {usuario['nombre']} | "
            f"Edad: {usuario['edad']}"
        )
    print("---------------------------\n")
    
def inicializar_datos(
    fichero_origen: str = "datos_usuarios_orig.json",
    fichero_destino: str = "datos_usuarios.json",
) -> bool:
    """Copia los datos desde el fichero original al fichero de trabajo.

    Args:
        fichero_origen (str): Nombre del fichero JSON base en `assets/`.
        fichero_destino (str): Nombre del fichero JSON destino en `assets/`.

    Returns:
        bool: "True" si se inicializó correctamente; "False" en caso contrario.
    """
    datos_iniciales = cargar_json(fichero_origen)
    if datos_iniciales is None:
        return False

    return guardar_json(fichero_destino, datos_iniciales)

def main() -> None:
    """Coordina las operaciones de gestión del fichero de usuarios."""
    fichero_origen = "datos_usuarios_orig.json"
    nombre_fichero = "datos_usuarios.json"
    datos = cargar_json(nombre_fichero)

    # Si el fichero falta o no es válido, no se continúa ni se sobrescribe.
    if datos is None:
        return
    
    if not inicializar_datos(fichero_origen, nombre_fichero):
        print("*ERROR* No se pudieron inicializar los datos.")
        return

    if actualizar_usuario(datos, id_usuario=1, nueva_edad=31):
        print("Usuario con ID 1 actualizado.")
    else:
        print("Usuario con ID 1 no encontrado.")

    nuevo_usuario = {"id": 3, "nombre": "Pedro", "edad": 40}
    if insertar_usuario(datos, nuevo_usuario):
        print(f"Usuario {nuevo_usuario['nombre']} añadido con éxito.")
    else:
        print(f"*ERROR* Ya existe un usuario con ID {nuevo_usuario['id']}.")

    if eliminar_usuario(datos, id_usuario=2):
        print("Usuario con ID 2 eliminado.")
    else:
        print("Usuario con ID 2 no encontrado.")

    if guardar_json(nombre_fichero, datos):
        print("Operaciones completadas. Archivo actualizado.")
    
    mostrar_datos(datos)
    
    
if __name__ == "__main__":
    main()