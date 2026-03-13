import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine


# 1. Cargar dataset
df = pd.read_csv("boca_juniors19_20.csv")

# 2. Eliminar filas completamente vacías
df = df.dropna(how="all")

# 3. Renombrar columnas
df.columns = ["fecha", "equipo", "resultado", "rival", "estado", "competicion"]

# 4. Eliminar filas con valores nulos en columnas importantes
df = df.dropna(subset=["resultado", "rival", "competicion"])

# 5. Convertir resultado a texto y limpiar espacios
df["resultado"] = df["resultado"].astype(str).str.strip()

# 6. Normalizar formatos de guion raros y eliminar espacios internos
df["resultado"] = (
    df["resultado"]
    .str.replace("–", "-", regex=False)
    .str.replace("—", "-", regex=False)
    .str.replace(" ", "", regex=False)
)

# 7. Filtrar solo resultados válidos tipo numero-numero
df = df[df["resultado"].str.match(r"^\d+-\d+$", na=False)].copy()

# 8. Separar goles
df[["goles_boca", "goles_rival"]] = df["resultado"].str.split("-", n=1, expand=True)

# 9. Convertir goles a enteros
df["goles_boca"] = pd.to_numeric(df["goles_boca"], errors="coerce")
df["goles_rival"] = pd.to_numeric(df["goles_rival"], errors="coerce")

# 10. Eliminar filas que no pudieron convertirse
df = df.dropna(subset=["goles_boca", "goles_rival"]).copy()

# 11. Pasar a tipo int
df["goles_boca"] = df["goles_boca"].astype(int)
df["goles_rival"] = df["goles_rival"].astype(int)

# 12. Crear nuevas columnas analíticas
df["dif_gol"] = df["goles_boca"] - df["goles_rival"]

df["resultado_partido"] = df.apply(
    lambda x: "Victoria"
    if x["goles_boca"] > x["goles_rival"]
    else "Derrota"
    if x["goles_boca"] < x["goles_rival"]
    else "Empate",
    axis=1
)

df["puntos"] = df["resultado_partido"].apply(
    lambda x: 3 if x == "Victoria" else 1 if x == "Empate" else 0
)

# 13. Mostrar información general
print("\nPrimeras filas del dataset limpio:")
print(df.head())

print("\nInformación del dataset:")
print(df.info())

print("\nConteo de resultados:")
print(df["resultado_partido"].value_counts())

print("\nResumen de goles:")
print(df[["goles_boca", "goles_rival", "dif_gol"]].describe())

# 14. Guardar dataset limpio
df.to_csv("boca_dataset_limpio.csv", index=False, encoding="utf-8-sig")

print("\nArchivo limpio guardado como: boca_dataset_limpio.csv")

# ============================================
# 5. CONEXIÓN A MYSQL
# ============================================
usuario = "root"
password = "Facdef37618516*"
host = "localhost"
puerto = "3306"
database = "boca_analytics"

try:
    # Crear engine de conexión
    engine = create_engine(
        f"mysql+pymysql://{usuario}:{password}@{host}:{puerto}/{database}"
    )

    # Enviar DataFrame a MySQL
    df.to_sql("boca_partidos", con=engine, if_exists="replace", index=False)

    print("✅ Datos cargados correctamente en MySQL, tabla: boca_partidos")

except Exception as e:
    print("❌ Error al conectar o cargar datos en MySQL:")
    print(e)

# ============================================
# 6. RESUMEN EN PANTALLA
# ============================================
print("\nPrimeras filas del dataset limpio:")
print(df.head())

print("\nInformación general:")
print(df.info())

print("\nCantidad de partidos por resultado:")
print(df["resultado_partido"].value_counts())

print("\nResumen estadístico:")
print(df[["goles_boca", "goles_rival", "dif_gol", "puntos"]].describe())

df["resultado_partido"].value_counts().plot(kind="bar")
plt.title("Resultados de Boca Juniors")
plt.xlabel("Resultado")
plt.ylabel("Cantidad de partidos")
plt.show()