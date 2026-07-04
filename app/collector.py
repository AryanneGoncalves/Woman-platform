import os
import re
import json
from groq import Groq
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

CATEGORIES = {
    "ciencias":   {"id": 1, "topics": ["Marie Curie e a radioatividade", "Rosalind Franklin e o DNA", "Katherine Johnson e a NASA"]},
    "politica":   {"id": 2, "topics": ["Sufragismo e o direito ao voto", "Angela Davis e o ativismo", "Primeiras presidentes do mundo"]},
    "filosofia":  {"id": 3, "topics": ["Simone de Beauvoir", "Hannah Arendt", "Hipatia de Alexandria"]},
    "guerra":     {"id": 4, "topics": ["Palestina e a crise em Gaza em 2026", "Somalia crise humanitaria 2026", "Israel e Ira o conflito atual"]},
    "tecnologia": {"id": 5, "topics": ["Ada Lovelace a primeira programadora", "Startups lideradas por mulheres em 2026", "Inteligencia artificial e vies de genero"]},
}

def slugify(text):
    text = text.lower().strip()
    for a, b in [('a','[àáâãä]'),('e','[èéêë]'),('i','[ìíîï]'),('o','[òóôõö]'),('u','[ùúûü]'),('c','[ç]')]:
        text = re.sub(b, a, text)
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s]+', '-', text)
    return text[:80]

def generate_article(topic, category_slug):
    # Envia o tópico para o Groq (Llama 3) e pede um artigo em JSON
    prompt = f"""Voce e jornalista do site Woman. Escreva um artigo informativo em portugues sobre: "{topic}".
Categoria: {category_slug}

Responda APENAS neste formato JSON sem markdown:
{{"titulo": "...", "resumo": "...", "corpo": "...", "tags": "tag1, tag2, tag3, tag4, tag5"}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=1500
    )
    text = re.sub(r'```json|```', '', response.choices[0].message.content).strip()
    return json.loads(text)

def run_collector():
    print("Iniciando geracao de artigos com Groq...")
    for slug, cat in CATEGORIES.items():
        print(f"\nCategoria: {slug}")
        for topic in cat["topics"]:
            slug_gerado = slugify(topic)
            existing = supabase.table("artigos").select("id").eq("slug", slug_gerado).execute()
            if existing.data:
                print(f"  Ja existe: {topic}")
                continue
            try:
                print(f"  Gerando: {topic}")
                generated = generate_article(topic, slug)
                tags = [t.strip() for t in generated["tags"].split(",")]
                supabase.table("artigos").insert({
                    "categoria_id": cat["id"],
                    "titulo_pt": generated["titulo"],
                    "resumo_pt": generated["resumo"],
                    "corpo_pt": generated["corpo"],
                    "slug": slugify(generated["titulo"]),
                    "tags": tags,
                    "status": "publicado",
                    "gerado_por_ia": True,
                    "tempo_leitura": 5
                }).execute()
                print(f"  Criado: {generated['titulo']}")
            except Exception as e:
                print(f"  Erro: {e}")
    print("\nColeta finalizada!")

if __name__ == "__main__":
    run_collector()