# ToDo Vitaminado (Flet)

Lista de tareas con clases (Custom Controls), filtros y asincronía, hecha con Flet 1.0.5.
Práctica de 2.º ASIR. Autor: Bruno Picó.

## Funcionalidades añadidas
- Botón Cancelar en la edición de cada tarea.
- Pestaña «hoy» y «Borrar completadas» desactivado si no hay completadas.
- Contador rojo (sin tareas) / verde (con tareas).
- Prioridad (alta, media, baja) con bandera de color.
- Sin tareas duplicadas al añadir, editar y cargar.
- Botón «Marcar Todas» (solo las visibles).
- Carga de tareas reales desde jsonplaceholder con httpx (asíncrono).
- `ejercicios/paso11a_async_consola.py`: tres descargas con `asyncio.gather`.

## Ejecutar
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flet==1.0.5 flet-cli==1.0.5 flet-desktop==1.0.5 flet-web==1.0.5 httpx
flet run src/main.py            # ventana
flet run --web src/main.py      # navegador
```
