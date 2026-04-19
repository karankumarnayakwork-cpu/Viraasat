# import ollama
# import pandas as pd
# import math
# import json
# import re
# from PIL import Image
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity


# # ---------- IMAGE PREPROCESS ----------
# def preprocess_image(image_path):
#     img = Image.open(image_path).convert("RGB")
#     img.thumbnail((1024, 1024))
#     img.save(image_path, format="JPEG", quality=90)
#     return image_path


# # ---------- LLAVA VISION ----------
# def get_llava_description(image_path):
#     image_path = preprocess_image(image_path)
#     response = ollama.chat(
#         model='llava:7b',
#         messages=[
#             {
#                 'role': 'user',
#                 'content': """Analyze this structure's architecture carefully. DO NOT guess its name.

# Answer each point separately:
# 1. Architectural style (Kalinga, Dravidian, Mughal, Buddhist, Jain, Colonial, or other)
# 2. Building material and color (sandstone, granite, marble, brick, whitewash, etc.)
# 3. Structural form (shikhara tower, dome, stupa, chariot shape, circular, cave-cut, flat roof, terraced platform)
# 4. Decorative features (carved stone wheels, horses, erotic carvings, torana arch, spire, flag, yogini figures, sun motifs)
# 5. Setting (hilltop, plains, waterfront, forest, urban, open field)
# 6. Crowd and scale (small/large structure, tourist footfall visible)
# 7. Any distinctive iconography (sun motifs, chariot wheels, animals like horses, lingam, lotus, circular arrangement)

# Be specific and factual. Use bullet points.""",
#                 'images': [image_path]
#             }
#         ]
#     )
#     return response['message']['content']


# # ---------- LOAD DATA ----------
# def load_monuments():
#     return pd.read_csv("data/monuments.csv")


# # ---------- HAVERSINE ----------
# def haversine(lat1, lon1, lat2, lon2):
#     R = 6371
#     dlat = math.radians(lat2 - lat1)
#     dlon = math.radians(lon2 - lon1)
#     a = (math.sin(dlat / 2) ** 2 +
#          math.cos(math.radians(lat1)) *
#          math.cos(math.radians(lat2)) *
#          math.sin(dlon / 2) ** 2)
#     return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


# # ---------- LOCATION FILTER ----------
# def filter_by_location(user_lat, user_lon, df, radius=150):
#     candidates = []
#     for _, row in df.iterrows():
#         dist = haversine(user_lat, user_lon, row["lat"], row["lon"])
#         if dist <= radius:
#             candidates.append({
#                 "name": row["name"],
#                 "description": row["description"],
#                 "info": row["info"],
#                 "distance_km": round(dist, 2),
#             })
#     return sorted(candidates, key=lambda x: x["distance_km"])


# # ---------- SEMANTIC RERANKING ----------
# def rerank_by_similarity(vision_desc, candidates):
#     if not candidates:
#         return candidates

#     monument_texts = [c["description"] + " " + c["info"] for c in candidates]
#     corpus = [vision_desc] + monument_texts

#     vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
#     tfidf_matrix = vectorizer.fit_transform(corpus)
#     similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

#     max_dist = max(c["distance_km"] for c in candidates) or 1

#     for i, c in enumerate(candidates):
#         sem_score = float(similarities[i])
#         # Smooth proximity score — avoids 0km dominating purely on distance
#         dist_score = 1 / (1 + c["distance_km"] / 10)
#         # Strong proximity bonus: if within 5km, add extra 0.2
#         proximity_bonus = 0.2 if c["distance_km"] <= 5 else 0.0
#         c["hybrid_score"] = round(0.65 * sem_score + 0.25 * dist_score + proximity_bonus, 4)
#         c["semantic_score"] = round(sem_score, 4)

#     return sorted(candidates, key=lambda x: x["hybrid_score"], reverse=True)


# # ---------- MISTRAL REASONING ----------
# def ask_mistral(vision_desc, candidates):
#     candidates_text = "\n".join(
#         f"  Rank {i+1}. {c['name']} | hybrid_score={c['hybrid_score']} | dist={c['distance_km']}km\n"
#         f"           Description: {c['description']}"
#         for i, c in enumerate(candidates)
#     )

#     top = candidates[0]

#     prompt = f"""You are an expert in Indian monuments and Odisha heritage sites.

# The image has been analyzed and monuments have been pre-ranked by a hybrid score (architectural similarity + GPS proximity). The ranking is highly reliable.

# VISION ANALYSIS OF IMAGE:
# {vision_desc}

# PRE-RANKED CANDIDATES (Rank 1 is the strongest match):
# {candidates_text}

# IMPORTANT RULES:
# - Rank 1 ({top['name']}, score={top['hybrid_score']}) is almost certainly correct unless the vision analysis contains strong contradictory evidence.
# - Only pick a lower-ranked candidate if the vision analysis clearly describes features that CONTRADICT Rank 1 and strongly match another candidate instead.
# - Do not override Rank 1 based on vague reasoning.

# Reply ONLY with valid JSON, no extra text:
# {{
#   "name": "<exact name from candidates>",
#   "confidence": <integer 0 to 100>,
#   "reason": "<2-3 sentences citing specific visual features that match your chosen monument>",
#   "ruling_out": "<one sentence explaining why other candidates were eliminated>"
# }}"""

#     response = ollama.chat(
#         model='mistral',
#         messages=[{'role': 'user', 'content': prompt}]
#     )
#     return response['message']['content']


# # ---------- PARSE MISTRAL JSON ----------
# def parse_mistral_output(raw_text):
#     try:
#         return json.loads(raw_text.strip())
#     except json.JSONDecodeError:
#         pass

#     cleaned = re.sub(r"```(?:json)?", "", raw_text).strip()
#     try:
#         return json.loads(cleaned)
#     except json.JSONDecodeError:
#         pass

#     match = re.search(r'\{.*\}', raw_text, re.DOTALL)
#     if match:
#         try:
#             return json.loads(match.group())
#         except json.JSONDecodeError:
#             pass

#     name_match  = re.search(r'"name"\s*:\s*"([^"]+)"', raw_text)
#     conf_match  = re.search(r'"confidence"\s*:\s*(\d+)', raw_text)
#     reason_match = re.search(r'"reason"\s*:\s*"([^"]+)"', raw_text)

#     return {
#         "name": name_match.group(1) if name_match else None,
#         "confidence": int(conf_match.group(1)) if conf_match else 50,
#         "reason": reason_match.group(1) if reason_match else "Could not parse reason.",
#         "ruling_out": ""
#     }


# # ---------- SAFETY NET ----------
# def apply_safety_net(result, candidates):
#     """
#     If Mistral's chosen name is not Rank 1 AND Rank 1's score is
#     significantly higher (>0.08 gap), override to Rank 1 with a note.
#     This catches cases where Mistral hallucinates or ignores the ranking.
#     """
#     if not candidates:
#         return result

#     rank1 = candidates[0]
#     chosen_name = result.get("name", "")

#     if chosen_name == rank1["name"]:
#         return result  # All good

#     # Find chosen candidate's score
#     chosen = next((c for c in candidates if c["name"] == chosen_name), None)
#     chosen_score = chosen["hybrid_score"] if chosen else 0

#     score_gap = rank1["hybrid_score"] - chosen_score

#     if score_gap > 0.08:
#         return {
#             "name": rank1["name"],
#             "confidence": max(result.get("confidence", 60) - 10, 50),
#             "reason": f"Overriding to top-ranked candidate {rank1['name']} (score={rank1['hybrid_score']}) which had a significantly higher hybrid score ({score_gap:.3f} gap) over Mistral's pick.",
#             "ruling_out": result.get("ruling_out", ""),
#             "_safety_net_triggered": True
#         }

#     return result


# # ---------- FULL PIPELINE ----------
# def run_pipeline(image_path, user_lat, user_lon):
#     df = load_monuments()
#     vision_desc = get_llava_description(image_path)
#     candidates = filter_by_location(user_lat, user_lon, df, radius=150)

#     if not candidates:
#         return {"error": "No monuments found within 150km of your location."}

#     ranked = rerank_by_similarity(vision_desc, candidates)
#     top5 = ranked[:5]
#     raw_output = ask_mistral(vision_desc, top5)
#     result = parse_mistral_output(raw_output)

#     # Safety net: prevent Mistral from overriding a clearly better-ranked candidate
#     result = apply_safety_net(result, top5)

#     name = result.get("name", "")
#     matched_row = df[df["name"] == name]
#     extra_info = matched_row.iloc[0]["info"] if not matched_row.empty else "No additional info."

#     return {
#         "name": name,
#         "confidence": result.get("confidence", 0),
#         "reason": result.get("reason", ""),
#         "ruling_out": result.get("ruling_out", ""),
#         "info": extra_info,
#         "vision_description": vision_desc,
#         "safety_net": result.get("_safety_net_triggered", False),
#         "top_candidates": [
#             {"name": c["name"], "score": c["hybrid_score"], "dist": c["distance_km"]}
#             for c in top5
#         ],
#     }

import ollama
import pandas as pd
import math
import json
import re
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError


# ---------- IMAGE PREPROCESS ----------
def preprocess_image(image_path):
    img = Image.open(image_path).convert("RGB")
    img.thumbnail((1024, 1024))
    img.save(image_path, format="JPEG", quality=90)
    return image_path


# ---------- PLACE NAME → COORDINATES ----------
def resolve_location(place_name, df):
    """
    1. Check CSV first (instant, works offline)
    2. Fall back to Nominatim / OpenStreetMap (free, no API key)
    Returns (lat, lon, resolved_name) or raises ValueError.
    """
    # --- CSV lookup (case-insensitive) ---
    place_lower = place_name.strip().lower()
    match = df[df['place'].str.lower() == place_lower]
    if not match.empty:
        row = match.iloc[0]
        return float(row['lat']), float(row['lon']), row['place']

    # --- Nominatim fallback ---
    try:
        geolocator = Nominatim(user_agent="drishti_ai_monument_recognition")
        # Bias search to India for better results
        location = geolocator.geocode(
            f"{place_name}, India",
            timeout=10,
            language="en"
        )
        if location:
            return location.latitude, location.longitude, location.address.split(",")[0]
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        raise ValueError(f"Geocoding service unavailable: {e}. Please check your internet connection.")

    raise ValueError(
        f"Could not find '{place_name}'. "
        f"Try a nearby city or district name (e.g. 'Konark', 'Puri', 'Bhubaneswar')."
    )


# ---------- LLAVA VISION ----------
def get_llava_description(image_path):
    image_path = preprocess_image(image_path)
    response = ollama.chat(
        model='llava:7b',
        messages=[
            {
                'role': 'user',
                'content': """Analyze this structure's architecture carefully. DO NOT guess its name.

Answer each point separately:
1. Architectural style (Kalinga, Dravidian, Mughal, Buddhist, Jain, Colonial, or other)
2. Building material and color (sandstone, granite, marble, brick, whitewash, etc.)
3. Structural form (shikhara tower, dome, stupa, chariot shape, circular, cave-cut, flat roof, terraced platform)
4. Decorative features (carved stone wheels, horses, erotic carvings, torana arch, spire, flag, yogini figures, sun motifs)
5. Setting (hilltop, plains, waterfront, forest, urban, open field)
6. Crowd and scale (small/large structure, tourist footfall visible)
7. Any distinctive iconography (sun motifs, chariot wheels, animals like horses, lingam, lotus, circular arrangement)

Be specific and factual. Use bullet points.""",
                'images': [image_path]
            }
        ]
    )
    return response['message']['content']


# ---------- LOAD DATA ----------
def load_monuments():
    return pd.read_csv("data/monuments.csv")


# ---------- HAVERSINE ----------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


# ---------- LOCATION FILTER ----------
def filter_by_location(user_lat, user_lon, df, radius=150):
    candidates = []
    for _, row in df.iterrows():
        dist = haversine(user_lat, user_lon, row["lat"], row["lon"])
        if dist <= radius:
            candidates.append({
                "name": row["name"],
                "description": row["description"],
                "info": row["info"],
                "distance_km": round(dist, 2),
            })
    return sorted(candidates, key=lambda x: x["distance_km"])


# ---------- SEMANTIC RERANKING ----------
def rerank_by_similarity(vision_desc, candidates):
    if not candidates:
        return candidates

    monument_texts = [c["description"] + " " + c["info"] for c in candidates]
    corpus = [vision_desc] + monument_texts

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(corpus)
    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    for i, c in enumerate(candidates):
        sem_score = float(similarities[i])
        dist_score = 1 / (1 + c["distance_km"] / 10)
        proximity_bonus = 0.2 if c["distance_km"] <= 5 else 0.0
        c["hybrid_score"] = round(0.65 * sem_score + 0.25 * dist_score + proximity_bonus, 4)
        c["semantic_score"] = round(sem_score, 4)

    return sorted(candidates, key=lambda x: x["hybrid_score"], reverse=True)


# ---------- MISTRAL REASONING ----------
def ask_mistral(vision_desc, candidates):
    candidates_text = "\n".join(
        f"  Rank {i+1}. {c['name']} | hybrid_score={c['hybrid_score']} | dist={c['distance_km']}km\n"
        f"           Description: {c['description']}"
        for i, c in enumerate(candidates)
    )
    top = candidates[0]

    prompt = f"""You are an expert in Indian monuments and Odisha heritage sites.

The image has been analyzed and monuments pre-ranked by hybrid score (architectural similarity + GPS proximity).

VISION ANALYSIS:
{vision_desc}

PRE-RANKED CANDIDATES (Rank 1 is strongest match):
{candidates_text}

RULES:
- Rank 1 ({top['name']}, score={top['hybrid_score']}) is almost certainly correct unless vision analysis strongly contradicts it.
- Only pick a lower rank if vision analysis clearly describes features that CONTRADICT Rank 1.

Reply ONLY with valid JSON:
{{
  "name": "<exact name from candidates>",
  "confidence": <integer 0 to 100>,
  "reason": "<2-3 sentences citing specific visual features>",
  "ruling_out": "<one sentence on why other candidates were eliminated>"
}}"""

    response = ollama.chat(
        model='mistral',
        messages=[{'role': 'user', 'content': prompt}]
    )
    return response['message']['content']


# ---------- PARSE MISTRAL JSON ----------
def parse_mistral_output(raw_text):
    try:
        return json.loads(raw_text.strip())
    except json.JSONDecodeError:
        pass
    cleaned = re.sub(r"```(?:json)?", "", raw_text).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    match = re.search(r'\{.*\}', raw_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    name_match   = re.search(r'"name"\s*:\s*"([^"]+)"', raw_text)
    conf_match   = re.search(r'"confidence"\s*:\s*(\d+)', raw_text)
    reason_match = re.search(r'"reason"\s*:\s*"([^"]+)"', raw_text)
    return {
        "name": name_match.group(1) if name_match else None,
        "confidence": int(conf_match.group(1)) if conf_match else 50,
        "reason": reason_match.group(1) if reason_match else "Could not parse reason.",
        "ruling_out": ""
    }


# ---------- SAFETY NET ----------
def apply_safety_net(result, candidates):
    if not candidates:
        return result
    rank1 = candidates[0]
    chosen_name = result.get("name", "")
    if chosen_name == rank1["name"]:
        return result
    chosen = next((c for c in candidates if c["name"] == chosen_name), None)
    chosen_score = chosen["hybrid_score"] if chosen else 0
    if rank1["hybrid_score"] - chosen_score > 0.08:
        return {
            "name": rank1["name"],
            "confidence": max(result.get("confidence", 60) - 10, 50),
            "reason": f"Auto-corrected to top-ranked {rank1['name']} (score={rank1['hybrid_score']}) which had a significantly higher hybrid score.",
            "ruling_out": result.get("ruling_out", ""),
            "_safety_net_triggered": True
        }
    return result


# ---------- FULL PIPELINE ----------
def run_pipeline(image_path, place_name):
    """
    Accepts a place name string — resolves to lat/lon automatically.
    """
    df = load_monuments()

    # Resolve place name → coordinates
    try:
        lat, lon, resolved_name = resolve_location(place_name, df)
    except ValueError as e:
        return {"error": str(e)}

    vision_desc = get_llava_description(image_path)
    candidates  = filter_by_location(lat, lon, df, radius=150)

    if not candidates:
        return {"error": f"No monuments found within 150km of '{resolved_name}'."}

    ranked  = rerank_by_similarity(vision_desc, candidates)
    top5    = ranked[:5]
    raw_out = ask_mistral(vision_desc, top5)
    result  = parse_mistral_output(raw_out)
    result  = apply_safety_net(result, top5)

    name        = result.get("name", "")
    matched_row = df[df["name"] == name]
    extra_info  = matched_row.iloc[0]["info"] if not matched_row.empty else "No additional info."

    return {
        "name": name,
        "confidence": result.get("confidence", 0),
        "reason": result.get("reason", ""),
        "ruling_out": result.get("ruling_out", ""),
        "info": extra_info,
        "vision_description": vision_desc,
        "resolved_location": resolved_name,
        "resolved_lat": lat,
        "resolved_lon": lon,
        "safety_net": result.get("_safety_net_triggered", False),
        "top_candidates": [
            {"name": c["name"], "score": c["hybrid_score"], "dist": c["distance_km"]}
            for c in top5
        ],
    }