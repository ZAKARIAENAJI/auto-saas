import os
import psycopg
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL") or "postgresql://UTILISATEUR:MOT_DE_PASSE@localhost:5432/NOM_BASE"

app = FastAPI()

class UserInput(BaseModel):
    budget_mad: int
    km_per_year: int
    city_ratio: float
    fuel_price: float = 14.0

@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/recommend")
def recommend(data: UserInput):
    results = []
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT name, type, price_mad, conso_city, conso_highway FROM cars WHERE price_mad <= %s",
                (data.budget_mad,),
            )
            rows = cur.fetchall()

    for name, car_type, price, c_city, c_hwy in rows:
        avg_conso = (float(c_city) * data.city_ratio) + (float(c_hwy) * (1 - data.city_ratio))
        annual_cost = (data.km_per_year / 100.0) * avg_conso * data.fuel_price
        results.append({
            "name": name,
            "type": car_type,
            "price_mad": price,
            "avg_conso": round(avg_conso, 2),
            "annual_fuel_cost": round(annual_cost, 0),
        })

    results.sort(key=lambda x: x["annual_fuel_cost"])
    return {"recommendations": results}
