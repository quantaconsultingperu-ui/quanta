"""
Script para extraer contenido de PDFs y Excel del ejemplo de declaración mensual.
Genera un archivo .md con todo el contenido extraído, organizado por carpeta.
"""
import os
import pdfplumber
import openpyxl

BASE_DIR = r"d:\0.-Quanta\Pixely express documentacion\proceso\ejemplo"
OUTPUT_FILE = r"d:\0.-Quanta\Pixely express documentacion\proceso\contenido_extraido.md"

def extract_pdf(filepath):
    """Extrae texto de un PDF."""
    try:
        text_parts = []
        with pdfplumber.open(filepath) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"--- Página {i+1} ---\n{page_text}")
                # Try extracting tables too
                tables = page.extract_tables()
                for j, table in enumerate(tables):
                    text_parts.append(f"\n[Tabla {j+1} en página {i+1}]")
                    for row in table:
                        cleaned = [str(cell).strip() if cell else "" for cell in row]
                        text_parts.append(" | ".join(cleaned))
        return "\n".join(text_parts) if text_parts else "(PDF sin texto extraíble - posiblemente es imagen escaneada)"
    except Exception as e:
        return f"(Error al leer PDF: {e})"

def extract_excel(filepath):
    """Extrae contenido de un Excel."""
    try:
        text_parts = []
        wb = openpyxl.load_workbook(filepath, data_only=True)
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            text_parts.append(f"--- Hoja: {sheet_name} ---")
            for row in ws.iter_rows(values_only=True):
                cleaned = [str(cell).strip() if cell is not None else "" for cell in row]
                if any(c for c in cleaned):  # Skip completely empty rows
                    text_parts.append(" | ".join(cleaned))
        return "\n".join(text_parts)
    except Exception as e:
        return f"(Error al leer Excel: {e})"

def process_directory(dirpath, output, depth=0):
    """Recursively process directory and extract file contents."""
    items = sorted(os.listdir(dirpath))
    
    for item in items:
        full_path = os.path.join(dirpath, item)
        
        if os.path.isdir(full_path):
            heading = "#" * min(depth + 2, 6)
            output.append(f"\n{heading} 📁 {item}\n")
            process_directory(full_path, output, depth + 1)
        
        elif item.lower().endswith('.pdf'):
            output.append(f"\n**📄 {item}**\n")
            output.append("```")
            content = extract_pdf(full_path)
            # Limit very long outputs
            if len(content) > 5000:
                output.append(content[:5000])
                output.append(f"\n... [truncado - {len(content)} caracteres totales]")
            else:
                output.append(content)
            output.append("```\n")
        
        elif item.lower().endswith(('.xlsx', '.xls')):
            output.append(f"\n**📊 {item}**\n")
            output.append("```")
            content = extract_excel(full_path)
            if len(content) > 5000:
                output.append(content[:5000])
                output.append(f"\n... [truncado - {len(content)} caracteres totales]")
            else:
                output.append(content)
            output.append("```\n")
        
        elif item.lower().endswith(('.doc', '.docx')):
            output.append(f"\n**📝 {item}** (Word - requiere python-docx para extraer)\n")

def main():
    output = ["# Contenido Extraído — Ejemplo Declaración Mensual (BICIMOTOS KENYI S.A.C.)\n"]
    output.append("Este documento contiene el texto extraído automáticamente de todos los PDFs y Excel\n")
    output.append(f"del ejemplo real de declaración mensual ubicado en: `{BASE_DIR}`\n")
    output.append("---\n")
    
    # Process the main declaration folder first (has the key files)
    dj_dir = os.path.join(BASE_DIR, "5.- DECLARACIONES JURADAS", "8. EJEMPLO DE D.J. MENSUAL", "8. ENERO")
    
    if os.path.exists(dj_dir):
        output.append("\n# DECLARACIÓN JURADA MENSUAL — ENERO 2026\n")
        process_directory(dj_dir, output, depth=0)
    
    # Process other top-level folders
    for item in sorted(os.listdir(BASE_DIR)):
        full_path = os.path.join(BASE_DIR, item)
        if os.path.isdir(full_path) and item != "5.- DECLARACIONES JURADAS":
            output.append(f"\n# {item}\n")
            process_directory(full_path, output, depth=0)
        elif os.path.isfile(full_path):
            # Root level files
            if item.lower().endswith('.pdf'):
                output.append(f"\n**📄 {item}** (archivo raíz)\n")
                output.append("```")
                output.append(extract_pdf(full_path))
                output.append("```\n")
    
    # Write output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(output))
    
    print(f"✅ Contenido extraído exitosamente a: {OUTPUT_FILE}")
    print(f"   Total de líneas: {len(output)}")

if __name__ == "__main__":
    main()
