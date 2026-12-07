# xml2kml.py
# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

def prologoKML(archivo, nombre):
    """Escribe el prólogo del archivo KML y define los estilos"""
    archivo.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    archivo.write('<kml xmlns="http://www.opengis.net/kml/2.2">\n')
    archivo.write("<Document>\n")
    archivo.write("<name>" + nombre + "</name>\n")
    
    # --- Estilos de Puntos ---
    archivo.write("<Style id='puntoRojo'>\n<IconStyle>\n<Icon>\n<href>http://maps.google.com/mapfiles/ms/icons/red-dot.png</href>\n</Icon>\n</IconStyle>\n</Style>\n")
    archivo.write("<Style id='puntoVerde'>\n<IconStyle>\n<Icon>\n<href>http://maps.google.com/mapfiles/ms/icons/green-dot.png</href>\n</Icon>\n</IconStyle>\n</Style>\n")
    archivo.write("<Style id='puntoAzul'>\n<IconStyle>\n<Icon>\n<href>http://maps.google.com/mapfiles/ms/icons/blue-dot.png</href>\n</Icon>\n</IconStyle>\n</Style>\n")
    archivo.write("<Style id='puntoAmarillo'>\n<IconStyle>\n<Icon>\n<href>http://maps.google.com/mapfiles/ms/icons/yellow-dot.png</href>\n</Icon>\n</IconStyle>\n</Style>\n")

    # --- Estilo de Línea (Roja, ancho 5) ---
    archivo.write("<Style id='lineaRoja'>\n")
    archivo.write("<LineStyle>\n")
    archivo.write("<color>ff0000ff</color>\n")
    archivo.write("<width>5</width>\n")
    archivo.write("</LineStyle>\n")
    archivo.write("</Style>\n")

def escribirMarcador(archivo, nombre, coordenadas, estilo_id):
    """Escribe un Placemark de tipo Punto"""
    archivo.write("<Placemark>\n")
    if nombre:
        archivo.write("<name>" + nombre + "</name>\n")
    archivo.write(f"<styleUrl>#{estilo_id}</styleUrl>\n")
    archivo.write("<Point>\n")
    archivo.write("<coordinates>" + coordenadas + "</coordinates>\n")
    archivo.write("</Point>\n")
    archivo.write("</Placemark>\n")

def escribirRuta(archivo, lista_coordenadas):
    """Escribe el Placemark de tipo LineString que une todas las coordenadas en orden"""
    if not lista_coordenadas:
        return
        
    archivo.write("<Placemark>\n")
    archivo.write("<name>Ruta completa de la etapa</name>\n")
    archivo.write("<styleUrl>#lineaRoja</styleUrl>\n")
    archivo.write("<LineString>\n")
    archivo.write("<extrude>1</extrude>\n")
    archivo.write("<tessellate>1</tessellate>\n")
    archivo.write("<altitudeMode>relativeToGround</altitudeMode>\n")
    archivo.write("<coordinates>\n")
    
    for coord in lista_coordenadas:
        archivo.write(coord + "\n")
        
    archivo.write("</coordinates>\n")
    archivo.write("</LineString>\n")
    archivo.write("</Placemark>\n")

def epilogoKML(archivo):
    """Escribe el epílogo del archivo KML"""
    archivo.write("</Document>\n")
    archivo.write("</kml>\n")

def extraer_coordenadas(nodo, ns):
    """Extrae las coordenadas de un nodo dado"""
    if nodo is None:
        return None
    lon = nodo.find(f'.//{ns}longitud')
    lat = nodo.find(f'.//{ns}latitud')
    alt = nodo.find(f'.//{ns}altitud')
    
    if lon is not None and lat is not None and alt is not None:
        return f"{lon.text.strip()},{lat.text.strip()},{alt.text.strip()}"
    return None

def main():
    archivo_entrada = 'etapaEsquema.xml'
    archivo_salida = 'etapa.kml'
    
    try:
        arbol = ET.parse(archivo_entrada)
        raiz = arbol.getroot()
        
        namespace = ''
        if '}' in raiz.tag:
            namespace = raiz.tag.split('}')[0] + '}'
            
        with open(archivo_salida, 'w', encoding='utf-8') as salida:
            nombre_etapa = raiz.attrib.get('nombre', 'Etapa')
            prologoKML(salida, nombre_etapa)
            
            # Listas para almacenar los datos
            puntos_para_marcar = [] # Guardará tuplas: (nombre, coordenadas, tipo)
            coordenadas_linea = []  # Guardará estrictamente las coordenadas en orden para la línea
            
            # 1. Salida (Rojo)
            lugar_salida = raiz.find(f'.//{namespace}lugar-salida')
            if lugar_salida is not None:
                coords = extraer_coordenadas(lugar_salida, namespace)
                ciudad_inicial = raiz.attrib.get('ciudad-inicial', 'Salida')
                if coords:
                    nombre = f"Salida: {ciudad_inicial}"
                    puntos_para_marcar.append((nombre, coords, 'puntoRojo'))
                    coordenadas_linea.append(coords)
                    
            # 2. Puntos intermedios (Puertos, Sprints, Anónimos)
            
            todos_puntos_intermedios = []
            
            # Hitos (Puertos y Sprints)
            hitos = raiz.find(f'.//{namespace}hitos')
            if hitos is not None:
                for puerto in hitos.findall(f'.//{namespace}puerto'):
                    coords = extraer_coordenadas(puerto, namespace)
                    dist_nodo = puerto.find(f'.//{namespace}distancia')
                    dist = float(dist_nodo.text.strip()) if dist_nodo is not None and dist_nodo.text else 0.0
                    if coords:
                        categoria = puerto.attrib.get('categoria', '')
                        todos_puntos_intermedios.append((dist, f"Puerto ({categoria})", coords, 'puntoVerde'))
                
                for sprint in hitos.findall(f'.//{namespace}sprint'):
                    coords = extraer_coordenadas(sprint, namespace)
                    dist_nodo = sprint.find(f'.//{namespace}distancia')
                    dist = float(dist_nodo.text.strip()) if dist_nodo is not None and dist_nodo.text else 0.0
                    if coords:
                        tipo = sprint.attrib.get('tipo', '')
                        todos_puntos_intermedios.append((dist, f"Sprint ({tipo})", coords, 'puntoAzul'))

            # Puntos Anónimos
            puntos_anonimos = raiz.find(f'.//{namespace}puntos-anonimos')
            if puntos_anonimos is not None:
                for pa in puntos_anonimos.findall(f'.//{namespace}punto-anonimo'):
                    coords = extraer_coordenadas(pa, namespace)
                    dist_nodo = pa.find(f'.//{namespace}distancia')
                    dist = float(dist_nodo.text.strip()) if dist_nodo is not None and dist_nodo.text else 0.0
                    if coords:
                        nombre_punto = pa.attrib.get('nombre', 'Punto Anónimo')
                        todos_puntos_intermedios.append((dist, nombre_punto, coords, 'puntoAmarillo'))

            # Ordenar todos los puntos intermedios por su distancia kilométrica para que la línea de la ruta sea coherente
            todos_puntos_intermedios.sort(key=lambda x: x[0])

            # Añadirlos a las listas principales de marcadores y de línea
            for dist, nombre, coords, estilo in todos_puntos_intermedios:
                puntos_para_marcar.append((nombre, coords, estilo))
                coordenadas_linea.append(coords)

            # 3. Meta (Rojo) al final
            lugar_meta = raiz.find(f'.//{namespace}lugar-meta')
            if lugar_meta is not None:
                coords = extraer_coordenadas(lugar_meta, namespace)
                ciudad_final = raiz.attrib.get('ciudad-final', 'Meta')
                if coords:
                    nombre = f"Meta: {ciudad_final}"
                    puntos_para_marcar.append((nombre, coords, 'puntoRojo'))
                    coordenadas_linea.append(coords)

            # Escribir todos los marcadores en el KML
            for nombre, coords, estilo in puntos_para_marcar:
                escribirMarcador(salida, nombre, coords, estilo)

            # Dibujar la línea uniendo absolutamente todo en orden de recorrido
            if coordenadas_linea:
                escribirRuta(salida, coordenadas_linea)
            
            epilogoKML(salida)
            print(f"Éxito: Se ha generado '{archivo_salida}'.")

    except Exception as e:
        print(f"Error procesando el archivo: {e}")

if __name__ == '__main__':
    main()