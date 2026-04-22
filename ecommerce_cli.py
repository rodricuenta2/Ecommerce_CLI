
class EcommerceError(Exception):
    """Clase base para excepciones del sistema."""
    pass

class ProductoNoEncontradoError(EcommerceError):
    """Se lanza cuando un ID no existe en el catálogo."""
    pass

class CantidadInvalidaError(EcommerceError):
    """Se lanza cuando la cantidad es <= 0."""
    pass

import datetime

# --- MODELOS ---
class Producto:
    def __init__(self, id_prod, nombre, categoria, precio):
        self.id = id_prod
        self.nombre = nombre
        self.categoria = categoria
        self.precio = precio

    def __str__(self):
        return f"[{self.id}] {self.nombre} ({self.categoria}) - ${self.precio}"

class Catalogo:
    def __init__(self, archivo="catalogo.txt"):
        self.archivo = archivo
        self.productos = {}
        self.cargar_desde_archivo()

    def agregar(self, producto):
        self.productos[producto.id] = producto

    def eliminar(self, id_prod):
        if id_prod not in self.productos:
            raise ProductoNoEncontradoError(f"El ID {id_prod} no existe.")
        del self.productos[id_prod]

    def guardar_en_archivo(self):
        try:
            with open(self.archivo, "w") as f:
                for p in self.productos.values():
                    f.write(f"{p.id},{p.nombre},{p.categoria},{p.precio}\n")
        except IOError as e:
            print(f"Error al guardar catálogo: {e}")

    def cargar_desde_archivo(self):
        try:
            with open(self.archivo, "r") as f:
                for linea in f:
                    id_p, nom, cat, pre = linea.strip().split(",")
                    self.agregar(Producto(id_p, nom, cat, float(pre)))
        except FileNotFoundError:
            pass # Si no existe, inicia vacío

# --- USUARIOS (HERENCIA) ---
class Usuario:
    def __init__(self, nombre_usuario):
        self.nombre_usuario = nombre_usuario

class Admin(Usuario):
    def gestionar_catalogo(self, catalogo):
        # Aquí iría la lógica de interacción para el Admin
        pass

class Cliente(Usuario):
    def __init__(self, nombre_usuario):
        super().__init__(nombre_usuario)
        self.carrito = [] # Composición: Cliente tiene una lista de items

    def agregar_al_carrito(self, catalogo, id_prod, cantidad):
        if cantidad <= 0:
            raise CantidadInvalidaError("La cantidad debe ser mayor a 0.")
        if id_prod not in catalogo.productos:
            raise ProductoNoEncontradoError("Producto no disponible.")
        
        producto = catalogo.productos[id_prod]
        self.carrito.append({"producto": producto, "cantidad": cantidad})

# --- COORDINADOR (TIENDA) ---
class Tienda:
    def __init__(self):
        self.catalogo = Catalogo()
        self.ejecutando = True

    def menu_principal(self):
        print("\n--- BIENVENIDO AL ECOMMER-CE ---")
        rol = input("Identificarse como (1) ADMIN o (2) CLIENTE: ")
        if rol == "1":
            self.interfaz_admin()
        elif rol == "2":
            self.interfaz_cliente()

    def interfaz_admin(self):
        while True:
            print("\n--- MENÚ ADMIN ---")
            print("1. Listar productos\n2. Crear producto\n3. Eliminar producto\n4. Salir")
            op = input("Seleccione: ")
            
            try:
                if op == "1":
                    for p in self.catalogo.productos.values(): print(p)
                elif op == "2":
                    idx = input("ID: ")
                    nom = input("Nombre: ")
                    cat = input("Categoría: ")
                    pre = float(input("Precio: "))
                    self.catalogo.agregar(Producto(idx, nom, cat, pre))
                    self.catalogo.guardar_en_archivo()
                elif op == "4": break
            except ValueError:
                print("Error: El precio debe ser un número.")

    def interfaz_cliente(self):
        cliente = Cliente("Usuario Invitado")
        while True:
            print("\n--- MENÚ CLIENTE ---")
            print("1. Ver catálogo\n2. Agregar al carrito\n3. Ver carrito y comprar\n4. Salir")
            op = input("Seleccione: ")

            try:
                if op == "1":
                    for p in self.catalogo.productos.values(): print(p)
                elif op == "2":
                    id_p = input("ID del producto: ")
                    cant = int(input("Cantidad: "))
                    cliente.agregar_al_carrito(self.catalogo, id_p, cant)
                elif op == "3":
                    self.procesar_compra(cliente)
                elif op == "4": break
            except EcommerceError as e:
                print(f"Error: {e}")
            except Exception as e:
                print(f"Ocurrió un error inesperado: {e}")

    def procesar_compra(self, cliente):
        if not cliente.carrito:
            print("El carrito está vacío.")
            return

        total = 0
        print("\n--- RESUMEN DE COMPRA ---")
        for item in cliente.carrito:
            subtotal = item['producto'].precio * item['cantidad']
            total += subtotal
            print(f"{item['producto'].nombre} x{item['cantidad']} - ${subtotal}")
        
        print(f"TOTAL: ${total}")
        confirmar = input("¿Confirmar compra? (s/n): ")
        
        if confirmar.lower() == 's':
            with open("ordenes.txt", "a") as f:
                fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                f.write(f"Compra {fecha} - Total: ${total}\n")
            cliente.carrito = [] # Vaciar carrito
            print("¡Compra realizada con éxito!")

# --- INICIO ---
if __name__ == "__main__":
    app = Tienda()
    app.menu_principal()