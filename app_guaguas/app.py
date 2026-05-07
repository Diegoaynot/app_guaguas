import folium
from datetime import datetime, timedelta
# 📍 PARADAS
paradas = {
    "Puerto del Rosario": [28.5004, -13.8627],
    "Hospital General": [28.4950, -13.8700],
    "El Matorral": [28.4600, -13.8600],
    "Aeropuerto": [28.4527, -13.8638],
    "Caleta de Fuste": [28.3966, -13.8629],
    "Las Salinas": [28.3500, -13.8600],
    "Triquivijate": [28.3300, -13.9000],
    "Antigua": [28.4200, -14.0100],
    "Betancuria": [28.4240, -14.0560],
    "Gran Tarajal": [28.2127, -14.0210],
    "Tuineje": [28.3240, -14.0470],
    "Tiscamanita": [28.3080, -14.0600],
    "La Lajita": [28.1880, -14.1550],
    "Costa Calma": [28.1615, -14.2269],
    "Morro Jable": [28.0506, -14.3513],
    "Corralejo": [28.7306, -13.8675],
    "Parque Holandés": [28.6600, -13.9000],
    "El Cotillo": [28.6827, -14.0090],
    "Pájara": [28.3500, -14.1000],
    "Cofete": [28.1000, -14.4160],
    "Punta de Jandía": [28.0600, -14.5000],
    "Las Playitas": [28.2150, -13.9900],
    "El Time": [28.5200, -13.9000]
}
# 🚌 RUTAS (basadas en Tiadhe)
rutas = {
    "1": ["Puerto del Rosario", "Hospital General", "Aeropuerto", "Gran Tarajal", "Costa Calma", "Morro Jable"],
    "2": ["Puerto del Rosario", "Antigua", "Betancuria"],
    "3": ["Puerto del Rosario", "Aeropuerto", "Caleta de Fuste", "Las Salinas"],
    "4": ["Pájara", "Costa Calma", "Morro Jable"],
    "5": ["Costa Calma", "Morro Jable"],
    "6": ["Puerto del Rosario", "Parque Holandés", "Corralejo"],
    "7": ["Puerto del Rosario", "Corralejo", "El Cotillo"],
    "8": ["Corralejo", "El Cotillo"],
    "9": ["Pájara", "Costa Calma", "Morro Jable"],
    "10": ["Puerto del Rosario", "Aeropuerto", "Gran Tarajal", "Morro Jable"],
    "11": ["Tuineje", "Tiscamanita", "La Lajita", "Gran Tarajal"],
    "12": ["Gran Tarajal", "Las Playitas"],
    "14": ["Puerto del Rosario", "El Time"],
    "15": ["Puerto del Rosario", "Triquivijate"],
    "16": ["Gran Tarajal", "Tuineje", "Tiscamanita", "Puerto del Rosario"],
    "18": ["Pájara", "Tiscamanita", "Gran Tarajal"],
    "25": ["La Lajita", "Costa Calma", "Morro Jable"],
    "111": ["Morro Jable", "Cofete", "Punta de Jandía"]
}
# ⏱ FRECUENCIAS (min aprox)
frecuencias = {
    "1": 60, "2": 120, "3": 30, "4": 60, "5": 30,
    "6": 30, "7": 60, "8": 45, "9": 60, "10": 120,
    "11": 60, "12": 60, "14": 90, "15": 60, "16": 60,
    "18": 90, "25": 60, "111": 120
}
# ⏳ DURACIONES ENTRE PARADAS
duraciones = {
    "1": [5, 10, 35, 40, 20],
    "2": [20, 20],
    "3": [10, 10, 10],
    "4": [25, 20],
    "5": [20],
    "6": [25, 15],
    "7": [40, 35],
    "8": [25],
    "9": [25, 20],
    "10": [10, 35, 50],
    "11": [10, 20, 15],
    "12": [10],
    "14": [15],
    "15": [20],
    "16": [15, 10, 30],
    "18": [20, 20],
    "25": [15, 20],
    "111": [40, 30]
}
# 🔹 siguiente guagua
def siguiente_bus(linea, hora_actual):
    inicio = datetime.strptime("06:00", "%H:%M")
    fin = datetime.strptime("22:30", "%H:%M")
    freq = frecuencias[linea]
    while inicio <= fin:
        if inicio >= hora_actual:
            return inicio
        inicio += timedelta(minutes=freq)
    return None
# 🔹 calcular tiempo
def tiempo_linea(linea, i, j):
    return sum(duraciones[linea][min(i,j):max(i,j)])
# 🔹 buscar ruta
def buscar_ruta(origen, destino, hora_actual):
    mejor = None
    # DIRECTO
    for linea, stops in rutas.items():
        if origen in stops and destino in stops:
            i, j = stops.index(origen), stops.index(destino)
            salida = siguiente_bus(linea, hora_actual)
            if not salida:
                continue
            tiempo = tiempo_linea(linea, i, j)
            llegada = salida + timedelta(minutes=tiempo)
            mejor = {
                "tipo": "directo",
                "linea": linea,
                "salida": salida,
                "llegada": llegada,
                "trayecto": stops[min(i,j):max(i,j)+1]
            }
    # TRANSBORDO
    for l1, s1 in rutas.items():
        if origen in s1:
            for cambio in s1:
                for l2, s2 in rutas.items():
                    if destino in s2 and cambio in s2:
                        salida1 = siguiente_bus(l1, hora_actual)
                        if not salida1:
                            continue
                        t1 = tiempo_linea(l1, s1.index(origen), s1.index(cambio))
                        llegada1 = salida1 + timedelta(minutes=t1)
                        salida2 = siguiente_bus(l2, llegada1 + timedelta(minutes=5))
                        if not salida2:
                            continue
                        t2 = tiempo_linea(l2, s2.index(cambio), s2.index(destino))
                        llegada2 = salida2 + timedelta(minutes=t2)
                        if not mejor or llegada2 < mejor["llegada"]:
                            mejor = {
                                "tipo": "transbordo",
                                "linea1": l1,
                                "linea2": l2,
                                "cambio": cambio,
                                "salida": salida1,
                                "llegada": llegada2
                            }
    return mejor
# 🗺️ MAPA
def crear_mapa(ruta):
    mapa = folium.Map(location=[28.4, -14.0], zoom_start=10)
    if ruta["tipo"] == "directo":
        coords = [paradas[p] for p in ruta["trayecto"] if p in paradas]
        for p in ruta["trayecto"]:
            if p in paradas:
                folium.Marker(paradas[p], popup=p).add_to(mapa)
        folium.PolyLine(coords, color="blue").add_to(mapa)
    else:
        for p in [ruta["cambio"]]:
            if p in paradas:
                folium.Marker(paradas[p], popup=p).add_to(mapa)
    mapa.save("mapa.html")
# 🖥️ INTERFAZ
print("🚌 GUAGUAS FUERTEVENTURA COMPLETA\n")
origen = input("📍 Origen: ")
destino = input("🎯 Destino: ")
hora = input("🕒 Hora (HH:MM): ")
tipo_viaje = input("🔁 ¿Ida o ida y vuelta? (ida / ida_vuelta): ").lower()
hora_actual = datetime.strptime(hora, "%H:%M")
# 🔹 función para mostrar resultado
def mostrar_resultado(resultado, titulo):
    print(f"\n=== {titulo} ===")
    if resultado["tipo"] == "directo":
        print(f"🚌 Línea {resultado['linea']}")
        # 🔥 arreglo ida/vuelta visual
        stops = rutas[resultado["linea"]]
        i = stops.index(resultado["trayecto"][0])
        j = stops.index(resultado["trayecto"][-1])
        if i < j:
            trayecto = stops[i:j+1]
        else:
            trayecto = stops[j:i+1][::-1]
        print("📌 Trayecto:", " → ".join(trayecto))
    else:
        print(f"🚌 Línea {resultado['linea1']} → {resultado['linea2']}")
        print(f"🔁 Cambio en: {resultado['cambio']}")
    print(f"🕒 Sale: {resultado['salida'].strftime('%H:%M')}")
    print(f"🏁 Llega: {resultado['llegada'].strftime('%H:%M')}")
# 🔹 IDA
resultado_ida = buscar_ruta(origen, destino, hora_actual)
if resultado_ida:
    mostrar_resultado(resultado_ida, "IDA")
    crear_mapa(resultado_ida)
    # 🔁 IDA Y VUELTA
    if tipo_viaje == "ida_vuelta":
        # salida de vuelta = llegada + 10 min
        hora_vuelta = resultado_ida["llegada"] + timedelta(minutes=10)
        resultado_vuelta = buscar_ruta(destino, origen, hora_vuelta)
        if resultado_vuelta:
            mostrar_resultado(resultado_vuelta, "VUELTA")
        else:
            print("\n❌ No hay ruta de vuelta disponible")
    print("\n🗺 Mapa generado: mapa.html")
else:
    print("❌ No hay ruta disponible") 

