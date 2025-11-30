# app.py
import streamlit as st
import google.generativeai as genai
import json
import math

# ==========================================
# CONFIGURACIÓN DE LA PÁGINA
# ==========================================
st.set_page_config(
    page_title="Recomendaciones ML + Gemini",
    page_icon="🗺️",
    layout="wide"
)

# ==========================================
# DATOS SIMULADOS
# ==========================================
PLACES_DATA = [
    {
        "id": 1,
        "name": "Parque de la Reserva",
        "category": "Parque",
        "rating": 4.7,
        "reviews": 1250,
        "lat": -12.0707,
        "lng": -77.0361,
        "price": "$",
        "tags": ["familia", "naturaleza", "fotografia"]
    },
    {
        "id": 2,
        "name": "Museo Larco",
        "category": "Museo",
        "rating": 4.8,
        "reviews": 3420,
        "lat": -12.0689,
        "lng": -77.0710,
        "price": "$$",
        "tags": ["cultura", "historia", "arte"]
    },
    {
        "id": 3,
        "name": "Circuito Mágico del Agua",
        "category": "Atracción",
        "rating": 4.6,
        "reviews": 2100,
        "lat": -12.0707,
        "lng": -77.0361,
        "price": "$",
        "tags": ["familia", "noche", "fotografia"]
    },
    {
        "id": 4,
        "name": "Larcomar",
        "category": "Shopping",
        "rating": 4.5,
        "reviews": 5600,
        "lat": -12.1340,
        "lng": -77.0219,
        "price": "$$$",
        "tags": ["compras", "restaurantes", "vista al mar"]
    },
    {
        "id": 5,
        "name": "Huaca Pucllana",
        "category": "Sitio Arqueológico",
        "rating": 4.7,
        "reviews": 1890,
        "lat": -12.1117,
        "lng": -77.0294,
        "price": "$",
        "tags": ["historia", "arqueologia", "cultura"]
    },
    {
        "id": 6,
        "name": "Barranco",
        "category": "Distrito",
        "rating": 4.8,
        "reviews": 4200,
        "lat": -12.1456,
        "lng": -77.0201,
        "price": "$$",
        "tags": ["arte", "vida nocturna", "bohemio"]
    },
    {
        "id": 7,
        "name": "Parque Kennedy",
        "category": "Parque",
        "rating": 4.4,
        "reviews": 2800,
        "lat": -12.1208,
        "lng": -77.0311,
        "price": "Free",
        "tags": ["gatos", "artesania", "relax"]
    },
    {
        "id": 8,
        "name": "Costa Verde",
        "category": "Playa",
        "rating": 4.3,
        "reviews": 3100,
        "lat": -12.1389,
        "lng": -77.0242,
        "price": "Free",
        "tags": ["playa", "deportes", "naturaleza"]
    }
]

USER_PROFILES = [
    {
        "id": 1,
        "name": "Turista Cultural",
        "preferences": ["cultura", "historia", "arte", "arqueologia"],
        "visited_places": [2, 5]
    },
    {
        "id": 2,
        "name": "Familia con Niños",
        "preferences": ["familia", "naturaleza", "parques"],
        "visited_places": [1, 3, 7]
    },
    {
        "id": 3,
        "name": "Aventurero",
        "preferences": ["deportes", "naturaleza", "fotografia"],
        "visited_places": [8]
    },
    {
        "id": 4,
        "name": "Amante del Arte",
        "preferences": ["arte", "bohemio", "vida nocturna"],
        "visited_places": [6]
    }
]

# ==========================================
# FUNCIONES DE ML
# ==========================================
def calculate_distance(lat1, lng1, lat2, lng2):
    """Calcula distancia entre dos puntos (Haversine)"""
    R = 6371  # Radio de la Tierra en km
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (math.sin(dlat/2) ** 2 + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
         math.sin(dlng/2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def calculate_ml_score(place, user_profile, user_location):
    """Calcula score de recomendación ML"""
    score = 0
    
    # Factor 1: Match de preferencias (40%)
    matched_tags = len([tag for tag in place["tags"] 
                       if tag in user_profile["preferences"]])
    score += (matched_tags / len(place["tags"])) * 40
    
    # Factor 2: Rating (30%)
    score += (place["rating"] / 5.0) * 30
    
    # Factor 3: Popularidad (15%)
    max_reviews = max([p["reviews"] for p in PLACES_DATA])
    score += (place["reviews"] / max_reviews) * 15
    
    # Factor 4: Cercanía (15%)
    distance = calculate_distance(
        user_location["lat"], user_location["lng"],
        place["lat"], place["lng"]
    )
    max_distance = 10
    score += max(0, (1 - distance / max_distance)) * 15
    
    # Bonus: Lugar no visitado
    if place["id"] not in user_profile["visited_places"]:
        score += 10
    
    return min(100, score), distance

def generate_recommendations(user_profile, user_location):
    """Genera recomendaciones ML"""
    recommendations = []
    
    for place in PLACES_DATA:
        if place["id"] not in user_profile["visited_places"]:
            ml_score, distance = calculate_ml_score(place, user_profile, user_location)
            recommendations.append({
                **place,
                "ml_score": ml_score,
                "distance": distance
            })
    
    # Ordenar por score ML
    recommendations.sort(key=lambda x: x["ml_score"], reverse=True)
    return recommendations[:5]

# ==========================================
# FUNCIÓN GEMINI
# ==========================================
def call_gemini(user_message, recommendations, user_profile, chat_history):
    """Llama a Gemini 2.5 Flash"""
    try:
        # Construir contexto
        rec_context = "\n".join([
            f"{i+1}. {r['name']} ({r['category']}) - "
            f"Rating: {r['rating']}⭐, Score ML: {r['ml_score']:.1f}%, "
            f"Distancia: {r['distance']:.1f}km, Precio: {r['price']}, "
            f"Tags: {', '.join(r['tags'])}"
            for i, r in enumerate(recommendations)
        ])
        
        system_prompt = f"""Eres un experto asistente de turismo en Lima, Perú.

CONTEXTO DEL USUARIO:
- Perfil: {user_profile['name']}
- Preferencias: {', '.join(user_profile['preferences'])}
- Lugares visitados: {len(user_profile['visited_places'])}

RECOMENDACIONES ML GENERADAS:
{rec_context}

INSTRUCCIONES:
- Responde de forma amigable y concisa
- Usa la información de las recomendaciones
- Habla en español
- Si te preguntan por lugares, refiérete a la lista anterior
"""
        
        # Configurar modelo
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction=system_prompt
        )
        
        # Iniciar chat con historial
        chat = model.start_chat(history=chat_history)
        
        # Enviar mensaje
        response = chat.send_message(user_message)
        
        return response.text, chat.history
        
    except Exception as e:
        return f"Error al conectar con Gemini: {str(e)}", chat_history

# ==========================================
# INICIALIZAR SESSION STATE
# ==========================================
if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "selected_profile" not in st.session_state:
    st.session_state.selected_profile = USER_PROFILES[0]
if "recommendations" not in st.session_state:
    st.session_state.recommendations = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "gemini_chat_history" not in st.session_state:
    st.session_state.gemini_chat_history = []
if "user_location" not in st.session_state:
    st.session_state.user_location = {"lat": -12.1022, "lng": -77.0440}

# ==========================================
# INTERFAZ PRINCIPAL
# ==========================================
st.title("🗺️ Sistema de Recomendaciones ML + Gemini 2.5")
st.markdown("*Recomendaciones personalizadas con Machine Learning y chat con Gemini AI*")

# ==========================================
# SIDEBAR - API KEY
# ==========================================
with st.sidebar:
    st.header("⚙️ Configuración")
    
    api_key_input = st.text_input(
        "API Key de Gemini",
        type="password",
        value=st.session_state.api_key,
        help="Obtén tu API Key en: https://aistudio.google.com/app/apikey"
    )
    
    if api_key_input != st.session_state.api_key:
        st.session_state.api_key = api_key_input
        if api_key_input:
            genai.configure(api_key=api_key_input)
            st.success("✅ API Key configurada")
    
    st.divider()
    
    st.header("📊 Sobre el Modelo ML")
    st.markdown("""
    **Factores del algoritmo:**
    - Match de preferencias (40%)
    - Rating del lugar (30%)
    - Popularidad (15%)
    - Proximidad (15%)
    - Bonus novedad (+10%)
    """)
    
    st.divider()
    st.caption(f"🤖 Modelo: gemini-2.5-flash")
    st.caption(f"📍 {len(PLACES_DATA)} lugares disponibles")

# ==========================================
# SELECTOR DE PERFIL
# ==========================================
st.header("👤 Selecciona tu Perfil")

cols = st.columns(4)
for idx, profile in enumerate(USER_PROFILES):
    with cols[idx]:
        if st.button(
            profile["name"],
            key=f"profile_{profile['id']}",
            use_container_width=True,
            type="primary" if st.session_state.selected_profile["id"] == profile["id"] else "secondary"
        ):
            st.session_state.selected_profile = profile
            st.session_state.chat_history = []
            st.session_state.gemini_chat_history = []
            st.rerun()

# Mostrar perfil seleccionado
st.info(f"**Perfil actual:** {st.session_state.selected_profile['name']} | "
        f"**Preferencias:** {', '.join(st.session_state.selected_profile['preferences'])}")

# ==========================================
# GENERAR RECOMENDACIONES
# ==========================================
if st.button("🔄 Generar Recomendaciones", use_container_width=True):
    with st.spinner("Procesando algoritmo ML..."):
        st.session_state.recommendations = generate_recommendations(
            st.session_state.selected_profile,
            st.session_state.user_location
        )
        st.success("✅ Recomendaciones generadas!")

# ==========================================
# LAYOUT: RECOMENDACIONES + CHAT
# ==========================================
col1, col2 = st.columns([2, 1])

# ==========================================
# COLUMNA 1: RECOMENDACIONES
# ==========================================
with col1:
    st.header("🎯 Recomendaciones Personalizadas")
    
    if st.session_state.recommendations:
        for idx, place in enumerate(st.session_state.recommendations):
            with st.container():
                st.markdown(f"### #{idx+1} {place['name']}")
                
                col_a, col_b, col_c, col_d = st.columns(4)
                with col_a:
                    st.metric("Rating", f"{place['rating']}⭐")
                with col_b:
                    st.metric("Distancia", f"{place['distance']:.1f}km")
                with col_c:
                    st.metric("Precio", place['price'])
                with col_d:
                    st.metric("Categoría", place['category'])
                
                # Score ML
                st.markdown(f"**Score ML:** {place['ml_score']:.1f}%")
                st.progress(place['ml_score'] / 100)
                
                # Tags
                tags_html = " ".join([
                    f"<span style='background-color: {'#90EE90' if tag in st.session_state.selected_profile['preferences'] else '#E0E0E0'}; "
                    f"padding: 4px 12px; border-radius: 12px; font-size: 12px; margin: 2px;'>{tag}</span>"
                    for tag in place['tags']
                ])
                st.markdown(tags_html, unsafe_allow_html=True)
                
                st.divider()
    else:
        st.info("👆 Haz clic en 'Generar Recomendaciones' para comenzar")

# ==========================================
# COLUMNA 2: CHAT CON GEMINI
# ==========================================
with col2:
    st.header("💬 Chat con Gemini")
    
    # Mostrar historial de chat
    chat_container = st.container(height=400)
    with chat_container:
        if not st.session_state.chat_history:
            st.info("Pregunta sobre las recomendaciones...")
        
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.chat_message("user").write(msg["content"])
            else:
                st.chat_message("assistant").write(msg["content"])
    
    # Input de chat
    user_input = st.chat_input(
        "Escribe tu pregunta...",
        disabled=not st.session_state.api_key or not st.session_state.recommendations
    )
    
    if user_input:
        # Agregar mensaje del usuario
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Llamar a Gemini
        with st.spinner("Gemini está pensando..."):
            response, new_history = call_gemini(
                user_input,
                st.session_state.recommendations,
                st.session_state.selected_profile,
                st.session_state.gemini_chat_history
            )
        
        # Agregar respuesta
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })
        
        # Actualizar historial de Gemini
        st.session_state.gemini_chat_history = new_history
        
        st.rerun()
    
    if not st.session_state.api_key:
        st.warning("⚠️ Configura tu API Key en el sidebar")
    elif not st.session_state.recommendations:
        st.warning("⚠️ Genera recomendaciones primero")