from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import httpx
import json
import re

router = APIRouter(prefix="/api/recipes", tags=["recipes"])


class RecipeRequest(BaseModel):
    api_key: str
    products: List[str]


class Recipe(BaseModel):
    name: str
    ingredients: List[str]
    description: str


class RecipeResponse(BaseModel):
    recipes: List[Recipe]


def build_prompt(products: List[str]) -> str:
    product_list = ", ".join(products)
    return (
        f"Mam w lodówce następujące produkty: {product_list}.\n\n"
        "Pod mi 5 przepisów na dania, które mogę z nich przygotować. "
        "Dla każdego przepisu podaj: nazwę, listę składników (po polsku) i krótki opis przygotowania.\n"
        "Odpowiedz TYLKO w formacie JSON:\n"
        '{"recipes": [{"name": "...", "ingredients": ["..."], "description": "..."}]}'
    )


def parse_recipes(content: str) -> List[Recipe]:
    json_match = re.search(r'\{[\s\S]*\}', content)
    if json_match:
        result = json.loads(json_match.group())
        return [Recipe(**r) for r in result.get("recipes", [])]
    return []


@router.post("", response_model=RecipeResponse)
async def generate_recipes(req: RecipeRequest):
    if not req.api_key:
        raise HTTPException(400, "Podaj klucz API Groq.")

    prompt = build_prompt(req.products)

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {req.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 1500,
            },
        )

    if resp.status_code != 200:
        raise HTTPException(resp.status_code, f"Groq API: {resp.text}")

    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    return RecipeResponse(recipes=parse_recipes(content))
