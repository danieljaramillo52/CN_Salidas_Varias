import streamlit as st

class SessionStateManager:
    """
    Clase para manejar el estado de la interfaz de usuario utilizando `st.session_state`.

    Esta clase proporciona métodos para inicializar y manipular el estado de la sesión en una aplicación
    de Streamlit, incluyendo la gestión de filas, elementos seleccionados y meses.

    Attributes:
        No tiene atributos públicos. Utiliza `st.session_state` para almacenar el estado.
    """

    def __init__(self):
        """
        Inicializa la clase y configura el estado inicial de la sesión.

        Llama a `initialize_session_state()` para asegurar que todas las variables necesarias
        estén inicializadas en `st.session_state`.
        """
        self.initialize_session_state()

    def initialize_session_state(self, reset=False):
        """
        Inicializa las variables en `st.session_state` con valores predeterminados.

        Si las variables no existen en `st.session_state`, se crean con los siguientes valores:
        - `rows`: Lista vacía para almacenar filas de selección.
        - `show_selected_items`: Booleano que indica si se deben mostrar los elementos seleccionados.
        - `show_percentage_selection`: Booleano que indica si se deben mostrar los porcentajes de selección.
        - `show_selected_month`: Booleano que indica si se debe mostrar la selección de meses.
        - `show_build_table`: Booleano que indica si se debe mostrar la tabla construida.
        - `selected_items`: Diccionario para almacenar elementos seleccionados y sus porcentajes.
        - `selected_month`: Lista para almacenar los meses seleccionados.
        """
# session_state_manager.py
        initial_state = {
            "rows": [],
            "show_selected_items": False,
            "show_selected_month": False,
            "show_build_table": False,
            "selected_items": {},
            "rows_confirmed": False,
            "materials_confirmed": False,
            "months_confirmed": False,
            "show_preparation": False,
            "show_append_rows" : False,
            "show_muestras": False,
            "show_muestras_preparacion": False,
            "show_confirm_mat_porc": False,
            "current_process": None,
        }
        if not reset:
            for key, value in initial_state.items():
                if key not in st.session_state:
                    st.session_state[key] = value
        else:
            for key, value in initial_state.items():
                st.session_state[key] = value
        
    def add_row(self):
        """
        Agrega una nueva fila a la tabla de selección en `st.session_state`.

        Cada fila contiene las siguientes columnas con valores iniciales `None`:
        - `Regional`
        - `Documento 1`
        - `Documento 2`
        - `Cupos Impulso`
        """
        st.session_state.rows.append(
            {
                "Regional": None,
                "Documento 1": None,
                "Documento 2": None,
                "Cupos Impulso": None,
            }
        )

    def delete_row(self, index):
        """
        Elimina una fila específica de la tabla de selección en `st.session_state`.

        Args:
            index (int): Índice de la fila que se desea eliminar.

        Raises:
            IndexError: Si el índice está fuera del rango de filas existentes.
        """
        if 0 <= index < len(st.session_state.rows):
            st.session_state.rows.pop(index)
        st.rerun()

    def add_item(self, item):
        """
        Agrega un nuevo material a la selección con un porcentaje inicial de 10.

        Args:
            item (str): Nombre del material que se desea agregar.

        También activa la visualización de la selección de porcentajes.
        """
        if item not in st.session_state.selected_items:
            st.session_state.selected_items[item] = 10
        st.session_state.show_percentage_selection = True

    def remove_item(self, item):
        """
        Elimina un material de la selección en `st.session_state`.

        Args:
            item (str): Nombre del material que se desea eliminar.

        Si el material existe en la selección, se elimina y se actualiza la interfaz.
        """
        if item in st.session_state.selected_items:
            del st.session_state.selected_items[item]
        st.rerun()

    def total_percentage(self):
        """
        Calcula la suma total de los porcentajes seleccionados.

        Returns:
            int: Suma de los porcentajes de todos los materiales seleccionados.
        """
        return sum(st.session_state.selected_items.values())