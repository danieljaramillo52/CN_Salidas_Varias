import streamlit as st
import pandas as pd
from config_loader import ConfigLoader
from session_state_manager import SessionStateManager
import streamlit.components.v1 as components


class StreamlitRenderer:
    """
    Clase para manejar la renderización de la interfaz en Streamlit.

    Args:
        config_loader (ConfigLoader): Instancia de ConfigLoader para acceder a la configuración y datos.
        state_manager (SessionStateManager): Instancia de SessionStateManager para manejar el estado de la interfaz.
        utils (module): Módulo con funciones auxiliares.
    """

    PREPARACION = "Preparación"
    MUESTRAS = "Muestras"
    PREP_MUES = "Preparación_y_muestras"

    def __init__(self, config_loader, state_manager, utils):
        self.config_loader = config_loader
        self.state_manager = state_manager
        self.utils = utils

        # Cargar datos y configuraciones
        self.df_prep_def = self.config_loader._modified_preparacion_df
        self.df_mues_def = self.config_loader._modified_muestras_df
        self.cod_descrp_x_material = self.config_loader.dict_cols_adicionales[
            "cod_desp_x_mat"
        ]
        self.textos = config_loader.textos  # Acceder a los textos

        # Inicializar la lista para almacenar los resultados
        if "resultados" not in st.session_state:
            st.session_state["resultados"] = []

        if "valor_porcentaje" not in st.session_state:
            st.session_state["valor_porcentaje"] = 100

        if "valor_porcentaje_mues" not in st.session_state:
            st.session_state["valor_porcentaje_mues"] = 100

        if "valor_porcentaje_prep" not in st.session_state:
            st.session_state["valor_porcentaje_prep"] = 100

    def render_sidebar(self):
        """Renderiza la barra lateral con el script de interactividad."""
        components.html('<script src="static/scripts.js"></script>', height=0)
        with st.sidebar:
            st.title("📌 Menú : ")
            st.divider()
            st.markdown(
                "<h4 class='section-title'>Selección de Materiales y Porcentajes</h4>",
                unsafe_allow_html=True,
            )
            st.divider()

            # Inicializar current_process si no existe
            if "current_process" not in st.session_state:
                st.session_state.current_process = None

            # Botones principales con reinicio de estado
            if st.button("Preparación", key="prep_button"):
                self.state_manager.initialize_session_state(reset=True)
                st.session_state.show_append_rows = True
                st.session_state.show_preparation = True
                st.session_state.current_process = self.PREPARACION

            if st.button("Muestras", key="muest_button"):
                self.state_manager.initialize_session_state(reset=True)
                st.session_state.show_append_rows = True
                st.session_state.show_muestras = True
                st.session_state.current_process = self.MUESTRAS

            # Botón para seleccionar semanas
            if st.button("Seleccionar semanas", key="select_weeks_button"):
                st.session_state.show_selected_month = True  # Activa el slider

            if st.session_state.get("show_selected_month", False):
                st.write("### Selecciona el número de semanas:")
                selected_weeks = st.slider(
                    "Semanas", min_value=1, max_value=15, value=4
                )

                if st.button("Confirmar semanas"):
                    st.session_state.selected_month = selected_weeks  # Guardar
                    st.session_state.show_selected_month = False
                    st.session_state.show_confirm_mat_porc = True
                    st.rerun()

            # Botón para ajustar porcentajes
            if st.button("Ajustar porcentajes", key="adjust_percentages_button"):
                st.session_state.show_percentage_controls = not st.session_state.get(
                    "show_percentage_controls", False
                )

            if st.session_state.get("show_percentage_controls", False):
                st.write("### Configurar porcentajes independientes")

                # Controles independientes
                new_prep = st.number_input(
                    "% Preparación (Individual)",
                    min_value=0,
                    max_value=100,
                    value=50,
                    key="prep_slider_independent",
                    help="Establece el porcentaje exclusivo para preparación",
                )

                new_mues = st.number_input(
                    "% Muestras (Individual)",
                    min_value=0,
                    max_value=100,
                    value=50,
                    key="mues_slider_independent",
                    help="Establece el porcentaje exclusivo para muestras",
                )

                if new_mues + new_prep > 100:
                    st.warning("⚠️ Los porcentajes superan el 100%. Ajustalos.")
                elif new_mues + new_prep < 100:
                    st.warning("⚠️ Los porcentajes no completan el 100%. Ajustalos.")
                else:
                    # Botón para guardar ambos valores
                    if st.button("💾 Guardar Ambos Porcentajes"):
                        st.session_state.valor_porcentaje_prep = new_prep
                        st.session_state.valor_porcentaje_mues = new_mues
                        st.session_state.show_percentage_controls = False
                        st.success("Valores guardados correctamente")
                        st.rerun()

            # Botón para mostrar los resultados acumulados
            if st.session_state["resultados"]:
                if "show_results" not in st.session_state:
                    st.session_state["show_results"] = False

                if st.button("Mostrar resultados acumulados"):
                    st.session_state["show_results"] = not st.session_state[
                        "show_results"
                    ]

            st.write("")
            st.sidebar.image("Img/footer_analitica_negra.png")
            st.sidebar.image("Img/Experiencia Impulso.png")
            st.sidebar.image("Img/Logo Comercial Nutresa.png")

    def render_add_row_button(self):
        """Renderiza el botón para agregar nuevas filas con clave única por proceso."""
        if not st.session_state.show_append_rows:
            return

        if st.button(
            self.textos["agregar_fila"],
            key=f"add_row_{st.session_state.get('current_process', 'default')}",
        ):
            self.state_manager.add_row()

    def render_rows(self):
        """Renderiza las filas de selección con sus opciones y botones de eliminación."""
        if not st.session_state.rows:
            return

        # Modo edición: solo mostrar si no están confirmadas
        if not st.session_state.rows_confirmed:
            for i, row in enumerate(st.session_state.rows):
                st.write(f"**Selección {i + 1}**")
                cols = st.columns(4)

                column_config = {
                    "Regional": [*self.config_loader.config["dict_cedis"]],
                    "Documento 1": self.config_loader.config["list_doc1"],
                    "Documento 2": self.config_loader.config["list_doc2"],
                    "Cupos Impulso": self.config_loader.config["cupos_impulso"],
                }

                for col, (key, options) in zip(cols, column_config.items()):
                    with col:
                        st.session_state.rows[i][key] = st.selectbox(
                            key.capitalize(), options, key=f"{key}_{i}"
                        )

                # Botón de eliminación
                if st.button(f"❌", key=f"delete_row_{i}"):
                    self.state_manager.delete_row(i)

                st.divider()

            # Mover toda la sección de resumen dentro del bloque no confirmado
            st.write("### Resumen de las selecciones:")
            st.dataframe(pd.DataFrame(st.session_state.rows))
            st.divider()

            if st.button("✅ Confirmar filas", type="primary"):
                st.session_state.show_append_rows = False
                st.session_state.rows_confirmed = True
                st.session_state.show_selected_items = True

    def seleccionar_df(self, seleccion):
        if seleccion == self.PREPARACION:
            df = self.df_prep_def
        elif seleccion == self.MUESTRAS:
            df = self.df_mues_def
        return df

    def render_material_selection(self, seleccion: str):
        """Renderiza la interfaz de selección de materiales."""
        if not st.session_state.show_selected_items:
            return

        df_trabajar = StreamlitRenderer.seleccionar_df(self, seleccion=seleccion)

        st.write(f"### {self.textos['seleccionar_materiales']}")
        list_items = df_trabajar[self.cod_descrp_x_material].unique().tolist()
        selected_item = st.selectbox(
            "",  # Título del selectbox
            list_items,  # Lista de materiales
            index=None,
            placeholder=self.textos["seleccion_material_placeholder"],
        )

        if selected_item and st.button("Agregar", key=f"btn_agregar_{seleccion}"):
            self.state_manager.add_item(selected_item)

        self._render_percentage_controls(seleccion)

    def _render_percentage_controls(self, seleccion):
        """Renderiza los controles de porcentaje (modo edición)."""
        if st.session_state.selected_items:
            st.divider()
            st.write("### Elementos seleccionados:")
            updated = False

            if seleccion == self.PREPARACION:
                st.session_state.valor_porcentaje = (
                    st.session_state.valor_porcentaje_prep
                )
            else:
                st.session_state.valor_porcentaje = (
                    st.session_state.valor_porcentaje_mues
                )

            for item in list(st.session_state.selected_items.keys()):
                col1, col2, col3 = st.columns([5.5, 3.6, 1])

                with col1:
                    st.write(item)

                with col2:
                    old_value = st.session_state.selected_items[item]
                    new_percentage = st.number_input(
                        f"%  Material {item[0:7]}",
                        min_value=1,
                        max_value=100,
                        value=old_value,
                        key=f"percent_{item}",
                    )

                    if new_percentage != old_value:
                        st.session_state.selected_items[item] = new_percentage
                        updated = True

                    st.divider()

                with col3:
                    if st.button("❌", key=f"remove_{item}"):
                        self.state_manager.remove_item(item)

            if updated:
                st.rerun()
                pass

            total = self.state_manager.total_percentage()
            if total < st.session_state.valor_porcentaje:
                st.warning(
                    f"{self.textos['mensaje_advertencia']}{st.session_state.valor_porcentaje}% / Porcentaje faltante: {abs(total-st.session_state.valor_porcentaje)}%"
                )
            elif total == st.session_state.valor_porcentaje:
                st.success(
                    f'{self.textos["mensaje_exito"]}{st.session_state.valor_porcentaje}%'
                )
            else:
                st.error(
                    f" ❗ {self.textos['mensaje_error']}{st.session_state.valor_porcentaje}% / Porcentaje excedido: {abs(st.session_state.valor_porcentaje-total)}%"
                )

            if not st.session_state.show_confirm_mat_porc:
                st.warning("⚠️ Recuerda elegir y confirmar las semanas.")

            if (
                total == st.session_state.valor_porcentaje
                and st.session_state.show_confirm_mat_porc
            ):
                if st.button("✅ Confirmar materiales y porcentajes", type="primary"):
                    st.session_state.materials_confirmed = True
                    st.session_state.show_selected_items = False
                    st.session_state.show_build_table = True
                    st.rerun()

    def render_final_table(self, seleccion: str, llave=True):
        """Renderiza la tabla final después de seleccionar los meses."""
        if st.session_state.get("show_build_table", False):
            df = pd.DataFrame(st.session_state.rows)
            df_completo, df_imprimir_sin_duplicados = self.calculos_preparaciones(
                df=df, seleccion=seleccion, llave=llave
            )
            self.utils.crear_boton_exportar(df_imprimir_sin_duplicados)

            return df_completo

    def calculos_preparaciones(self, df: pd.DataFrame, seleccion, llave=True):
        """Lógica de cálculos de preparaciones (mantenido igual que tu versión original)."""
        contactos_x_dia = self.config_loader.dict_cols_prep["contactos_dia"]
        total_degustaciones = self.config_loader.dict_cols_adicionales[
            "total_degustaciones"
        ]
        gramos_ml_contacto = self.config_loader.dict_cols_prep["gramos_ml_contacto"]
        gr_ml_empaque = self.config_loader.dict_cols_adicionales["gr_ml_empaque"]
        muest_empaque = self.config_loader.dict_cols_adicionales["muestras_x_empaque"]

        df_trabajar = StreamlitRenderer.seleccionar_df(self, seleccion=seleccion)

        df_trabajar.loc[:, "Material"] = df_trabajar[self.cod_descrp_x_material]

        for cada_ref, cada_porcentaje in st.session_state.selected_items.items():
            ref_data = df_trabajar[df_trabajar[self.cod_descrp_x_material] == cada_ref]

            contactos_por_dia = float(ref_data[contactos_x_dia].iloc[0])

            df[total_degustaciones] = (
                df["Cupos Impulso"]
                * contactos_por_dia
                * st.session_state.selected_month
                * 6
            ).astype(int)

            if seleccion == self.PREPARACION:
                gramos_ml_por_contacto = float(ref_data[gramos_ml_contacto].iloc[0])
                gr_ml_por_empaque = float(ref_data[gr_ml_empaque].iloc[0])

                df[cada_ref] = (
                    df[total_degustaciones]
                    * (cada_porcentaje / 100)
                    * gramos_ml_por_contacto
                    / gr_ml_por_empaque
                ).astype(int)

            elif seleccion == self.MUESTRAS:
                muest_x_empaque = float(ref_data[muest_empaque].iloc[0])

                df[cada_ref] = (
                    df[total_degustaciones] * (cada_porcentaje / 100) / muest_x_empaque
                ).astype(int)

        if llave:

            st.markdown(f"## Resultados finales: ")

            df = self.utils.transformar_estructura(
                df=df,
                columnas_referencia=[
                    "Regional",
                    "Documento 1",
                    "Documento 2",
                    "Cupos Impulso",
                    "Cantidad de degustaciones",
                ],
            )

            # Ordenar con base en la Regional
            df_final_reorder = df.sort_values(by="Regional", inplace=False)

            df.rename(
                columns={"Cantidad de degustaciones": "Contactos esperados"},
                inplace=True,
            )

            df_imprimir = df[
                [
                    "Regional",
                    "Documento 1",
                    "Documento 2",
                    "Cupos Impulso",
                    "Contactos esperados",
                ]
            ]

            df_imprimir_sin_duplicados = df_imprimir.drop_duplicates()
            st.dataframe(df_imprimir_sin_duplicados)

            df_final_reorder = self.utils.left_merge_on_columns(
                df1=df_final_reorder,
                df2=df_trabajar[self.config_loader.config["cols_seleccionar"]],
                key_columns=["Material"],
            )
            df_final_reorder.loc[:, "Dirección"] = ""

            df_final_replace = self.utils.reemplazar_columna_en_funcion_de_otra(
                df=df_final_reorder,
                nom_columna_a_reemplazar="Dirección",
                nom_columna_de_referencia="Regional",
                mapeo=self.config_loader.config["dict_cedis"],
            )

            df_final_select = self.utils.Seleccionar_columnas_pd(
                df=df_final_replace,
                cols_elegidas=self.config_loader.config["lista_columnas_finales"],
            )

        return df_final_select, df_imprimir_sin_duplicados

    def _render_process(self, process_type):
        """Maneja la renderización completa de un proceso individual."""
        self.render_add_row_button()
        self.render_rows()
        self.render_material_selection(seleccion=process_type)
        df_final = self.render_final_table(seleccion=process_type)

        # Si hay un resultado, guardarlo en la lista de session_state
        if df_final is not None:
            st.session_state["resultados"] = [
                (tipo, df)
                for tipo, df in st.session_state["resultados"]
                if tipo != process_type
            ]
            st.session_state["resultados"].append((process_type, df_final))

        return df_final

    def render(self):
        """Ejecuta la renderización principal de la interfaz."""
        self.render_sidebar()

        if st.session_state.get("show_preparation", False):
            self._render_process(self.PREPARACION)

        if st.session_state.get("show_muestras", False):
            self._render_process(self.MUESTRAS)

        if st.session_state.get("show_results", False):
            st.write("### Producto requerido:")
            for tipo, df in st.session_state["resultados"]:
                st.write(f"#### {tipo}")
                st.dataframe(df)
                self.utils.crear_boton_exportar(
                    df, filename=f"Selecciones_{tipo}_finales.xlsx"
                )

            if len(st.session_state["resultados"]) > 1:
                dataframes = [df for (tipo, df) in st.session_state["resultados"]]

                # Concatenar todos los DataFrames
                df_combinado = pd.concat(dataframes, axis=0, ignore_index=True)

                # Limpiar valores nulos y formatear
                df_combinado = df_combinado.dropna(subset=["Cantidad"]).reset_index(
                    drop=True
                )

                st.divider()
                st.markdown("## Resultados combinados")
                
                df_combinado_reorder = df_combinado.sort_values(
                    by=["Regional", "Documento 1"], ascending=[True, True]
                )
                st.dataframe(df_combinado_reorder)

                self.utils.crear_boton_exportar(
                    df_combinado_reorder, filename="Selecciones_finales.xlsx"
                )
