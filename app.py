from flask import redirect, url_for, render_template
from flask import Flask, render_template, request, session, redirect, url_for
#from flask_sqlalchemy import SQLAlchemy
# from sqlalchemy import create_engine
from flask import Flask, request, jsonify
# from flask_debugtoolbar import DebugToolbarExtension
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import threading
import time
import serial
from datetime import datetime
from serial import Serial
import requests
import json
from datetime import datetime
from  export import mySerialport
import sqlite3
import tkinter as tk
import platform
import socket
import random
import string
import subprocess
import re
import numpy as np
import paho.mqtt.client as mqtt
import logging
import os
from flask_cors import CORS

import tempfile
import os
    



import logging
logging.basicConfig(level=logging.DEBUG)




#import usb.core
#import usb.util    

#import win32api
#import win32file

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root@127.0.0.1:3306/laravel'  # Default connection
app.config['SECRET_KEY'] = '1212121212'  # Replace with a strong secret key
app.debug = True

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


# Single CORS header setup - ONLY ONCE
@app.after_request
def add_cors_headers(response):
    # Remove any existing CORS headers
    response.headers.pop('Access-Control-Allow-Origin', None)
    response.headers.pop('Access-Control-Allow-Headers', None)
    response.headers.pop('Access-Control-Allow-Methods', None)
    response.headers.pop('Access-Control-Allow-Credentials', None)
    
    # Set fresh headers
    response.headers['Access-Control-Allow-Origin'] = 'http://localhost:3000'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    return response

# DebugToolbarExtension(app)

# brokerIp = subprocess.run(["nmblookup", "MNFLAPTOP"], capture_output=True, text=True)
# output = brokerIp.stdout.strip()
# output1 = result.output.strip() 
# new_url = output1.split()[0] # Strip to remove extra whitespace/newlines
        
       

            





# db = SQLAlchemy(app)


#class Users(db.Model):
    #id = db.Column(db.Integer, primary_key=True)
    #name = db.Column(db.String(50), nullable=False)
    #email = db.Column(db.String(50), nullable=False, unique=True)
    #password = db.Column(db.String(50), nullable=False)
    #userId = db.Column(db.String(50), nullable=False, unique=True)
    #other = db.Column(db.String(50), nullable=False)
    #created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    #updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


DATABASE = 'database.db'



"""
print_api.py  —  Drop this into your existing Flask app (or register as a Blueprint)
Endpoints:
  POST /api/print    — render labels and send to XPrinter 350B via CUPS/lpr
  GET  /api/settings — fetch current label size settings
  POST /api/settings — save label size settings
"""

import json
import os
import subprocess
import tempfile
from pathlib import Path

from flask import Blueprint, jsonify, request

# pip install Pillow
from PIL import Image, ImageDraw, ImageFont

from flask import Blueprint, Flask, request, jsonify
from pathlib import Path
from flask_cors import CORS
import json

# ========== BLUEPRINT DEFINITION (TOP) ==========
print_bp = Blueprint("print_bp", __name__)

# ========== SETTINGS FILE ==========
SETTINGS_FILE = Path(__file__).parent / "print_settings.json"
DEFAULT_SETTINGS = {
    "printer_name": "",
    "label_width_mm": 60,
    "label_height_mm": 40,
    "dpi": 203,
}

def _load_settings():
    if not SETTINGS_FILE.exists():
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r") as f:
            data = json.load(f)
            merged = DEFAULT_SETTINGS.copy()
            merged.update(data)
            return merged
    except:
        return DEFAULT_SETTINGS.copy()

def _save_settings(settings):
    current = _load_settings()
    current.update(settings)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(current, f, indent=2)

def _render_label(label_data, settings):
    # Your label rendering logic here
    from PIL import Image, ImageDraw, ImageFont
    width = int(settings["label_width_mm"] * settings["dpi"] / 25.4)
    height = int(settings["label_height_mm"] * settings["dpi"] / 25.4)
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), label_data.get("product_name", ""), fill="black")
    return img

def _send_to_printer(img, settings):
    # Your printer sending logic here
    img.save("/tmp/label.png")
    import subprocess
    subprocess.run(["lp", "/tmp/label.png"])

# ========== ROUTES (ALL DEFINED HERE BEFORE REGISTRATION) ==========
@print_bp.route("/api/settings", methods=["GET"])
def get_settings():
    return jsonify(_load_settings())

@print_bp.route("/api/settings", methods=["POST"])
def save_settings():
    body = request.get_json(force=True, silent=True) or {}
    allowed = {"printer_name", "label_width_mm", "label_height_mm", "dpi"}
    filtered = {k: v for k, v in body.items() if k in allowed}
    if not filtered:
        return jsonify({"error": "No valid fields provided"}), 400
    _save_settings(filtered)
    return jsonify({"ok": True, "settings": _load_settings()})

@print_bp.route("/print/api/print", methods=["POST"])
def print_labels():
    body = request.get_json(force=True, silent=True)
    if not body:
        return jsonify({"error": "Invalid JSON"}), 400

    copies = max(1, min(int(body.get("copies", 1)), 100))
    label_data = body.get("label", {})
    settings = _load_settings()

    errors = []
    printed = 0
    for i in range(copies):
        try:
            img = _render_label(label_data, settings)
            _send_to_printer(img, settings)
            printed += 1
        except Exception as e:
            errors.append(f"Copy {i + 1}: {str(e)}")

    status = 200 if not errors else (207 if printed > 0 else 500)
    return jsonify({
        "printed": printed,
        "copies_requested": copies,
        "errors": errors,
    }), status


def get_printer_settings():
    """Get printer settings from database"""
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT labelWidth, labelHeight, printerName FROM settings WHERE id = 1')
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "printer_name": row[2] if row[2] else "",
                "label_width_mm": int(row[0]) if row[0] else 60,
                "label_height_mm": int(row[1]) if row[1] else 40,
                "dpi": 203
            }
        else:
            return {
                "printer_name": "",
                "label_width_mm": 60,
                "label_height_mm": 40,
                "dpi": 203
            }
    except Exception as e:
        print(f"Error getting printer settings: {e}")
        return {
            "printer_name": "",
            "label_width_mm": 60,
            "label_height_mm": 40,
            "dpi": 203
        }







@app.route('/api/machines-by-process', methods=['GET'])
def get_machines_by_process():
    try:
        # Get process from settings
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT Process FROM settings WHERE id = 1')
        row = cursor.fetchone()
        conn.close()
        
        # Get all machines from page-data
        import requests
        response = requests.get('http://localhost:5000/page-data')
        if response.status_code != 200:
            return jsonify({'error': 'Failed to fetch machines'}), 500
        
        page_data = response.json()
        all_machines = page_data.get('machines', [])
        
        # If no process setting or process is empty, return all machines
        if not row or not row[0] or row[0] == '':
            return jsonify({
                'process': 'none',
                'machines': all_machines,
                'count': len(all_machines),
                'message': 'No process set, showing all machines'
            })
        
        process_setting = row[0]
        filtered_machines = []
        
        # Check if process is for Extruding Top
        if process_setting == 'machineExTop':
            for machine in all_machines:
                name = machine['name']
                # Show machines that have "Extruder" and "Top" in name
                if 'Extruder' in name and 'Top' in name:
                    filtered_machines.append(machine)
        
        # Check if process is for Extruding Bottom
        elif process_setting == 'machineExBottom':
            for machine in all_machines:
                name = machine['name']
                # Show machines that have "Extruder" and "Bottom" in name
                if 'Extruder' in name and 'Bottom' in name:
                    filtered_machines.append(machine)
        
        # Check if process is for Bagging Top
        elif process_setting == 'machineBagTop':
            for machine in all_machines:
                name = machine['name']
                # Show machines that don't have "Extruder" but have "Top" in name
                if 'Extruder' not in name and 'Top' in name:
                    filtered_machines.append(machine)
        
        # Check if process is for Bagging Bottom
        elif process_setting == 'machineBagBottom':
            for machine in all_machines:
                name = machine['name']
                # Show machines that don't have "Extruder" but have "Bottom" in name
                if 'Extruder' not in name and 'Bottom' in name:
                    filtered_machines.append(machine)
        
        # If no machines match the filter, return all machines
        if not filtered_machines:
            filtered_machines = all_machines
        
        return jsonify({
            'process': process_setting,
            'machines': filtered_machines,
            'count': len(filtered_machines)
        })
        
    except Exception as e:
        print(f"Error in get_machines_by_process: {e}")
        return jsonify({'error': str(e)}), 500



def _load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE) as f:
                data = json.load(f)
                # Merge with defaults so new keys always exist
                return {**DEFAULT_SETTINGS, **data}
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()


def _save_settings(data: dict) -> None:
    merged = {**_load_settings(), **data}
    with open(SETTINGS_FILE, "w") as f:
        json.dump(merged, f, indent=2)


# ── mm → pixels helper ─────────────────────────────────────────────────────────
def _mm_to_px(mm: float, dpi: int) -> int:
    return int(mm * dpi / 25.4)


# ── Label renderer ─────────────────────────────────────────────────────────────
def _render_label(data: dict, settings: dict) -> Image.Image:
    """
    Render one label as a PIL Image.
    data keys expected (all optional — falls back to empty string):
      product_name, packaging, packer, job_id, date_string,
      shift, barcode_value, show_date, show_micron, special_text
    """
    dpi = settings["dpi"]
    w_px = _mm_to_px(settings["label_width_mm"], dpi)
    h_px = _mm_to_px(settings["label_height_mm"], dpi)

    img = Image.new("1", (w_px, h_px), 1)   # 1-bit: 1 = white, 0 = black
    draw = ImageDraw.Draw(img)

    # ── Font helpers (fall back gracefully if no TTF available) ───────────────
    def font(size: int, bold: bool = False):
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold
            else "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    margin = _mm_to_px(2, dpi)
    y = margin
    line_gap = _mm_to_px(1, dpi)

    special = (data.get("special_text") or "").strip()

    # ── Special label mode (big centred text, e.g. "REJECT") ─────────────────
    if special and special.lower() != "none":
        big = font(int(h_px * 0.35), bold=True)
        draw.text((w_px // 2, h_px // 2), special.upper(),
                  font=big, fill=0, anchor="mm")
        sub = f"{data.get('packaging', '')}   {data.get('date_string', '')}"
        small = font(int(h_px * 0.10))
        draw.text((w_px // 2, h_px - margin * 3), sub,
                  font=small, fill=0, anchor="mb")
        return img

    # ── Normal label ──────────────────────────────────────────────────────────
    product = data.get("product_name", "")
    if data.get("show_micron") is False:
        import re
        product = re.sub(r"\d+mic", "", product)

    # Product name
    f_product = font(int(h_px * 0.18), bold=True)
    draw.text((margin, y), product.upper(), font=f_product, fill=0)
    y += int(h_px * 0.18) + line_gap

    # Packaging
    packaging = data.get("packaging", "")
    f_pack = font(int(h_px * 0.13))
    draw.text((margin, y), packaging, font=f_pack, fill=0)
    y += int(h_px * 0.13) + line_gap

    # Date / packer / shift / job  (only if show_date is True)
    if data.get("show_date", True):
        info = (
            f"Date: {data.get('date_string', '')}  "
            f"Packer: {data.get('packer', '')}  "
            f"Shift: {data.get('shift', '')}  "
            f"Job: {data.get('job_id', '')}"
        )
        f_info = font(int(h_px * 0.10))
        draw.text((margin, y), info, font=f_info, fill=0)
        y += int(h_px * 0.10) + line_gap

    # Barcode  (simple Code-39 via python-barcode if installed, else skip)
    barcode_val = data.get("barcode_value", "")
    if barcode_val:
        try:
            import barcode as bc
            from barcode.writer import ImageWriter

            writer = ImageWriter()
            writer.set_options({"write_text": True, "quiet_zone": 1})
            code = bc.get("code39", barcode_val, writer=writer)

            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                tmp_path = tmp.name
            code.save(tmp_path.replace(".png", ""), options={"write_text": True})
            bc_img = Image.open(tmp_path).convert("1")
            os.unlink(tmp_path)

            # Scale barcode to fit remaining height
            remaining = h_px - y - margin
            if remaining > _mm_to_px(8, dpi):
                bc_w = w_px - 2 * margin
                bc_h = min(remaining, _mm_to_px(12, dpi))
                bc_img = bc_img.resize((bc_w, bc_h), Image.LANCZOS)
                img.paste(bc_img, (margin, y))
        except ImportError:
            # python-barcode not installed — print barcode value as text
            f_bc = font(int(h_px * 0.10), bold=True)
            draw.text((margin, y), f"* {barcode_val} *", font=f_bc, fill=0)

    return img


# ── lpr sender ────────────────────────────────────────────────────────────────
def _send_to_printer(img: Image.Image, settings: dict) -> None:
    """Save label as PNG in a temp file and spool to CUPS via lpr."""
    printer = settings.get("printer_name", "").strip()
    lpr_cmd = ["lpr"]
    if printer:
        lpr_cmd += ["-P", printer]

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        img.save(tmp_path)
        result = subprocess.run(
            lpr_cmd + [tmp_path],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            raise RuntimeError(f"lpr error: {result.stderr}")
    finally:
        os.unlink(tmp_path)


# Add this to your main app.py file (where your other routes are)

@app.route('/print_label', methods=['POST'])
def print_label():
    """
    Direct print endpoint for Raspberry Pi
    """
    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({"error": "Invalid JSON"}), 400

        copies = max(1, min(int(body.get("copies", 1)), 100))
        label_data = body.get("label", {})
        
        # Get printer settings
        settings = {
            "printer_name": "EPSON_TM_T88V",  # Change to your printer name
            "label_width": 60,
            "label_height": 40
        }
        
        # Try to get printer from database
        try:
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute('SELECT printer_name FROM settings WHERE id = 1')
            result = cursor.fetchone()
            if result and result[0]:
                settings["printer_name"] = result[0]
            cursor.close()
            conn.close()
        except:
            pass

        errors = []
        printed = 0
        
        for i in range(copies):
            try:
                # Generate the label image
                img_bytes = render_label(label_data, settings)
                # Send to printer using CUPS
                send_to_printer_cups(img_bytes, settings)
                printed += 1
            except Exception as e:
                errors.append(f"Copy {i + 1}: {str(e)}")
                app.logger.error(f"Print error: {str(e)}")

        status = 200 if not errors else (207 if printed > 0 else 500)
        return jsonify({
            "printed": printed,
            "copies_requested": copies,
            "errors": errors,
        }), status
        
    except Exception as e:
        app.logger.error(f"Print endpoint error: {str(e)}")
        return jsonify({"error": str(e)}), 500


def render_label(label_data, settings):
    """
    Render simplified label:
    - If special_text exists: ONLY special text (bold), packer, barcode
    - If no special_text: product name (bold), packer, barcode
    """
    from PIL import Image, ImageDraw, ImageFont
    import io
    
    # Create a blank image
    width = int(settings.get("label_width", 60) * 3.78)  # ~226px
    height = int(settings.get("label_height", 40) * 3.78)  # ~151px
    
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Load fonts
    try:
        font_huge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
        font_barcode = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
    except:
        font_huge = ImageFont.load_default()
        font_small = ImageFont.load_default()
        font_barcode = ImageFont.load_default()
    
    center_x = width // 2
    y_position = 20
    
    # Check if special text exists and is not empty/None
    special_text = label_data.get('special_text', '')
    
    if special_text and special_text != "None":
        # ONLY show special text - NO product name
        # Special text - Big Bold Centered
        lines = special_text.split('\n') if '\n' in special_text else [special_text]
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font_huge)
            text_width = bbox[2] - bbox[0]
            x_position = center_x - (text_width // 2)
            draw.text((x_position, y_position), line, fill='black', font=font_huge)
            y_position += 30
    else:
        # Show product name
        product_name = label_data.get('product_name', '')
        if product_name:
            bbox = draw.textbbox((0, 0), product_name, font=font_huge)
            text_width = bbox[2] - bbox[0]
            x_position = center_x - (text_width // 2)
            draw.text((x_position, y_position), product_name, fill='black', font=font_huge)
            y_position += 35
    
    # Add spacing
    y_position += 20
    
    # Packer - small text
    packer = label_data.get('packer', '')
    if packer:
        bbox = draw.textbbox((0, 0), f"Packer: {packer}", font=font_small)
        text_width = bbox[2] - bbox[0]
        x_position = center_x - (text_width // 2)
        draw.text((x_position, y_position), f"Packer: {packer}", fill='black', font=font_small)
        y_position += 35
    
    # Barcode Area
    barcode_value = label_data.get('barcode_value', '')
    
    # Draw barcode box
    barcode_box_top = y_position
    barcode_box_height = 45
    draw.rectangle(
        [(center_x - 70, barcode_box_top), (center_x + 70, barcode_box_top + barcode_box_height)],
        outline='black',
        width=1
    )
    
    # Draw simple barcode lines
    import random
    for i in range(30):
        x = center_x - 60 + (i * 4)
        bar_height = random.randint(30, 40)
        draw.line(
            [(x, barcode_box_top + 5), (x, barcode_box_top + bar_height)],
            fill='black',
            width=2
        )
    
    # Barcode text below the box
    if barcode_value:
        bbox = draw.textbbox((0, 0), barcode_value, font=font_barcode)
        text_width = bbox[2] - bbox[0]
        x_position = center_x - (text_width // 2)
        draw.text((x_position, barcode_box_top + barcode_box_height + 5), 
                  barcode_value, fill='black', font=font_barcode)
    
    # Save to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG', dpi=(300, 300))
    
    return img_bytes.getvalue() 



def send_to_printer_cups(img_bytes, settings):
    """
    Send the image to printer using CUPS on Raspberry Pi
    """
    import cups
    import tempfile
    import os
    
    printer_name = settings.get("printer_name", "")
    
    # Connect to CUPS
    conn = cups.Connection()
    
    # Get list of available printers
    printers = conn.getPrinters()
    app.logger.info(f"Available printers: {list(printers.keys())}")
    
    # Find the printer - try the configured one first
    target_printer = None
    
    if printer_name and printer_name in printers:
        target_printer = printer_name
    else:
        # Try common names from your list
        for name in ['XP-350B', 'XP-350B-2', '4BARCODE_3B-350B', 'Xerox_Xprinter_XP-350B']:
            if name in printers:
                target_printer = name
                break
    
    if not target_printer:
        # Use the first available printer
        target_printer = list(printers.keys())[0] if printers else None
    
    if not target_printer:
        raise Exception("No printer found. Please install and configure a printer.")
    
    app.logger.info(f"Using printer: {target_printer}")
    
    # Save image to temporary file
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        tmp.write(img_bytes)
        tmp_path = tmp.name
    
    try:
        # Print options - ALL VALUES MUST BE STRINGS
        print_options = {
            'media': 'Label',           # String
            'print-quality': '5',       # String, not integer!
            'fit-to-page': 'true',      # String
            'orientation-requested': '3',  # 3 = portrait, string
        }
        
        # Print the file
        print_id = conn.printFile(
            target_printer, 
            tmp_path, 
            "Label Print", 
            print_options
        )
        app.logger.info(f"Print job sent successfully. Job ID: {print_id}")
        return True
        
    except Exception as e:
        app.logger.error(f"CUPS print error: {str(e)}")
        
        # Try again with NO options (just basic print)
        try:
            app.logger.info("Retrying with no print options...")
            print_id = conn.printFile(target_printer, tmp_path, "Label Print", {})
            app.logger.info(f"Print job sent successfully with no options. Job ID: {print_id}")
            return True
        except Exception as e2:
            raise Exception(f"Failed to print: {str(e2)}")
            
    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def send_to_printer_cups(img_bytes, settings):
    """
    Send the image to printer using CUPS on Raspberry Pi
    """
    import cups
    import tempfile
    import os
    
    printer_name = settings.get("printer_name", "")
    
    # Connect to CUPS
    conn = cups.Connection()
    
    # Get list of available printers
    printers = conn.getPrinters()
    app.logger.info(f"Available printers: {list(printers.keys())}")
    
    # Find the printer
    if printer_name and printer_name in printers:
        target_printer = printer_name
    else:
        # Use the first available printer
        target_printer = list(printers.keys())[0] if printers else None
    
    if not target_printer:
        raise Exception("No printer found. Please install and configure a printer.")
    
    # Save image to temporary file
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        tmp.write(img_bytes)
        tmp_path = tmp.name
    
    try:
        # Print the file
        print_id = conn.printFile(
            target_printer, 
            tmp_path, 
            "Label Print", 
            {
                'media': 'Label',  # Adjust based on your label size
                'print-quality': 5,  # High quality
            }
        )
        app.logger.info(f"Print job sent successfully. Job ID: {print_id}")
    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


# If you don't have CUPS installed, install it:
# sudo apt-get install cups cups-client cups-common
# sudo usermod -a -G lpadmin pi
# Then install pycups: pip install pycups
@app.route('/direct_print', methods=['POST'])
def direct_print():
    """
    Direct print endpoint - bypass blueprint
    """
    body = request.get_json(force=True, silent=True)
    if not body:
        return jsonify({"error": "Invalid JSON"}), 400

    copies = max(1, min(int(body.get("copies", 1)), 100))
    label_data = body.get("label", {})
    
    # You'll need to import or define these functions
    from print_routes import _load_settings, _render_label, _send_to_printer
    
    settings = _load_settings()

    errors = []
    printed = 0
    for i in range(copies):
        try:
            img = _render_label(label_data, settings)
            _send_to_printer(img, settings)
            printed += 1
        except Exception as e:
            errors.append(f"Copy {i + 1}: {str(e)}")

    status = 200 if not errors else (207 if printed > 0 else 500)
    return jsonify({
        "printed": printed,
        "copies_requested": copies,
        "errors": errors,
    }), status



def resolve_s1_ip():
    try:
        name=get_server()
        result = subprocess.run(["nmblookup", name], capture_output=True, text=True)

        if result.returncode != 0:
            print(f"Error: nmblookup failed for '{name}' with return code {result.returncode}")
            print(f"stderr: {result.stderr}")
            return None

        output = result.stdout.strip()
        if output:
            # Usually the first word is the IP address
            ip_address = output.split()[0]
            return ip_address

        print("No output from nmblookup.")
        return None

    except Exception as e:
        print(f"Exception occurred while resolving '{name}': {e}")
        return None





# client = mqtt.Client()
# client.connect(MQTT_BROKER, MQTT_PORT, 120)
# client.loop_start()

client = mqtt.Client()

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn






def connect_mqtt():
    try:
        client.on_message = on_message
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
        return True
    except Exception as e:
        return False

    
@app.route('/reboot', methods=['POST'])
def reboot_pi():
    try:
        os.system('sudo reboot')
        return jsonify({'status': 'success', 'message': 'Rebooting Raspberry Pi...'}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/setProtocol/http', methods=['POST'])
def set_protocol_http():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE settings SET protocol = 'http' WHERE id = 1")
    db.commit()
    return jsonify({"message": "Protocol set to http"})

@app.route('/setProtocol/mqtt', methods=['POST'])
def set_protocol_mqtt():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE settings SET protocol = 'mqtt' WHERE id = 1")
    db.commit()
    return jsonify({"message": "Protocol set to mqtt"})

@app.route('/getServer', methods=['GET'])
def get_server():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT server FROM settings WHERE id = 1')
    row = cursor.fetchone()
    if row:
        row1 = str(row[0])
        return row1
    else:
        return jsonify({"error": "No server found"}), 404
    

@app.route('/fetchUrl', methods=['POST', 'GET'])
def fetchUrl():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT url FROM settings WHERE id = 1')
    url_tuple = cursor.fetchone()

    if url_tuple:
        url = str(url_tuple[0])
        return url # Wrap the URL in a dictionary for clarity
    else:
        return jsonify({"error": "No URL found"}), 404  # Return an error if no URL is found
    
@app.route('/fetchBrokerIp', methods=['POST', 'GET'])
def fetchBrokerIp():
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT broker_ip FROM settings WHERE id = 1')
        broker_tuple = cursor.fetchone()
        db.close()

        if broker_tuple and broker_tuple[0]:
            return broker_tuple[0]
    except Exception as e:
        print(f"Error fetching broker IP: {e}")

    # Default fallback
    return "12.0.0.0"

MQTT_BROKER = fetchBrokerIp()
MQTT_PORT = 1883
MQTT_TOPIC = "test/topic"
MQTT_TIMEOUT = 2 

try:
    client.connect(MQTT_BROKER, MQTT_PORT, MQTT_TIMEOUT)
    client.loop_start()
except Exception as e:
    print(f"Could not connect to MQTT broker: {e}")


# Get the Raspberry Pi's IP address
def get_pi_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except:
        return "unknown_pi"

# Callback function to handle incoming MQTT messages
def on_message(client, userdata, message):
    global mqtt_response
    mqtt_response = json.loads(message.payload.decode())



@app.route('/mqtt')
def send_page():
    return render_template('mqtt.html')  # Load the form page

@app.route('/publish', methods=['POST'])
def publish_message():
    topic = request.form.get('topic')
    message = request.form.get('message')

   

    if topic and message:
        try:
            client.publish(MQTT_TOPIC, message)
            #mid = client.publish(MQTT_TOPIC, mqtt_message).mid
            return jsonify({"status": "Message sent", "topic": topic, "message": message}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": "Topic and message required"}), 400




def resolve_s1():
    try:
        # Run the nmblookup command to resolve 's1'
        name=get_server()
        result = subprocess.run(["nmblookup",name], capture_output=True, text=True)
        
        # Check if the command was successful (return code 0)
        if result.returncode != 0:
            print(f"Error: nmblookup failed with return code {result.returncode}")
            print(f"stderr: {result.stderr}")
            raise Exception(f"Failed to resolve 's88888888888888888*******************************************************1'. stderr: {result.stderr}")
        
        # Check and return the output of the command
        output = result.stdout.strip()  # Strip to remove extra whitespace/newlines
        
        if output:

            new_url = output.split()[0]

            url = f"http://{new_url}/LaravelCRUD/"


            db = get_db()  
            cursor = db.cursor()
            cursor.execute('UPDATE settings SET url = ? WHERE id = 1', (url,))
            cursor.execute('UPDATE settings SET broker_ip = ? WHERE id = 1', (new_url,))
            db.commit()
            cursor.close()
            db.close()


    
            return output
        else:
            raise Exception("No output received from nmblookup")
    
    except Exception as e:
       
        return None

# Test the function
# print(resolve_s1())




        # Run the nmblookup command to resolve 's1'
       
        





@app.route('/process_temp_items', methods=['POST'])
def process_temp_items():
    db = get_db()
    cursor = db.cursor()

    # Fetch the URL for the API from the settings table
    api_url = fetchUrl()

    # Set consistent timeouts
    MQTT_TIMEOUT = 120  # Give MQTT 30 seconds
    HTTP_TIMEOUT = 120   # Give HTTP 30 seconds as fallback

    # Fetch all rows from the temp_items table
    cursor.execute('SELECT id, productionId, jobcarditemId, productId, qnt, unitId, weight, processId, weightState, wpProduct, shiftId, code, rollId FROM temp_items LIMIT 4')
    rows = cursor.fetchall()

    # Flag to track whether any row was processed successfully
    rows_processed = False

    for row in rows:
        row_id, productionId, jobcarditemId, productId, qnt, unitId, weight, processId, weightState, wpProduct, shiftId, code, rollId = row
        
        # Define parameters for the API request
        data = {
            'qnt': qnt,
            'weight': weight,
            'jobcarditemId': jobcarditemId,
            'productionId': productionId,
            'machine': 10,  # Replace with actual data if available
            'userId': 68,   # Replace with actual data if available
            'shiftId': shiftId,
            'productId': productId,
            'unitId': unitId,
            'wpProduct': wpProduct,
            'processId': processId,
            'weightState': weightState,
            'code': code,
            'rollId': rollId
        }

        # ─── Try MQTT first, HTTP fallback ──────────────────────────────────────────
        success = False

        if connect_mqtt():
            global mqtt_response
            mqtt_topic_request  = "items/request"
            mqtt_topic_response = "items/response"
            
            try:
                # Subscribe to response topic
                client.subscribe(mqtt_topic_response)
                mqtt_response = None
                
                # Prepare and publish request
                request_data = {
                    'storeType': 1,
                    'data': data,
                    'action': 'store_production_item',
                    'jobcarditemId': jobcarditemId
                }
                
                client.publish(mqtt_topic_request, json.dumps(request_data))
                app.logger.debug(f"MQTT request sent for jobcarditemId: {jobcarditemId}")

                # Wait for response
                start_time = time.time()
                while time.time() - start_time < MQTT_TIMEOUT:
                    if mqtt_response:
                        try:
                            if mqtt_response.get('success', False) and mqtt_response.get('jobcarditemId') == jobcarditemId:
                                success = True
                                app.logger.debug(f"MQTT successful for row ID {row_id}")
                                break
                        except Exception as e:
                            app.logger.debug(f"Error parsing MQTT response: {e}")
                    time.sleep(0.05)
                    
            except Exception as mqtt_error:
                app.logger.debug(f"MQTT error for row ID {row_id}: {mqtt_error}")

        # ─── HTTP Fallback ──────────────────────────────────────────────────────────
        if not success:
            app.logger.debug(f"MQTT unavailable or timed out, falling back to HTTP for row ID {row_id}")
            try:
                response = requests.get(f'{api_url}qryproductionitems/store?storeType=1', params=data, timeout=HTTP_TIMEOUT)
                
                if response.status_code == 200:
                    success = True
                    app.logger.debug(f"HTTP successful for row ID {row_id}")
                else:
                    app.logger.error(f'HTTP failed for row ID {row_id}: {response.text}')
            except Exception as http_error:
                app.logger.error(f"HTTP error for row ID {row_id}: {http_error}")

        # ─── If successful, delete the row ──────────────────────────────────────────
        if success:
            cursor.execute('DELETE FROM temp_items WHERE id = ?', (row_id,))
            rows_processed = True
            db.commit()
        else:
            app.logger.error(f'Failed to process row ID {row_id} with both MQTT and HTTP')

    db.close()

    if rows_processed:
        return jsonify({'status': 'Main database successfully updated'}), 200
    else:
        return jsonify({'status': 'No data processed'}), 200

lock = threading.Lock()





def delete_temp_item(cursor, row_id):
    """Delete the processed temp_item row safely."""
    cursor.execute('DELETE FROM temp_items WHERE id = ?', (row_id,))

from datetime import datetime, timedelta

def delete_old_jobcards():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Just delete everything older than 10 hours using simple string comparison
    cutoff = (datetime.now() - timedelta(hours=10)).strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute("DELETE FROM jobcard_local WHERE created_at < ?", (cutoff,))
    conn.commit()
    
    print(f"Deleted {cursor.rowcount} records")
    conn.close()



# THEN define scheduled_task
def scheduled_task():
    # Use the lock to prevent overlapping executions
    if lock.acquire(blocking=False):
        try:
            # Define the function logic that should be called every 30 minutes
            process_temp_items()
            
            resolve_s1()

        finally:
            lock.release()
    else:
        print("Task is already running, skipping this execution.")

# THEN create scheduler and add jobs
scheduler = BackgroundScheduler()

scheduler.add_job(
    func=scheduled_task,
    trigger=IntervalTrigger(minutes=10),
    id='my_job_id',
    name='Run scheduled_task every minute',
    replace_existing=True
)

scheduler.add_job(
    func=resolve_s1, 
    trigger=IntervalTrigger(hours=7),
    id='my_job_id_1_min',
    name='Run ip() function every 1 minutes',
    replace_existing=True
)

# NOW add the delete_old_jobcards job (after the function is defined)
scheduler.add_job(
    func=delete_old_jobcards,
    trigger=IntervalTrigger(hours=1),
    id='delete_old_jobcards_job',
    name='Delete jobcard entries older than 10 hours',
    replace_existing=True
)

scheduler.start()



#create database connnection
def get_db():
    db = sqlite3.connect(DATABASE)
    return db

def init_db():
    with app.app_context():
        db = get_db()
        with app.open_resource('schema.sql',mode='r') as f:
            db.cursor().executescip(f.read())
        db.commit()


@app.route('/logout',methods = ['POST', 'GET'])
def logout():
    
    session.clear()

   


@app.route('/',methods = ['POST', 'GET'])
def index():
    
    session.clear()
    
    #conn = sqlite3.connect('database.db')
    #cursor = conn.cursor()
    #cursor.execute("UPDATE user_jobcard SET enabled = 0 WHERE enabled=1 AND date < DATE('now','-2 day')")
    #cursor.close()
    #conn.close()
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    current_date = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("""
        UPDATE user_jobcard
        SET enabled  = 0
        WHERE enabled = 1 AND date !=?
    """,(current_date,))
    conn.commit()
    conn.close
    
     
    # db = get_db()
    # cursor = db.cursor()
    # cursor.execute('SELECT url FROM settings  WHERE id = 1')
    # urlturple = cursor.fetchone()

    url = fetchUrl()
    
    
    
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT process FROM settings  WHERE id = 1')
    processturple = cursor.fetchone()

    processType = str(processturple[0])
    
    machine =  processType
    
 
    #url = "https://sailingpackaging.co.za/"
    #machine = request.args.get('machines')
    #query = Machinery.query

        # Check the value of 'machine' and perform different queries
    if machine == 'machineBagTop':
        # Query for 'top' description and processId = 24
        cursor.execute('''
            SELECT * FROM machines 
            WHERE processId = 24 AND description = 'top'
            ORDER BY id ASC
        ''')
        data = cursor.fetchall()  # Fetch all results

    elif machine == 'machineBagBottom':
        # Query for 'btm' description and processId = 24
        cursor.execute('''
            SELECT * FROM machines 
            WHERE processId = 24 AND description = 'btm'
        ''')
        data = cursor.fetchall()  # Fetch all results

    elif machine == 'machineExTop':
        # Query for 'top' description with names starting with 'ex', 'pe', or 'dr'
        cursor.execute('''
            SELECT * FROM machines 
            WHERE description = 'top' 
            AND (name LIKE 'ex%' OR name LIKE 'pe%' OR name LIKE 'dr%')
        ''')
        data = cursor.fetchall()  # Fetch all results

    elif machine == 'machineExBottom':
        # Query for 'btm' description with names starting with 'ex', 'pe', or 'dr'
        cursor.execute('''
            SELECT * FROM machines 
            WHERE description = 'btm'
            AND (name LIKE 'ex%' OR name LIKE 'pe%' OR name LIKE 'dr%')
        ''')
        data = cursor.fetchall()  # Fetch all results

    else:
        # Default query to select all machines
        cursor.execute('SELECT * FROM machines')  # Selects all columns from the 'machines' table.
        data = cursor.fetchall()  # Fetch all results

# Do something with 'data' after fetching the result set


    
    machines = [
        [int(row[0]), int(row[1]), row[2], row[3], int(row[4])]  # Cast to int where necessary
        for row in data
    ]

    # Return the list of machines as a JSON response
#     return jsonify(machines_list)

   
    #api_machine = f"{url}qrytype/index?machine="+ processType
    #api_process = f"{url}qrytype/index?type=processes"
    
    
    
  
    
#     machines = requests.get(api_machine).json()
    
    processes = [
  {

    "id": 23,
    "name": "Extruding"

  },
  {

    "id": 24,
    "name": "Bagging"

  },
  {

    "id": 84,
    "name": "Printing"

  }
]
    
#     return processes
    
    shifts = [
              {

                "id": 30,
      
                "name": "night"

              },
              {

                "id": 31,

                "name": "day"

              }
            ]
    
    
    
    
 

   

    return render_template('login.html', shifts=shifts, machines=machines, processes=processes)

@app.route('/init',methods = ['POST', 'GET'])


# Global variables


# Define mqtt_query function HERE before using it
def mqtt_query(payload, timeout=MQTT_TIMEOUT):
    global mqtt_response
    mqtt_response = None
    
    mqtt_topic_request = "jobcard1/request"
    mqtt_topic_response = "jobcard1/response"

    if connect_mqtt():
        client.subscribe(mqtt_topic_response)
        client.publish(mqtt_topic_request, json.dumps(payload))

        start_time = time.time()
        while time.time() - start_time < timeout:
            if mqtt_response is not None:
                if isinstance(mqtt_response, str):
                    try:
                        return json.loads(mqtt_response)
                    except json.JSONDecodeError:
                        return mqtt_response
                return mqtt_response
            time.sleep(0.1)
        app.logger.debug("MQTT timeout waiting for response")
    else:
        app.logger.debug("Failed to connect to MQTT")
    return None



























#----------------------------------------------------------------------------API CALLS With Mqtt-----------------------------------------------------------------------------------------------

from flask import render_template_string, session, request, jsonify



@app.route('/get_session_data')
def get_session_data():
    app.logger.info(f"Cookies received: {request.cookies}")
    app.logger.info(f"Session contents: {dict(session)}")

    return jsonify({
        "productionId": session.get('productionId'),
        "userId": session.get('userId'),
        "username": session.get('username'),
        "packer": session.get('packer'),
        "shift": session.get('shift'),
        "rollId": session.get('rollId'),
        "jobcardId": session.get('jobcardId'),
        "machineId": session.get('machineId'),
        "processId": session.get('processId')
    })




@app.route('/api_login', methods=['POST', 'OPTIONS'])
def api_login():
    global mqtt_response
    
    if request.method == 'OPTIONS':
        response = app.make_default_options_response()
        return response
    
    try:
        # Parse JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({"success": False, "error": "Invalid JSON data"}), 400
        
        # Extract parameters
        user_param     = data.get('username')
        password_param = data.get('password')
        packer_param   = data.get('packer')
        machine_param  = data.get('machineId')
        jobcard_param  = data.get('jobcardId')
        shift_param    = data.get('shiftId')
        processId_param = data.get('processId', 24)

        app.logger.info(f"Published MQTT production request")
        app.logger.info(f"Published MQTdddddest for user: {user_param}")
        app.logger.info(f"Published MQTddddddddddddddT auth request for user: {password_param}")
        app.logger.info(f"Published MQTdddddddddddddddddddddddddddddddddddT auth request for user: {user_param}")
        app.logger.info(f"Published MQTT production request")
        app.logger.info(f"PublisheddddddddddddddT auth request for user: {machine_param}")
        app.logger.info(f"Published Mddddddddddddddauth request for user: {jobcard_param}")
        app.logger.info(f"Published dddddddddddddddddddddddddddddT auth request for user: {processId_param}")



        # Validate required fields
        if not all([user_param, password_param, machine_param, jobcard_param, shift_param]):
            missing_fields = []
            if not user_param: missing_fields.append('username')
            if not password_param: missing_fields.append('password')
            if not machine_param: missing_fields.append('machineId')
            if not jobcard_param: missing_fields.append('jobcardId')
            if not shift_param: missing_fields.append('shiftId')
            
            return jsonify({"success": False, "error": f"Missing required fields: {', '.join(missing_fields)}"}), 400
        
        # CLEAR ANY EXISTING SESSION FIRST (only one session allowed)
        session.clear()
        app.logger.info("Cleared existing session")
        
        # Fetch URL (still needed for fallback)
        url = fetchUrl()
        
        userAuth = 0
        production_id = None
        mqtt_success = False
        
        if connect_mqtt():
            try:
                set_protocol_mqtt()

                app.logger.info("Using trying 1 mqqqqqqqqqt")

                # Attach callback + start network loop (CRITICAL)
                client.on_message = on_message
                client.loop_start()

                mqtt_response = None

                app.logger.info("Using trying 2 mqqqqqqqqqt")

                # IMPORTANT: subscribe to RESPONSE topic (not request)
                client.subscribe("qryallocations/response")

                app.logger.info("Using trying 3 mqqqqqqqqqt")

                # allow subscription to register (prevents race condition)
                time.sleep(0.2)

                # Prepare authentication message
                auth_message = {
                    "username": user_param,
                    "password": password_param
                }

                payload = json.dumps({"username": user_param,"password": password_param})
               

                app.logger.info("Using trying 4 mqqqqqqqqqt")

                # Publish REQUEST (correct direction)
                client.publish("qryallocations/request", payload)

                app.logger.info("Using trying 5 mqqqqqqqqqt")

                # Wait for response
                start_time = time.time()
                timeout = 15  # 120 is too long for login flow

                app.logger.info("Using trying 6 mqqqqqqqqqt")


                while time.time() - start_time < timeout:
                    if mqtt_response is not None:
                        app.logger.info(f"Using trying 7 mqqqqqqqqqt {mqtt_response}")

                        userAuth = int(mqtt_response.get("user_id", 0))

                        if userAuth > 0:
                            mqtt_success = True
                            app.logger.info(
                                f"MQTT authentication successful for user: {user_param}"
                            )
                            break

                    time.sleep(0.1)

                client.loop_stop()

            except Exception as mqtt_error:
                app.logger.warning(f"MQTT authentication failed: {mqtt_error}")
                mqtt_success = False


        # ── HTTP FALLBACK ─────────────────────────────────────────────────────

        if not mqtt_success:
            app.logger.info("Using HTTP fallback for authenticatiooon")

            api_url = f"{url}qryallocations/index?username={user_param}&password={password_param}"

            try:
                response = requests.get(api_url, timeout=10)
                userAuth = int(response.text)
            except (requests.exceptions.RequestException, ValueError):
                userAuth = 0


        
        if userAuth == 0:
            return jsonify({"success": False, "error": "Invalid login credentials"}), 401
        
        # Extract jobcard ID
        extracted_id = jobcard_param.split('-')[1] if '-' in jobcard_param else '0'
        processId = processId_param
        
        # ── MQTT PRODUCTION CREATION (replaces qryproduction/store) ──────────────────────────
        production_id = None
        mqtt_production_success = False
        
        if mqtt_success and connect_mqtt():  # Only try MQTT for production if auth was MQTT
            try:
                set_protocol_mqtt()
                
                mqtt_response = None
                
                # Subscribe to production response topic
                client.subscribe("production/response")
                
                # Prepare production message



                production_message = {
 
                'userId':      userAuth,
                'shiftId':     shift_param,
                'machineryId': machine_param,
                'processId':   processId,
                'jobcard':     jobcard_param,
            }
                app.logger.info("Using trying 12 mqqqqqqqqqt")

                payload = json.dumps({"userId": userAuth,"shiftId": shift_param,"machineryId": machine_param,"processId": processId,"jobcard": jobcard_param})
               
                
                # Publish production request
                client.publish("production/request", payload)

                app.logger.info("Using trying 34 mqqqqqqqqqt")

                start_time = time.time()
                timeout = 120

                app.logger.info("Using trying 45 mqqqqqqqqqt")
                
                while time.time() - start_time < timeout:
                    if mqtt_response :
                        app.logger.info(f"Using trying 700000 mqqqqqqqqqt {mqtt_response}")
                        production_id = mqtt_response.get('id',None)
                        if production_id:
                            mqtt_production_success = True
                            app.logger.info(f"MQTT production created successfully: {production_id}")
                            break
                    time.sleep(0.1)
                
                if not mqtt_production_success:
                    app.logger.warning("MQTT production creation timeout")
                    
            except Exception as mqtt_error:
                app.logger.warning(f"MQTT production creation failed: {mqtt_error}")
                mqtt_production_success = False
        
        # ── HTTP FALLBACK for production creation ──────────────────────────
        if not mqtt_production_success:
            app.logger.info("Using HTTP fallback for production creation")
            
            production_data = {
                'userId':      userAuth,
                'shiftId':     shift_param,
                'machineryId': machine_param,
                'processId':   processId,
                'jobcard':     jobcard_param,
            }
            
            http_url = f'{url}qryproduction/store'
            
            try:
                response = requests.get(http_url, params=production_data)
                response_data = response.json()
                production_id = response_data.get("id", None)
                app.logger.info("Just received production data...................")
            except (requests.exceptions.RequestException, ValueError):
                production_id = None
        
        if not production_id:
            return jsonify({"success": False, "error": "Failed to create production session"}), 500
        
        app.logger.info(f" about to New session created for ")
        # ── Store session data ──────────────────────────────────────────────
        session['userId']       = userAuth
        session['username']     = user_param
        session['packer']       = packer_param
        session['shift']        = shift_param
        session['rollId']       = extracted_id
        session['jobcardId']    = jobcard_param
        session['machineId']    = machine_param
        session['processId']    = processId
        session['productionId'] = production_id

        app.logger.info("===== SESSION CREATED =====")
        app.logger.info(f"userId       = {session['userId']}")
        app.logger.info(f"username     = {session['username']}")
        app.logger.info(f"packer       = {session['packer']}")
        app.logger.info(f"shift        = {session['shift']}")
        app.logger.info(f"rollId       = {session['rollId']}")
        app.logger.info(f"jobcardId    = {session['jobcardId']}")
        app.logger.info(f"machineId    = {session['machineId']}")
        app.logger.info(f"processId    = {session['processId']}")
        app.logger.info(f"productionId = {session['productionId']}")
        app.logger.info("==========================")
        
        return jsonify({
            "success": True,
            "userId": userAuth,
            "username": user_param,
            "packer": packer_param,
            "shift": shift_param,
            "rollId": extracted_id,
            "jobcardId": jobcard_param,
            "machineId": machine_param,
            "processId": processId,
            "productionId": production_id
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500















# # ── Bridge page: writes sessionStorage then jumps to React /jobcard ────────────
# @app.route('/launch')
# def launch():
#     prod_data = {
#         "productionId": session.get('productionId'),
#         "userId":       session.get('userId'),
#         "username":     session.get('username'),
#         "packer":       session.get('packer'),
#         "shift":        session.get('shift'),
#         "rollId":       session.get('rollId'),
#         "jobcardId":    session.get('jobcardId'),
#         "machineId":    session.get('machineId'),
#         "processId":    session.get('processId'),
#     }

#     # If session is empty (direct navigation with no login) bounce back to React login
#     if not prod_data.get('userId'):
#         return '''<script>window.location.replace("http://localhost:3000/");</script>'''

#     return render_template_string("""
# <!DOCTYPE html>
# <html>
# <head>
#   <meta charset="utf-8">
#   <title>Loading…</title>
#   <style>
#     body { margin: 0; background: #0f1923; display: flex; align-items: center;
#            justify-content: center; height: 100vh; font-family: system-ui; }
#     p    { color: #7a8899; font-size: 13px; letter-spacing: .04em; }
#   </style>
# </head>
# <body>
#   <p>Loading production session…</p>
#   <script>
#     try {
#       sessionStorage.setItem('productionData', JSON.stringify({{ data | tojson }}));
#       window.location.replace('http://localhost:3000/jobcard');
#     } catch(e) {
#       window.location.replace('http://localhost:3000/');
#     }
#   </script>
# </body>
# </html>
# """, data=prod_data)

@app.route('/login', methods=['POST', 'GET'])
def login():
    try:
        # Check if this is an API request from React
        is_api_request = False
        
        # Check for API indicator (can be header or form field)
        if request.method == 'POST':
            # Check if it's JSON request (from React)
            if request.is_json:
                is_api_request = True
                data = request.get_json()
                user_param = data.get('userId')
                password_param = data.get('password')
                packer_param = data.get('packer')
                machine_param = data.get('machineId')
                jobcard_param = data.get('jobcardId')
                shift_param = data.get('shiftId')
            else:
                # Traditional form data
                user_param = request.form.get('username')
                password_param = request.form.get('password')
                packer_param = request.form.get('packer')
                machine_param = request.form.get('machineId')
                jobcard_param = request.form.get('jobcardId')
                shift_param = request.form.get('shiftId')
        else:  # GET request
            user_param = request.args.get('username')
            password_param = request.form.get('password')  # Original unusual approach
            is_api_request = request.args.get('api') == 'true'  # Check for API flag
        
        # Validate required fields
        if not all([user_param, password_param, machine_param, jobcard_param, shift_param]):
            if is_api_request:
                return jsonify({
                    "success": False,
                    "error": "Missing required fields"
                }), 400
            return redirect(url_for('index', error_msg="Missing required fields"))
        
        url = fetchUrl()
        userAuth = 0
        
        # MQTT Authentication Attempt
        mqtt_topic_request = "login/request"
        mqtt_topic_response = "login/response"
        
        if connect_mqtt():
            client.subscribe(mqtt_topic_response)
            global mqtt_response
            mqtt_response = None
            
            client.publish(mqtt_topic_request, json.dumps({"username": user_param, "password": password_param}))
            
            start_time = time.time()
            while time.time() - start_time < MQTT_TIMEOUT:
                if mqtt_response is not None:
                    app.logger.debug(f"MQTT login response: {mqtt_response}")
                    try:
                        userAuth = int(mqtt_response)
                    except (ValueError, TypeError, AttributeError):
                        userAuth = 0
                    break
        
        # HTTP fallback if MQTT fails

        
        logging.debug(f"Login attempt -------------------------------------- User: {user_param}, Machine: {machine_param}")
        logging.debug(f"URL--------------------------------------------: {fetchUrl()}")
        logging.debug(f"Full API URL --------------------------------------: {url}qryallocations/index?username={user_param}&password={password_param}")

        
        if userAuth == 0:
            api_url = f"{url}qryallocations/index?username={user_param}&password={password_param}"
            response = requests.get(api_url)
            userAuth = int(response.text)
        
        # Check authentication
        if userAuth == 0:
            if is_api_request:
                return jsonify({
                    "success": False,
                    "error": "Invalid login credentials"
                }), 401
            error_msg = "<h1>Incorrect Login details</h1>"
            return redirect(url_for('index', error_msg=error_msg))
        
        # Database operations
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT process FROM settings WHERE id = 1')
        urlturple = cursor.fetchone()
        
        processType = str(urlturple[0])[8:] if urlturple else ""
        
        if processType == 'machineB':
            processId = 24
        else:
            processId = 23
        
        user_id_param = userAuth
        enabled_param = 1
        
        # Extract roll ID from jobcard
        id_value = jobcard_param
        if '-' in id_value:
            extracted_id = id_value.split('-')[1]
        else:
            extracted_id = '0'
        
        # Set session variables (works for both API and web)
        session['userId'] = user_id_param
        session['username'] = user_param
        session['packer'] = packer_param
        session['shift'] = shift_param
        session['rollId'] = extracted_id
        session['jobcardId'] = jobcard_param
        session['machineId'] = machine_param
        session['processId'] = processId
        
        # Check for existing production
        cursor.execute("""
            SELECT * FROM user_jobcard 
            WHERE userId = ? AND machineId = ? AND processId = ? AND enabled = ? 
            AND shiftId = ? AND productionId IS NOT NULL
        """, (user_id_param, machine_param, processId, enabled_param, shift_param))
        
        user_info = cursor.fetchone()
        
        if user_info:
            production_id = user_info[9]
            
            if is_api_request:
                cursor.close()
                conn.close()
                return jsonify({
                    "success": True,
                    "message": "Existing production session found",
                    "productionId": production_id,
                    "userId": user_id_param,
                    "username": user_param,
                    "packer": packer_param,
                    "shift": shift_param,
                    "rollId": extracted_id,
                    "jobcardId": jobcard_param,
                    "machineId": machine_param,
                    "processId": processId
                }), 200
            
            # Web version - render template
            return render_template('main.html', user=user_id_param, job=jobcard_param, data=production_id, rollId=extracted_id)
        
        # Create new production session
        current_date = datetime.now().date()
        date_param = current_date.strftime("%Y-%m-%d")
        
        # Prepare data for production creation
        production_data = {
            'userId': user_id_param,
            'shiftId': shift_param,
            'machineryId': machine_param,
            'processId': processId,
            'jobcard': jobcard_param
        }
        
        production_id_param = None
        
        # MQTT for production creation
        mqtt_topic_request = "production/request"
        mqtt_topic_response = "production/response"
        
        if connect_mqtt():
            client.subscribe(mqtt_topic_response)
            mqtt_response = None
            client.publish(mqtt_topic_request, json.dumps(production_data))
            
            start_time = time.time()
            while time.time() - start_time < MQTT_TIMEOUT:
                if mqtt_response is not None:
                    try:
                        response_data = mqtt_response
                        production_id_param = response_data.get("id", None)
                        break
                    except (ValueError, TypeError):
                        pass
        
        # HTTP fallback
        if not production_id_param:
            response = requests.get(f'{url}qryproduction/store', params=production_data)
            response_data = response.json()
            production_id_param = response_data.get("id", None)
        
        # Insert into database
        insert_data = [
            (user_id_param, password_param, date_param, shift_param, machine_param, 
             processId, jobcard_param, enabled_param, production_id_param, packer_param)
        ]
        
        cursor.executemany("""
            INSERT INTO user_jobcard 
            (userId, password, date, shiftId, machineId, processId, jobcardId, enabled, productionId, packer) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, insert_data)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        # Return based on request type
        if is_api_request:
            return jsonify({
                "success": True,
                "message": "New production session created",
                "productionId": production_id_param,
                "userId": user_id_param,
                "username": user_param,
                "packer": packer_param,
                "shift": shift_param,
                "rollId": extracted_id,
                "jobcardId": jobcard_param,
                "machineId": machine_param,
                "processId": processId
            }), 200
        
        # Web version
        return render_template('main.html', user=user_id_param, job=10, data=production_id_param, rollId=extracted_id)
    
    except requests.RequestException as e:
        app.logger.error(f"Request error: {str(e)}")
        if is_api_request:
            return jsonify({"success": False, "error": "Network error occurred"}), 500
        return redirect('/')
    
    except Exception as e:
        app.logger.error(f"Unexpected error: {str(e)}")
        if is_api_request:
            return jsonify({"success": False, "error": "Internal server error"}), 500
        return redirect('/')



@app.route('/main')
def main():

  

    user = request.args.get('user')
 

    return render_template('jobcard.html', user=user )

@app.route('/barcode',methods = ['POST', 'GET'])
def barcode():
    return render_template('barcode.html')


@app.route('/recycleproduction',methods = ['POST', 'GET'])
def recycleproduction():
    
    # db = get_db()
    # cursor = db.cursor()
    # cursor.execute('SELECT url FROM settings WHERE id = 1')
    # url_tuple = cursor.fetchone()
    # db.close()
    
    url = fetchUrl()
    
    api_machine = f"{url}qrytype/index?machine="+ 'all'
    
    machines = requests.get(api_machine).json()
    
    
    
    operator   = request.form['operator']
    kilos     = request.form['qnt']
    machineId    = request.form['machineId']
    material   = request.form['material']
    shiftId     = request.form['shiftId']
    
    data = {
        'operator': operator,
        'kilos': kilos,
        'machineId': machineId,
        'materialTypeId': material ,
        'shiftId': shiftId    
    }
    response = requests.get(f'{url}qryrecycle/store', params=data)
    data = response.json()
    saved_recycleId = data
    
    
    
    
    return render_template('recycle.html', machines=machines , saved_recycleId=saved_recycleId)
    

@app.route('/laravel', methods=['POST', 'GET'])
def laravel():
    if request.method == 'GET':
        # db = get_db()
        # cursor = db.cursor()
        # cursor.execute('SELECT url FROM settings WHERE id = 1')
        url_tuple = fetchUrl()
        # db.close()  # Always close the connection after use

        if url_tuple:
            ip_address = str(url_tuple[0])
            employee_id = 68  # or retrieve this dynamically if needed
            url = f'{ip_address}login?'
            
            # Redirect to the constructed URL
            return redirect(url)

    return render_template('/')


@app.route('/recycle',methods = ['POST', 'GET'])
def recycle():
    
    # db = get_db()
    # cursor = db.cursor()
    # cursor.execute('SELECT url FROM settings WHERE id = 1')
    url_tuple = fetchUrl()
    # db.close()
    
    url = str(url_tuple[0])
    
    api_machine = f"{url}qrytype/index?machine="+ 'all'
    
    machines = requests.get(api_machine).json()
    
    saved_recycleId=0
    
    return render_template('recycle.html', machines=machines,saved_recycleId=saved_recycleId)


@app.route('/logou',methods = ['GET'])
def logou():
    return render_template('settings.html')




# ─── Imports (add these if not already present) ───────────────────────────────
import json
import time
import requests
from flask import request, session, redirect, url_for, render_template

# ══════════════════════════════════════════════════════════════════════════════
# TABLE INIT
# ══════════════════════════════════════════════════════════════════════════════

def init_jobcard_table():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobcard_local (
            job             TEXT NOT NULL,
            data            TEXT NOT NULL,
            user_id         TEXT,
            process         TEXT,
            processId       TEXT,
            bagtype         TEXT,
            materialtype    TEXT,
            machineId       TEXT,
            unittype        TEXT,
            colour          TEXT,
            unitpack        TEXT,
            client          TEXT,
            serialNo        TEXT,
            username        TEXT,
            packer          TEXT,
            shift           TEXT,
            rollId          TEXT,
            jobcard_json    TEXT,
            created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (job, data)
        )
    ''')
    db.commit()
    app.logger.debug("jobcard_local table ready")


# ══════════════════════════════════════════════════════════════════════════════
# DB HELPERS
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/api/check-local-jobcard', methods=['POST'])
def check_local_jobcard():
    """Check if local jobcard data exists"""
    try:
        data = request.get_json()
        job = data.get('job')
        job_data = data.get('data')
        
        if not job or not job_data:
            return jsonify({'exists': False, 'error': 'Missing job or data parameter'}), 400
        
        existing_row = get_local_jobcard(job, job_data)
        
        if existing_row:
            # Return the existing data
            return jsonify({
                'exists': True,
                'jobcardData': existing_row
            }), 200
        else:
            return jsonify({'exists': False}), 200
            
    except Exception as e:
        app.logger.error(f"Error checking local jobcard: {e}")
        return jsonify({'exists': False, 'error': str(e)}), 500
    


@app.route('/api/check-production', methods=['POST'])
def check_production():
    try:
        request_data = request.get_json()
        
        if not request_data:
            return jsonify({"exists": False, "error": "No data provided"}), 400
        
        userId = request_data.get('userId')
        jobcardId = request_data.get('jobcardId')
        machineId = request_data.get('machineId')
        
        # Log the request
        app.logger.info(f"Checking production for userId={userId}, jobcardId={jobcardId}, machineId={machineId}")
        
        if not all([userId, jobcardId, machineId]):
            missing = []
            if not userId: missing.append('userId')
            if not jobcardId: missing.append('jobcardId')
            if not machineId: missing.append('machineId')
            app.logger.error(f"Missing fields: {missing}")
            return jsonify({"exists": False, "error": f"Missing required fields: {missing}"}), 400
        
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Query ALL matching productions (not just the latest)
        cursor.execute('''
            SELECT job, data, user_id, process, processId, bagtype, materialtype,
                   unittype, colour, unitpack, client, username, packer, shift,
                   rollId, machineId, jobcard_json, created_at
            FROM jobcard_local 
            WHERE user_id = ? AND job = ? AND machineId = ?
            ORDER BY created_at DESC
        ''', (str(userId), str(jobcardId), str(machineId)))
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if results:
            import json
            productions = []
            
            for result in results:
                jobcard_data = json.loads(result[16]) if result[16] else {}
                productions.append({
                    "productionId": result[1],  # data field is productionId
                    "processId": result[4],
                    "packer": result[12],
                    "shift": result[13],
                    "rollId": result[14],
                    "machineId": result[15],
                    "jobcard": jobcard_data,
                    "created_at": result[17],
                    "process": result[3],
                    "bagtype": result[5],
                    "materialtype": result[6],
                    "unittype": result[7],
                    "colour": result[8],
                    "unitpack": result[9],
                    "client": result[10],
                    "username": result[11],
                    "user_id": result[2]
                })
            
            app.logger.info(f"Found {len(productions)} existing productions")
            return jsonify({
                "exists": True,
                "count": len(productions),
                "productions": productions  # Send all productions
            }), 200
        else:
            app.logger.info("No existing production found")
            return jsonify({"exists": False, "count": 0, "productions": []}), 200
        
    except Exception as e:
        app.logger.error(f"Error in check_production: {str(e)}")
        import traceback
        app.logger.error(traceback.format_exc())
        return jsonify({"exists": False, "error": str(e)}), 500



        
    
def get_local_jobcard(job, data):
    """Return existing row as dict, or None if not found."""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            'SELECT * FROM jobcard_local WHERE job = ? AND data = ?',
            (str(job), str(data))
        )
        row = cursor.fetchone()
        if row:
            col_names = [desc[0] for desc in cursor.description]
            result = dict(zip(col_names, row))
            app.logger.debug(f"get_local_jobcard HIT — job={job}, data={data}")
            return result
        app.logger.debug(f"get_local_jobcard MISS — job={job}, data={data}")
        return None
    except Exception as e:
        app.logger.debug(f"get_local_jobcard error: {e}")
        return None


def save_local_jobcard(job, data, jobcard_data, template_args):
    """Insert new row or update existing one."""
    try:
        db = get_db()
        cursor = db.cursor()
        
        # Insert or update as before
        cursor.execute('''
            INSERT INTO jobcard_local
                (job, data, user_id, process, processId, bagtype, materialtype,
                 unittype, colour, unitpack, client, serialNo, username, packer,
                 shift, rollId, machineId, jobcard_json, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(job, data) DO UPDATE SET
                process      = excluded.process,
                processId    = excluded.processId,
                bagtype      = excluded.bagtype,
                materialtype = excluded.materialtype,
                unittype     = excluded.unittype,
                colour       = excluded.colour,
                unitpack     = excluded.unitpack,
                client       = excluded.client,
                shift        = excluded.shift,
                rollId       = excluded.rollId,
                machineId    = excluded.machineId,
                jobcard_json = excluded.jobcard_json,
                updated_at   = CURRENT_TIMESTAMP
        ''', (
            str(job), str(data),
            str(template_args.get('user', '')),
            str(template_args.get('process', '')),
            str(template_args.get('processId', '')),
            str(template_args.get('bagtype', '')),
            str(template_args.get('materialtype', '')),
            str(template_args.get('unittype', '')),
            str(template_args.get('colour', '')),
            str(template_args.get('unitpack', '')),
            str(template_args.get('client', '')),
            str(template_args.get('serialNo', '')),
            str(template_args.get('username', '')),
            str(template_args.get('packer', '')),
            str(template_args.get('shift', '')),
            str(template_args.get('rollId', '')),
            str(template_args.get('machineId', '')),
            json.dumps(jobcard_data),
        ))
        
        # FIXED: Delete records older than 10 hours
        # Method 1: Simple comparison if updated_at is valid datetime string
        cursor.execute('''
            DELETE FROM jobcard_local 
            WHERE updated_at < datetime('now', '-10 hours')
        ''')
        
        # Get count of deleted rows (SQLite doesn't always return rowcount reliably)
        deleted_count = cursor.execute('SELECT changes()').fetchone()[0]
        
        db.commit()
        app.logger.debug(f"save_local_jobcard OK — job={job}, data={data}")
        app.logger.debug(f"Cleaned up {deleted_count} old records")
        
    except Exception as e:
        app.logger.error(f"save_local_jobcard error: {e}")
        db.rollback()
# ══════════════════════════════════════════════════════════════════════════════
# ERROR HTML
# ══════════════════════════════════════════════════════════════════════════════

def _go_back_html():
    return '''
        <div style="max-width:500px;margin:50px auto;padding:20px;border:1px solid #ddd;
                    border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.1);
                    text-align:center;font-family:Arial,sans-serif;">
            <h2 style="color:#333;">Oops! Action Needed</h2>
            <p style="font-size:16px;color:#555;">
                It looks like you need to go back and select <strong>Login</strong> again.
            </p>
            <a href="javascript:history.back()"
               style="display:inline-block;margin-top:15px;padding:10px 20px;
                      background-color:#007BFF;color:white;text-decoration:none;
                      border-radius:5px;font-weight:bold;">
                ⬅ Go Back
            </a>
        </div>
    '''


# ══════════════════════════════════════════════════════════════════════════════
# ROUTE
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/jobcard', methods=['POST', 'GET'])
def jobcard():
    try:
        url      = fetchUrl()
        job      = request.args.get('job')
        data     = request.args.get('data')
        serialNo = request.args.get('serialNo')
        packer   = session.get('packer')
        username = session.get('username')
        shift    = session.get('shift')
        userId   = session.get('userId')
        rollId   = session.get('rollId')

        if not job:
            return redirect(url_for('index', errorMsg="<h1>Incorrect Login details</h1>"))

        # ─── 1. Check local table first ──────────────────────────────────────────
        existing = get_local_jobcard(job, data) if (job and data) else None

        if existing:
            app.logger.debug(f"Serving job={job} data={data} from local table")
            app.logger.debug("─── local table values ──────────────────────────────")
            for key, value in existing.items():
                app.logger.debug(f"  {key}: {value}")
            app.logger.debug("─────────────────────────────────────────────────────")

            # Restore full jobcard_data from stored JSON
            try:
                jobcard_data = json.loads(existing.get('jobcard_json', '{}'))
            except Exception:
                jobcard_data = {}

            template_args = dict(
                jobcard      = jobcard_data,
                process      = existing['process'],
                processId    = existing['processId'],
                bagtype      = existing['bagtype'],
                materialtype = existing['materialtype'],
                unittype     = existing['unittype'],
                colour       = existing['colour'],
                unitpack     = existing['unitpack'],
                client       = existing['client'],
                user         = userId,       # always live from session
                data         = data,
                serialNo     = serialNo,
                username     = username,     # always live from session
                packer       = packer,       # always live from session
                shift        = existing['shift'],
                job          = job,
                rollId       = rollId,
            )

            if existing['process'] == "Extruding":
                mySerialport.closeAndOpenSerialPort()
                return render_template('jobcardex.html', **template_args)
            return render_template('jobcard.html', **template_args)

        # ─── 2. Not in local table — fetch jobcard_data: MQTT first, HTTP fallback 
        app.logger.debug(f"job={job} data={data} not in local table, querying server")
        jobcard_data = None

        if connect_mqtt():
            global mqtt_response
            mqtt_topic_request  = "jobcard2/request"
            mqtt_topic_response = "jobcard2/response"
            client.subscribe(mqtt_topic_response)
            mqtt_response = None
            client.publish(mqtt_topic_request, json.dumps({'id': job}))

            start_time = time.time()
            while time.time() - start_time < MQTT_TIMEOUT:
                if mqtt_response:
                    try:
                        jobcard_data = {
                            "product":      mqtt_response.get("product"),
                            "jobcarditems": mqtt_response.get("jobcarditems"),
                            "jobcard":      mqtt_response.get("jobcard"),
                        }
                        app.logger.debug("jobcard_data fetched via MQTT")
                    except Exception as e:
                        app.logger.debug(f"Error parsing MQTT jobcard response: {e}")
                    break
                time.sleep(0.05)

        if jobcard_data is None:
            app.logger.debug("MQTT unavailable or timed out, falling back to HTTP")
            response     = requests.get(f"{url}qryjobcarditems/show?id={job}")
            jobcard_data = response.json()
            app.logger.debug("jobcard_data fetched via HTTP")

        # ─── 3. Extract IDs from jobcard_data ────────────────────────────────────
        processId    = jobcard_data.get('jobcarditems',      [{}])[0].get('processId',      '')
        bagType      = jobcard_data.get('product',      [{}])[0].get('bagType',      '')
        materialType = jobcard_data.get('product',      [{}])[0].get('materialTypeId','')
        unitType     = jobcard_data.get('product',      [{}])[0].get('unitTypeId',   '')
        unitPackId   = jobcard_data.get('product',      [{}])[0].get('unitPackId',   '')
        colourType   = jobcard_data.get('product',      [{}])[0].get('color',        '')
        customerType = jobcard_data.get('jobcard',      [{}])[0].get('customerId',   '')

        app.logger.debug(f"Extracted IDs — processId={processId}, bagType={bagType}, "
                         f"materialType={materialType}, unitType={unitType}, "
                         f"unitPackId={unitPackId}, colourType={colourType}, "
                         f"customerType={customerType}")

        # ─── 4. Lookup helper: MQTT first, HTTP fallback ──────────────────────────
        def lookup(query_key, query_value, is_customer=False):
            result = None
            if connect_mqtt():
                try:
                    result = get_data(query_key, query_value, True, is_customer=is_customer)
                    if result:
                        app.logger.debug(f"lookup MQTT OK  — {query_key}={query_value} → {result}")
                except Exception as e:
                    app.logger.debug(f"lookup MQTT fail — {query_key}={query_value}: {e}")

            if not result:
                app.logger.debug(f"lookup HTTP     — {query_key}={query_value}")
                endpoint = (f"qrytype/index?customer={query_value}"
                            if is_customer else
                            f"qrytype/index?name={query_value}")
                result = requests.get(f"{url}{endpoint}").json()

            return result

        # ─── 5. Fetch all lookup values ───────────────────────────────────────────
        shifttype    = lookup("name",     shift)
        process      = lookup("name",     process)
        bagtype      = lookup("name",     bagType)
        materialtype = lookup("name",     materialType)
        unittype     = lookup("name",     unitType)
        unitpack     = lookup("name",     unitPackId)
        colour       = lookup("name",     colourType)
        customertype = lookup("customer", customerType, is_customer=True)

        # ─── 6. Build template_args ───────────────────────────────────────────────
        template_args = dict(
            jobcard      = jobcard_data,
            process      = process,
            processId    = processId,
            bagtype      = bagtype,
            materialtype = materialtype,
            unittype     = unittype,
            colour       = colour,
            unitpack     = unitpack,
            client       = customertype,
            user         = userId,
            data         = data,
            serialNo     = serialNo,
            username     = username,
            packer       = packer,
            shift        = shifttype,
            job          = job,
            rollId       = rollId,
        )

        app.logger.debug("─── template_args ───────────────────────────────────")
        for key, value in template_args.items():
            app.logger.debug(f"  {key}: {value}")
        app.logger.debug("─────────────────────────────────────────────────────")

        # ─── 7. Save to local table ───────────────────────────────────────────────
        save_local_jobcard(job, data, jobcard_data, template_args)

        # ─── 8. Render ────────────────────────────────────────────────────────────
        if process == "Extruding":
            mySerialport.closeAndOpenSerialPort()
            return render_template('jobcardex.html', **template_args)
        return render_template('jobcard.html', **template_args)

    except requests.RequestException as e:
        app.logger.debug(f"RequestException in jobcard: {e}")
        return _go_back_html()

    except Exception as e:
        app.logger.debug(f"Exception in jobcard: {e}")
        return _go_back_html()


# ══════════════════════════════════════════════════════════════════════════════
# CALL THIS ONCE AT STARTUP
# ══════════════════════════════════════════════════════════════════════════════

with app.app_context():
    init_jobcard_table()
    
def get_data(param_key, value, is_mqtt=True, is_customer=False):

    url = fetchUrl()

    if is_mqtt:
        payload = {"params": {param_key: str(value)}}
        return mqtt_query(payload)
    else:
        if is_customer:
            url_suffix = f"{url}qrytype/index?customer={value}"
        else:
            url_suffix = f"{url}qrytype/index?{param_key}={value}"
        response = requests.get(url_suffix)
        return response.json()



def process_jobcard(row):
    
    # Your function to process the jobcard row
    return("Processing jobcard:", row)

    #return render_template('jobcard_offline.html', jobcard_data=row)
    # Add your processing logic here
    
    
@app.route('/process_form_productionex', methods=['POST'])
def process_form_productionex():
    # Extract form data
    
   
    quantity = request.form.get('quantity')

    if quantity is None or quantity == '':
        
        quantity = 0.00
   # Convert to float if it's not None
    quantity = quantity
    max_param = request.form.get('max')
    min_param = request.form.get('minW')
    unit_pack_type_name = request.form.get('unitPackTypeName')
    customer_type_name = request.form.get('customerTypeName')
    product_type_name = request.form.get('productTypeName')
    colour_type_name = request.form.get('colourTypeName')
    material_type_name = request.form.get('materialTypeName')
    bag_type_name = request.form.get('bagTypeName')
    wp_product = request.form.get('wpProduct')
    job_card_id = request.form.get('jobCardId')
    production_id = request.form.get('productionId')
    process_id = request.form.get('processId')
    machinery_id = request.form.get('MachineryId')
    product_id = request.form.get('productId')
    employee_id = request.form.get('employeeId')
    shift_id = request.form.get('shiftId')
    unit_id = request.form.get('unitId')
    packer = request.form.get('packer')
    username = request.form.get('username')
    lableMicron = request.form.get('lableMicron')
    lableDate = request.form.get('lableDate')
    lableWeight = request.form.get('lableWeight')
    shift = request.form.get('shift')
    unit_n = request.form.get('unitN')
    user = request.form.get('employeeId')
    rollId = request.form.get('rollId')
    lable_text = request.form.get('lable_text')
    sticker = 20
    
    conn = get_db()
    cursor = conn.cursor()

    code = generate_unique_code()

    # Insert data into the database
    cursor.execute('''
        INSERT INTO temp_items (
            productionId,jobcarditemId,productId, qnt, unitId, weight, processId, WeightState,
            WpProduct, shiftId, code ,rollId
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ? ,?,?)
    ''', (
        production_id,
        job_card_id,  # Assuming jobcarditemId is auto-incremented
        product_id,
        quantity ,  # quantity is not provided in the form
        unit_id,
        quantity,
        process_id,
        187,  # avgweight is not provided in the form
        0,
        31,
        code,
        rollId

    ))

    # Commit the transaction
    conn.commit()
    conn.close()

    
    
    
        
    conn = get_db()
    cursor = conn.cursor()
    # Check if the jobcardId already exists
    cursor.execute('''
        SELECT * FROM current_jobcards WHERE jobcardId = ?
    ''', (job_card_id,))
    row = cursor.fetchone()
    conn.commit()
    conn.close()

    if row:
            # If the row is found, pass it to the processing function
           return render_template('jobcardex_offline.html', jobcard_data=row,packer=packer,username=username,lable_text=lable_text,sticker=sticker,production_id=production_id,lableMicron=lableMicron,lableDate=lableDate,lableWeight=lableWeight,user=user,quantity=quantity)
    else:

        # Connect to the database
        conn = get_db()
        cursor = conn.cursor()

        # Insert data into the database
        cursor.execute('''
            INSERT INTO current_jobcards (
                jobcarditemId, bagtypeName, materialName, quantity, colourName, productName,
                customerName, minWeight, maxweight, unitpackName, wpProduct,
                jobcardId, productionId, processId, productId, unitId, packer, process,
                unitName, userName
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job_card_id,  # Assuming jobcarditemId is auto-incremented
            bag_type_name,
            material_type_name,
            quantity,  # quantity is not provided in the form
            colour_type_name,
            product_type_name,
            customer_type_name,
            min_param,  # avgweight is not provided in the form
            max_param,
            unit_pack_type_name,
            wp_product,
            job_card_id,
            production_id,
            process_id,
            product_id,
            unit_id,
            packer,
            shift,  # Assuming shift is equivalent to 'process'
            unit_n,  # Assuming unit_n is equivalent to 'unitName'
            username
        ))

        # Commit the transaction
        conn.commit()
        conn.close()

            # Connect to the database
        conn = get_db()
        cursor = conn.cursor()
        
        conn = get_db()
        cursor = conn.cursor()
        # Check if the jobcardId already exists
        cursor.execute('''
            SELECT * FROM current_jobcards WHERE jobcardId = ?
        ''', (job_card_id,))
        row = cursor.fetchone()
        conn.commit()
        conn.close()
            
        return render_template('jobcardex_offline.html', jobcard_data=row,packer=packer,username=username,lable_text=lable_text,sticker=sticker,production_id=production_id,lableMicron=lableMicron,lableDate=lableDate,lableWeight=lableWeight,user=user,quantity=quantity,rollId=rollId)




   #-----------------------------------------------------------------------------------------------------------------
@app.route('/process_form_production', methods=['POST'])
def process_form_production():
    # Extract form data
    quantity = request.form.get('stickers')
    max_param = request.form.get('max')
    min_param = request.form.get('minW')
    lable_text = request.form.get('lable_text')
    stickers = request.form.get('stickers')
    unit_pack_type_name = request.form.get('unitPackTypeName')
    customer_type_name = request.form.get('customerTypeName')
    product_type_name = request.form.get('productTypeName')
    colour_type_name = request.form.get('colourTypeName')
    material_type_name = request.form.get('materialTypeName')
    bag_type_name = request.form.get('bagTypeName')
    wp_product = request.form.get('wpProduct')
    job_card_id = request.form.get('jobCardId')
    production_id = request.form.get('productionId')
    process_id = request.form.get('processId')
    machinery_id = request.form.get('MachineryId')
    product_id = request.form.get('productId')
    employee_id = request.form.get('employeeId')
    shift_id = request.form.get('shiftId')
    unit_id = request.form.get('unitId')
    packer = request.form.get('packer')
    username = request.form.get('username')
    lableMicron = request.form.get('lableMicron')
    lableDate = request.form.get('lableDate')
    lableWeight = request.form.get('lableWeight')
    shift = request.form.get('shift')
    unit_n = request.form.get('unitN')
    user = request.form.get('employeeId')
    rollId = request.form.get('rollId')
    sticker = 20
    
    code = generate_unique_code()
    
    # Save data to temp_items table
    conn = get_db()
    cursor = conn.cursor()
    
    # Insert data into the database
    cursor.execute('''
        INSERT INTO temp_items (
            productionId,jobcarditemId,productId, qnt, unitId, weight, processId, WeightState,
            WpProduct, shiftId, code,rollId 
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ? ,?,?)
    ''', (
        production_id,
        job_card_id,
        product_id,
        quantity,
        unit_id,
        quantity,
        process_id,
        187,
        0,
        31,
        code,
        rollId
    ))
    
    # Commit the transaction
    conn.commit()
    conn.close()
    app.logger.info("Data saved to temp_items table")
    
    # Continue with jobcard processing
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if the jobcardId already exists
    cursor.execute('''
        SELECT * FROM current_jobcards WHERE jobcardId = ?
    ''', (job_card_id,))
    row = cursor.fetchone()
    conn.commit()
    conn.close()

    if row:
        # If the row is found, pass it to the processing function
        return render_template('jobcard_offline.html', 
                             jobcard_data=row,
                             packer=packer,
                             username=username,
                             sticker=sticker,
                             stickers=stickers,
                             production_id=production_id,
                             lableMicron=lableMicron,
                             lableDate=lableDate,
                             lableWeight=lableWeight,
                             user=user,
                             rollId=rollId,
                             lable_text=lable_text,
                             code=code)
    else:
        # Connect to the database
        conn = get_db()
        cursor = conn.cursor()

        # Insert data into the database
        cursor.execute('''
            INSERT INTO current_jobcards (
                jobcarditemId, bagtypeName, materialName, quantity, colourName, productName,
                customerName, minWeight, maxweight, unitpackName, wpProduct,
                jobcardId, productionId, processId, productId, unitId, packer, process,
                unitName, userName
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job_card_id,
            bag_type_name,
            material_type_name,
            quantity,
            colour_type_name,
            product_type_name,
            customer_type_name,
            min_param,
            max_param,
            unit_pack_type_name,
            wp_product,
            job_card_id,
            production_id,
            process_id,
            product_id,
            unit_id,
            packer,
            shift,
            unit_n,
            username
        ))

        # Commit the transaction
        conn.commit()
        conn.close()

        # Get the inserted jobcard data
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM current_jobcards WHERE jobcardId = ?
        ''', (job_card_id,))
        row = cursor.fetchone()
        conn.commit()
        conn.close()
            
        return render_template('jobcard_offline.html', 
                             jobcard_data=row,
                             packer=packer,
                             username=username,
                             sticker=sticker,
                             stickers=stickers,
                             production_id=production_id,
                             lableMicron=lableMicron,
                             lableDate=lableDate,
                             lableWeight=lableWeight,
                             user=user,
                             lable_text=lable_text,
                             rollId=rollId,
                             code=code)


# @app.route('/process_form_production', methods=['POST'])
# def process_form_production():
#     # Extract form data
#     quantity = request.form.get('quantity')
#     max_param = request.form.get('max')
#     min_param = request.form.get('minW')
#     unit_pack_type_name = request.form.get('unitPackTypeName')
#     customer_type_name = request.form.get('customerTypeName')
#     product_type_name = request.form.get('productTypeName')
#     colour_type_name = request.form.get('colourTypeName')
#     material_type_name = request.form.get('materialTypeName')
#     bag_type_name = request.form.get('bagTypeName')
#     wp_product = request.form.get('wpProduct')
#     job_card_id = request.form.get('jobCardId')
#     production_id = request.form.get('productionId')
#     process_id = request.form.get('processId')
#     machinery_id = request.form.get('MachineryId')
#     product_id = request.form.get('productId')
#     employee_id = request.form.get('employeeId')
#     shift_id = request.form.get('shiftId')
#     unit_id = request.form.get('unitId')
#     packer = request.form.get('packer')
#     username = request.form.get('username')
#     lableMicron = request.form.get('lableMicron')
#     lableDate = request.form.get('lableDate')
#     lableWeight = request.form.get('lableWeight')
#     shift = request.form.get('shift')
#     unit_n = request.form.get('unitN')
#     user = request.form.get('employeeId')
#     rollId = request.form.get('rollId')
#     sticker = 20
    
#     conn = get_db()
#     cursor = conn.cursor()
    
#     code = generate_unique_code()

#     # Insert data into the database
#     cursor.execute('''
#         INSERT INTO temp_items (
#             productionId,jobcarditemId,productId, qnt, unitId, weight, processId, WeightState,
#             WpProduct, shiftId, code,rollId 
#         ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ? ,?,?)
#     ''', (
#         production_id,
#         job_card_id,  # Assuming jobcarditemId is auto-incremented
#         product_id,
#         quantity ,  # quantity is not provided in the form
#         unit_id,
#         quantity,
#         process_id,
#         187,  # avgweight is not provided in the form
#         0,
#         31,
#         code,
#         rollId

#     ))

#     # Commit the transaction
#     conn.commit()
#     conn.close()

    
    
    
        
#     conn = get_db()
#     cursor = conn.cursor()
#     # Check if the jobcardId already exists
#     cursor.execute('''
#         SELECT * FROM current_jobcards WHERE jobcardId = ?
#     ''', (job_card_id,))
#     row = cursor.fetchone()
#     conn.commit()
#     conn.close()

#     if row:
#             # If the row is found, pass it to the processing function
#            return render_template('jobcard_offline.html', jobcard_data=row,packer=packer,username=username,sticker=sticker,  production_id=production_id,lableMicron=lableMicron,lableDate=lableDate,lableWeight=lableWeight,user=user,rollId=rollId,code=code)
#     else:

#         # Connect to the database
#         conn = get_db()
#         cursor = conn.cursor()

#         # Insert data into the database
#         cursor.execute('''
#             INSERT INTO current_jobcards (
#                 jobcarditemId, bagtypeName, materialName, quantity, colourName, productName,
#                 customerName, minWeight, maxweight, unitpackName, wpProduct,
#                 jobcardId, productionId, processId, productId, unitId, packer, process,
#                 unitName, userName
#             ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         ''', (
#             job_card_id,  # Assuming jobcarditemId is auto-incremented
#             bag_type_name,
#             material_type_name,
#             quantity,  # quantity is not provided in the form
#             colour_type_name,
#             product_type_name,
#             customer_type_name,
#             min_param,  # avgweight is not provided in the form
#             max_param,
#             unit_pack_type_name,
#             wp_product,
#             job_card_id,
#             production_id,
#             process_id,
#             product_id,
#             unit_id,
#             packer,
#             shift,  # Assuming shift is equivalent to 'process'
#             unit_n,  # Assuming unit_n is equivalent to 'unitName'
#             username
#         ))

#         # Commit the transaction
#         conn.commit()
#         conn.close()

#             # Connect to the database
#         conn = get_db()
#         cursor = conn.cursor()
        
#         conn = get_db()
#         cursor = conn.cursor()
#         # Check if the jobcardId already exists
#         cursor.execute('''
#             SELECT * FROM current_jobcards WHERE jobcardId = ?
#         ''', (job_card_id,))
#         row = cursor.fetchone()
#         conn.commit()
#         conn.close()
            
#         return render_template('jobcard_offline.html', jobcard_data=row,packer=packer,username=username,sticker=sticker,production_id=production_id,lableMicron=lableMicron,lableDate=lableDate,lableWeight=lableWeight,user=user,rollId=rollId,code=code)








@app.route('/print',methods = ['POST', 'GET'])

def print():
    
    #PrintWeight()
    return render_template('print.html')

import string
import random

def generate_unique_code(length=13):
    digits = string.digits  # 0-9
    unique_code = ''.join(random.choices(digits, k=length))
    return unique_code


@app.route('/api_productionitem', methods=['POST'])
def api_productionitem():
    try:
        # Get request data
        request_data = request.get_json()
        
        # Extract each parameter individually
        quantityParam = request_data.get('quantity')
        weightParam = request_data.get('quantity')
        jobcardParam = request_data.get('jobCardId')
        productionParam = request_data.get('productionId')
        processParam = request_data.get('processId')
        machineParam = request_data.get('MachineryId')
        employeeParam = request_data.get('employeeId')
        shiftParam = request_data.get('shiftId')
        productParam = request_data.get('productId')
        unitParam = request_data.get('unitId')
        wpProduct = request_data.get('wpProduct')
        weightState = request_data.get('weightState')
        codeParam = request_data.get('code')
        rollIdParam = request_data.get('rollId')
        
        # Force weight to 187 for this API endpoint (optional - uncomment if you want to force it)
        # weightParam = 187
        
        # Generate unique code if not provided
        if not codeParam or codeParam == '':
            codeParam = generate_unique_code()
        
        # Jobcard local fields
        process = request_data.get('process')
        bagtype = request_data.get('bagtype')
        materialtype = request_data.get('materialtype')
        unittype = request_data.get('unittype')
        colour = request_data.get('colour')
        unitpack = request_data.get('unitpack')
        client = request_data.get('client')
        username = request_data.get('username')
        packer = request_data.get('packer')
        shift = request_data.get('shift')
        jobcard_json = request_data.get('jobcard')
        
        # Validate required fields
        required_fields = {
            'quantity': quantityParam,
            'jobCardId': jobcardParam,
            'productionId': productionParam,
            'processId': processParam,
            'MachineryId': machineParam,
            'employeeId': employeeParam,
            'shiftId': shiftParam
        }
        
        missing_fields = []
        for field_name, field_value in required_fields.items():
            if not field_value:
                missing_fields.append(field_name)
        
        if missing_fields:
            return jsonify({"success": False, "error": f"Missing required fields: {', '.join(missing_fields)}"}), 400
        
        # Save to local tables
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # 1. Insert into temp_items table
        insert_temp_data = (
            productionParam,           # productionId
            jobcardParam,              # jobcarditemId
            productParam,              # productId
            quantityParam,             # qnt
            unitParam,                 # unitId
            weightParam,               # weight (now defaults to 187)
            processParam,              # processId
            187,               # weightState
            0,                 # wpProduct
            31,                # shiftId
            codeParam,                 # code (generated unique code)
            rollIdParam                # rollId
        )
        
        cursor.execute('''
            INSERT INTO temp_items 
            (productionId, jobcarditemId, productId, qnt, unitId, weight, processId, weightState, wpProduct, shiftId, code, rollId)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', insert_temp_data)
        
        temp_inserted_id = cursor.lastrowid
        
        # 2. Check if jobcard_local exists with same job and data
        cursor.execute('''
            SELECT job, data, jobcard_json FROM jobcard_local 
            WHERE job = ? AND data = ?
        ''', (str(jobcardParam), str(productionParam)))
        
        existing_jobcard = cursor.fetchone()
        
        # Check if we need to update jobcard_local
        should_save_jobcard = False
        
        if existing_jobcard:
            existing_json = existing_jobcard[2]
            if existing_json:
                try:
                    import json
                    existing_data = json.loads(existing_json) if isinstance(existing_json, str) else existing_json
                    should_save_jobcard = True
                except:
                    should_save_jobcard = True
            else:
                should_save_jobcard = True
        else:
            should_save_jobcard = True
        
        # 3. Insert or replace into jobcard_local table
        if should_save_jobcard and jobcard_json:
            import json
            if isinstance(jobcard_json, dict):
                jobcard_json['productionId'] = productionParam
                jobcard_json_str = json.dumps(jobcard_json)
            else:
                jobcard_json_str = str(jobcard_json)
            
            insert_jobcard_data = (
                str(jobcardParam),           # job
                str(productionParam),        # data = productionId
                employeeParam,               # user_id
                process,                     # process
                str(processParam),           # processId
                bagtype,                     # bagtype
                materialtype,                # materialtype
                machineParam,                # machineId
                unittype,                    # unittype
                colour,                      # colour
                unitpack,                    # unitpack
                client,                      # client
                None,                        # serialNo
                username,                    # username
                packer,                      # packer
                shift,                       # shift
                str(rollIdParam),            # rollId
                jobcard_json_str             # jobcard_json
            )
            
            cursor.execute('''
                INSERT OR REPLACE INTO jobcard_local 
                (job, data, user_id, process, processId, bagtype, materialtype, machineId, unittype, colour, unitpack, client, serialNo, username, packer, shift, rollId, jobcard_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', insert_jobcard_data)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "Production item saved to local tables",
            "temp_item_id": temp_inserted_id,
            "code": codeParam,
            "jobcard_updated": should_save_jobcard,
            "weight_used": weightParam,  # Include the weight value used (187 by default)
            "data": {
                "quantity": quantityParam,
                "weight": weightParam,  # Will be 187 if not provided
                "jobCardId": jobcardParam,
                "productionId": productionParam,
                "processId": processParam,
                "machineId": machineParam,
                "employeeId": employeeParam,
                "shiftId": shiftParam,
                "productId": productParam,
                "unitId": unitParam,
                "wpProduct": wpProduct,
                "weightState": weightState,
                "code": codeParam,
                "rollId": rollIdParam
            }
        }), 200
        
    except Exception as e:
        import traceback
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500
        
@app.route('/productionitem', methods=['POST'])
def productionitem():
    
#     db = get_db()
#     cursor = db.cursor()
#     cursor.execute('SELECT url FROM settings  WHERE id = 1')
#     urlturple = cursor.fetchone()
# 
#     url = str(urlturple[0])
    
    

    request_data = request.get_json()
    quantityParam = request_data['quantity']
    weightParam = request_data['weight']
    jobcardParam = request_data['jobCardId']
    productionParam = request_data['productionId']
    processParam = request_data['processId']
    machineParam = request_data['MachineryId']
    employeeParam = request_data['employeeId']
    shiftParam = request_data['shiftId']
    productParam = request_data['productId']
    unitParam = request_data['unitId']
    wpProduct = request_data['wpProduct']
    weightState = request_data['weightState']

  
    data = {

        'qnt': quantityParam,
        'weight': weightParam,
        'jobcarditemId':  jobcardParam ,
        'productionId': productionParam,
        'machine': machineParam,
        'userId':  employeeParam,
        'shiftId': shiftParam,
        'productId': productParam,
        'unitId': unitParam,
        'wpProduct': wpProduct,
        'processId': processParam,
        ' weightState': weightState

    }
    
    
        
    data_temp = [
        (productionParam,jobcardParam,productParam,quantityParam,unitParam, weightParam,processParam,weightState,wpProduct,shiftParam)
    ]
    
        
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.executemany('INSERT INTO temp_items (productionId,jobcarditemId,productId,qnt,unitId,weight,processId,weightState,wpProduct,shiftId) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',data_temp)
    conn.commit()
    cursor.close()
    conn.close()
    

    data = 10


    return jsonify(data)


@app.route('/complete', methods=['POST'])
def complete():
    
    db = get_db()
    cursor = db.cursor()
    # cursor.execute('SELECT url FROM settings  WHERE id = 1')
    # urlturple = cursor.fetchone()

    url = fetchUrl()

    request_data = request.get_json()


    productionParam = request_data['productionId']


    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    
    cursor.execute("""
        UPDATE user_jobcard
        SET enabled = 0
        WHERE productionId = ?
    """, (productionParam,))  
    
    conn.commit()
    conn.close()


  
    data = {

        'id': productionParam,

    }

    response = requests.get(f'{url}/qryproduction/destroy', params=data)
    data = response.json()


    return jsonify(data)


# @app.route('/productionite',methods = ['POST' , 'GET'])
# def productionitem():
      
#     if request.method == 'POST':
#       quantityParam = request.form['quantity']
#       jobcardParam = request.form['jobCardId']
#       productionParam = request.form['productionId']
#       processParam = request.form['processId']
#       machineParam = request.form['MachineryId']
#       employeeParam = request.form['employeeId']
#       shiftParam = request.form['shiftId']
#       productParam = request.form['productId']
#       unitParam = request.form['unitId']

 


#     url = 'http://localhost/LaravelCRUD'  
#     data = {

#         'qnt': quantityParam,
#         'jobcarditemId':  jobcardParam ,
#         'productionId': productionParam,
#         'machine': machineParam,
#         'userId':  employeeParam,
#         'shiftId': shiftParam,
#         'productId': productParam ,
#         'unitId': unitParam,
#         'processId': processParam

#     }
#3080
#     response = requests.get(url + '/qryproductionitems/store', params=data)
#     data = response.json()

  

#     return render_template('main.html')




@app.route('/closeSerialPort', methods=['POST', 'GET'])

def closeSerialPort():
    
    
    mySerialport()
    mySerialport.closeAndExitSerialPort() 

    data = "done"

    return jsonify(data)



@app.route('/scale', methods=['POST', 'GET'])



def scale():


    mySerialport()  # Create serial port.
    mySerialport.myOpenSerialPort()  # Open the port.
    

    while True:
        try:
            # Getting serial data

            foo = mySerialport.myReadbyte()
            #if foo is not None:
            # for i in range(1, 30):
            #    continue
            # for i in range(1, 11):
            if '=' in foo:
                
                cleaned_data = foo.strip("=")
            else:
                cleaned_data = foo
                
                     
            # Convert the string to a float
            decimal_value = float(cleaned_data)
            return jsonify(decimal_value )
            # break
            # If foo is None, continue to the next iteration of the loop
            #continue
        except Exception as e:
            # Handle any exceptions that might occur during r
            # eading
             print("Error:", e)
          


    

       

@app.route('/product',methods = ['POST', 'GET'])
def product():

    api_url = "https://sailingpackaging.co.za/queryrest/qryproduct?id=200"
    response = requests.get(api_url)
    resp = response.json()

    return render_template('product.html', resp = resp)


# @app.route('/canvas',methods = ['POST', 'GET'])
# def canvas():

#     return render_template('canvas.html')


# @app.route('/toprintn',methods = ['POST', 'GET'])
# def toprintn():

#     return render_template('toprint.html')

# @app.route('/production', methods=['POST', 'GET'])
# def production():
#     productionitems = 0 
#     return render_template('production.html', productionitems=productionitems)


# @app.route('/toprintn1',methods = ['POST', 'GET'])
# def toprintn1():
    
#     data_to_print = "\x1B\x40Hello, Xprinter!\nThis is a test print.\n\x0A\x0A\x0A\x0A"

#     # Call the function to print to the Xprinter
#     #print_to_xprinter(data_to_print)

#     drive_list = win32api.GetLogicalDriveStrings()
#     leng = len(drive_list) 
#     val1 = "count:" + str(leng)
#     print (val1)
#     drive_list = drive_list.split("\x00")[0:-1]  # the last element is ""
#     for letter in drive_list:
#        let = format(letter)
#        if let != None:
#            print("a" + let)
#        if win32file.GetDriveType(letter) == win32file.DRIVE_REMOVABLE:# check if the drive is of type removable 
#            let1 = format(letter)
#            if let1 != None:
#                print("b" + let1)


#     #usb_devices = usb.core.find(find_all=True)
#     #for usb_device in usb_devices:
#     #   print(usb_device)

#     return render_template('toprint.html')


# def find_xprinter():
#     # Find Xprinter XP-470B USB device
#     return usb.core.find(idVendor=0x2D84, idProduct=0xB468)

# def print_to_xprinter(data):
#     # Find the Xprinter device
#     xprinter = find_xprinter()

#     if xprinter is None:
#         print("Xprinter XP-470B not found.")
#         return

#     try:
#         # Detach the kernel driver if it's attached
#         if xprinter.is_kernel_driver_active(0):
#             xprinter.detach_kernel_driver(0)

#         # Set configuration
#         xprinter.set_configuration()

#         # Write data to the printer
#         xprinter.write(1, data.encode('utf-8'), 1000)

#     finally:
#         # Reattach the kernel driver
#         usb.util.dispose_resources(xprinter)






   

@app.route('/success/<name>')
def success(name):
   return 'welcome %s' % name

#@app.route('/login',methods = ['POST', 'GET'])
#def login():
#   if request.method == 'POST':
#      user = request.form['nm']
#      return redirect(url_for('success',name = user))
#   else:
#      user = request.args.get('nm')
#      return redirect(url_for('success',name = user))

@app.route('/hello/<name>')
def hello_name(name):
   return 'Hello %s!' % name


@app.route('/admin')
def hello_admin():
   return 'Hello Admin'

@app.route('/guest/<guest>')
def hello_guest(guest):
   return 'Hello %s as Guest' % guest

@app.route('/user/<name>')
def hello_user(name):
   if name =='admin':
      return redirect(url_for('hello_admin'))
   else:
      return redirect(url_for('hello_guest',guest = name))
    
    

@app.route('/updatesettings', methods=['POST', 'GET'])
def updatesettings():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Check if request is JSON (from React) or form data (from old HTML)
    if request.is_json:
        data = request.get_json()
        admin_param = data.get('username', '')
        url_param = data.get('url', '')
        scaleport_param = data.get('usbPort', '')
        process_param = data.get('Process', '')
        broker_param = data.get('broker_ip', '')
        server_param = data.get('server', '')
        protocol_param = data.get('protocol', '')
        label_width = data.get('labelWidth', '50')
        label_height = data.get('labelHeight', '50')
        printer_name = data.get('printerName', 'default_printer')
        ip_address = data.get('ipAddress', '')
    else:
        # Handle form data from old HTML form
        admin_param = request.form.get('admin', '')
        url_param = request.form.get('url', '')
        scaleport_param = request.form.get('scaleport', '')
        process_param = request.form.get('process', '')
        broker_param = request.form.get('broker_ip', '')
        server_param = request.form.get('server', '')
        protocol_param = request.form.get('protocol', '')
        label_width = request.form.get('labelWidth', '50')
        label_height = request.form.get('labelHeight', '50')
        printer_name = request.form.get('printerName', 'default_printer')
        ip_address = request.form.get('ipAddress', '')
    
    # Updated SQL query with new columns
    cursor.execute("""
        UPDATE settings SET 
            username = ?, 
            url = ?, 
            usbPort = ?,
            Process = ?,
            broker_ip = ?,
            server = ?,
            protocol = ?,
            labelWidth = ?,
            labelHeight = ?,
            printerName = ?,
            ipAddress = ?
        WHERE id = ?
    """, (
        admin_param, 
        url_param, 
        scaleport_param, 
        process_param,
        broker_param,
        server_param,
        protocol_param,
        label_width,
        label_height,
        printer_name,
        ip_address,
        1
    ))
    
    cursor.execute('SELECT COUNT(*) FROM user_jobcard WHERE enabled = 0')
    
    if cursor.fetchone()[0] > 0:
        cursor.execute('DELETE FROM user_jobcard WHERE enabled = 0')
        
    conn.commit()
    conn.close()

    # Return JSON response for API calls, redirect for form submissions
    if request.is_json:
        return jsonify({'success': True, 'message': 'Settings updated successfully'})
    else:
        return redirect(url_for('index'))

# @app.route('/userDetails', methods=['POST', 'GET'])

# def userDetails():
    
#     db = get_db()
#     cursor = db.cursor()
#     cursor.execute('SELECT url FROM settings  WHERE id = 1')
#     urlturple = cursor.fetchone()

#     url = str(urlturple[0])



#     request_data = request.get_json()
#     userId = request_data['userId']
    
#     #process_url = requests.get(f'{url}/userrest/qryUser?id='+ str(userId))

#     #process_url = ('https://sailingpackaging.co.za/userrest/qryUser?id='+ str(userId))
#     process_url = f"{url}userrest/qryUser?id=" + str(userId)
#     response = requests.get(process_url)
#     data = response.json()
    
    
  

#     return jsonify( data )


@app.route('/page-data', methods=['GET'])
def page_data():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name FROM machines")
    machines_raw = cursor.fetchall()
    
    conn.close()

    machines = [{"id": row[0], "name": row[1]} for row in machines_raw]

    processes = [
        {"id": 24, "name": "Bagging"},
        {"id": 23, "name": "Extruding"},
        {"id": 23, "name": "Printing"},
    ]

    shifts = [
        {"id": 30, "name": "Day"},
        {"id": 31, "name": "Night"},
    ]

    return jsonify({
        "machines": machines,
        "processes": processes,
        "shifts": shifts
    })



# Add these helper functions at the top of your file or in a separate module

from datetime import datetime
import json

from datetime import datetime
import json

def get_user_from_local_cache(userId, max_cache_age_minutes=200):
    """Get user from local cache if not expired"""
    db = get_db()
    cursor = db.cursor()
    
    try:
        cursor.execute("""
            SELECT userId, username, password, date FROM user_details 
            WHERE userId = ? 
            ORDER BY date DESC LIMIT 1
        """, (userId,))
        
        result = cursor.fetchone()
        if result:
            user_id, username, password, cache_date = result
            
            # Parse the cache date
            try:
                if isinstance(cache_date, str):
                    last_updated = datetime.strptime(cache_date, '%Y-%m-%d %H:%M:%S')
                else:
                    last_updated = datetime.strptime(str(cache_date), '%Y-%m-%d %H:%M:%S')
            except:
                last_updated = datetime.now()
            
            age_minutes = (datetime.now() - last_updated).total_seconds() / 60
            
            if age_minutes < max_cache_age_minutes:
                app.logger.info(f"Cache hit for userId: {user_id} (username: {username}, age: {age_minutes:.1f} minutes)")
                return {
                    "userId": user_id,
                    "username": username,
                    "password": password,
                    "cached_date": cache_date
                }
            else:
                app.logger.info(f"Cache expired for userId: {userId} (age: {age_minutes:.1f} minutes)")
                return None
    except Exception as e:
        app.logger.error(f"Error reading from cache: {e}")
        return None
    finally:
        db.close()
    
    return None

def save_user_to_local_cache(userId, username, password):
    """Save user credentials to local cache"""
    db = get_db()
    cursor = db.cursor()
    
    try:
        current_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute("""
            INSERT OR REPLACE INTO user_details (userId, username, password, date)
            VALUES (?, ?, ?, ?)
        """, (userId, username, password, current_date))
        db.commit()
        app.logger.info(f"User saved to cache - ID: {userId}, Username: {username}, Password: {'*' * len(password) if password else 'None'}, Date: {current_date}")
        return True
    except Exception as e:
        app.logger.error(f"Error saving to cache: {e}")
        return False
    finally:
        db.close()

def create_user_details_table():
    """Create the user_details table if it doesn't exist"""
    db = get_db()
    cursor = db.cursor()
    
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId TEXT UNIQUE NOT NULL,
                username TEXT NOT NULL,
                password TEXT NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create an index on userId for faster lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_details_userId 
            ON user_details(userId)
        """)
        
        db.commit()
        app.logger.info("User details table created/verified successfully")
    except Exception as e:
        app.logger.error(f"Error creating user_details table: {e}")
    finally:
        db.close()


@app.route('/settings', methods=['POST', 'GET'])
def settings():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT username, url, usbPort, operatingsys, ipAddress, broker_ip, process, server, protocol, labelWidth, labelHeight, printerName FROM settings WHERE id = ?", (1,))
    settingInfo = cursor.fetchone()

    os = socket.gethostname()
    
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip_address = s.getsockname()[0]
    s.close()
    
    ip = "000000000"

    if settingInfo:
        username = settingInfo[0]  
        url = settingInfo[1]  
        usb_port = settingInfo[2]  
        operating_sys = settingInfo[3]  
        ipAddress = settingInfo[4]
        broker_ip = settingInfo[5] 
        process = settingInfo[6] 
        server = settingInfo[7] 
        protocol = settingInfo[8]
        label_width = settingInfo[9] if len(settingInfo) > 9 else '50'
        label_height = settingInfo[10] if len(settingInfo) > 10 else '50'
        printer_name = settingInfo[11] if len(settingInfo) > 11 else 'default_printer'

        return render_template('settings.html',
                               server=server,
                               protocol=protocol,
                               os=os,
                               broker_ip=broker_ip,
                               process=process,
                               username=username,
                               url=url,
                               usb_port=usb_port,
                               operating_sys=os,
                               ip_address=ip_address,
                               ip=ip,
                               labelWidth=label_width,
                               labelHeight=label_height,
                               printerName=printer_name)
    else:
        return "No settings found"

@app.route('/userDetails', methods=['POST', 'GET'])
def userDetails():
    global mqtt_response

    create_user_details_table()

    db = get_db()
    cursor = db.cursor()

    try:
        url = fetchUrl()

        # Get userId from GET or POST
        if request.method == "GET":
            userId = request.args.get("userId")
        else:
            request_data = request.get_json(silent=True)
            userId = request_data.get("userId") if request_data else None

        if not userId:
            app.logger.error("Missing userId in request")
            return jsonify({"error": "userId is required"}), 400

        app.logger.info(f"Fetching user details for userId: {userId}")

        # STEP 1: Check local database (access by index [0])
        cursor.execute(
            "SELECT username, password FROM user_details WHERE userId = ?",
            (userId,)
        )
        local_user = cursor.fetchone()

        if local_user:
            return jsonify({
                "name": local_user[0],      # ← Access by index [0] for username
                "other": local_user[1],     # ← Access by index [1] for password
                "source": "local"
            })

        # STEP 2: MQTT
        if connect_mqtt():
            try:
                set_protocol_mqtt()

                mqtt_response = None

                client.subscribe("user/response")

                payload = json.dumps({"id": userId})
                client.publish("user/request", payload)

                app.logger.info(f"Published MQTT request: {payload}")

                start_time = time.time()

                while time.time() - start_time < MQTT_TIMEOUT:

                    if mqtt_response:

                        username = (
                            mqtt_response.get("name")
                            or mqtt_response.get("username")
                            or mqtt_response.get("user")
                            or ""
                        )

                        password = (
                            mqtt_response.get("other")
                            or mqtt_response.get("password")
                            or mqtt_response.get("pass")
                            or ""
                        )

                        if username and password:
                            cursor.execute("""
                                INSERT OR REPLACE INTO user_details
                                (userId, username, password)
                                VALUES (?, ?, ?)
                            """, (userId, username, password))
                            db.commit()

                        return jsonify({
                            "name": username,
                            "other": password,
                            "source": "mqtt"
                        })

                    time.sleep(0.1)

                app.logger.warning(
                    f"MQTT timeout for userId {userId}"
                )

            except Exception as e:
                app.logger.error(f"MQTT error: {e}")

        # STEP 3: HTTP fallback
        set_protocol_http()

        process_url = f"{url}userrest/qryUser?id={userId}"

        app.logger.info(f"HTTP fallback: {process_url}")

        response = requests.get(process_url, timeout=10)
        response.raise_for_status()

        data = response.json()

        username = (
            data.get("name")
            or data.get("username")
            or data.get("user")
            or ""
        )

        password = (
            data.get("other")
            or data.get("password")
            or data.get("pass")
            or ""
        )

        if username and password:
            cursor.execute("""
                INSERT OR REPLACE INTO user_details
                (userId, username, password)
                VALUES (?, ?, ?)
            """, (userId, username, password))
            db.commit()

        return jsonify({
            "name": username,
            "other": password,
            "source": "http"
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "HTTP request timeout"
        }), 504

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "HTTP connection failed"
        }), 503

    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response else 500
        return jsonify({
            "error": str(e)
        }), status

    except Exception as e:
        app.logger.exception("Unexpected error")
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        db.close()

def generate_unique_code(length=13):
    digits = string.digits  # 0-9
    unique_code = ''.join(random.choices(digits, k=length))
    return unique_code


# Example usage
#code = generate_unique_code()
#print(code)


    

# s1_ip = resolve_s1()
# if s1_ip:
#     api_url = f"http://{s1_ip}/LaravelCRUD"
#     print(f"Calling API at: {api_url}")

################################################################################################################################################################################
from flask import render_template_string

@app.route('/launch')
def launch():
    # Pull everything from Flask session
    prod_data = {
        "productionId": session.get('productionId'),  # make sure you set this in api_login
        "userId":       session.get('userId'),
        "username":     session.get('username'),
        "packer":       session.get('packer'),
        "shift":        session.get('shift'),
        "rollId":       session.get('rollId'),
        "jobcardId":    session.get('jobcardId'),
        "machineId":    session.get('machineId'),
        "processId":    session.get('processId'),
    }
    return render_template_string("""
<!DOCTYPE html>
<html>
<head><title>Loading...</title></head>
<body>
<script>
  sessionStorage.setItem('productionData', JSON.stringify({{ data | tojson }}));
  window.location.replace('http://localhost:3000/jobcard');
</script>
</body>
</html>
""", data=prod_data)




@app.route('/api/jobcard-data', methods=['GET'])
def api_jobcard_data():
    global mqtt_response
    
    try:
        url = fetchUrl()
        jobcardId = request.args.get('jobcardId')
        
        if not jobcardId:
            return jsonify({'error': 'jobcardId is required'}), 400

        # Initialize lookup tables in your existing production database
        init_lookup_database()

        app.logger.info(f"=== JOBCARD DATA REQUEST START for ID: {jobcardId} ===")
        
        # ─── Try MQTT first for jobcard data ──────────────────────────────────────────
        jobcard_data = None
        mqtt_success = False
        
        if connect_mqtt():
            try:
                set_protocol_mqtt()
                
                mqtt_response = None
                
                # Subscribe to jobcard response topic
                client.subscribe("qryjobcard/response")
                app.logger.info(f"Subscribed to topic: qryjobcard/response")
                
                # Prepare jobcard request message
                payload = json.dumps({"id": jobcardId})
                
                # Publish jobcard request
                client.publish("qryjobcard/request", payload)
                app.logger.info(f"Published MQTT jobcard request for ID: {jobcardId}")
                
                # Wait for response with timeout
                start_time = time.time()
                timeout = 120
                
                while time.time() - start_time < timeout:
                    if mqtt_response:
                        app.logger.info(f"MQTT RESPONSE RECEIVED at {time.time() - start_time:.2f} seconds")
                        app.logger.info(f"Raw MQTT response content: {json.dumps(mqtt_response, indent=2)}")
                        
                        # Check if response contains jobcard data
                        if mqtt_response.get('jobcardId') == jobcardId or 'jobcarditems' in mqtt_response:
                            jobcard_data = mqtt_response
                            mqtt_success = True
                            app.logger.info(f"✅ MQTT jobcard data received successfully for ID: {jobcardId}")
                            break
                    time.sleep(0.1)
                
                if not mqtt_success:
                    app.logger.warning(f"⏰ MQTT jobcard timeout after {timeout} seconds for ID: {jobcardId}")
                    
            except Exception as mqtt_error:
                app.logger.warning(f"❌ MQTT jobcard request failed: {str(mqtt_error)}")
                mqtt_success = False
        else:
            app.logger.warning(f"MQTT connection failed, cannot connect to broker")
        
        # ─── HTTP FALLBACK for jobcard data if MQTT failed ──────────────────────────
        if not mqtt_success:
            app.logger.info(f"📡 Using HTTP fallback for jobcard ID: {jobcardId}")
            http_url = f"{url}qryjobcarditems/show?id={jobcardId}"
            app.logger.info(f"HTTP URL: {http_url}")
            
            try:
                response = requests.get(http_url, timeout=120)
                app.logger.info(f"HTTP Response status code: {response.status_code}")
                response.raise_for_status()
                jobcard_data = response.json()
                app.logger.info(f"✅ HTTP jobcard data received successfully")
                app.logger.info(f"HTTP Response data: {json.dumps(jobcard_data, indent=2)}")
            except Exception as http_error:
                app.logger.error(f"❌ HTTP request failed: {str(http_error)}")
                raise

        # ─── Extract IDs from jobcard data ───────────────────────────────────────────
        app.logger.info(f"=== EXTRACTING DATA FROM JOBCARD ===")
        app.logger.info(f"Full jobcard_data keys: {list(jobcard_data.keys()) if jobcard_data else 'None'}")
        
        processId    = jobcard_data.get('jobcarditems', [{}])[0].get('processId', '')
        bagType      = jobcard_data.get('product', [{}])[0].get('bagType', '')
        materialType = jobcard_data.get('product', [{}])[0].get('materialTypeId', '')
        unitType     = jobcard_data.get('product', [{}])[0].get('unitTypeId', '')
        unitPackId   = jobcard_data.get('product', [{}])[0].get('unitPackId', '')
        colourType   = jobcard_data.get('product', [{}])[0].get('color', '')
        customerType = jobcard_data.get('jobcard', [{}])[0].get('customerId', '')
        
        app.logger.info(f"Extracted values:")
        app.logger.info(f"  - processId: {processId}")
        app.logger.info(f"  - bagType: {bagType}")
        app.logger.info(f"  - materialType: {materialType}")
        app.logger.info(f"  - unitType: {unitType}")
        app.logger.info(f"  - unitPackId: {unitPackId}")
        app.logger.info(f"  - colourType: {colourType}")
        app.logger.info(f"  - customerType: {customerType}")

        # ─── Cache-First Lookup Function ────────────────────────────────────────────
        def fetch_type_with_cache(type_id, is_customer=False):
            """
            First check local database, if not found then fetch from backend (MQTT/HTTP)
            and save to local database for next time
            """
            if not type_id:
                app.logger.info(f"Lookup skipped: empty ID")
                return ''
            
            # STEP 1: Check local database first
            if is_customer:
                cached_name = get_customer_from_local(type_id)
            else:
                cached_name = get_type_from_local(type_id)
            
            if cached_name:
                app.logger.info(f"✅ CACHE HIT for {'customer' if is_customer else 'type'}: {type_id} -> {cached_name}")
                return cached_name
            
            # STEP 2: Not in cache, fetch from backend
            app.logger.info(f"📡 CACHE MISS for {'customer' if is_customer else 'type'}: {type_id}, fetching from backend...")
            
            backend_name = None
            
            # Try MQTT first for backend fetch
            if connect_mqtt():
                try:
                    set_protocol_mqtt()
                    global mqtt_response
                    mqtt_response = None
                    client.subscribe("qrytype/response")
                    
                    # Prepare payload based on type
                    if is_customer:
                        payload = json.dumps({"customer": type_id})
                    else:
                        payload = json.dumps({"name": type_id})
                    
                    client.publish("qrytype/request", payload)
                    app.logger.info(f"MQTT request sent for {'customer' if is_customer else 'type'}: {type_id}")
                    app.logger.info(f"MQTT payload: {payload}")
                    
                    # Wait for response
                    start_time = time.time()
                    timeout = 5
                    while time.time() - start_time < timeout:
                        if mqtt_response:
                            app.logger.info(f"MQTT response received: {json.dumps(mqtt_response, indent=2)}")
                            # Extract data from response (backend returns {data: "name"})
                            if isinstance(mqtt_response, dict):
                                # Check if response has 'data' field (from your backend)
                                backend_name = mqtt_response.get('data', '')
                                if not backend_name:
                                    # Try other common fields
                                    backend_name = mqtt_response.get('name', mqtt_response.get('result', ''))
                            elif isinstance(mqtt_response, str):
                                backend_name = mqtt_response
                            
                            if backend_name:
                                app.logger.info(f"✅ MQTT fetched {'customer' if is_customer else 'type'}: {type_id} -> {backend_name}")
                                break
                        time.sleep(0.1)
                        
                except Exception as e:
                    app.logger.warning(f"MQTT fetch failed: {e}")
            
            # HTTP fallback if MQTT failed
            if not backend_name:
                try:
                    if is_customer:
                        http_url = f"{url}qrytype/index?customer={type_id}"
                    else:
                        http_url = f"{url}qrytype/index?name={type_id}"
                    
                    app.logger.info(f"HTTP request: {http_url}")
                    response = requests.get(http_url, timeout=5)
                    result = response.json()
                    app.logger.info(f"HTTP response: {result}")
                    
                    # Parse HTTP response
                    if isinstance(result, dict):
                        backend_name = result.get('name', result.get('data', ''))
                    elif isinstance(result, str):
                        backend_name = result
                    elif isinstance(result, list) and len(result) > 0:
                        backend_name = result[0].get('name', '') if isinstance(result[0], dict) else str(result[0])
                    
                    if backend_name:
                        app.logger.info(f"✅ HTTP fetched {'customer' if is_customer else 'type'}: {type_id} -> {backend_name}")
                except Exception as e:
                    app.logger.warning(f"HTTP fetch failed: {e}")
            
            # STEP 3: Save to local database for next time
            if backend_name:
                if is_customer:
                    save_customer_to_local(type_id, backend_name)
                else:
                    save_type_to_local(type_id, backend_name)
                return backend_name
            else:
                app.logger.warning(f"⚠️ Could not fetch {'customer' if is_customer else 'type'} from backend: {type_id}")
                return ''

        # ─── Fetch all lookup values using cache-first strategy ─────────────────────
        app.logger.info(f"=== STARTING CACHE-FIRST LOOKUPS ===")
        process      = fetch_type_with_cache(processId, False)
        bagtype      = fetch_type_with_cache(bagType, False)
        materialtype = fetch_type_with_cache(materialType, False)
        unittype     = fetch_type_with_cache(unitType, False)
        unitpack     = fetch_type_with_cache(unitPackId, False)
        colour       = fetch_type_with_cache(colourType, False)
        customertype = fetch_type_with_cache(customerType, True)
        app.logger.info(f"=== LOOKUPS COMPLETE ===")
        app.logger.info(f"Results - process: {process}, bagtype: {bagtype}, customer: {customertype}")

        # ─── Build response payload ────────────────────────────────────────────────
        payload = {
            'jobcard':      jobcard_data,
            'process':      process if process else '',
            'processId':    processId if processId else '',
            'bagtype':      bagtype if bagtype else '',
            'materialtype': materialtype if materialtype else '',
            'unittype':     unittype if unittype else '',
            'unitpack':     unitpack if unitpack else '',
            'colour':       colour if colour else '',
            'client':       customertype if customertype else '',
            'method':       'mqtt' if mqtt_success else 'http'
        }

        app.logger.info(f"=== FINAL PAYLOAD ===")
        app.logger.info(f"Response method: {payload['method']}")
        app.logger.info(f"=== JOBCARD DATA REQUEST END ===")
        
        return jsonify(payload)

    except requests.exceptions.RequestException as e:
        app.logger.error(f"Network error in /api/jobcard-data: {str(e)}")
        import traceback
        app.logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Network error: {str(e)}'}), 503
    except Exception as e:
        app.logger.error(f"Unexpected error in /api/jobcard-data: {str(e)}")
        import traceback
        app.logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500




        

import subprocess
import socket
import platform

# Your existing functions...


@app.route('/api/settings', methods=['GET'])
def get_settings():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM settings WHERE id = 1')
    row = cursor.fetchone()
    
    # Get local IP automatically
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
    except Exception:
        local_ip = '127.0.0.1'
    finally:
        s.close()
    
    # Check if the IP in database is different from current local IP
    current_ip = row[5] if row and len(row) > 5 else None
    if current_ip != local_ip:
        # Auto-update the IP address in database
        cursor.execute('UPDATE settings SET ipAddress = ? WHERE id = 1', (local_ip,))
        conn.commit()
    
    conn.close()
    
    if row:
        # Return settings in format expected by both frontend and print blueprint
        return jsonify({
            # Original fields (for your main app)
            'id': row[0],
            'username': row[1],
            'url': row[2],
            'usbPort': row[3],
            'operatingsys': row[4],
            'ipAddress': local_ip,
            'Process': row[6],
            'broker_ip': row[7],
            'server': row[8],
            'protocol': row[9],
            
            # Print settings fields (for the print blueprint)
            'printer_name': row[12] if len(row) > 12 else 'default_printer',
            'label_width_mm': int(row[10]) if len(row) > 10 and row[10] else 60,
            'label_height_mm': int(row[11]) if len(row) > 11 and row[11] else 40,
            'dpi': 203,  # Default DPI for Zebra printers
            
            # Keep camelCase versions for frontend compatibility
            'labelWidth': row[10] if len(row) > 10 else '50',
            'labelHeight': row[11] if len(row) > 11 else '50',
            'printerName': row[12] if len(row) > 12 else 'default_printer',
        })
    return jsonify({'error': 'Settings not found'}), 404



@app.route('/api/update-settings', methods=['POST'])
def update_settings():
    try:
        data = request.get_json()
        
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Check if settings exist
        cursor.execute('SELECT id FROM settings WHERE id = 1')
        existing = cursor.fetchone()
        
        if existing:
            # Update existing settings with all fields
            cursor.execute('''
                UPDATE settings SET
                    username = ?,
                    url = ?,
                    usbPort = ?,
                    operatingsys = ?,
                    ipAddress = ?,
                    Process = ?,
                    broker_ip = ?,
                    server = ?,
                    protocol = ?,
                    labelWidth = ?,
                    labelHeight = ?,
                    printerName = ?
                WHERE id = 1
            ''', (
                data.get('username', 'admin'),
                data.get('url', 'http://localhost:5000'),
                data.get('usbPort', '/dev/ttyUSB0'),
                data.get('operatingsys', 'linux'),
                data.get('ipAddress', ''),
                data.get('Process', ''),
                data.get('broker_ip', ''),
                data.get('server', 's1'),
                data.get('protocol', 'http'),
                data.get('labelWidth', '50'),
                data.get('labelHeight', '500'),
                data.get('printerName', 'default_printer')
            ))
        else:
            # Insert new settings
            cursor.execute('''
                INSERT INTO settings 
                (username, url, usbPort, operatingsys, ipAddress, Process, 
                 broker_ip, server, protocol, labelWidth, labelHeight, printerName)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('username', 'admin'),
                data.get('url', 'http://localhost:5000'),
                data.get('usbPort', '/dev/ttyUSB0'),
                data.get('operatingsys', 'linux'),
                data.get('ipAddress', ''),
                data.get('Process', ''),
                data.get('broker_ip', ''),
                data.get('server', 's1'),
                data.get('protocol', 'http'),
                data.get('labelWidth', '50'),
                data.get('labelHeight', '500'),
                data.get('printerName', 'default_printer')
            ))
        
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "message": "Settings saved"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# NEW FUNCTION - Get available printers
@app.route('/api/printers', methods=['GET'])
def get_printers():
    printers = []
    system = platform.system()
    
    try:
        if system == 'Linux':
            # For Linux using CUPS (Common Unix Printing System)
            try:
                result = subprocess.run(['lpstat', '-e'], capture_output=True, text=True)
                if result.returncode == 0:
                    printer_names = result.stdout.strip().split('\n')
                    for name in printer_names:
                        if name:
                            # Get printer status
                            status_result = subprocess.run(['lpstat', '-p', name], capture_output=True, text=True)
                            status = 'unknown'
                            if status_result.returncode == 0:
                                if 'ready' in status_result.stdout:
                                    status = 'ready'
                                elif 'disabled' in status_result.stdout:
                                    status = 'disabled'
                            
                            printers.append({
                                'name': name,
                                'description': '',
                                'status': status
                            })
            except Exception as e:
                print(f"Linux printer error: {e}")
                
        elif system == 'Windows':
            # For Windows using PowerShell
            try:
                result = subprocess.run(
                    ['powershell', '-Command', 'Get-Printer | Select-Object Name, DriverName, PrinterStatus | ConvertTo-Json'],
                    capture_output=True, 
                    text=True
                )
                if result.returncode == 0 and result.stdout:
                    import json
                    printer_list = json.loads(result.stdout)
                    if isinstance(printer_list, dict):
                        printer_list = [printer_list]
                    for p in printer_list:
                        status = 'ready' if p.get('PrinterStatus') == 1 or p.get('PrinterStatus') == 0 else 'unknown'
                        printers.append({
                            'name': p.get('Name', ''),
                            'description': p.get('DriverName', ''),
                            'status': status
                        })
            except Exception as e:
                print(f"Windows printer error: {e}")
                
                # Fallback using win32print if available
                try:
                    import win32print
                    for printer in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS):
                        printer_name = printer[2]
                        printers.append({
                            'name': printer_name,
                            'description': '',
                            'status': 'unknown'
                        })
                except ImportError:
                    pass
                
        elif system == 'Darwin':  # macOS
            try:
                result = subprocess.run(['lpstat', '-e'], capture_output=True, text=True)
                if result.returncode == 0:
                    printer_names = result.stdout.strip().split('\n')
                    for name in printer_names:
                        if name:
                            printers.append({
                                'name': name,
                                'description': '',
                                'status': 'unknown'
                            })
            except Exception as e:
                print(f"macOS printer error: {e}")
    
    except Exception as e:
        print(f"Error getting printers: {e}")
        return jsonify({'printers': [], 'error': str(e)}), 500
    
    return jsonify({'printers': printers})








import sqlite3

def get_db_connection():
    """Get connection to your existing database"""
    conn = sqlite3.connect('database.db')  # Use your existing database
    conn.row_factory = sqlite3.Row
    return conn

def create_user_details_table():
    """Create user_details table in your database if it doesn't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_details (
                userId TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        app.logger.info("User details table created/verified in database.db")
    except Exception as e:
        app.logger.error(f"Error creating user_details table: {e}")
    finally:
        conn.close()

def init_lookup_database():
    """Initialize lookup tables in your existing database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Create type lookups table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS type_lookups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_id TEXT NOT NULL,
                type_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(type_id)
            )
        ''')
        
        # Create customer lookups table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customer_lookups (
                customer_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_type_lookups_id ON type_lookups(type_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_customer_lookups_id ON customer_lookups(customer_id)')
        
        conn.commit()
        app.logger.info("Lookup tables initialized in database.db")
    except Exception as e:
        app.logger.error(f"Error initializing lookup tables: {e}")
    finally:
        conn.close()

def get_type_from_local(type_id):
    """Get type name from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'SELECT type_name FROM type_lookups WHERE type_id = ?',
            (type_id,)
        )
        result = cursor.fetchone()
        return result['type_name'] if result else None
    except Exception as e:
        app.logger.error(f"Error getting type: {e}")
        return None
    finally:
        conn.close()

def save_type_to_local(type_id, type_name):
    """Save type to database"""
    if not type_id or not type_name:
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO type_lookups (type_id, type_name, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (type_id, type_name))
        conn.commit()
        app.logger.info(f"Saved type to DB: {type_id} -> {type_name}")
    except Exception as e:
        app.logger.error(f"Error saving type: {e}")
    finally:
        conn.close()

def get_customer_from_local(customer_id):
    """Get customer name from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'SELECT customer_name FROM customer_lookups WHERE customer_id = ?',
            (customer_id,)
        )
        result = cursor.fetchone()
        return result['customer_name'] if result else None
    except Exception as e:
        app.logger.error(f"Error getting customer: {e}")
        return None
    finally:
        conn.close()

def save_customer_to_local(customer_id, customer_name):
    """Save customer to database"""
    if not customer_id or not customer_name:
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO customer_lookups (customer_id, customer_name, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (customer_id, customer_name))
        conn.commit()
        app.logger.info(f"Saved customer to DB: {customer_id} -> {customer_name}")
    except Exception as e:
        app.logger.error(f"Error saving customer: {e}")
    finally:
        conn.close()



from datetime import datetime, timedelta







import os
from datetime import datetime
import json


# For USB ESC/POS printers on Raspberry Pi
try:
    from escpos.printer import Usb
    ESCPOS_AVAILABLE = True
except ImportError:
    ESCPOS_AVAILABLE = False
    print("python-escpos not installed. Install with: pip install python-escpos")

def get_printer_settings():
    """Get printer settings from database"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    try:
        # Create settings table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY DEFAULT 1,
                printer_name TEXT DEFAULT 'Xerox_Xprinter_XP-350B',
                label_width INTEGER DEFAULT 80,
                label_height INTEGER DEFAULT 60,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        
        cursor.execute('SELECT * FROM settings WHERE id = 1')
        result = cursor.fetchone()
        
        if result:
            columns = [description[0] for description in cursor.description]
            settings = dict(zip(columns, result))
        else:
            # Default settings for XP-350B
            settings = {
                'printer_name': 'XP-350B',
                'label_width': 80,
                'label_height': 60,
            }
            cursor.execute('''
                INSERT INTO settings (printer_name, label_width, label_height)
                VALUES (?, ?, ?)
            ''', (settings['printer_name'], settings['label_width'], settings['label_height']))
            conn.commit()
        
        return settings
    except Exception as e:
        app.logger.error(f"Error getting printer settings: {e}")
        return {
            'printer_name': 'XP-350B',
            'label_width': 80,
            'label_height': 60,
        }
    finally:
        conn.close()


import sqlite3
from flask import current_app

def get_printer_settings():
    """Fetch printer settings from the database"""
    try:
        # Assuming you have a database connection
        # Adjust the database path to your actual path
        db_path = 'your_database.db'  # Change this to your actual database path
        
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # This allows accessing columns by name
        cursor = conn.cursor()
        
        # Get the first settings row (or the one you want)
        cursor.execute("""
            SELECT printerName, labelWidth, labelHeight, usbPort, ipAddress 
            FROM settings 
            ORDER BY id ASC 
            LIMIT 1
        """)
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            settings = {
                'printer_name': row['printerName'] or 'XP-350B',  # Default if None
                'label_width': row['labelWidth'] or '68',  # Default if None
                'label_height': row['labelHeight'] or '45',  # Default if None
                'usb_port': row['usbPort'],
                'ip_address': row['ipAddress']
            }
            return settings
        else:
            # Return defaults if no settings found
            return {
                'printer_name': 'XP-350B',
                'label_width': '68',
                'label_height': '45',
                'usb_port': None,
                'ip_address': None
            }
            
    except Exception as e:
        app.logger.error(f"Error fetching printer settings: {e}")
        return {
            'printer_name': 'XP-350B',
            'label_width': '68',
            'label_height': '45',
            'usb_port': None,
            'ip_address': None
        }


from reportlab.lib.pagesizes import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm as mm_unit
import tempfile
import os
from datetime import datetime
import subprocess
import json

@app.route('/print_packet_label', methods=['POST'])
def print_packet_label():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        copies = data.get('copies', 1)
        label_data = data.get('label', {})
        
        # Get printer settings from database
        printer_settings = get_printer_settings()
        
        # Use settings from database with fallbacks
        printer_name = printer_settings.get('printer_name', 'XP-350B')
        label_width = int(printer_settings.get('label_width', 68))
        label_height = int(printer_settings.get('label_height', 45))
        
        # Extract fields
        product_name = label_data.get('product_name', '')
        packer = label_data.get('packer', '')
        packaging = label_data.get('packaging', '')
        date = label_data.get('date', '')
        date_enabled = label_data.get('date_enabled', False)
        micron = label_data.get('micron', '')
        micron_enabled = label_data.get('micron_enabled', False)
        date_time = label_data.get('date_time', datetime.now().strftime('%d/%m/%Y %H:%M'))
        
        # Create PDF with settings from database
        pdf_file = create_multipage_sticker_pdf(
            product_name, packer, packaging,
            label_width, label_height, copies,
            date, date_enabled, micron, micron_enabled, date_time
        )
        
        # Print with settings from database
        result = subprocess.run([
            'lp',
            '-d', printer_name,
            '-n', '1',
            '-o', f'media=Custom.{label_width}x{label_height}mm',
            '-o', 'scaling=100',
            '-o', 'fit-to-page=false',
            '-o', 'page-left=0',
            '-o', 'page-right=0',
            '-o', 'page-top=0',
            '-o', 'page-bottom=0',
            pdf_file
        ], capture_output=True)
        
        os.unlink(pdf_file)
        
        if result.returncode == 0:
            app.logger.info(f"✅ Printed {copies} sticker(s) on {printer_name}")
            return jsonify({
                "success": True, 
                "printed": copies,
                "printer": printer_name,
                "label_size": f"{label_width}x{label_height}mm",
                "message": f"Printed {copies} sticker(s)"
            }), 200
        else:
            return jsonify({"success": False, "error": result.stderr.decode()}), 500
            
    except Exception as e:
        app.logger.error(f"Error: {str(e)}")
        import traceback
        app.logger.error(traceback.format_exc())
        return jsonify({"error": str(e)}), 500
    

@app.route('/print_pack_label', methods=['POST'])
def print_pack_label():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        copies = data.get('copies', 1)
        label_data = data.get('label', {})
        
        # Get printer settings from database
        printer_settings = get_printer_settings()
        
        # Use settings from database with fallbacks
        printer_name = printer_settings.get('printer_name', 'XP-350B')
        label_width = int(printer_settings.get('label_width', 68))
        label_height = int(printer_settings.get('label_height', 50))
        
        app.logger.info(f"Using printer: {printer_name}")
        app.logger.info(f"Label size: {label_width}x{label_height}mm")
        
        # Extract all required fields for pack label
        product_name = label_data.get('product_name', '')
        packer = label_data.get('packer', '')
        packaging = label_data.get('packaging', '')
        unitpack = label_data.get('unitpack', '')
        unittype = label_data.get('unittype', '')
        colour = label_data.get('colour', '')
        weight = label_data.get('weight', '')
        date = label_data.get('date', '')
        micron = label_data.get('micron', '')
        checkbox_options = label_data.get('checkbox_options', '')
        date_time = label_data.get('date_time', datetime.now().strftime('%d/%m/%Y %H:%M'))
        shift = label_data.get('shift', '')
        barcode = label_data.get('barcode', '')
        
        # Boolean flags
        weight_enabled = label_data.get('weight_enabled', False)
        date_enabled = label_data.get('date_enabled', False)
        micron_enabled = label_data.get('micron_enabled', False)
        
        # Create PDF with settings from database
        pdf_file = create_pack_label_pdf(
            product_name=product_name,
            packer=packer,
            packaging=packaging,
            unitpack=unitpack,
            unittype=unittype,
            colour=colour,
            weight=weight,
            date=date,
            micron=micron,
            checkbox_options=checkbox_options,
            date_time=date_time,
            shift=shift,
            weight_enabled=weight_enabled,
            date_enabled=date_enabled,
            micron_enabled=micron_enabled,
            width_mm=label_width,  # From settings
            height_mm=label_height,  # From settings
            copies=copies,
            barcode=barcode
        )
        
        # Print with settings from database
        result = subprocess.run([
            'lp',
            '-d', printer_name,  # From settings
            '-n', '1',
            '-o', f'media=Custom.{label_width}x{label_height}mm',  # From settings
            '-o', 'scaling=100',
            '-o', 'fit-to-page=false',
            '-o', 'page-left=0',
            '-o', 'page-right=0',
            '-o', 'page-top=0',
            '-o', 'page-bottom=0',
            '-o', 'PageSize=Custom.68x45mm',
            '-o', 'MediaType=Labels',
            '-o', 'cupsPrintQuality=5',
            pdf_file
        ], capture_output=True)
        
        # Clean up temp file
        try:
            os.unlink(pdf_file)
        except:
            pass
        
        if result.returncode == 0:
            app.logger.info(f"✅ Printed {copies} pack label(s) on {printer_name}")
            return jsonify({
                "success": True, 
                "printed": copies, 
                "printer": printer_name,
                "label_size": f"{label_width}x{label_height}mm",
                "message": f"Printed {copies} pack label(s)"
            }), 200
        else:
            error_msg = result.stderr.decode()
            app.logger.error(f"Print error: {error_msg}")
            return jsonify({"success": False, "error": error_msg}), 500
            
    except Exception as e:
        app.logger.error(f"Error in print_pack_label: {str(e)}")
        import traceback
        app.logger.error(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

        
def create_multipage_sticker_pdf(product_name, packer, packaging, width_mm, height_mm, copies,
                                  date, date_enabled, micron, micron_enabled, date_time):
    """Create a SINGLE PDF with multiple pages - one page per sticker"""
    
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm as mm_unit
    
    width_pt = width_mm * 2.83465
    height_pt = height_mm * 2.83465
    
    temp_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.pdf', delete=False)
    temp_file.close()
    
    c = canvas.Canvas(temp_file.name, pagesize=(width_pt, height_pt))
    
    left_x = 2      # mm from left
    right_x = width_mm - 2  # mm from right
    top_padding = 8  # ORIGINAL padding (was 8, now restored)
    
    # Check if packer should be shown
    show_packer = packer and packer != "None" and packer.strip() != ""
    
    # Calculate appropriate font size for product name
    if len(product_name) > 45:
        product_font_size = 7
    elif len(product_name) > 35:
        product_font_size = 9
    elif len(product_name) > 25:
        product_font_size = 10
    elif len(product_name) > 18:
        product_font_size = 11
    else:
        product_font_size = 12  # Changed from 20 to 12 to fit label
    
    for sticker_num in range(copies):
        if sticker_num > 0:
            c.showPage()
        
        title_y = height_mm - top_padding
        
        # "PACKET" on the left - bold
        c.setFont("Helvetica-Bold", 9)
        c.drawString(left_x * mm_unit, title_y * mm_unit, "PACKET")
        
        # Packaging on the right ABOVE the line - bold
        packaging_text_above = packaging[:15]
        c.setFont("Helvetica-Bold", 9)
        text_width_above = c.stringWidth(packaging_text_above, "Helvetica-Bold", 9)
        c.drawString((right_x * mm_unit) - text_width_above, title_y * mm_unit, packaging_text_above)
        
        # Line
        line_y = title_y - 2.5
        c.line(left_x * mm_unit, line_y * mm_unit, 
               (width_mm - left_x) * mm_unit, line_y * mm_unit)
        
        # Content - starts after the line
        y = line_y - 4
        
        # Product Name
        c.setFont("Helvetica-Bold", product_font_size)
        c.drawString(left_x * mm_unit, y * mm_unit, product_name)
        
        # Packer - ONLY if packer exists and is not "None"
        if show_packer:
            y -= 4
            c.setFont("Helvetica", 7)
            c.drawString(left_x * mm_unit, y * mm_unit, f"Packer: {packer[:15]}")
        
        # Packaging BELOW the line - normal font
        y -= 3.5
        c.setFont("Helvetica", 7)
        c.drawString(left_x * mm_unit, y * mm_unit, f"Packaging: {packaging[:15]}")
        
        # Micron - only if enabled
        if micron_enabled and micron:
            y -= 3.5
            c.setFont("Helvetica", 7)
            c.drawString(left_x * mm_unit, y * mm_unit, f"Micron: {micron}")
        
        # Pack Date - only if enabled (this is the date field)
        if date_enabled and date:
            y -= 3.5
            c.setFont("Helvetica", 7)
            c.drawString(left_x * mm_unit, y * mm_unit, f"Pack Date: {date}")
        
        # Date and Time - Time should be the smallest
        y -= 3.5
        if date_enabled:
            # Show full date and time with time being smaller
            c.setFont("Helvetica", 7)
            date_part = date_time.split(' ')[0] if ' ' in date_time else date_time
            time_part = date_time.split(' ')[1] if ' ' in date_time else ''
            c.drawString(left_x * mm_unit, y * mm_unit, date_part)
            
            # Time on next line with smaller font
            if time_part:
                y -= 2.5
                c.setFont("Helvetica", 5)  # Smallest font for time
                c.drawString(left_x * mm_unit, y * mm_unit, time_part)
        else:
            # Show only time (smallest font)
            time_only = date_time.split(' ')[-1] if ' ' in date_time else date_time
            c.setFont("Helvetica", 5)  # Smallest font for time
            c.drawString(left_x * mm_unit, y * mm_unit, time_only)
        
        # Sticker number if multiple
        if copies > 1:
            c.setFont("Helvetica", 5)
            c.drawString(left_x * mm_unit, 2 * mm_unit, f"{sticker_num + 1}/{copies}")
    
    c.save()
    return temp_file.name




import tempfile
from flask import Flask, request, jsonify, send_file, after_this_request
import os
from datetime import datetime





import tempfile
import os
from datetime import datetime
from flask import Flask, request, jsonify, send_file, after_this_request
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm as mm_unit


def create_pack_label_pdf(product_name, packer, packaging, unitpack, unittype, colour, weight, 
                            date, micron, checkbox_options, date_time, shift,
                            weight_enabled, date_enabled, micron_enabled,
                            width_mm, height_mm, copies, barcode=""):
    """Create PDF pack label with unittype, unitpack, and barcode at bottom"""
    
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm as mm_unit
    from reportlab.graphics.barcode import code128  # Add this import
    
    width_pt = width_mm * 2.83465
    height_pt = height_mm * 2.83465
    
    temp_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.pdf', delete=False)
    temp_file.close()
    
    c = canvas.Canvas(temp_file.name, pagesize=(width_pt, height_pt))
    
    left_x = 2
    right_x = width_mm - 2
    top_padding = 8
    
    # Calculate max characters per line
    max_chars_per_line = 38
    
    def wrap_text(text, max_chars):
        """Wrap text to multiple lines without breaking words"""
        if not text or len(text) <= max_chars:
            return [text] if text else []
        
        lines = []
        words = text.split()
        current_line = []
        current_length = 0
        
        for word in words:
            if len(word) > max_chars:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = []
                    current_length = 0
                for i in range(0, len(word), max_chars):
                    lines.append(word[i:i+max_chars])
            elif current_length + len(word) + (1 if current_line else 0) <= max_chars:
                current_line.append(word)
                current_length += len(word) + (1 if current_line else 0)
            else:
                lines.append(' '.join(current_line))
                current_line = [word]
                current_length = len(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    for sticker_num in range(copies):
        if sticker_num > 0:
            c.showPage()
        
        title_y = height_mm - top_padding
        
        # Header: PACK on left
        c.setFont("Helvetica-Bold", 7)
        c.drawString(left_x * mm_unit, title_y * mm_unit, "PACK")
        
        # Display unittype and unitpack on the right
        c.setFont("Helvetica-Bold", 7)
        unit_info = f"{unittype} {unitpack}".strip()
        if unit_info:
            text_width = c.stringWidth(unit_info, "Helvetica-Bold", 7)
            c.drawString((right_x * mm_unit) - text_width, title_y * mm_unit, unit_info)
        
        # Line
        line_y = title_y - 3
        c.line(left_x * mm_unit, line_y * mm_unit, 
               (width_mm - left_x) * mm_unit, line_y * mm_unit)
        
        y = line_y - 4
        
        # Product Name with wrapping
        c.setFont("Helvetica-Bold", 8)
        if product_name:
            product_lines = wrap_text(product_name, max_chars_per_line)
            for product_line in product_lines:
                c.drawString(left_x * mm_unit, y * mm_unit, product_line)
                y -= 3.5
            y -= 1
        
        # Packer
        if packer:
            c.setFont("Helvetica", 8)
            c.drawString(left_x * mm_unit, y * mm_unit, f"Packer: {packer[:20]}")
            y -= 3.5
        
        # Weight
        if weight_enabled and weight:
            c.drawString(left_x * mm_unit, y * mm_unit, f"Weight: {weight}kg")
            y -= 3.5
        
        # Micron
        if micron_enabled and micron:
            c.drawString(left_x * mm_unit, y * mm_unit, f"Micron: {micron}")
            y -= 3.5
        
        # Date
        if date_enabled and date:
            c.drawString(left_x * mm_unit, y * mm_unit, f"Date: {date}")
            y -= 12  # Even more space before barcode (increased from 8 to 12)
        
        # Add Barcode if present (positioned much lower)
        if barcode:
            try:
                # Generate Code 128 barcode
                barcode128 = code128.Code128(barcode, barHeight=30, barWidth=1)
                barcode_width = barcode128.width
                # Center the barcode horizontally
                barcode_x = left_x + ((width_mm - (left_x * 2)) / 2) - (barcode_width / mm_unit / 2)
                barcode128.drawOn(c, barcode_x * mm_unit, y * mm_unit)
                y -= 3  # Space after barcode
                
                # Add barcode details below in small text
                c.setFont("Helvetica", 6)
                text_width = c.stringWidth(barcode, "Helvetica", 6)
                text_x = left_x + ((width_mm - (left_x * 2)) / 2) - (text_width / mm_unit / 2)
                c.drawString(text_x * mm_unit, y * mm_unit, barcode)
                y -= 4
            except Exception as e:
                app.logger.warning(f"Failed to generate barcode: {e}")
                # Fallback: just print the barcode number
                c.setFont("Helvetica", 5)
                c.drawString(left_x * mm_unit, y * mm_unit, f"BC: {barcode}")
                y -= 4
        
        # Sticker number if multiple
        if copies > 1:
            c.setFont("Helvetica", 5)
            c.drawString(left_x * mm_unit, 2 * mm_unit, f"{sticker_num + 1}/{copies}")
    
    c.save()
    return temp_file.name

    
if __name__ == '__main__':

     resolve_s1()
     
     app.run(host="0.0.0.0", port=5000, debug=True)





