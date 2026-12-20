from fastapi import FastAPI
from pydantic import BaseModel,Field
import uuid
from hr_agent.db import init,enqueue,log_audit,get_events
from hr_agent.worker import run_once
app=FastAPI(title="HR Agent Webhook API")
class HRRequest(BaseModel):
    request_id:str
    employee_id:str
    request_text:str=Field(min_length=5)
    idempotency_key:str=Field(min_length=6)
@app.on_event("startup")
def startup(): init()
@app.post("/webhook/hr-request")
def receive(x:HRRequest):
    init(); enqueue(x.idempotency_key,x.request_id,x.model_dump())
    log_audit(x.request_id,"WEBHOOK_RECEIVED",x.model_dump())
    return {"accepted":True,"event_id":x.idempotency_key,"status":"QUEUED"}
@app.get("/events")
def events(): init(); return get_events()
@app.post("/worker/run")
def worker(): return run_once()
