import os
import glob
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from datetime import date

# CONFIGURACIÓN
INPUT_DIR = "html_input"
OUTPUT_DIR = "md_output"


def limpiar_nombre_archivo(titulo):
    """Convierte el título en un nombre de archivo seguro (slug)."""
    keepcharacters = (" ", ".", "_")
    return (
        "".join(c for c in titulo if c.isalnum() or c in keepcharacters)
        .rstrip()
        .replace(" ", "-")
        .lower()
    )


def procesar_html(file_path):
    try:
        print(f"🔄 Procesando: {os.path.basename(file_path)}...")

        with open(file_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        # 1. Parsear HTML con BeautifulSoup
        soup = BeautifulSoup(html_content, "html.parser")

        # 2. Extraer Título para Metadatos
        # Buscamos el primer H1. Si no hay, usamos el nombre del archivo.
        h1_tag = soup.find("h1")
        title = h1_tag.get_text().strip() if h1_tag else "Sin Titulo"

        # Opcional: Si quieres quitar el H1 del contenido porque ya va en el frontmatter,
        # descomenta la siguiente línea:
        # if h1_tag: h1_tag.decompose()

        # 3. Conversión a Markdown
        # heading_style="ATX" fuerza el uso de # ## ###
        # strip=['style'] elimina etiquetas <style> internas si las hubiera
        markdown_body = md(str(soup), heading_style="ATX", strip=["style"])

        # 4. Crear Frontmatter (Metadatos para Hugo, Jekyll, Gatsby, etc.)
        # Esto es muy útil para blogs estáticos.
        today = date.today().isoformat()
        frontmatter = f"""---
title: "{title}"
date: {today}
draft: false
---

"""
        # Unimos todo
        final_content = frontmatter + markdown_body.strip()

        # 5. Guardar archivo
        filename = os.path.basename(file_path).replace(".html", "")
        # Si prefieres usar el título del post como nombre de archivo, usa esto:
        # filename = limpiar_nombre_archivo(title)

        output_path = os.path.join(OUTPUT_DIR, f"{filename}.md")

        with open(output_path, "w", encoding="utf-8") as f_out:
            f_out.write(final_content)

        print(f"✅ Guardado en: {output_path}")

    except Exception as e:
        print(f"❌ Error procesando {file_path}: {e}")


def main():
    # Crear carpetas si no existen
    if not os.path.exists(INPUT_DIR):
        os.makedirs(INPUT_DIR)
        print(f"📁 Carpeta '{INPUT_DIR}' creada. Pon tus HTMLs ahí.")
        return

    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    # Buscar todos los archivos .html en la carpeta de entrada
    files = glob.glob(os.path.join(INPUT_DIR, "*.html"))

    if not files:
        print(f"⚠️  No hay archivos .html en la carpeta '{INPUT_DIR}'.")
        return

    print(f"🚀 Iniciando conversión de {len(files)} archivos...\n")

    for file in files:
        procesar_html(file)

    print("\n✨ ¡Trabajo terminado!")


if __name__ == "__main__":
    main()
