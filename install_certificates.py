import ssl
import certifi
import os
import shutil

print("Ubicación actual de certificados:", certifi.where())

# Ruta destino en la carpeta SSL de Python
dst_path = os.path.join(os.path.dirname(ssl.__file__), "cacert.pem")

# Copiar el archivo cacert.pem si no está en el destino
if not os.path.exists(dst_path):
    shutil.copyfile(certifi.where(), dst_path)
    print(f"✅ Certificado copiado exitosamente a: {dst_path}")
else:
    print("✅ El certificado ya existe en el destino.")
