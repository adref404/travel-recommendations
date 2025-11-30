# 🗺️ Sistema de Recomendaciones ML + Gemini 2.5

Sistema simple de recomendaciones de lugares usando Machine Learning y chat con Gemini 2.5 Flash.

## 📁 Estructura del Proyecto

```
travel-recommendations/
│
├── app.py              # Aplicación principal
├── requirements.txt    # Dependencias
└── README.md          # Este archivo
```

## 🚀 Instalación

### 1. Clonar o crear el proyecto

```bash
mkdir travel-recommendations
cd travel-recommendations
```

### 2. Crear entorno virtual (recomendado)

```bash
# Windows
py -3.10 -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
python.exe -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Obtener API Key de Gemini

1. Ve a: https://aistudio.google.com/app/apikey
2. Crea una API Key gratuita
3. Cópiala (la necesitarás en la app)

## ▶️ Ejecutar la Aplicación

```bash
streamlit run app.py
```

La app se abrirá en: http://localhost:8501

## 🎯 Características

### ✅ Machine Learning
- Algoritmo de scoring personalizado
- Factores: preferencias (40%), rating (30%), popularidad (15%), distancia (15%)
- Bonus por lugares no visitados (+10%)

### ✅ Chat con Gemini 2.5 Flash
- Modelo: `gemini-2.5-flash` (estable, noviembre 2025)
- Mantiene contexto de conversación
- Responde preguntas sobre las recomendaciones

### ✅ Perfiles de Usuario
- Turista Cultural
- Familia con Niños
- Aventurero
- Amante del Arte

## 💡 Ejemplos de Uso

### Preguntas para probar:
- "¿Cuál es el mejor lugar para visitar con niños?"
- "Compara el Museo Larco con Huaca Pucllana"
- "¿Qué lugar tiene mejor valoración?"
- "Dame un itinerario para medio día"
- "¿Cuál es el lugar más cercano y económico?"

## 🔧 Personalización

### Agregar más lugares

Edita el array `PLACES_DATA` en `app.py`:

```python
PLACES_DATA = [
    {
        "id": 9,
        "name": "Tu Lugar",
        "category": "Categoría",
        "rating": 4.5,
        "reviews": 1000,
        "lat": -12.0000,
        "lng": -77.0000,
        "price": "$$",
        "tags": ["tag1", "tag2"]
    }
]
```

### Agregar perfiles

Edita el array `USER_PROFILES`:

```python
USER_PROFILES = [
    {
        "id": 5,
        "name": "Tu Perfil",
        "preferences": ["tag1", "tag2"],
        "visited_places": []
    }
]
```

## 🌐 Despliegue en Streamlit Cloud

1. Sube tu código a GitHub
2. Ve a: https://share.streamlit.io
3. Conecta tu repositorio
4. Configura los secrets (API Key) en Settings → Secrets:

```toml
GEMINI_API_KEY = "tu-api-key-aqui"
```

5. Modifica `app.py` para usar secrets:

```python
# En lugar de:
api_key_input = st.text_input(...)

# Usa:
if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
```

## 📊 Modelo de Gemini

- **Nombre:** `gemini-2.5-flash`
- **Versión:** Estable (noviembre 2025)
- **Características:**
  - Contexto: 1M tokens
  - Multimodal: texto, imágenes, audio
  - Precio: $0.10 por 1M tokens input, $0.40 por 1M tokens output
  - Native tool use y function calling

## 🐛 Solución de Problemas

### Error: "API key not valid"
- Verifica que la API Key sea correcta
- Asegúrate de que la API de Gemini esté habilitada en Google Cloud

### Error: "Resource exhausted"
- Has alcanzado el límite de requests
- Espera unos minutos o actualiza tu plan en Google AI Studio

### La app no carga
```bash
# Reinstala dependencias
pip uninstall -y streamlit google-generativeai
pip install -r requirements.txt
```

## 📝 Notas

- Los datos de lugares son simulados (Lima, Perú)
- El algoritmo ML es una simulación educativa
- Gemini 2.5 Flash es un modelo real de Google
- La API Key es gratuita pero tiene límites de uso

## 🤝 Contribuir

¿Mejoras? ¡Pull requests bienvenidos!

## 📄 Licencia

MIT License - Libre para usar y modificar