from datetime import date
import re
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,Field,field_validator,ConfigDict
from src.predict import predict_one,load_model
from src.text import classify_ticket
from src.memory import Memory
from src.agent import run_agent

app=FastAPI(title="Swiggy Care Copilot",version="1.0")
sessions={}

class Order(BaseModel):
    model_config=ConfigDict(extra="forbid")
    order_id:str=Field(pattern=r"^ORD\d{6}$")
    customer_id:str=Field(pattern=r"^C\d{4}$")
    order_date:date
    order_hour:int=Field(ge=0,le=23)
    city:str=Field(min_length=1)
    city_tier:Literal["Metro","Tier-2"]
    cuisine_category:Literal["North Indian","South Indian","Biryani","Fast Food","Desserts","Chinese"]
    membership_level:Literal["Basic","Silver","Gold"]
    payment_mode:Literal["UPI","Card","Cash on Delivery","Wallet"]
    weather:Literal["Clear","Rain"]
    items_count:int=Field(gt=0)
    order_value_inr:float=Field(gt=0)
    delivery_distance_km:float=Field(gt=0)
    promised_eta_min:int=Field(gt=0)
    actual_delivery_min:int=Field(ge=0)
    restaurant_rating:float=Field(ge=0,le=5)
    customer_age:float=Field(ge=0)
    customer_tenure_days:int=Field(ge=0)
    orders_last_90d:int=Field(ge=0)
    avg_order_value_inr:float=Field(gt=0)
    is_high_value_order:bool

class Ticket(BaseModel):
    text:str=Field(min_length=1,max_length=4000)
    @field_validator("text")
    @classmethod
    def not_blank(cls,v):
        if not v.strip(): raise ValueError("Text cannot be empty")
        return v

class Ask(BaseModel):
    message:str=Field(min_length=1,max_length=4000)
    session_id:str=Field(min_length=1,max_length=100)
    @field_validator("message","session_id")
    @classmethod
    def not_blank(cls,v):
        if not v.strip(): raise ValueError("Cannot be blank")
        return v

@app.get("/health")
def health():
    return {"status":"healthy","model_version":"v2"}

@app.post("/predict-risk")
def risk(order:Order):
    p=predict_one(order.model_dump(mode="json"))
    threshold=load_model()["threshold"]
    return {"probability":p,"threshold":threshold,"risk_flag":p>=threshold}

@app.post("/triage")
def triage(ticket:Ticket):
    category,confidence=classify_ticket(ticket.text)
    return {"category":category,"confidence":confidence}

@app.post("/ask")
def ask(req:Ask):
    return run_agent(req.message,sessions.setdefault(req.session_id,Memory()))
