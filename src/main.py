# ToDo Vitaminado - Bruno Picó - 2.º ASIR
# Lista de tareas con clases (Tarea y AppTareas), pestañas para filtrar y carga asíncrona.
# Cambios del ejercicio: botón Cancelar al editar, pestaña hoy, Borrar completadas desactivado,
# contador rojo/verde, prioridad con bandera de color, sin tareas repetidas,
# botón Marcar Todas y carga de tareas reales desde una API (jsonplaceholder).

from datetime import date, timedelta   # fechas: para saber si una tarea es de hoy (pestaña hoy)
from random import randint             # números al azar: para que algunas tareas sean "de ayer"
from typing import Callable            # Callable = "aquí va una función" (para los campos on_...)
import httpx                           # para pedir las tareas a la API de internet sin bloquear
import sys
import flet as ft                      # importamos flet y le llamamos ft para que sea más fácil


# ───────────────────────── CLASE TAREA ─────────────────────────
# Cada tarea de la lista es un objeto de esta clase: tiene su casilla, su bandera y sus botones.

@ft.control                            # indicamos que esta clase es un control de Flet
class Tarea(ft.Column):                # cada tarea es una columna (hereda de ft.Column)
    nombre: str = ""                   # el texto con el que se crea la tarea
    prioridad: str = "media"           # alta, media o baja; si no se indica ninguna, media
    # Huecos donde la app mete funciones suyas al crear la tarea, para que la tarea pueda avisarla:
    on_borrar: Callable | None = None     # guarda eliminar_tarea de la app: se llama al pulsar la papelera
    on_cambio: Callable | None = None     # guarda update de la app: se llama al marcar o desmarcar
    on_comprobar: Callable | None = None  # guarda comprobar_repetidas de la app: se llama al guardar una edición

    def init(self):                                   # se ejecuta al crear cada tarea: aquí se monta lo que se ve
        self.completada = False                       # guarda si la tarea está hecha (empieza sin hacer)
        self.fecha_creacion = date.today()            # fecha de creación: hoy (para la pestaña hoy)
        if randint(0, 6) % 2 == 0:                    # si sale un número par al azar...
            self.fecha_creacion = date.today() - timedelta(days=1)   # ...se pone de ayer, para poder probar la pestaña hoy
        self.casilla = ft.Checkbox(                   # casilla con el texto de la tarea
            value=False, label=self.nombre, on_change=self.cambio_estado   # al marcarla llama a cambio_estado
        )
        self.campo_edicion = ft.TextField(expand=True)   # campo para editar el texto (sale en la vista de edición), ocupa todo el ancho

        if self.prioridad == "alta":                  # color de la bandera según la prioridad: alta roja, media naranja, baja verde
            color = ft.Colors.RED
        elif self.prioridad == "media":
            color = ft.Colors.ORANGE
        else:
            color = ft.Colors.GREEN
        self.icono = ft.Icon(ft.Icons.FLAG, color=color, tooltip=f"Prioridad {self.prioridad}")   # bandera con su color; al pasar el ratón dice la prioridad

        self.vista_normal = ft.Row(                   # vista normal (bandera + casilla + editar + borrar); se ve al arrancar
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,      # casilla a la izquierda y botones a la derecha
            vertical_alignment=ft.CrossAxisAlignment.CENTER,   # todo centrado en vertical
            controls=[
                ft.Row([self.icono, self.casilla]),     # bandera + casilla juntas a la izquierda
                ft.Row(
                    spacing=0,                          # botones pegados
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.CREATE_OUTLINED,
                            tooltip="Editar tarea",
                            on_click=self.clic_editar,  # lápiz: pasa a la vista de edición
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            tooltip="Eliminar tarea",
                            on_click=self.clic_borrar,  # papelera: le pide a la app que borre esta tarea
                        ),
                    ],
                ),
            ],
        )

        self.vista_edicion = ft.Row(                  # vista de edición (campo + guardar + cancelar)
            visible=False,                            # visible=False para que no se vea al arrancar
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.campo_edicion,
                ft.IconButton(
                    icon=ft.Icons.DONE_OUTLINE_OUTLINED,
                    icon_color=ft.Colors.GREEN,
                    tooltip="Guardar cambios",
                    on_click=self.clic_guardar,       # tick verde: comprueba y guarda el texto nuevo
                ),
                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    icon_color=ft.Colors.RED,
                    tooltip="Cancelar cambios",
                    on_click=self.clic_cancelar,      # X roja: vuelve a la vista normal sin guardar (2.1)
                ),
            ],
        )

        self.controls = [self.vista_normal, self.vista_edicion]   # metemos las dos vistas en la tarea (aunque solo se ve una)

    def clic_cancelar(self, e):                    # X roja: vuelve a la vista normal sin cambiar nada (2.1)
        self.vista_normal.visible = True           # se muestra la vista normal
        self.vista_edicion.visible = False         # se oculta la de edición
        self.update()                              # se actualiza la pantalla para que se vea

    def clic_editar(self, e):                      # lápiz: paso a la vista de edición
        self.campo_edicion.value = self.casilla.label   # se copia el texto actual al campo para editarlo desde ahí
        self.vista_normal.visible = False          # se oculta la vista normal
        self.vista_edicion.visible = True          # se muestra la de edición
        self.update()

    def clic_guardar(self, e):                     # tick verde: guarda el texto nuevo si es válido
        nuevo_texto = self.campo_edicion.value.strip()   # lo escrito, sin espacios a los lados

        if not nuevo_texto:                        # si está vacío -> error y no se guarda
            self.campo_edicion.error = "La tarea no puede estar vacía"
            self.update()
            return

        if self.on_comprobar(nuevo_texto, self):   # pregunta a la app si ya existe; pasa self para que no se compare con ella misma (2.4.3)
            self.campo_edicion.error = "Esta tarea ya existe"
            self.update()
            return

        self.campo_edicion.error = None            # se quita el error si lo había
        self.casilla.label = nuevo_texto           # se cambia el texto de la tarea (solo aquí, por eso Cancelar no lo cambia)
        self.vista_normal.visible = True           # vuelve a la vista normal
        self.vista_edicion.visible = False
        self.update()

    def cambio_estado(self, e):                    # al marcar o desmarcar la casilla
        self.completada = self.casilla.value       # se guarda si está hecha (lo miran el contador, las pestañas y Borrar completadas)
        self.on_cambio()                           # avisa a la app para que se actualice (recuenta en before_update)

    def clic_borrar(self, e):                      # papelera
        self.on_borrar(self)                       # pide a la app que la borre; pasa self para que sepa cuál es


# ───────────────────────── CLASE APPTAREAS ─────────────────────────
# La app entera: el campo para escribir, el desplegable, las pestañas, la lista de tareas,
# el contador y los botones.

@ft.control                            # también es un control de Flet
class AppTareas(ft.Column):            # la app es una columna con todo lo de arriba a abajo
    def init(self):                    # se ejecuta al crear la app: aquí se monta la interfaz
        self.width = 600               # ancho de la app

        self.nueva_tarea = ft.TextField(                     # campo para escribir tareas nuevas
            label="Nueva tarea", expand=True, on_submit=self.clic_añadir   # Enter = añadir
        )
        self.prioridad = ft.Dropdown(                        # desplegable para elegir la prioridad (2.4.1)
            label="Prioridad",
            value="media",                                   # la que sale elegida al principio
            width=140,
            options=[
                ft.DropdownOption("alta"),
                ft.DropdownOption("media"),
                ft.DropdownOption("baja"),
            ],
        )
        self.tareas = ft.Column()                            # la columna donde van todas las tareas (self.tareas.controls es la lista)

        self.pestanas = ft.TabBar(                           # las pestañas para filtrar
            scrollable=False,
            tabs=[
                ft.Tab(label="todas"),
                ft.Tab(label="activas"),
                ft.Tab(label="completadas"),
                ft.Tab(label="hoy"),                         # pestaña hoy (2.2)
            ],
        )
        self.filtro = ft.Tabs(                               # controla qué pestaña está seleccionada
            length=4,                                        # 4 pestañas
            selected_index=0,                                # empieza en "todas"
            on_change=self.cambio_filtro,                    # al cambiar de pestaña, se actualiza
            content=self.pestanas,
        )

        self.contador = ft.Text("Tareas pendientes: 0")     # texto con las pendientes (se calcula en before_update)
        self.boton_completadas = ft.OutlinedButton(          # se guarda en self para poder desactivarlo (2.2)
            content="Borrar completadas",
            on_click=self.clic_limpiar,
        )

        self.boton_marcar = ft.Button(content="Marcar Todas", on_click=self.marcar_todas)   # marca las tareas visibles (2.4.4)

        self.boton_cargar = ft.OutlinedButton(               # carga tareas desde la API (2.4.6)
            content="Cargar tareas de ejemplo", on_click=self.clic_cargar
        )
        self.anillo = ft.ProgressRing(visible=False, width=24, height=24)   # anillo de "cargando", oculto al principio

        self.controls = [                                    # lo que se ve, de arriba a abajo
            ft.Row(                                          # título centrado
                [ft.Text("Mis tareas", theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM)],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Row(                                          # campo + desplegable + botón Añadir
                [
                    self.nueva_tarea,
                    self.prioridad,
                    ft.Button(content="Añadir", on_click=self.clic_añadir),
                ]
            ),
            ft.Row([self.boton_cargar, self.anillo]),        # botón de cargar + anillo
            ft.Column(
                spacing=25,
                controls=[
                    self.filtro,                             # pestañas
                    self.tareas,                             # la lista de tareas
                    ft.Row(                                  # fila de abajo: contador + botones
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            self.contador,
                            self.boton_completadas,
                            self.boton_marcar,
                        ],
                    ),
                ],
            ),
        ]

    def comprobar_repetidas(self, text, excluir=None):   # True si ya existe una tarea con ese texto (2.4.3)
        for tarea in self.tareas.controls:               # recorre cada tarea
            if tarea is excluir:                         # si es la que se está editando...
                continue                                 # ...la salta (no se compara con ella misma)
            if text.lower() == tarea.casilla.label.lower():   # compara en minúsculas (pepe = PEPE)
                return True
        return False

    async def clic_añadir(self, e):                    # botón Añadir o Enter (async porque usa await al final)
        texto = self.nueva_tarea.value.strip()         # lo escrito, sin espacios a los lados

        if not texto:                                  # vacío -> error y sale
            self.nueva_tarea.error = "Escribe una tarea"
            self.update()
            return

        if self.comprobar_repetidas(texto):            # repetida -> error y sale (2.4.3)
            self.nueva_tarea.error = "Esta tarea ya existe"
            self.update()
            return

        self.nueva_tarea.error = None                  # se quita el error
        self.tareas.controls.append(                   # se crea la tarea y se añade a la lista
            Tarea(
                nombre=texto,
                prioridad=self.prioridad.value,        # la prioridad elegida en el desplegable (2.4.1)
                on_borrar=self.eliminar_tarea,         # se le pasan funciones de la app para que pueda avisarla
                on_cambio=self.update,
                on_comprobar=self.comprobar_repetidas,
            )
        )
        self.nueva_tarea.value = ""                    # se vacía el campo
        self.update()
        await self.nueva_tarea.focus()                 # devuelve el cursor al campo (focus es asíncrono, por eso await)

    def marcar_todas(self, e):                         # Marcar Todas: marca solo las tareas que se ven (2.4.4)
        for tarea in self.tareas.controls:
            if tarea.visible:                          # solo las visibles (respeta la pestaña)
                tarea.casilla.value = True             # se pone el tick en la casilla
                tarea.completada = True                # y se marca como completada
        self.update()                                  # before_update recuenta y activa Borrar completadas

    async def clic_cargar(self, e):                    # carga tareas de la API sin congelar la ventana (2.4.6)
        # 1) Se muestra el anillo de carga y se desactiva el botón para no pulsarlo dos veces
        self.boton_cargar.disabled = True
        self.anillo.visible = True
        self.update()

        # 2) Se piden las tareas a la API real (jsonplaceholder)
        url = "https://jsonplaceholder.typicode.com/todos?_limit=5"
        try:
            if sys.platform == "emscripten":                           # la app va dentro del navegador (versión web, Pyodide)
                from pyodide.http import pyfetch                       # descarga propia del navegador (solo existe en la web)
                respuesta = await pyfetch(url)                         # se espera la respuesta sin bloquear
                datos = await respuesta.json()                         # en pyfetch, leer el json también se espera
            else:                                                      # escritorio y móvil
                async with httpx.AsyncClient() as cliente:             # "navegador" asíncrono
                    respuesta = await cliente.get(url)                 # se espera la respuesta sin bloquear
                datos = respuesta.json()                               # lista de diccionarios
        except (httpx.HTTPError, OSError):                             # si falla internet o la web (httpx o pyfetch)
            datos = []                                                 # no se carga nada y la app sigue funcionando
            self.nueva_tarea.error = "No se han podido cargar las tareas"

        # 3) Se añade cada tarea (sin repetidas), con la prioridad elegida en el desplegable
        for dato in datos:
            texto = dato["title"]                      # el texto de cada tarea está en "title"
            if self.comprobar_repetidas(texto):        # si ya existe, se la salta
                continue
            self.tareas.controls.append(
                Tarea(
                    nombre=texto,
                    prioridad=self.prioridad.value,    # la API no trae prioridad: se usa la del desplegable (todas las cargadas salen con la misma)
                    on_borrar=self.eliminar_tarea,
                    on_cambio=self.update,
                    on_comprobar=self.comprobar_repetidas,
                ),
            )

        # 4) Se quita el anillo y se vuelve a activar el botón
        self.anillo.visible = False
        self.boton_cargar.disabled = False
        self.update()

    def eliminar_tarea(self, tarea):                   # la llama la tarea al pulsar su papelera (on_borrar)
        self.tareas.controls.remove(tarea)             # se quita de la lista
        self.update()

    def clic_limpiar(self, e):                         # Borrar completadas
        for tarea in self.tareas.controls[:]:          # recorre una COPIA ([:]) para poder borrar sin saltarse ninguna
            if tarea.completada:
                self.tareas.controls.remove(tarea)
        self.update()

    def cambio_filtro(self, e):                        # al cambiar de pestaña
        self.update()                                  # before_update decide qué tareas se ven

    def before_update(self):                           # Flet lo llama solo antes de cada update: aquí se calcula todo lo que depende de las tareas
        filtro = self.pestanas.tabs[self.filtro.selected_index].label   # nombre de la pestaña seleccionada
        pendientes = 0
        completadas = 0

        for tarea in self.tareas.controls:
            tarea.visible = (                          # la tarea se ve si cumple la condición de su pestaña
                filtro == "todas"
                or (filtro == "activas" and not tarea.completada)
                or (filtro == "completadas" and tarea.completada)
                or (filtro == "hoy" and tarea.fecha_creacion == date.today())   # pestaña hoy (2.2)
            )
            if not tarea.completada:                   # cuenta pendientes y completadas
                pendientes += 1
            else:
                completadas += 1

        self.contador.value = f"Tareas pendientes: {pendientes}"
        if len(self.tareas.controls) == 0:             # sin tareas -> contador rojo (2.3)
            self.contador.color = ft.Colors.RED
        else:                                          # con alguna tarea -> verde
            self.contador.color = ft.Colors.GREEN
        self.boton_completadas.disabled = completadas == 0   # sin completadas, el botón sale desactivado (2.2)


# ───────────────────────── ARRANQUE ─────────────────────────

def main(page: ft.Page):                               # Flet la llama al abrir y le pasa la ventana (page)
    page.title = "Lista de tareas de Bruno"                     # título de la ventana
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER   # centra la app
    page.scroll = ft.ScrollMode.ADAPTIVE               # scroll si hay muchas tareas
    page.add(AppTareas())                              # crea la app y la pone en la ventana


ft.run(main)                                           # arranca la aplicación
