import flet as ft
from urllib.parse import urlparse, parse_qs
import random
import os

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
        "imagen": "https://via.placeholder.com/150x100/363636/FFFFFF?text=Air+Max+270",
        "tipo": "Calzado"
    },
    {
        "nombre": "Adidas Ultraboost 21",
        "color": "Blanco",
        "precio": 149.99,
        "imagen": "https://via.placeholder.com/150x100/363636/FFFFFF?text=Ultraboost+21",
        "tipo": "Calzado"
    },
    {
        "nombre": "Puma RS-X Pop",
        "color": "Gris/Azul",
        "precio": 99.00,
        "imagen": "https://via.placeholder.com/150x100/363636/FFFFFF?text=RS-X+Pop",
        "tipo": "Calzado"
    },
    {
        "nombre": "Reebok Nano X2",
        "color": "Rojo",
        "precio": 110.50,
        "imagen": "https://via.placeholder.com/150x100/363636/FFFFFF?text=Nano+X2",
        "tipo": "Calzado"
    },
    {
        "nombre": "New Balance 990v5",
        "color": "Gris",
        "precio": 185.00,
        "imagen": "https://via.placeholder.com/150x100/363636/FFFFFF?text=990v5",
        "tipo": "Calzado"
    },
    {
        "nombre": "Vans Old Skool",
        "color": "Azul Marino",
        "precio": 65.00,
        "imagen": "https://via.placeholder.com/150x100/363636/FFFFFF?text=Old+Skool",
        "tipo": "Calzado"
    },
]

PRODUCTOS_INDUMENTARIA = [
    {"nombre": "Camiseta principal Real Madrid", "precio": 99.99, "color": "Blanca", "tipo": "Indumentaria"},
    {"nombre": "Camiseta principal Chelsea", "precio": 89.99, "color": "Azul", "tipo": "Indumentaria"},
    {"nombre": "Camiseta principal Barcelona", "precio": 94.99, "color": "Azulgrana", "tipo": "Indumentaria"},
    {"nombre": "Camiseta principal Inter de Milan", "precio": 92.50, "color": "Negro/Azul", "tipo": "Indumentaria"},
    {"nombre": "Camiseta principal Manchester United", "precio": 97.99, "color": "Roja", "tipo": "Indumentaria"},
    {"nombre": "Camiseta principal Olimpia", "precio": 79.99, "color": "Blanca/Negra", "tipo": "Indumentaria"},
]

TODOS_LOS_PRODUCTOS = PRODUCTOS_CALZADO + PRODUCTOS_INDUMENTARIA
# ---------------------------------------------

# --- Funciones de Utilidad ---

def parse_route_params(route: str):
    """Extrae los parametros de la ruta."""
    parsed_url = urlparse(route)
    params = parse_qs(parsed_url.query)
    return {k: v[0] for k, v in params.items()}

# --- Funciones y Controles Reutilizables ---

def get_product_card(page: ft.Page, product_info):
    """Crea una tarjeta de producto con Dropdown de Talla y boton 'Anadir' directo."""
    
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
    
    # Funcion de click para anadir al carrito
    def add_to_cart_inline(e):
        selected_size = talla_dropdown.value
        if not selected_size:
            page.snack_bar = ft.SnackBar(ft.Text("Selecciona un talle."), duration=1000)
            page.snack_bar.open = True
            page.update()
            return
        
        product_key = f"{product_info['nombre']} - Talle {selected_size}"
        
        # 1. LOGICA: Añadir el producto al diccionario global
        carrito_data[product_key] = carrito_data.get(product_key, 0) + 1
        
        # 2. FEEDBACK: Mostrar la notificación
        page.snack_bar = ft.SnackBar(
            ft.Text(f"✅ {product_info['nombre']} (Talle {selected_size}) anadido! Redirigiendo...", color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN_700,
            duration=1000, 
        )
        page.snack_bar.open = True
        
        # 3. NAVEGACIÓN: Llevamos directamente a la vista del carrito
        page.go("/cart") 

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

def login_view(page: ft.Page, route):
    """Vista de Iniciar Sesion (Simplificada)."""
    
    def iniciar_sesion(e):
        page.snack_bar = ft.SnackBar(ft.Text("Inicio de Sesion Exitoso (Demo)"), duration=1000)
        page.snack_bar.open = True
        page.update()
        page.go("/") 

    return ft.View(
        "/login",
        bgcolor=ft.Colors.BLACK,
        padding=20,
        controls=[
            ft.Column(
                [
                    ft.Container(
                        content=ft.Icon(ft.Icons.EMOJI_EVENTS_ROUNDED, color=ft.Colors.RED_ACCENT_700, size=50), 
                        padding=20,
                        border_radius=50,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.RED_ACCENT_700),
                        alignment=ft.alignment.center,
                    ),
                    ft.Text("SportZone", size=30, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ft.Text("Tu tienda deportiva de elite", size=16, color=ft.Colors.RED_ACCENT_400),
                    ft.Divider(height=40, color=ft.Colors.TRANSPARENT),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Iniciar Sesion", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                                ft.TextField(
                                    label="Correo electronico",
                                    value="tu@email.com",
                                    border_color=ft.Colors.WHITE24,
                                    label_style=ft.TextStyle(color=ft.Colors.WHITE54),
                                    color=ft.Colors.WHITE
                                ),
                                ft.TextField(
                                    label="Contrasena",
                                    value="********",
                                    password=True,
                                    can_reveal_password=True,
                                    border_color=ft.Colors.WHITE24,
                                    label_style=ft.TextStyle(color=ft.Colors.WHITE54),
                                    color=ft.Colors.WHITE
                                ),
                                ft.Row([
                                    ft.Text("¿Olvidaste tu contrasena?", size=12, color=ft.Colors.RED_ACCENT_400, italic=True)
                                ], alignment=ft.MainAxisAlignment.END),
                                ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                                ft.ElevatedButton(
                                    text="Iniciar sesion",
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
                                    ft.Text("💡 Demo: Haz clic en 'Iniciar sesion' para explorar", size=12, color=ft.Colors.WHITE54),
                                    alignment=ft.alignment.center
                                ),
                                ft.TextButton(
                                    text="¿No tienes cuenta? Registrate aqui",
                                    style=ft.ButtonStyle(color=ft.Colors.RED_ACCENT_400),
                                    on_click=lambda e: print("Navegar a Registrarse (no implementado)")
                                )
                            ],
                            spacing=10,
                            alignment=ft.MainAxisAlignment.START,
                        ),
                        padding=20,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
                        border_radius=15,
                        expand=True,
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.START,
                expand=True,
                scroll=ft.ScrollMode.ADAPTIVE,
            ),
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
    """Vista de Busqueda (Placeholder)."""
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
                        ft.Text("🔍 Escribe algo para buscar en SportZone...", color=ft.Colors.WHITE70),
                        ft.TextField(
                            label="Buscar", 
                            prefix_icon=ft.Icons.SEARCH,
                            border_radius=10,
                            border_color=ft.Colors.RED_ACCENT_400,
                            color=ft.Colors.WHITE
                        )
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

def favorites_view(page: ft.Page, route):
    """Vista de Favoritos (Placeholder)."""
    return ft.View(
        "/favorites",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.AppBar(
                title=ft.Text("Mis Favoritos", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.TRANSPARENT,
            ),
            ft.Container(
                ft.Column(
                    [
                        ft.Icon(ft.Icons.HEART_BROKEN_ROUNDED, size=50, color=ft.Colors.RED_ACCENT_700),
                        ft.Text("Aún no tienes favoritos", size=18, color=ft.Colors.WHITE),
                        ft.Text("Guarda productos que te gusten para verlos aquí.", size=14, color=ft.Colors.WHITE70),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    expand=True
                ),
                padding=ft.padding.only(left=20, right=20, top=20, bottom=70),
                expand=True
            ),
            app_bottom_bar(page, "Favoritos")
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
                            child_aspect_ratio=0.6, 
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
    """Crea la barra de navegacion inferior de la aplicacion."""
    
    # 🆕 ACTUALIZADO: 5 Pestañas
    nav_items = [
        ("Inicio", ft.Icons.HOME_OUTLINED, ft.Icons.HOME_ROUNDED, "/"), 
        ("Buscar", ft.Icons.SEARCH_OUTLINED, ft.Icons.SEARCH_ROUNDED, "/search"), 
        ("Carrito", ft.Icons.SHOPPING_CART_OUTLINED, ft.Icons.SHOPPING_CART_ROUNDED, "/cart"), 
        ("Favoritos", ft.Icons.HEART_BROKEN_OUTLINED, ft.Icons.HEART_BROKEN_ROUNDED, "/favorites"), 
        ("Perfil", ft.Icons.PERSON_OUTLINE_ROUNDED, ft.Icons.PERSON_ROUNDED, "/profile"), 
    ]
    
    def create_nav_item(label, icon_default, icon_active, route):
        is_active = (label == current_tab)
        
        current_route_base = page.route.split('?')[0]
        if current_route_base == route:
            is_active = True
        
        # Corrección para que la pestaña Inicio se vea activa en /category
        if label == "Inicio" and current_route_base == "/category":
            is_active = True
        
        icon_color = ft.Colors.RED_ACCENT_400 if is_active else ft.Colors.WHITE54
        icon_to_use = icon_active if is_active else icon_default
        
        # El icono base sin el contador
        icon_control_base = ft.Icon(icon_to_use, color=icon_color, size=24)
        
        final_icon_control = icon_control_base

        # LÓGICA DEL CONTADOR (STACK MANUAL)
        if label == "Carrito":
            item_count = get_cart_item_count()
            if item_count > 0:
                badge_content = ft.Container(
                    content=ft.Text(
                        str(item_count), 
                        size=9, 
                        weight=ft.FontWeight.BOLD, 
                        color=ft.Colors.WHITE 
                    ),
                    width=16,
                    height=16,
                    border_radius=8, 
                    bgcolor=ft.Colors.RED_ACCENT_700, 
                    alignment=ft.alignment.center,
                    padding=ft.padding.all(0)
                )
                
                final_icon_control = ft.Container(
                    content=ft.Stack(
                        [
                            icon_control_base,
                            ft.Container(
                                badge_content,
                                alignment=ft.alignment.top_right,
                                top=-5,  
                                right=-5, 
                            ),
                        ],
                        width=24, 
                        height=24, 
                    ),
                    width=24,
                    height=24,
                    alignment=ft.alignment.center,
                )
        # ----------------------------------------------------------------------
        
        # --- IMPLEMENTACIÓN DE ft.Container ---
        return ft.Container(
            content=ft.Column(
                [
                    final_icon_control, 
                    ft.Text(label, size=10, color=icon_color),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2
            ),
            padding=5,
            expand=True,
            alignment=ft.alignment.center,
            on_click=lambda e: page.go(route), # Usamos on_click del Container
        )

    return ft.Container(
        ft.Row(
            [create_nav_item(label, icon_def, icon_act, route) for label, icon_def, icon_act, route in nav_items],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        height=60,
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
        border_radius=ft.BorderRadius(top_left=15, top_right=15, bottom_left=0, bottom_right=0),
        alignment=ft.alignment.center,
        margin=ft.margin.only(top=-60) 
    )

def create_profile_option(text, icon, badge_count=None):
    """Crea un elemento de opcion de perfil con o sin contador."""
    
    badge = None
    if badge_count is not None:
        badge = ft.Container(
            content=ft.Text(str(badge_count), size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            width=20,
            height=20,
            border_radius=10,
            bgcolor=ft.Colors.RED_ACCENT_700,
            alignment=ft.alignment.center
        )

    return ft.Container(
        ft.Row(
            [
                ft.Row(
                    [
                        ft.Icon(icon, color=ft.Colors.RED_ACCENT_400),
                        ft.Text(text, color=ft.Colors.WHITE),
                    ],
                    spacing=15
                ),
                ft.Row(
                    [
                        badge if badge is not None else ft.Container(),
                        ft.Icon(ft.Icons.CHEVRON_RIGHT, color=ft.Colors.WHITE54), 
                    ],
                    spacing=5,
                    alignment=ft.MainAxisAlignment.END,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        padding=15,
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
        border_radius=10,
        on_click=lambda e: print(f"Clic en {text}") 
    )

def profile_view(page: ft.Page, route):
    
    def cerrar_sesion(e):
        page.snack_bar = ft.SnackBar(ft.Text("Cerrando sesion..."), duration=1000)
        page.snack_bar.open = True
        page.update()
        page.go("/login") 

    return ft.View(
        "/profile",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.Container(
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Container(
                                    content=ft.Icon(ft.Icons.PERSON, color=ft.Colors.WHITE, size=40), 
                                    width=60,
                                    height=60,
                                    border_radius=30,
                                    bgcolor=ft.Colors.RED_ACCENT_700,
                                    alignment=ft.alignment.center
                                ),
                                ft.Column(
                                    [
                                        ft.Text("Juan Perez", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                        ft.Text("juan.perez@email.com", size=14, color=ft.Colors.WHITE70),
                                    ],
                                    spacing=2
                                )
                            ],
                            spacing=15
                        ),
                        ft.Container(
                            ft.Row(
                                [
                                    ft.Column(
                                        [
                                            ft.Text("12", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                            ft.Text("PEDIDOS", size=12, color=ft.Colors.WHITE54),
                                        ],
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                                    ),
                                    ft.VerticalDivider(width=1, thickness=1, color=ft.Colors.WHITE24),
                                    ft.Column(
                                        [
                                            ft.Text("245", size=30, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400),
                                            ft.Text("PUNTOS", size=14, color=ft.Colors.RED_ACCENT_400),
                                        ],
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                                    ),
                                    ft.VerticalDivider(width=1, thickness=1, color=ft.Colors.WHITE24),
                                    ft.Column(
                                        [
                                            ft.Text("3", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                            ft.Text("EN TRANSITO", size=12, color=ft.Colors.WHITE54),
                                        ],
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_AROUND
                            ),
                            margin=ft.margin.only(top=20, bottom=20),
                            padding=ft.padding.symmetric(vertical=15),
                            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
                            border_radius=10,
                        ),
                        
                        ft.Column(
                            [
                                create_profile_option("Mis pedidos", ft.Icons.SHOPPING_BAG_OUTLINED, 3), 
                                create_profile_option("Direcciones", ft.Icons.LOCATION_ON_OUTLINED), 
                                create_profile_option("Metodos de pago", ft.Icons.CREDIT_CARD_OUTLINED), 
                                create_profile_option("Notificaciones", ft.Icons.NOTIFICATIONS_OUTLINED), 
                                create_profile_option("Configuracion", ft.Icons.SETTINGS_OUTLINED), 
                                create_profile_option("Ayuda y soporte", ft.Icons.HELP_OUTLINE), 
                            ],
                            spacing=5
                        ),

                        ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                        
                        ft.ElevatedButton(
                            text="Cerrar sesion",
                            icon=ft.Icons.LOGOUT_ROUNDED, 
                            on_click=cerrar_sesion,
                            style=ft.ButtonStyle(
                                bgcolor=ft.Colors.RED_ACCENT_700,
                                color=ft.Colors.WHITE,
                                shape=ft.RoundedRectangleBorder(radius=10)
                            ),
                            height=50,
                            width=float('inf')
                        ),
                    ],
                    scroll=ft.ScrollMode.ADAPTIVE,
                    expand=True
                ),
                padding=ft.padding.only(left=20, right=20, top=20, bottom=70),
                expand=True
            ),
            app_bottom_bar(page, "Perfil")
        ]
    )

def cart_view(page: ft.Page, route):
    """Vista de Carrito de Compras. Con botón para volver al inicio."""
    
    # --- Controles y Lógica interna ---
    cart_content = ft.ListView(expand=True, spacing=10, padding=0)
    subtotal_text = ft.Text("", color=ft.Colors.WHITE)
    envio_text = ft.Text("", color=ft.Colors.GREEN_400, weight=ft.FontWeight.BOLD) 
    total_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400)
    
    def update_quantity(product_key, delta):
        carrito_data[product_key] = carrito_data.get(product_key, 0) + delta
        update_cart_ui()
    
    def handle_checkout(e):
        page.snack_bar = ft.SnackBar(
            ft.Text("🎉 Pago con exito. ¡Gracias por tu compra!", color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN_700,
            duration=3000,
        )
        page.snack_bar.open = True
        carrito_data.clear()
        update_cart_ui()
        page.update()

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
            ft.Row([
                ft.Column([
                    ft.Text("Envio", color=ft.Colors.WHITE),
                    ft.Text("¡Envio gratis en compras mayores a $100!", size=10, color=ft.Colors.GREEN_400)
                ], spacing=1),
                envio_text
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(color=ft.Colors.WHITE24),
            ft.Row([ft.Text("Total", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE), total_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ], spacing=8),
        padding=20,
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
        border_radius=10,
        margin=ft.margin.only(top=15, bottom=15)
    )

    def update_cart_ui():
        # Lógica para redibujar el contenido del carrito
        subtotal, envio, total = calculate_cart_total()
        items = []
        all_products_by_name = {p['nombre']: p for p in TODOS_LOS_PRODUCTOS}

        for product_key, quantity in list(carrito_data.items()):
            if quantity > 0:
                product_name = product_key.split(' - Talle')[0]
                product_info = all_products_by_name.get(product_name)

                if product_info:
                    talla_actual = product_key.split(' - Talle ')[-1]
                    precio_unitario = product_info['precio']
                    
                    items.append(
                        ft.Container(
                            ft.Column(
                                [
                                    ft.Row(
                                        [
                                            ft.Container(
                                                width=80,
                                                height=53,
                                                bgcolor=ft.Colors.WHITE10,
                                                border_radius=5,
                                                content=ft.Icon(ft.Icons.SHOPPING_BAG_OUTLINED, color=ft.Colors.WHITE54, size=25),
                                                alignment=ft.alignment.center
                                            ),
                                            ft.Column(
                                                [
                                                    ft.Text(product_info["nombre"], weight=ft.FontWeight.BOLD, size=14),
                                                    ft.Text(f"Talle: {talla_actual}", size=12, color=ft.Colors.WHITE70),
                                                    ft.Text(f"${precio_unitario:.2f} c/u", weight=ft.FontWeight.BOLD, color=ft.Colors.RED_ACCENT_400),
                                                ],
                                                spacing=2,
                                                expand=True
                                            ),
                                            ft.Row(
                                                [
                                                    ft.IconButton(
                                                        ft.Icons.REMOVE_CIRCLE_OUTLINE, 
                                                        icon_color=ft.Colors.WHITE54,
                                                        on_click=lambda e, k=product_key: update_quantity(k, -1)
                                                    ),
                                                    ft.Text(str(quantity), weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                                    ft.IconButton(
                                                        ft.Icons.ADD_CIRCLE_OUTLINE, 
                                                        icon_color=ft.Colors.RED_ACCENT_400,
                                                        on_click=lambda e, k=product_key: update_quantity(k, 1)
                                                    ),
                                                    ft.IconButton(
                                                        ft.Icons.DELETE_OUTLINE, 
                                                        icon_color=ft.Colors.RED_ACCENT_700,
                                                        on_click=lambda e, k=product_key: update_quantity(k, -quantity)
                                                    ),
                                                ],
                                                spacing=0,
                                                alignment=ft.MainAxisAlignment.CENTER
                                            )
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                    ),
                                ],
                                spacing=5
                            ),
                            padding=10,
                            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
                            border_radius=10,
                            margin=ft.margin.only(bottom=10)
                        )
                    )
            else:
                if product_key in carrito_data:
                    del carrito_data[product_key] 

        cart_content.controls = items
        subtotal_text.value = f"${subtotal:.2f}"
        envio_text.value = str(envio)
        total_text.value = f"${total:.2f}"
        
        # --- LÓGICA DE CARRITO VACÍO ---
        if not items:
            cart_content.controls = [
                ft.Container(
                    ft.Column([
                        ft.Icon(ft.Icons.SHOPPING_BAG_OUTLINED, size=50, color=ft.Colors.RED_ACCENT_700), 
                        ft.Text("Tu carrito esta vacio", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text("Agrega productos para comenzar a comprar", size=14, color=ft.Colors.WHITE70),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    alignment=ft.alignment.center,
                    expand=True
                )
            ]
            checkout_button.visible = False
            summary_container.visible = False
        else:
            checkout_button.visible = True
            summary_container.visible = True
            
        page.update() # Se deja solo page.update() para evitar el error de "Container Control must be added to the page first"

    # ------------------ CONTENEDOR PRINCIPAL DEL CARRITO ------------------
    cart_view_content = ft.Container(
        ft.Column(
            [
                cart_content, 
                summary_container, 
                checkout_button, 
            ],
            expand=True,
            scroll=ft.ScrollMode.ADAPTIVE
        ),
        padding=ft.padding.only(left=20, right=20, top=0, bottom=70),
        expand=True
    )
    # ---------------------------------------------------------

    view_instance = ft.View(
        "/cart",
        bgcolor=ft.Colors.BLACK,
        padding=0,
        controls=[
            ft.AppBar(
                title=ft.Text("Mi Carrito", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.TRANSPARENT,
                toolbar_height=60,
                leading=ft.IconButton( 
                    ft.Icons.ARROW_BACK,
                    icon_color=ft.Colors.WHITE,
                    on_click=lambda e: page.go("/") # VUELVE A INICIO
                ),
            ),
            cart_view_content,
            app_bottom_bar(page, "Carrito")
        ]
    )
    
    view_instance.update_cart_ui = update_cart_ui
    return view_instance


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
        elif current_route_base == "/favorites": # 🆕 Nueva ruta
            view_to_add = favorites_view(page, route_string)
        elif current_route_base == "/profile":
            view_to_add = profile_view(page, route_string)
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
    ft.app(target=main)