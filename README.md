# 📧➡️📄 MSG to PDF Converter

Una herramienta web moderna y fácil de usar para convertir archivos `.msg` (correos electrónicos de Microsoft Outlook) a formato PDF.

## ✨ Características

- 🚀 **Conversión rápida**: Convierte archivos .msg a PDF en segundos
- 📦 **Carga múltiple**: Sube y convierte varios archivos a la vez
- 💎 **Interfaz moderna**: Diseño intuitivo y atractivo con drag & drop
- 📥 **Descarga automática**: Descarga individual o en ZIP para múltiples archivos
- 🔒 **Procesamiento local**: Todos los archivos se procesan en tu servidor
- 📋 **Información completa**: Preserva asunto, remitente, destinatarios, fecha y cuerpo del mensaje
- 📎 **Detecta adjuntos**: Muestra información sobre archivos adjuntos incluidos en el correo

## 🛠️ Requisitos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

## 📦 Instalación

1. **Clona el repositorio**:
```bash
git clone https://github.com/Potiavvv/instagram-botter.git
cd instagram-botter
```

2. **Instala las dependencias**:
```bash
pip install -r requirements.txt
```

## 🚀 Uso

1. **Inicia el servidor**:
```bash
python app.py
```

2. **Abre tu navegador** y accede a:
```
http://localhost:5000
```

3. **Convierte tus archivos**:
   - Haz clic en el área de carga o arrastra archivos .msg
   - Selecciona uno o varios archivos .msg
   - Haz clic en "Convertir a PDF"
   - Los archivos se descargarán automáticamente

## 📁 Estructura del Proyecto

```
msg-to-pdf-converter/
│
├── app.py                 # Aplicación Flask principal
├── converter.py           # Lógica de conversión MSG → PDF
├── requirements.txt       # Dependencias del proyecto
├── README.md             # Documentación
│
├── templates/            # Plantillas HTML
│   ├── index.html       # Página principal
│   └── results.html     # Página de resultados
│
├── static/              # Archivos estáticos (CSS, JS, imágenes)
├── uploads/             # Carpeta temporal para archivos subidos
└── outputs/             # Carpeta temporal para PDFs generados
```

## 🔧 Tecnologías Utilizadas

- **Flask**: Framework web de Python
- **extract-msg**: Librería para leer archivos .msg
- **ReportLab**: Generación de documentos PDF
- **HTML/CSS/JavaScript**: Interfaz de usuario moderna

## 📝 Características del PDF Generado

El PDF generado incluye:

- ✉️ **Asunto** del correo electrónico
- 👤 **Remitente** (De:)
- 📧 **Destinatarios** (Para:)
- 📋 **Copia** (CC:) si existe
- 📅 **Fecha** del mensaje
- 📄 **Cuerpo** del mensaje con formato
- 📎 **Lista de archivos adjuntos** con tamaño

## ⚙️ Configuración

Puedes modificar la configuración en `app.py`:

```python
# Tamaño máximo de archivo (100 MB por defecto)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

# Puerto del servidor (5000 por defecto)
app.run(debug=True, host='0.0.0.0', port=5000)
```

## 🛡️ Seguridad

- Los archivos se procesan localmente en el servidor
- Los archivos temporales se limpian automáticamente después de cada conversión
- Solo se aceptan archivos con extensión `.msg`
- Límite de tamaño de archivo configurable

## 🐛 Solución de Problemas

### Error al instalar dependencias
```bash
# En Windows, puede que necesites:
pip install --upgrade pip
pip install -r requirements.txt
```

### Error de puerto en uso
```bash
# El puerto 5000 está ocupado, cambia el puerto en app.py
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Error al leer archivos .msg
- Asegúrate de que el archivo .msg sea válido
- Algunos archivos .msg corruptos pueden no convertirse correctamente

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Para cambios importantes:

1. Haz un fork del proyecto
2. Crea una rama para tu característica (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Creado con ❤️ por el equipo de desarrollo

## 🙏 Agradecimientos

- [extract-msg](https://github.com/TeamMsgExtractor/msg-extractor) - Por la librería de extracción de .msg
- [ReportLab](https://www.reportlab.com/) - Por la generación de PDFs
- [Flask](https://flask.palletsprojects.com/) - Por el framework web

---

**¿Problemas o sugerencias?** Abre un [issue](../../issues) en GitHub.
