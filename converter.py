import os
import tempfile
from pathlib import Path
import extract_msg
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from datetime import datetime


class MSGtoPDFConverter:
    """Convertidor de archivos .msg (Microsoft Outlook) a PDF"""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Configura estilos personalizados para el PDF"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1a73e8'),
            spaceAfter=12,
            bold=True
        ))

        self.styles.add(ParagraphStyle(
            name='FieldLabel',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#5f6368'),
            bold=True
        ))

        self.styles.add(ParagraphStyle(
            name='FieldValue',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6
        ))

    def extract_msg_data(self, msg_path):
        """Extrae datos del archivo .msg"""
        try:
            msg = extract_msg.Message(msg_path)

            data = {
                'subject': msg.subject or 'Sin asunto',
                'sender': msg.sender or 'Desconocido',
                'to': msg.to or 'No especificado',
                'cc': msg.cc or '',
                'date': msg.date or 'Fecha desconocida',
                'body': msg.body or 'Sin contenido',
                'attachments': []
            }

            # Obtener información de adjuntos si existen
            if msg.attachments:
                for attachment in msg.attachments:
                    data['attachments'].append({
                        'filename': attachment.longFilename or attachment.shortFilename,
                        'size': len(attachment.data) if hasattr(attachment, 'data') else 0
                    })

            msg.close()
            return data

        except Exception as e:
            raise Exception(f"Error al leer el archivo .msg: {str(e)}")

    def _format_file_size(self, size_bytes):
        """Formatea el tamaño del archivo en formato legible"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

    def _clean_text(self, text):
        """Limpia el texto para evitar problemas con caracteres especiales en PDF"""
        if not text:
            return ""
        # Reemplazar caracteres problemáticos
        text = str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return text

    def convert_to_pdf(self, msg_path, output_pdf_path):
        """Convierte un archivo .msg a PDF"""
        try:
            # Extraer datos del mensaje
            data = self.extract_msg_data(msg_path)

            # Crear el PDF
            doc = SimpleDocTemplate(
                output_pdf_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18,
            )

            # Contenedor para los elementos del PDF
            elements = []

            # Título
            title = Paragraph("Correo Electrónico", self.styles['CustomTitle'])
            elements.append(title)
            elements.append(Spacer(1, 0.2 * inch))

            # Información del correo en formato tabla
            email_data = [
                ['Asunto:', self._clean_text(data['subject'])],
                ['De:', self._clean_text(data['sender'])],
                ['Para:', self._clean_text(data['to'])],
            ]

            if data['cc']:
                email_data.append(['CC:', self._clean_text(data['cc'])])

            email_data.append(['Fecha:', self._clean_text(str(data['date']))])

            # Crear tabla con los datos del correo
            table = Table(email_data, colWidths=[1.5*inch, 5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f1f3f4')),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#5f6368')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dadce0'))
            ]))

            elements.append(table)
            elements.append(Spacer(1, 0.3 * inch))

            # Adjuntos si existen
            if data['attachments']:
                attachments_title = Paragraph("Archivos Adjuntos:", self.styles['FieldLabel'])
                elements.append(attachments_title)
                elements.append(Spacer(1, 0.1 * inch))

                for att in data['attachments']:
                    size_str = self._format_file_size(att['size'])
                    att_text = f"📎 {self._clean_text(att['filename'])} ({size_str})"
                    att_para = Paragraph(att_text, self.styles['Normal'])
                    elements.append(att_para)

                elements.append(Spacer(1, 0.2 * inch))

            # Cuerpo del mensaje
            body_title = Paragraph("Mensaje:", self.styles['FieldLabel'])
            elements.append(body_title)
            elements.append(Spacer(1, 0.1 * inch))

            # Dividir el cuerpo en párrafos
            body_text = self._clean_text(data['body'])
            paragraphs = body_text.split('\n')

            for para_text in paragraphs:
                if para_text.strip():
                    para = Paragraph(para_text.strip(), self.styles['FieldValue'])
                    elements.append(para)
                else:
                    elements.append(Spacer(1, 0.1 * inch))

            # Construir el PDF
            doc.build(elements)

            return True, f"Convertido exitosamente: {os.path.basename(msg_path)}"

        except Exception as e:
            return False, f"Error al convertir {os.path.basename(msg_path)}: {str(e)}"

    def convert_multiple(self, msg_files, output_dir):
        """Convierte múltiples archivos .msg a PDF"""
        results = []

        for msg_file in msg_files:
            try:
                # Generar nombre del archivo PDF
                base_name = Path(msg_file).stem
                pdf_name = f"{base_name}.pdf"
                output_path = os.path.join(output_dir, pdf_name)

                # Convertir
                success, message = self.convert_to_pdf(msg_file, output_path)

                results.append({
                    'filename': os.path.basename(msg_file),
                    'success': success,
                    'message': message,
                    'pdf_path': output_path if success else None
                })

            except Exception as e:
                results.append({
                    'filename': os.path.basename(msg_file),
                    'success': False,
                    'message': f"Error: {str(e)}",
                    'pdf_path': None
                })

        return results
