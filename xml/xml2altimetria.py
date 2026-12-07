# xml2altimetria.py
# -*- coding: utf-8 -*-
import math
import xml.etree.ElementTree as ET


class Svg(object):
    #Crea la raiz y dibuja un rectangulo blanco que sirve de fondo
    def __init__(self, width=1220, height=660):
        self.width = width
        self.height = height
        self.raiz = ET.Element(
            'svg',
            xmlns="http://www.w3.org/2000/svg",
            version="1.1",
            width=str(width),
            height=str(height),
            viewBox=f"0 0 {width} {height}"
        )
        self.defs = ET.SubElement(self.raiz, 'defs')
        ET.SubElement(self.raiz, 'rect', x="0", y="0", width=str(width), height=str(height), fill="white")

    #Crea un elemento que funciona como plantilla para dibujar las lineas horizontales cada 100 metros solo dentro de la silueta (no en el fondo blanco)
    def addClipPathPolygon(self, clip_id, points):
        clip = ET.SubElement(self.defs, 'clipPath', id=clip_id)
        ET.SubElement(clip, 'polygon', points=points)

    #Este y el siguiente dibujan lineas 
    def addPolyline(self, points, stroke, strokeWidth, fill="none", clip_path=None):
        attrs = {
            'points': points,
            'stroke': stroke,
            'stroke-width': str(strokeWidth),
            'fill': fill
        }
        if clip_path:
            attrs['clip-path'] = f"url(#{clip_path})"
        ET.SubElement(self.raiz, 'polyline', **attrs)

    def addLine(self, x1, y1, x2, y2, stroke, strokeWidth, clip_path=None):
        attrs = {
            'x1': str(round(x1, 2)),
            'y1': str(round(y1, 2)),
            'x2': str(round(x2, 2)),
            'y2': str(round(y2, 2)),
            'stroke': stroke,
            'stroke-width': str(strokeWidth)
        }
        if clip_path:
            attrs['clip-path'] = f"url(#{clip_path})"
        ET.SubElement(self.raiz, 'line', **attrs)

    #Este y el siguiente crean textos
    def addText(self, texto, x, y, fontFamily="Arial", fontSize="12", fill="#222222",
                anchor="start", weight="normal", rotate=None):
        elem = ET.SubElement(
            self.raiz,
            'text',
            x=str(round(x, 2)),
            y=str(round(y, 2)),
            fill=fill
        )
        elem.set('font-family', fontFamily)
        elem.set('font-size', str(fontSize))
        elem.set('text-anchor', anchor)
        if weight != "normal":
            elem.set('font-weight', weight)
        if rotate is not None:
            elem.set('transform', f"rotate({rotate} {round(x, 2)} {round(y, 2)})")
        elem.text = texto
        return elem

    def addTextNegritaYNormal(self, texto_negrita, texto_normal, x, y, fontSize="12",
                              fill="#222222", anchor="start", rotate=None):
        """Escribe un texto con una parte en negrita (nombre) y otra normal (/ altitud m)."""
        elem = ET.SubElement(
            self.raiz,
            'text',
            x=str(round(x, 2)),
            y=str(round(y, 2)),
            fill=fill
        )
        elem.set('font-family', 'Arial')
        elem.set('font-size', str(fontSize))
        elem.set('text-anchor', anchor)
        if rotate is not None:
            elem.set('transform', f"rotate({rotate} {round(x, 2)} {round(y, 2)})")

        tspan_b = ET.SubElement(elem, 'tspan')
        tspan_b.set('font-weight', 'bold')
        tspan_b.text = texto_negrita

        tspan_n = ET.SubElement(elem, 'tspan')
        tspan_n.text = texto_normal

    #Los siguientes 4 crean los iconos de los hitos
    def addIconoSalida(self, cx, cy):
        """Icono azul 'S' de salida estilo libro de ruta."""
        g = ET.SubElement(self.raiz, 'g', transform=f"translate({round(cx - 13, 2)}, {round(cy - 30, 2)})")
        ET.SubElement(g, 'rect', x="0", y="0", width="26", height="30", rx="6", ry="6", fill="#4ea8de")
        ET.SubElement(g, 'polygon', points="0,2 26,6 26,8 0,5", fill="white")
        txt = ET.SubElement(g, 'text', x="13", y="23", fill="white")
        txt.set('font-family', 'Arial')
        txt.set('font-size', '15')
        txt.set('font-weight', 'bold')
        txt.set('text-anchor', 'middle')
        txt.text = "S"

    def addIconoMeta(self, cx, cy):
        """Icono rojo 'M' de meta con bandera ajedrezada superior."""
        g = ET.SubElement(self.raiz, 'g', transform=f"translate({round(cx - 13, 2)}, {round(cy - 30, 2)})")
        ET.SubElement(g, 'rect', x="0", y="0", width="26", height="30", rx="6", ry="6", fill="#d62828")
        # Franja ajedrezada superior
        ET.SubElement(g, 'rect', x="2", y="1", width="22", height="6", fill="white")
        for i in range(6):
            color = "#d62828" if i % 2 == 0 else "white"
            ET.SubElement(g, 'rect', x=str(2 + i * 3.66), y="1", width="3.66", height="3", fill=color)
            color2 = "white" if i % 2 == 0 else "#d62828"
            ET.SubElement(g, 'rect', x=str(2 + i * 3.66), y="4", width="3.66", height="3", fill=color2)
        txt = ET.SubElement(g, 'text', x="13", y="24", fill="white")
        txt.set('font-family', 'Arial')
        txt.set('font-size', '15')
        txt.set('font-weight', 'bold')
        txt.set('text-anchor', 'middle')
        txt.text = "M"

    def addIconoPuerto(self, cx, cy, categoria_texto):
        """Icono magenta con picos de montaña y categoría del puerto (1, 2, 3, E)."""
        g = ET.SubElement(self.raiz, 'g', transform=f"translate({round(cx - 13, 2)}, {round(cy - 30, 2)})")
        ET.SubElement(g, 'rect', x="0", y="4", width="26", height="26", rx="6", ry="6", fill="#b55397")
        # Picos superiores blancos
        ET.SubElement(g, 'polygon', points="2,5 10,0 14,5", fill="#b55397")
        ET.SubElement(g, 'polygon', points="11,5 19,0 24,5", fill="#b55397")
        ET.SubElement(g, 'line', x1="1", y1="6", x2="25", y2="6", stroke="white", **{'stroke-width': '1.5'})
        txt = ET.SubElement(g, 'text', x="13", y="23", fill="white")
        txt.set('font-family', 'Arial')
        txt.set('font-size', '14')
        txt.set('font-weight', 'bold')
        txt.set('text-anchor', 'middle')
        txt.text = categoria_texto

    def addIconoSprint(self, cx, cy):
        """Icono verde lima 'SP' para sprint intermedio."""
        g = ET.SubElement(self.raiz, 'g', transform=f"translate({round(cx - 13, 2)}, {round(cy - 30, 2)})")
        ET.SubElement(g, 'rect', x="0", y="2", width="26", height="28", rx="6", ry="6", fill="#c7d953")
        ET.SubElement(g, 'polygon', points="0,4 26,0 26,4", fill="#c7d953")
        txt = ET.SubElement(g, 'text', x="13", y="22", fill="#222222")
        txt.set('font-family', 'Arial')
        txt.set('font-size', '13')
        txt.set('font-weight', 'bold')
        txt.set('text-anchor', 'middle')
        txt.text = "SP"

    def escribir(self, nombreArchivoSVG):
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)
        arbol.write(nombreArchivoSVG, encoding='utf-8', xml_declaration=True)


def formatear_km(valor):
    return f"{valor:g}"


def main():
    archivo_entrada = 'etapaEsquema.xml'
    archivo_salida = 'altimetria.svg'

    try:
        arbol = ET.parse(archivo_entrada)
        raiz = arbol.getroot()

        namespace = ''
        if '}' in raiz.tag:
            namespace = raiz.tag.split('}')[0] + '}'

        # Datos generales de la etapa
        ciudad_inicial = raiz.attrib.get('ciudad-inicial', 'Salida')
        ciudad_final = raiz.attrib.get('ciudad-final', 'Meta')
        distancia_total = float(raiz.find(f'.//{namespace}longitud-etapa').text.strip())

        desnivel_elem = raiz.find(f'.//{namespace}desnivel')
        desnivel_positivo = desnivel_elem.text.strip() if desnivel_elem is not None else '0'

        # Puntos para dibujar el perfil altimétrico completo (todos los puntos)
        puntos_perfil = []
        # Elementos que llevarán línea vertical y etiqueta
        etiquetas = []

        # 1. Salida
        salida = raiz.find(f'.//{namespace}lugar-salida')
        alt_salida = 0.0
        if salida is not None:
            alt_salida = float(salida.find(f'.//{namespace}altitud').text.strip())
            puntos_perfil.append((0.0, alt_salida))
            etiquetas.append({
                'dist': 0.0,
                'alt': alt_salida,
                'tipo': 'salida',
                'nombre': ciudad_inicial,
                'badge': 'S'
            })

        # 2. Hitos (puertos y sprints)
        mapa_categorias = {
            'primera': '1',
            'segunda': '2',
            'tercera': '3',
            'especial': 'E',
            'hc': 'E'
        }

        hitos = raiz.find(f'.//{namespace}hitos')
        if hitos is not None:
            for p in hitos.findall(f'.//{namespace}puerto'):
                dist = float(p.find(f'.//{namespace}distancia').text.strip())
                alt = float(p.find(f'.//{namespace}altitud').text.strip())
                cat = p.attrib.get('categoria', '').strip()
                badge = mapa_categorias.get(cat.lower(), cat[:1].upper() if cat else 'P')
                nombre = p.attrib.get('nombre', f"Puerto ({cat})" if cat else "Puerto")

                puntos_perfil.append((dist, alt))
                etiquetas.append({
                    'dist': dist,
                    'alt': alt,
                    'tipo': 'puerto',
                    'nombre': nombre,
                    'badge': badge
                })

            for s in hitos.findall(f'.//{namespace}sprint'):
                dist = float(s.find(f'.//{namespace}distancia').text.strip())
                alt = float(s.find(f'.//{namespace}altitud').text.strip())
                nombre = s.attrib.get('nombre', 'Sprint')

                puntos_perfil.append((dist, alt))
                etiquetas.append({
                    'dist': dist,
                    'alt': alt,
                    'tipo': 'sprint',
                    'nombre': nombre,
                    'badge': 'SP'
                })

        # 3. Puntos anónimos (todos al perfil, pero solo los que tienen 'nombre' a etiquetas)
        puntos_anonimos = raiz.find(f'.//{namespace}puntos-anonimos')
        if puntos_anonimos is not None:
            for pa in puntos_anonimos.findall(f'.//{namespace}punto-anonimo'):
                dist = float(pa.find(f'.//{namespace}distancia').text.strip())
                alt = float(pa.find(f'.//{namespace}altitud').text.strip())
                puntos_perfil.append((dist, alt))

                nombre = pa.attrib.get('nombre', '').strip()
                if nombre:
                    etiquetas.append({
                        'dist': dist,
                        'alt': alt,
                        'tipo': 'anonimo',
                        'nombre': nombre,
                        'badge': ''
                    })

        # 4. Meta
        meta = raiz.find(f'.//{namespace}lugar-meta')
        alt_meta = 0.0
        if meta is not None:
            alt_meta = float(meta.find(f'.//{namespace}altitud').text.strip())
            puntos_perfil.append((distancia_total, alt_meta))
            etiquetas.append({
                'dist': distancia_total,
                'alt': alt_meta,
                'tipo': 'meta',
                'nombre': ciudad_final,
                'badge': 'M'
            })

        puntos_perfil.sort(key=lambda x: x[0])
        etiquetas.sort(key=lambda x: x['dist'])

        # Configuración de dimensiones y escalas
        width = 1220
        height = 660
        margin_left = 115
        margin_right = 95
        svg_width = width - margin_left - margin_right
        y_base = 520
        svg_height = 240  # Altura del área de dibujo (0 a max_alt_escala)

        max_dist = distancia_total if distancia_total > 0 else 1
        max_alt_dato = max((d[1] for d in puntos_perfil), default=100)
        # Redondear escala vertical al siguiente múltiplo de 200 m (ej. 831 -> 1000 m)
        max_alt_escala = max(200, int(math.ceil(max_alt_dato / 200.0) * 200))

        escala_x = svg_width / max_dist
        escala_y = svg_height / max_alt_escala

        mi_svg = Svg(width=width, height=height)

        # Construir puntos de la polilínea cerrada del perfil
        puntos_polyline = [f"{margin_left},{y_base}"]
        for dist, alt in puntos_perfil:
            x = margin_left + (dist * escala_x)
            y = y_base - (alt * escala_y)
            puntos_polyline.append(f"{round(x, 2)},{round(y, 2)}")
        puntos_polyline.append(f"{margin_left + svg_width},{y_base}")
        puntos_polyline.append(f"{margin_left},{y_base}")
        puntos_str = " ".join(puntos_polyline)

        # ClipPath para líneas horizontales interiores cada 100 m
        mi_svg.addClipPathPolygon("clip-perfil", puntos_str)

        # Polilínea cerrada rellena de rojo
        mi_svg.addPolyline(puntos_str, stroke="#c92a1d", strokeWidth="1.5", fill="#e03a26")

        # Líneas horizontales cada 100 m dentro de la silueta roja
        for alt_tick in range(100, max_alt_escala + 1, 100):
            y_tick = y_base - (alt_tick * escala_y)
            mi_svg.addLine(
                margin_left, y_tick,
                margin_left + svg_width, y_tick,
                stroke="#a82416", strokeWidth="1",
                clip_path="clip-perfil"
            )

        # Eje vertical (escala en metros a la izquierda)
        y_top_eje = y_base - svg_height
        mi_svg.addLine(margin_left, y_base, margin_left, y_top_eje, stroke="#222222", strokeWidth="1.5")

        for alt_tick in range(0, max_alt_escala + 1, 100):
            y_tick = y_base - (alt_tick * escala_y)
            if alt_tick % 200 == 0:
                mi_svg.addLine(margin_left - 7, y_tick, margin_left, y_tick, stroke="#222222", strokeWidth="1.2")
                mi_svg.addText(
                    str(alt_tick),
                    margin_left - 11,
                    y_tick + 3,
                    fontSize="10",
                    fill="#333333",
                    anchor="end"
                )
            else:
                mi_svg.addLine(margin_left - 4, y_tick, margin_left, y_tick, stroke="#222222", strokeWidth="1")

        # Línea base horizontal (eje X)
        mi_svg.addLine(margin_left, y_base, margin_left + svg_width, y_base, stroke="#222222", strokeWidth="2")

        # Nombres de Salida y Meta en vertical en los laterales exteriores
        mi_svg.addTextNegritaYNormal(
            ciudad_inicial.upper(),
            f" / {int(round(alt_salida))} m",
            margin_left - 42,
            y_base,
            fontSize="16",
            anchor="start",
            rotate=-90
        )

        mi_svg.addTextNegritaYNormal(
            ciudad_final.upper(),
            f" / {int(round(alt_meta))} m",
            margin_left + svg_width + 38,
            y_base,
            fontSize="16",
            anchor="start",
            rotate=-90
        )

        # Evitar solapamientos horizontales entre etiquetas muy próximas
        y_linea_superior = y_top_eje - 14
        posiciones_x_etiquetas = []
        min_separacion_x = 24.0

        for et in etiquetas:
            x_real = margin_left + (et['dist'] * escala_x)
            x_visual = x_real
            if posiciones_x_etiquetas and (x_visual - posiciones_x_etiquetas[-1] < min_separacion_x):
                x_visual = posiciones_x_etiquetas[-1] + min_separacion_x
            posiciones_x_etiquetas.append(x_visual)
            et['x_real'] = x_real
            et['x_visual'] = x_visual

        # Dibujar hitos, puntos anónimos con nombre y escala horizontal en km
        ultimo_km_x = -999.0
        escalon_km = False

        for et in etiquetas:
            x_real = et['x_real']
            x_visual = et['x_visual']
            tipo = et['tipo']
            nombre = et['nombre']
            alt_txt = f" / {int(round(et['alt']))} m"

            # Línea vertical guía (con pequeño quiebro si se desplazó para evitar choque)
            if abs(x_visual - x_real) < 0.5:
                mi_svg.addLine(x_real, y_base + 8, x_real, y_linea_superior, stroke="#222222", strokeWidth="1.2")
            else:
                pts_guia = (
                    f"{round(x_real, 2)},{y_base + 8} "
                    f"{round(x_real, 2)},{y_linea_superior + 22} "
                    f"{round(x_visual, 2)},{y_linea_superior + 8} "
                    f"{round(x_visual, 2)},{y_linea_superior}"
                )
                mi_svg.addPolyline(pts_guia, stroke="#222222", strokeWidth="1.2", fill="none")

            # Iconos y textos verticales según el tipo de punto
            if tipo == 'salida':
                mi_svg.addIconoSalida(x_visual, y_linea_superior)
            elif tipo == 'meta':
                mi_svg.addIconoMeta(x_visual, y_linea_superior)
            elif tipo == 'puerto':
                mi_svg.addIconoPuerto(x_visual, y_linea_superior, et['badge'])
                mi_svg.addTextNegritaYNormal(
                    nombre,
                    alt_txt,
                    x_visual + 4,
                    y_linea_superior - 36,
                    fontSize="12",
                    anchor="start",
                    rotate=-90
                )
            elif tipo == 'sprint':
                mi_svg.addIconoSprint(x_visual, y_linea_superior)
                mi_svg.addTextNegritaYNormal(
                    nombre,
                    alt_txt,
                    x_visual + 4,
                    y_linea_superior - 36,
                    fontSize="12",
                    anchor="start",
                    rotate=-90
                )
            elif tipo == 'anonimo':
                mi_svg.addTextNegritaYNormal(
                    nombre,
                    alt_txt,
                    x_visual + 4,
                    y_linea_superior - 6,
                    fontSize="12",
                    anchor="start",
                    rotate=-90
                )

            # Escala horizontal en km bajo la línea base
            km_str = formatear_km(et['dist'])
            if tipo == 'meta':
                km_str = f"{km_str} km"

            if x_real - ultimo_km_x < 28:
                escalon_km = not escalon_km
            else:
                escalon_km = False
            ultimo_km_x = x_real

            y_km = y_base + (34 if escalon_km else 21)
            mi_svg.addText(
                km_str,
                x_real,
                y_km,
                fontSize="11",
                fill="#222222",
                anchor="middle",
                weight="bold"
            )

        # Pie horizontal con el desnivel positivo de la etapa
        mi_svg.addTextNegritaYNormal(
            "Desnivel positivo: ",
            f"{desnivel_positivo} m",
            margin_left + (svg_width / 2),
            height - 25,
            fontSize="15",
            anchor="middle"
        )

        mi_svg.escribir(archivo_salida)
        print(f"Éxito: Se ha generado '{archivo_salida}'.")

    except Exception as e:
        print(f"Error procesando el archivo: {e}")


if __name__ == '__main__':
    main()