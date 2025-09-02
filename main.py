import streamlit as st
import os
import utils 
from config_loader import ConfigLoader
from session_state_manager import SessionStateManager
from streamlit_renderer import StreamlitRenderer


class StreamlitApp:
    def __init__(self):
        self.config_loader = ConfigLoader(utils=utils)
        self.state_manager = SessionStateManager()
        self.renderer = StreamlitRenderer(self.config_loader, self.state_manager, utils)

    def render(self):
        self.renderer.render()

if __name__ == "__main__":
    import requests
    utils.setup_ui()
    url = "https://script.google.com/macros/s/AKfycbxrLMi97hhKLNp6aL0a6fumxo6TvZvXX58bX1WaSSesF5aoKcfdMOUnCSHa7wGE62ApMQ/exec"

    try:
        response = requests.get(url)
        print("✅ Conexión HTTPS exitosa:", response.status_code)
    except requests.exceptions.SSLError as ssl_err:
        print("❌ Error de certificado SSL:", ssl_err)
    except Exception as e:
        print("❌ Otro error:", e)

    utils.lectura_auxiliares_css_js(nom_modulo="styles.css")
    utils.lectura_auxiliares_css_js(nom_modulo="scripts.js")
    app = StreamlitApp()
    app.render()
    