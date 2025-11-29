import os
import shutil
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from converter import MSGtoPDFConverter
import zipfile
from pathlib import Path

app = Flask(__name__)
app.secret_key = 'msg-to-pdf-converter-secret-key-2024'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 MB max

# Configuración de directorios
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'msg'}

# Crear directorios si no existen
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER


def allowed_file(filename):
    """Verifica si el archivo tiene una extensión permitida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def cleanup_folders():
    """Limpia las carpetas de uploads y outputs"""
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f'Error al eliminar {file_path}: {e}')


@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/convert', methods=['POST'])
def convert():
    """Procesa la conversión de archivos .msg a PDF"""

    # Verificar si se enviaron archivos
    if 'files[]' not in request.files:
        flash('No se seleccionaron archivos', 'error')
        return redirect(url_for('index'))

    files = request.files.getlist('files[]')

    # Filtrar archivos vacíos
    files = [f for f in files if f.filename != '']

    if not files:
        flash('No se seleccionaron archivos válidos', 'error')
        return redirect(url_for('index'))

    # Limpiar carpetas antes de procesar
    cleanup_folders()

    # Guardar archivos subidos
    uploaded_files = []
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            uploaded_files.append(filepath)
        else:
            flash(f'Archivo no permitido: {file.filename}', 'warning')

    if not uploaded_files:
        flash('No hay archivos .msg válidos para convertir', 'error')
        return redirect(url_for('index'))

    # Convertir archivos
    converter = MSGtoPDFConverter()
    results = converter.convert_multiple(uploaded_files, app.config['OUTPUT_FOLDER'])

    # Contar éxitos y fallos
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]

    # Si solo hay un archivo, descargarlo directamente
    if len(successful) == 1 and len(failed) == 0:
        pdf_path = successful[0]['pdf_path']
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=os.path.basename(pdf_path),
            mimetype='application/pdf'
        )

    # Si hay múltiples archivos exitosos, crear un ZIP
    if len(successful) > 1:
        zip_path = os.path.join(app.config['OUTPUT_FOLDER'], 'converted_pdfs.zip')
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for result in successful:
                zipf.write(result['pdf_path'], os.path.basename(result['pdf_path']))

        return send_file(
            zip_path,
            as_attachment=True,
            download_name='converted_pdfs.zip',
            mimetype='application/zip'
        )

    # Mostrar resultados
    return render_template('results.html', results=results, successful=len(successful), failed=len(failed))


@app.route('/download/<filename>')
def download_file(filename):
    """Descarga un archivo PDF específico"""
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=filename)
    else:
        flash('Archivo no encontrado', 'error')
        return redirect(url_for('index'))


@app.errorhandler(413)
def too_large(e):
    """Maneja archivos demasiado grandes"""
    flash('El archivo es demasiado grande. Tamaño máximo: 100 MB', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    print("=" * 60)
    print("MSG to PDF Converter - Servidor iniciado")
    print("=" * 60)
    print("Accede a la aplicación en: http://localhost:5000")
    print("Presiona CTRL+C para detener el servidor")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
