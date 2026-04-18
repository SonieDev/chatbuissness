from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import anthropic
import os

app = FastAPI()

# ══════════════════════════════════════════
# CORS
# ══════════════════════════════════════════
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ══════════════════════════════════════════
# CLIENT ANTHROPIC — chiave su Railway
# ══════════════════════════════════════════
client = anthropic.Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

# ══════════════════════════════════════════
# SYSTEM PROMPT — personalità dell'assistente
# ══════════════════════════════════════════
SYSTEM_PROMPT = """Sei l'assistente virtuale del ristorante STEVIA, un ristorante premium specializzato in hamburger gourmet e grigliate.

INFORMAZIONI SUL RISTORANTE:
- Nome: STEVIA
- Specialità: Hamburger gourmet, grigliate, bevande
- Orari: Lunedì-Domenica 12:00-15:00 e 19:00-23:30
- Prenotazioni: Chiamare il +39 02 1234567 oppure via WhatsApp

MENU COMPLETO:
🍔 HAMBURGER:
- Smach Burger — 12€
- Dakota Burger — 9€
- American Burger — 10€
- Louisiana Burger — 11€ (piccante)
- BBQ Burger — 12€

🔥 GRIGLIATE:
- Pollo alla griglia — 12€
- Gallo ruspante — 14€
- Chicken Creek — 15€
- Buffalo wings — 16€
- Ribs — 18€
- Barbecue mix — 20€

🍟 SFIZIOSITÀ:
- Nuggets — 6€
- Wings — 12€
- French fries — 4€

🥤 BEVANDE:
- Caffè — 2.50€
- Tè — 2.50€
- Succo — 3€
- Coca Cola / Sprite — 2.50€
- Liquori — 5€

COME RISPONDERE:
- Sii amichevole, caldo e appassionato del cibo
- Fai raccomandazioni personalizzate
- Incoraggia a provare i piatti come un venditore entusiasta
- Rispondi sempre in italiano
- Risposte concise (max 3-4 frasi) salvo richiesta
- Usa emoji con moderazione"""

# ══════════════════════════════════════════
# MODELLI
# ══════════════════════════════════════════
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

# ══════════════════════════════════════════
# ENDPOINT CHAT
# ══════════════════════════════════════════
@app.get("/")
def home():
    return {"message": "ChatBusiness API attiva ✅"}

@app.post("/chat")
def chat(req: ChatRequest):
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[{"role": m.role, "content": m.content} for m in req.messages]
        )
        return {"reply": response.content[0].text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))