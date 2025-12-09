import flet as ft
from urllib.parse import urlparse, parse_qs
import random
import os
import sqlite3
import hashlib
from datetime import datetime
from guardar_venta import guardar_venta_desde_carrito

DB_NAME = "sport.db"

def validar_login(username, password):
    """Valida el usuario y contraseña contra la base de datos."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Aplicamos el mismo hash que cuando guardamos la contraseña
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    cursor.execute(
        "SELECT * FROM usuarios WHERE username = ? AND password = ?",
        (username, hashed_password)
    )

    usuario = cursor.fetchone()
    conn.close()

    if usuario:
        return True, usuario  # login correcto
    else:
        return False, None    # login incorrecto


# --- Datos de ejemplo para la aplicación ---
# Diccionario global que almacena el carrito: { "Nombre - Talle": cantidad }
carrito_data = {} 

# Función para obtener el recuento total de ítems en el carrito (necesario para el contador)
def get_cart_item_count():
    """Calcula el número total de productos (contando la cantidad de cada uno) en el carrito."""
    return sum(carrito_data.values())

# --- PRODUCTOS ---
PRODUCTOS_CALZADO = [
    {
        "nombre": "Nike Air Max 270",
        "color": "Negro",
        "precio": 127.99,
        "imagen": "https://static.nike.com/a/images/t_PDP_1280_v1/f_auto,q_auto:eco/8a9efd65-db93-482c-94f0-ad34a3b21265/air-max-270-mens-shoes-KkLcGR.png",
        "tipo": "Calzado"
    },
    {
        "nombre": "Adidas Ultraboost 21",
        "color": "Blanco",
        "precio": 149.99,
        "imagen": "https://th.bing.com/th/id/OIP.h4HMtQMJR9uzMJcZg9WHsAHaEK?w=305&h=180&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1",
        "tipo": "Calzado"
    },
    {
        "nombre": "Puma RS-X Pop",
        "color": "Gris/Azul",
        "precio": 99.00,
        "imagen": "https://artwalk.vtexassets.com/arquivos/ids/232603/Tenis-Puma-RS-X-POP-Branco-3.jpg?v=637535099732400000",
        "tipo": "Calzado"
    },
    {
        "nombre": "Reebok Nano X2",
        "color": "Rojo",
        "precio": 110.50,
        "imagen": "https://th.bing.com/th/id/OIP.TtdCbtAkv_RtuiERct1JKAHaHa?w=176&h=180&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1",
        "tipo": "Calzado"
    },
    {
        "nombre": "New Balance 990v5",
        "color": "Gris",
        "precio": 185.00,
        "imagen": "https://th.bing.com/th/id/OIP.aRguRlzb9eTM7mQnRllmkAHaE8?w=256&h=180&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1",
        "tipo": "Calzado"
    },
    {
        "nombre": "Vans Old Skool",
        "color": "Azul Marino",
        "precio": 65.00,
        "imagen": "https://th.bing.com/th/id/OIP.pL2tKKngMVBcJ3fI_0wNXQHaJ4?w=128&h=180&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1",
        "tipo": "Calzado"
    },
]

PRODUCTOS_INDUMENTARIA = [
    {
        "nombre": "Camiseta principal Real Madrid",
        "precio": 99.99,
        "color": "Blanca",
        "tipo": "Indumentaria",
        "imagen": "https://th.bing.com/th/id/OIP.oev6tVdWqdtqhvISC0dJ6gHaHa?w=205&h=205&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1"
    },
    {
        "nombre": "Camiseta principal Chelsea",
        "precio": 89.99,
        "color": "Azul",
        "tipo": "Indumentaria",
        "imagen": "https://th.bing.com/th/id/OIP.R22DRFamR3Xnk0S9ywua-wHaHa?w=207&h=207&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1"
    },
    {
        "nombre": "Camiseta principal Barcelona",
        "precio": 94.99,
        "color": "Azulgrana",
        "tipo": "Indumentaria",
        "imagen": "https://th.bing.com/th/id/OIP.tUCEAXJxkw3J15Ey1kw22wHaJ4?w=134&h=180&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1"
    },
    {
        "nombre": "Camiseta principal Inter de Milan",
        "precio": 92.50,
        "color": "Negro/Azul",
        "tipo": "Indumentaria",
        "imagen": "https://th.bing.com/th/id/OIP.sXab0Vqw6Ing8g_Apz2-UQHaHa?w=179&h=180&c=7&r=0&o=7&cb=ucfimg2&dpr=1.3&pid=1.7&rm=3&ucfimg=1"
    },
    {
        "nombre": "Camiseta principal Manchester United",
        "precio": 97.99,
        "color": "Roja",
        "tipo": "Indumentaria",
        "imagen": "https://tse3.mm.bing.net/th/id/OIP.t958EazEDHbLNtrwZOygxAHaHa?cb=ucfimg2&ucfimg=1&rs=1&pid=ImgDetMain&o=7&rm=3"
    },
    {
        "nombre": "Camiseta principal Olimpia",
        "precio": 79.99,
        "color": "Blanca/Negra",
        "tipo": "Indumentaria",
        "imagen": "https://th.bing.com/th/id/OIP.FehBy4d0Kjdh8vv933SpqQHaHa?w=172&h=180&c=7&r=0&o=7&dpr=1.3&pid=1.7&rm=3"
    },
]

TODOS_LOS_PRODUCTOS = PRODUCTOS_CALZADO + PRODUCTOS_INDUMENTARIA
# ---------------------------------------------

# --- Funciones de Utilidad ---
# --- Funciones de Utilidad (Añadir esta) ---

def filter_products(query: str):
    """Filtra la lista global de productos por nombre."""
    if not query:
        return []
    
    query = query.strip().lower()
    
    # Devuelve todos los productos cuyo nombre contenga la cadena de búsqueda
    return [
        p for p in TODOS_LOS_PRODUCTOS 
        if query in p["nombre"].lower()
    ]

# -------------------------------------------




def parse_route_params(route: str):
    """Extrae los parametros de la ruta."""
    parsed_url = urlparse(route)
    params = parse_qs(parsed_url.query)
    return {k: v[0] for k, v in params.items()}

# --- Funciones y Controles Reutilizables ---

def get_product_card(page: ft.Page, product_info):
    """Crea una tarjeta de producto con Dropdown de Talla y boton 'Añadir' directo."""

    product_type = product_info.get("tipo", "General")
    if product_type == "Calzado":
        tallas = ["US 8", "US 9", "US 10", "US 11"] 
        talla_label = "Talle US"
    else:
        tallas = ["S", "M", "L", "XL"] 
        talla_label = "Talle"

    talla_dropdown = ft.Dropdown(
        label=talla_label,
        options=[ft.dropdown.Option(t) for t in tallas],
        value=tallas[0],
        width=100,
        color=ft.Colors.BLUE_ACCENT_100,
        bgcolor=ft.Colors.WHITE10,
        text_size=12,
        content_padding=ft.padding.only(left=8, right=8, top=4, bottom=4)
    )

    # FUNCION CORREGIDA: Añadir al carrito sin redirigir
    def add_to_cart_inline(e):
        selected_size = talla_dropdown.value
        if not selected_size:
            page.snack_bar = ft.SnackBar(ft.Text("Selecciona un talle."), duration=1000)
            page.snack_bar.open = True
            page.update()
            return
        
        product_key = f"{product_info['nombre']} - Talle {selected_size}"
        carrito_data[product_key] = carrito_data.get(product_key, 0) + 1

        # Feedback: solo mostrar notificación y actualizar contador
        page.snack_bar = ft.SnackBar(
            ft.Text(f"✅ {product_info['nombre']} (Talle {selected_size}) añadido al carrito!", color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN_700,
            duration=1000
        )
        page.snack_bar.open = True
        page.update()


    

    # --- LÓGICA DE IMAGEN ---
    image_url = product_info.get("imagen")
    
    if image_url and image_url.startswith("http"):
        image_content = ft.Container(
            width=float('inf'), 
            height=120, 
            border_radius=8,
            content=ft.Image(src=image_url, fit=ft.ImageFit.COVER, border_radius=8),
            alignment=ft.alignment.center,
            clip_behavior=ft.ClipBehavior.HARD_EDGE
        )
    else:
        # Placeholder si la URL no existe o es inválida
        image_content = ft.Container(
            width=float('inf'), 
            height=120, 
            bgcolor=ft.Colors.WHITE10, 
            border_radius=8,
            content=ft.Icon(ft.Icons.IMAGE_NOT_SUPPORTED_ROUNDED, color=ft.Colors.WHITE30),
            alignment=ft.alignment.center
        )
    # ----------------------------------------
    
    # --- BLOQUE DE CONTROLES ---
    card_content_controls = [
        image_content,
        ft.Text(product_info["nombre"], weight=ft.FontWeight.BOLD, size=14, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
        ft.Text(f"Color: {product_info.get('color', 'N/A')}", size=12, color=ft.Colors.WHITE70),
        
        # FILA: Dropdown de Talle y Precio
        ft.Row(
            [
                # 1. Dropdown de Talle (le damos un ancho fijo para que no domine)
                ft.Container(
                    content=talla_dropdown,
                    width=90, 
                ),
                
                # 2. Precio
                ft.Text(f"${product_info['precio']:.2f}", weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400),
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        
        # BOTÓN DE AÑADIR (llama a add_to_cart_inline, que redirige)
        ft.ElevatedButton(
            text="Anadir",
            icon=ft.Icons.ADD_SHOPPING_CART_ROUNDED,
            on_click=add_to_cart_inline,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.RED_ACCENT_700,
                color=ft.Colors.WHITE,
                padding=ft.padding.symmetric(horizontal=10),
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            height=35, 
            width=float('inf')
        )
    ]
    # --- FIN DEL BLOQUE DE CONTROLES ---


    return ft.Card(
        ft.Container(
            content=ft.Column(
                card_content_controls,
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=10,
            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
            border_radius=10,
            on_click=None, 
        ),
        elevation=0,
        color=ft.Colors.TRANSPARENT,
    )

def calculate_cart_total():
    """Calcula el subtotal y el total del carrito."""
    subtotal = 0
    all_products_by_name = {p['nombre']: p for p in TODOS_LOS_PRODUCTOS}
    
    for key, quantity in carrito_data.items():
        product_name = key.split(' - Talle')[0]
        product_info = all_products_by_name.get(product_name)
        
        if product_info:
            subtotal += product_info['precio'] * quantity

    envio_gratis_monto = 100.00
    envio = "Gratis" if subtotal >= envio_gratis_monto else "Calculando..." 
    total = subtotal 
    
    return subtotal, envio, total


# --- Vistas del Aplicativo (Rutas) ---
import flet as ft

def login_view(page: ft.Page, route):
    """Vista de Iniciar Sesión con mensaje de advertencia debajo del formulario."""

    # Campos de texto
    input_username = ft.TextField(
        label="Correo electrónico",
        border_color=ft.Colors.WHITE24,
        label_style=ft.TextStyle(color=ft.Colors.WHITE54),
        color=ft.Colors.WHITE,
        expand=True
    )

    input_password = ft.TextField(
        label="Contraseña",
        password=True,
        can_reveal_password=True,
        border_color=ft.Colors.WHITE24,
        label_style=ft.TextStyle(color=ft.Colors.WHITE54),
        color=ft.Colors.WHITE,
        expand=True
    )

    # Texto de advertencia que se actualizará
    warning_text = ft.Text("", size=14, color=ft.Colors.RED_ACCENT_400)

    def iniciar_sesion(e):
        username = input_username.value.strip()
        password = input_password.value.strip()
        
        valid, usuario = validar_login(username, password)
        
        if valid:
            warning_text.value = "✅ Inicio de sesión exitoso!"
            warning_text.color = ft.Colors.GREEN_ACCENT_400
            page.update()
            page.go("/")  # Redirige al home
        else:
            warning_text.value = "❌ Usuario o contraseña incorrectos"
            warning_text.color = ft.Colors.RED_ACCENT_400
            page.update()

    return ft.View(
        "/login",
        bgcolor=ft.Colors.BLACK,
        padding=20,
        controls=[
            ft.Column(
                [
                    # Logo/Ícono
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.EMOJI_EVENTS_ROUNDED,
                            color=ft.Colors.RED_ACCENT_700,
                            size=50
                        ),
                        padding=20,
                        border_radius=50,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.RED_ACCENT_700),
                        alignment=ft.alignment.center,
                    ),
                    ft.Text("SportZone", size=30, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ft.Text("Tu tienda deportiva de élite", size=16, color=ft.Colors.RED_ACCENT_400),
                    ft.Divider(height=40, color=ft.Colors.TRANSPARENT),

                    # Contenedor del formulario
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Iniciar Sesión", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                                input_username,
                                input_password,
                                ft.Row(
                                    [
                                        ft.Text(
                                            "¿Olvidaste tu contraseña?",
                                            size=12,
                                            color=ft.Colors.RED_ACCENT_400,
                                            italic=True
                                        )
                                    ],
                                    alignment=ft.MainAxisAlignment.END
                                ),
                                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),

                                # Texto de advertencia
                                warning_text,

                                ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                                ft.ElevatedButton(
                                    text="Iniciar sesión",
                                    icon=ft.Icons.FLASH_ON,
                                    on_click=iniciar_sesion,
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.RED_ACCENT_700,
                                        color=ft.Colors.WHITE,
                                        shape=ft.RoundedRectangleBorder(radius=10)
                                    ),
                                    height=50,
                                    width=float('inf')
                                ),
                                ft.Container(
                                    ft.Text(
                                        "💡 Demo: Haz clic en 'Iniciar sesión' para explorar",
                                        size=12,
                                        color=ft.Colors.WHITE54
                                    ),
                                    alignment=ft.alignment.center
                                ),
                                ft.TextButton(
                                    text="¿No tienes cuenta? Regístrate aquí",
                                    style=ft.ButtonStyle(color=ft.Colors.RED_ACCENT_400),
                                    on_click=lambda e: print("Navegar a Registrarse (no implementado)")
                                )
                            ],
                            spacing=10,
                            alignment=ft.MainAxisAlignment.START
                        ),
                        padding=20,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
                        border_radius=15,
                        expand=True
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.START,
                expand=True,
                scroll=ft.ScrollMode.ADAPTIVE
            )
        ]
    )




def home_view(page: ft.Page, route):
    """Vista de Inicio con solo Calzado e Indumentaria."""

    # Solo las dos categorias solicitadas
    categorias = [
        {"nombre": "Calzado", "icon": ft.Icons.DIAMOND, "route": "/category?name=Calzado"}, 
        {"nombre": "Indumentaria", "icon": ft.Icons.DRY_CLEANING, "route": "/category?name=Indumentaria"}, 
    ]
    
    def create_category_card(cat):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Icon(cat["icon"], size=40, color=ft.Colors.RED_ACCENT_400),
                    ft.Text(cat["nombre"], weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER
            ),
            width=float('inf'), 
            height=120,
            padding=15,
            margin=ft.margin.symmetric(horizontal=5, vertical=5),
            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
            border_radius=15,
            on_click=lambda e: page.go(cat["route"]), 
        )

    producto_destacado = PRODUCTOS_CALZADO[random.randint(0, len(PRODUCTOS_CALZADO)-1)]

    return ft.View(
        "/",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.AppBar(
                title=ft.Column([
                    ft.Text("Hola, Bienvenido", size=14, color=ft.Colors.WHITE70),
                    ft.Text("SportZone", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400)
                ], spacing=2),
                bgcolor=ft.Colors.TRANSPARENT,
                actions=[
                    ft.IconButton(
                        ft.Icons.NOTIFICATIONS_NONE_ROUNDED, 
                        icon_color=ft.Colors.WHITE
                    )
                ],
                toolbar_height=80,
            ),
            ft.Container(
                ft.Column(
                    [
                        ft.Text("Categorias", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.GridView(
                            controls=[create_category_card(cat) for cat in categorias],
                            runs_count=2,
                            child_aspect_ratio=1.5,
                            spacing=10,
                            run_spacing=10,
                            height=120, 
                            expand=False
                        ),
                        ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                        ft.Text("Ofertas Destacadas", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.ListView(
                            controls=[
                                get_product_card(page, producto_destacado)
                            ],
                            spacing=10,
                            height=300
                        )
                    ],
                    expand=True,
                    scroll=ft.ScrollMode.ADAPTIVE
                ),
                padding=ft.padding.only(left=20, right=20, top=10, bottom=70),
                expand=True
            ),
            app_bottom_bar(page, "Inicio")
        ]
    )

def search_view(page: ft.Page, route):
    """Vista de Busqueda con funcionalidad de filtro."""

    # 1. Contenedor de resultados
    results_list = ft.ListView(
        spacing=15, 
        padding=0, 
        expand=True
    )
    
    # 2. Campo de texto para la búsqueda
    input_search = ft.TextField(
        label="Buscar producto por nombre (ej: Nike Air Max)", 
        prefix_icon=ft.Icons.SEARCH,
        border_radius=10,
        border_color=ft.Colors.RED_ACCENT_400,
        color=ft.Colors.WHITE,
        # Se expande para ocupar todo el ancho
        expand=True 
    )

    # 3. Función para ejecutar la búsqueda
    def execute_search(e):
        query = input_search.value
        
        # Filtra los productos
        filtered = filter_products(query)
        
        # Genera las tarjetas de producto
        if filtered:
            cards = [get_product_card(page, p) for p in filtered]
            results_list.controls = [
                ft.Text(f"Resultados para '{query}' ({len(filtered)}):", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                *cards
            ]
        else:
            results_list.controls = [
                ft.Column(
                    [
                        ft.Icon(ft.Icons.SEARCH_OFF_ROUNDED, size=50, color=ft.Colors.WHITE30),
                        ft.Text(f"No se encontraron resultados para '{query}'.", color=ft.Colors.WHITE70)
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15
                )
            ]
        
        # Actualiza la vista
        page.update()

    # 4. Botón de búsqueda
    search_button = ft.ElevatedButton(
        text="Buscar",
        icon=ft.Icons.SEARCH_ROUNDED,
        on_click=execute_search,
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.RED_ACCENT_700,
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=10)
        ),
        height=50,
        width=100 # Ancho fijo para el botón
    )


    # 5. Estructura de la vista
    return ft.View(
        "/search",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.AppBar(
                title=ft.Text("Buscar Productos", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.TRANSPARENT,
            ),
            ft.Container(
                ft.Column(
                    [
                        # Fila del campo de texto y botón
                        ft.Row(
                            [
                                input_search,
                                search_button
                            ],
                            spacing=10
                        ),
                        
                        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),

                        # Lista de resultados
                        ft.Text("Ingresa el nombre del producto que quieres encontrar.", color=ft.Colors.WHITE70),
                        results_list
                    ],
                    alignment=ft.MainAxisAlignment.START,
                    expand=True
                ),
                padding=ft.padding.only(left=20, right=20, top=20, bottom=70),
                expand=True
            ),
            app_bottom_bar(page, "Buscar")
        ]
    )



def category_view(page: ft.Page, route):
    """
    Vista para mostrar solo los productos de la categoria seleccionada.
    """
    
    params = parse_route_params(route)
    category_name = params.get('name')
    
    if category_name == "Calzado":
        filtered_products = PRODUCTOS_CALZADO
    elif category_name == "Indumentaria":
        filtered_products = PRODUCTOS_INDUMENTARIA
    else:
        page.go("/")
        return
    
    title_text = category_name
    
    productos_en_grid = [
        get_product_card(page, p) 
        for p in filtered_products
    ]
    
    return ft.View(
        f"/category?name={category_name}",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.AppBar(
                title=ft.Text(title_text, size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.TRANSPARENT,
                toolbar_height=60,
                leading=ft.IconButton(
                    ft.Icons.ARROW_BACK,
                    icon_color=ft.Colors.WHITE,
                    on_click=lambda e: page.go("/")
                ),
            ),
            ft.Container(
                ft.Column(
                    [
                        ft.Text(f"Productos ({len(filtered_products)})", weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        
                        ft.GridView(
                            controls=productos_en_grid,
                            runs_count=2,
                            child_aspect_ratio=0.45, 
                            spacing=15,
                            run_spacing=15,
                            expand=True,
                            padding=0
                        )
                    ],
                    expand=True,
                    scroll=ft.ScrollMode.ADAPTIVE
                ),
                padding=ft.padding.only(left=20, right=20, top=20, bottom=70),
                expand=True
            ),
            app_bottom_bar(page, "Inicio")
        ]
    )

def app_bottom_bar(page: ft.Page, current_tab):
    nav_items = [
        ("Inicio", ft.Icons.HOME_OUTLINED, ft.Icons.HOME_ROUNDED, "/"),
        ("Buscar", ft.Icons.SEARCH_OUTLINED, ft.Icons.SEARCH_ROUNDED, "/search"),
        ("Carrito", ft.Icons.SHOPPING_CART_OUTLINED, ft.Icons.SHOPPING_CART_ROUNDED, "/cart"),
        
    ]

    def create_nav_item(label, icon_default, icon_active, route):
        is_active = (page.route.split("?")[0] == route)
        icon_color = ft.Colors.RED_ACCENT_400 if is_active else ft.Colors.WHITE54
        icon_to_use = icon_active if is_active else icon_default

        # Contador carrito actualizado dinámicamente
        if label == "Carrito" and get_cart_item_count() > 0:
            badge = ft.Container(
                content=ft.Text(str(get_cart_item_count()), size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                width=16,
                height=16,
                border_radius=8,
                bgcolor=ft.Colors.RED_ACCENT_700,
                alignment=ft.alignment.center
            )
            icon_final = ft.Stack([
                ft.Icon(icon_to_use, color=icon_color, size=24),
                ft.Container(badge, alignment=ft.alignment.top_right, right=-5, top=-5)
            ])
        else:
            icon_final = ft.Icon(icon_to_use, color=icon_color, size=24)

        return ft.Container(
            content=ft.Column(
                [icon_final, ft.Text(label, size=10, color=icon_color)],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            padding=5,
            expand=True,
            alignment=ft.alignment.center,
            on_click=lambda e: page.go(route)
        )

    return ft.Container(
    ft.Row(
        [create_nav_item(label, ic1, ic2, ruta) for label, ic1, ic2, ruta in nav_items],
        alignment=ft.MainAxisAlignment.SPACE_AROUND
    ),
    height=60,
    bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
    border_radius=ft.BorderRadius(top_left=15, top_right=15, bottom_left=0, bottom_right=0)
    )







def cart_view(page: ft.Page, route):
    """Vista de Carrito de Compras. Con botón para volver al inicio."""
    cart_content = ft.ListView(expand=True, spacing=10, padding=0)
    subtotal_text = ft.Text("", color=ft.Colors.WHITE)
    envio_text = ft.Text("", color=ft.Colors.GREEN_400, weight=ft.FontWeight.BOLD)
    total_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400)

    def update_quantity(product_key, delta):
        """Actualiza la cantidad del producto y redibuja la UI del carrito."""
        carrito_data[product_key] = carrito_data.get(product_key, 0) + delta
        if carrito_data[product_key] <= 0:
            del carrito_data[product_key]
        update_cart_ui()
        page.update()

    def handle_checkout(e):
        """Procesa el pago del carrito y guarda la venta en la base de datos."""
        if not carrito_data:
            page.snack_bar = ft.SnackBar(ft.Text("El carrito está vacío."), duration=1500)
            page.snack_bar.open = True
            page.update()
            return

        all_products_by_name = {p['nombre']: p for p in TODOS_LOS_PRODUCTOS}
        carrito_lista = []
        for key, cantidad in carrito_data.items():
            nombre_producto = key.split(' - Talle')[0]
            producto_info = all_products_by_name.get(nombre_producto)
            if producto_info:
                carrito_lista.append({
                    "producto": nombre_producto,
                    "cantidad": cantidad,
                    "precio_unitario": producto_info["precio"]
                })

        id_venta = guardar_venta_desde_carrito(carrito_lista)
        if id_venta:
            page.snack_bar = ft.SnackBar(
                ft.Text(f"✅ Venta procesada correctamente! ID: {id_venta}"),
                bgcolor=ft.Colors.GREEN_700,
                duration=2000
            )
            page.snack_bar.open = True
            carrito_data.clear()
            update_cart_ui()
            page.update()
            page.go("/")

    checkout_button = ft.ElevatedButton(
        text="Proceder al pago",
        on_click=handle_checkout,
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.RED_ACCENT_700,
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=10)
        ),
        height=50,
        width=float('inf')
    )

    summary_container = ft.Container(
        ft.Column([
            ft.Row([ft.Text("Subtotal", color=ft.Colors.WHITE), subtotal_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([ft.Text("Envio", color=ft.Colors.WHITE), envio_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(color=ft.Colors.WHITE24),
            ft.Row([ft.Text("Total", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE), total_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ], spacing=8),
        padding=20,
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
        border_radius=10,
        margin=ft.margin.only(top=15, bottom=15)
    )

    def update_cart_ui():
        """Redibuja el contenido del carrito."""
        subtotal, envio, total = calculate_cart_total()
        items = []
        all_products_by_name = {p['nombre']: p for p in TODOS_LOS_PRODUCTOS}

        for product_key, quantity in carrito_data.items():
            product_name = product_key.split(' - Talle')[0]
            talla_actual = product_key.split(' - Talle ')[-1]
            product_info = all_products_by_name.get(product_name)
            if not product_info:
                continue
            precio_unitario = product_info["precio"]

            items.append(
                ft.Container(
                    ft.Row(
                        [
                            ft.Image(src=product_info.get("imagen", ""), width=80, height=80, fit=ft.ImageFit.COVER),
                            ft.Column(
                                [
                                    ft.Text(product_name, weight=ft.FontWeight.BOLD, size=14),
                                    ft.Text(f"Talle: {talla_actual}", size=12, color=ft.Colors.WHITE70),
                                    ft.Text(f"${precio_unitario:.2f} c/u", weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400)
                                ],
                                spacing=2,
                                expand=True
                            ),
                            ft.Row(
                                [
                                    ft.IconButton(ft.Icons.REMOVE_CIRCLE_OUTLINE, icon_color=ft.Colors.WHITE54, on_click=lambda e, k=product_key: update_quantity(k, -1)),
                                    ft.Text(str(quantity), weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                    ft.IconButton(ft.Icons.ADD_CIRCLE_OUTLINE, icon_color=ft.Colors.RED_ACCENT_400, on_click=lambda e, k=product_key: update_quantity(k, 1)),
                                    ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=ft.Colors.RED_ACCENT_700, on_click=lambda e, k=product_key: update_quantity(k, -quantity))
                                ],
                                spacing=0,
                                alignment=ft.MainAxisAlignment.CENTER
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                    padding=10,
                    bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
                    border_radius=10,
                    margin=ft.margin.only(bottom=10)
                )
            )

        if not items:
            items = [ft.Text("El carrito está vacío", color=ft.Colors.WHITE70, size=16, weight=ft.FontWeight.BOLD)]

        cart_content.controls = items
        subtotal_text.value = f"${subtotal:.2f}"
        envio_text.value = str(envio)
        total_text.value = f"${total:.2f}"

    update_cart_ui()

    return ft.View(
        "/cart",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.AppBar(
                title=ft.Text("Carrito de Compras", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.TRANSPARENT,
                leading=ft.IconButton(ft.Icons.ARROW_BACK, icon_color=ft.Colors.WHITE, on_click=lambda e: page.go("/")),
            ),
            ft.Container(
                ft.Column([cart_content, summary_container, checkout_button], spacing=10, expand=True),
                padding=ft.padding.only(left=20, right=20, top=20, bottom=70),
                expand=True
            ),
            app_bottom_bar(page, "Carrito")
        ]
    )


# --- Logica Principal de la Aplicacion ---

def main(page: ft.Page):
    """Funcion principal de la aplicacion Flet."""
    page.title = "SportZone"
    page.theme_mode = ft.ThemeMode.DARK
    page.dark_theme = ft.Theme(
        color_scheme_seed=ft.Colors.RED,
        visual_density=ft.VisualDensity.COMPACT
    )
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.window.width = 400
    page.window.height = 800
    
    page.dialog = None 
    
    # Inicia en la vista de Login
    page.go("/login") 

    def route_change(e):
        page.views.clear()
        
        if page.dialog and page.dialog.open:
            page.dialog.open = False
            
        current_route_base = e.route.split('?')[0]
        route_string = e.route 
        
        view_to_add = None
        
        # Lógica de creación/obtención de vistas
        if current_route_base == "/login":
            view_to_add = login_view(page, route_string)
        elif current_route_base == "/":
            view_to_add = home_view(page, route_string)
        elif current_route_base == "/search": # 🆕 Nueva ruta
            view_to_add = search_view(page, route_string)
        elif current_route_base == "/category": 
             view_to_add = category_view(page, route_string)
        elif current_route_base == "/cart":
            view_to_add = cart_view(page, route_string)
        else:
            view_to_add = home_view(page, "/")

        
        page.views.append(view_to_add)

        # Si es la vista del carrito, llamamos a su función de actualización
        if current_route_base == "/cart" and hasattr(view_to_add, 'update_cart_ui'):
            view_to_add.update_cart_ui()
            
        page.update()


    def view_pop(view):
        
        if page.views:
            page.views.pop()
        
        if page.views:
            top_view = page.views[-1]
        
            if top_view.route == "/cart" and hasattr(top_view, 'update_cart_ui'):
                top_view.update_cart_ui()
                    
            page.go(top_view.route)
        else:
            page.go("/login")


    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    # Simular el primer cambio de ruta
    route_change(ft.RouteChangeEvent(route=page.route))


if __name__ == "__main__":
    ft.app(target=main, assets_dir="imagenes")