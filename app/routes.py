from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import supabase

router = APIRouter()

class NewsletterInput(BaseModel):
    email: str
    idioma: str = "pt"

class ContactInput(BaseModel):
    nome: str
    email: str
    mensagem: str

@router.get("/categories")
def get_categories():
    result = supabase.table("categorias").select("*").execute()
    return result.data

@router.get("/articles")
def get_articles(categoria: str = None, limit: int = 10):
    query = supabase.table("articles").select("*").limit(limit)
    if categoria:
        query = query.eq("categoria_slug", categoria)
    result = query.execute()
    return result.data

@router.get("/articles/{slug}")
def get_article(slug: str):
    result = supabase.table("articles").select("*").eq("slug", slug).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Article not found")
    supabase.table("artigos").update(
        {"visualizacoes": result.data[0].get("visualizacoes", 0) + 1}
    ).eq("slug", slug).execute()
    return result.data[0]

@router.get("/trending")
def get_trending():
    result = supabase.table("trending").select("*").execute()
    return result.data

@router.post("/newsletter")
def subscribe_newsletter(data: NewsletterInput):
    try:
        supabase.table("newsletter").insert({
            "email": data.email,
            "idioma": data.idioma
        }).execute()
        return {"message": "Inscrito com sucesso!"}
    except Exception:
        raise HTTPException(status_code=400, detail="Email ja cadastrado.")

@router.post("/contact")
def send_contact(data: ContactInput):
    supabase.table("contatos").insert({
        "nome": data.nome,
        "email": data.email,
        "mensagem": data.mensagem
    }).execute()
    return {"message": "Mensagem enviada com sucesso!"}