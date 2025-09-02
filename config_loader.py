class ConfigLoader:
    """
    Clase responsable de cargar la configuración inicial y los datos necesarios para la aplicación.

    Args:
        utils (module): Módulo que contiene funciones auxiliares como `fetch_data_from_url` y `json_a_dataframe`.
        config_file (str): Ruta al archivo de configuración (por defecto, "config.yml").
    """

    def __init__(self, utils, config_file="config.yml"):
        """
        Inicializa la clase cargando la configuración y preparando los datos iniciales.

        Args:
            utils (module): Módulo con funciones auxiliares.
            config_file (str): Ruta al archivo de configuración.
        """
        self.utils = utils
        self.config = self.utils.procesar_configuracion(
            nom_archivo_configuracion=config_file
        )

        # Cargar valores de config en atributos
        self.dict_cols_adicionales = self.config["dict_cols"]["cols_adicionales"]
        self.dict_cols_prep = self.config["dict_cols"]["cols_df_preparacion"]
        self.dict_cols_mues = self.config["dict_cols"]["cols_df_muestras"]
        self.dict_cols_concat = self.config["dict_cols"]["cols_concat"]
        self.df_prep, self.df_mues = self._load_data()
        self._modified_preparacion_df = self.get_modified_preparacion_df(
            df=self.df_prep
        )
        self._modified_muestras_df = self.get_modified_preparacion_df(
            self.df_mues, True
        )
        self.textos = self.config["textos"]  # Cargar textos

    def _load_data(self):
        """
        Carga los datos desde una fuente externa especificada en la configuración.

        Realiza una solicitud HTTP GET a la URL definida en la configuración y convierte
        los datos obtenidos (en formato JSON) en un DataFrame.

        Returns:
            pd.DataFrame: DataFrame con los datos cargados y procesados.

        Raises:
            requests.exceptions.RequestException: Si ocurre un error al realizar la solicitud HTTP.
            ValueError: Si los datos no están en un formato JSON válido.
        """
        data = self.utils.fetch_data_from_url(url=self.config["url_app_apscritp"])

        df_preparacion = self.utils.json_a_dataframe(data=data["Preparación"])
        df_muestras = self.utils.json_a_dataframe(data=data["Muestras"])

        return df_preparacion, df_muestras

    def get_modified_preparacion_df(self, df, muestras=False):
        """
        Transforma el DataFrame de preparación aplicando concatenaciones de columnas.

        Recorre las columnas especificadas en la configuración y concatena sus valores
        en nuevas columnas, según las reglas definidas.

        Returns:
            pd.DataFrame: DataFrame modificado con las columnas concatenadas.
        """
        if muestras:
            del self.dict_cols_concat["gramos_mililitros_x_empaque"]

        for cada_key, list_values in self.dict_cols_concat.items():
            usar_sep = cada_key == self.dict_cols_adicionales["cod_desp_x_mat"]

            df = self.utils.concatenar_columnas_pd(
                dataframe=df,
                cols_elegidas=list_values,
                nueva_columna=cada_key,
                usar_separador=usar_sep,
            )
        return df

