#!/usr/bin/env python3
"""
LibreOffice Headless Conversion Service - Windows Version
Handles DOCX ↔ HTML conversions with style preservation
"""

import os
import sys
import tempfile
import shutil
import subprocess
import json
import hashlib
from pathlib import Path
from flask import Flask, request, jsonify, send_file
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

class LibreOfficeConverter:
    def __init__(self):
        self.soffice_port = 2002
        self.libreoffice_path = r"C:\Program Files\LibreOffice\program\soffice.exe"
        self.start_libreoffice_service()
    
    def start_libreoffice_service(self):
        """Start LibreOffice in headless mode on Windows"""
        try:
            # Kill any existing LibreOffice processes (Windows)
            subprocess.run(['taskkill', '/F', '/IM', 'soffice.exe'], capture_output=True, shell=True)
            subprocess.run(['taskkill', '/F', '/IM', 'soffice.bin'], capture_output=True, shell=True)
            time.sleep(2)
            
            # Start LibreOffice headless service
            cmd = [
                self.libreoffice_path,
                '--headless',
                '--invisible',
                '--nocrashreport',
                '--nodefault',
                '--nofirststartwizard',
                '--nologo',
                '--norestore',
                f'--accept=socket,host=localhost,port={self.soffice_port};urp;StarOffice.ServiceManager'
            ]
            
            subprocess.Popen(cmd, shell=True)
            time.sleep(5)  # Wait for service to start
            logger.info("LibreOffice service started on Windows")
            
        except Exception as e:
            logger.error(f"Failed to start LibreOffice service: {e}")
    
    def simple_docx_to_html(self, docx_path, html_path):
        """Simple DOCX to HTML conversion using LibreOffice command line"""
        try:
            cmd = [
                self.libreoffice_path,
                '--headless',
                '--convert-to', 'html',
                '--outdir', str(Path(html_path).parent),
                docx_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                # Rename the output file to match expected name
                output_file = Path(html_path).parent / f"{Path(docx_path).stem}.html"
                if output_file.exists():
                    shutil.move(str(output_file), html_path)
                    return True
            
            logger.error(f"Conversion failed: {result.stderr}")
            return False
            
        except Exception as e:
            logger.error(f"DOCX to HTML conversion failed: {e}")
            return False
    
    def simple_html_to_docx(self, html_path, docx_path):
        """Simple HTML to DOCX conversion using LibreOffice command line"""
        try:
            cmd = [
                self.libreoffice_path,
                '--headless',
                '--convert-to', 'docx',
                '--outdir', str(Path(docx_path).parent),
                html_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                # Rename the output file to match expected name
                output_file = Path(docx_path).parent / f"{Path(html_path).stem}.docx"
                if output_file.exists():
                    shutil.move(str(output_file), docx_path)
                    return True
            
            logger.error(f"Conversion failed: {result.stderr}")
            return False
            
        except Exception as e:
            logger.error(f"HTML to DOCX conversion failed: {e}")
            return False

# Initialize converter
converter = LibreOfficeConverter()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'LibreOffice Conversion Service',
        'version': '1.0.0',
        'timestamp': time.time()
    })

@app.route('/convert/docx-to-html', methods=['POST'])
def convert_docx_to_html():
    """Convert DOCX to HTML"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Create temporary files
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as docx_temp:
            file.save(docx_temp.name)
            docx_path = docx_temp.name
        
        with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as html_temp:
            html_path = html_temp.name
        
        # Convert DOCX to HTML
        success = converter.simple_docx_to_html(docx_path, html_path)
        
        if success and os.path.exists(html_path):
            with open(html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Cleanup
            os.unlink(docx_path)
            os.unlink(html_path)
            
            return jsonify({
                'success': True,
                'html': html_content,
                'metadata': {
                    'originalSize': len(file.read()),
                    'convertedSize': len(html_content),
                    'processingTime': time.time()
                }
            })
        else:
            return jsonify({'error': 'Conversion failed'}), 500
            
    except Exception as e:
        logger.error(f"Error in docx-to-html conversion: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/convert/html-to-docx', methods=['POST'])
def convert_html_to_docx():
    """Convert HTML to DOCX"""
    try:
        data = request.get_json()
        if not data or 'html' not in data:
            return jsonify({'error': 'No HTML content provided'}), 400
        
        html_content = data['html']
        
        # Create temporary files
        with tempfile.NamedTemporaryFile(suffix='.html', delete=False, mode='w', encoding='utf-8') as html_temp:
            html_temp.write(html_content)
            html_path = html_temp.name
        
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as docx_temp:
            docx_path = docx_temp.name
        
        # Convert HTML to DOCX
        success = converter.simple_html_to_docx(html_path, docx_path)
        
        if success and os.path.exists(docx_path):
            return send_file(
                docx_path,
                as_attachment=True,
                download_name='converted.docx',
                mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            )
        else:
            return jsonify({'error': 'Conversion failed'}), 500
            
    except Exception as e:
        logger.error(f"Error in html-to-docx conversion: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/convert/batch', methods=['POST'])
def batch_convert():
    """Batch convert multiple DOCX files"""
    try:
        files = request.files.getlist('files')
        if not files:
            return jsonify({'error': 'No files provided'}), 400
        
        results = []
        for file in files:
            if file.filename == '':
                continue
                
            # Process each file
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as docx_temp:
                file.save(docx_temp.name)
                docx_path = docx_temp.name
            
            with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as html_temp:
                html_path = html_temp.name
            
            success = converter.simple_docx_to_html(docx_path, html_path)
            
            if success and os.path.exists(html_path):
                with open(html_path, 'r', encoding='utf-8') as f:
                    html_content = f.read()
                
                results.append({
                    'filename': file.filename,
                    'success': True,
                    'html': html_content
                })
            else:
                results.append({
                    'filename': file.filename,
                    'success': False,
                    'error': 'Conversion failed'
                })
            
            # Cleanup
            os.unlink(docx_path)
            if os.path.exists(html_path):
                os.unlink(html_path)
        
        return jsonify({
            'success': True,
            'results': results,
            'total': len(files),
            'successful': len([r for r in results if r['success']])
        })
        
    except Exception as e:
        logger.error(f"Error in batch conversion: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting LibreOffice Conversion Service on Windows...")
    print("Service will be available at: http://localhost:8081")
    app.run(host='0.0.0.0', port=8081, debug=False)
