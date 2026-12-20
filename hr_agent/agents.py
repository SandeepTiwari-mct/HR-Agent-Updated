import re,uuid
from pathlib import Path
from .llm import ask_json
from .db import log_run,log_audit,save_state
POL=Path(__file__).resolve().parent.parent/"policies"

class BaseAgent:
    name="BaseAgent"; prompt="You are a specialist HR agent. Return JSON only."
    def call(self,p):
        try: return ask_json(self.prompt,p)
        except Exception as e: return {"llm_error":str(e)}

class ClassifierAgent(BaseAgent):
    name="ClassifierAgent"
    prompt="Classify HR request. JSON fields: request_type (ANNUAL_LEAVE, ATTENDANCE, REMOTE_WORK, POLICY_QUESTION), start_date, end_date, requested_days. Use null if unknown; never invent."
    def run(self,text):
        r=self.call({"request_text":text})
        if not r or r.get("request_type") not in ["ANNUAL_LEAVE","ATTENDANCE","REMOTE_WORK","POLICY_QUESTION"]:
            t=text.lower()
            kind="ANNUAL_LEAVE" if "leave" in t or "vacation" in t else "ATTENDANCE" if "attendance" in t or "absent" in t else "REMOTE_WORK" if "remote" in t or "work from home" in t else "POLICY_QUESTION"
            m=re.search(r"(\d+)\s+days?",t); dates=re.findall(r"\d{4}-\d{2}-\d{2}",text)
            r={"request_type":kind,"requested_days":int(m.group(1)) if m else None,
               "start_date":dates[0] if dates else None,"end_date":dates[-1] if dates else None}
        return r

class PolicyAgent(BaseAgent):
    name="PolicyAgent"
    prompt="You are the HR Policy specialist. Use ONLY supplied excerpts. JSON: policy_name, relevant_rules array, evidence array, approval_required boolean, uncertainty. Never invent."
    def run(self,kind,text):
        fname={"ANNUAL_LEAVE":"Annual_Leave_Policy.md","ATTENDANCE":"Attendance_Policy.md","REMOTE_WORK":"Remote_Work_Policy.md"}.get(kind,"Annual_Leave_Policy.md")
        lines=[x for x in (POL/fname).read_text(encoding="utf8").splitlines() if x and not x.startswith("#")]
        terms=set(re.findall(r"[a-z]{4,}",text.lower()))
        excerpts=sorted(lines,key=lambda x:sum(w in x.lower() for w in terms),reverse=True)[:4]
        p={"request_type":kind,"request_text":text,"source_document":fname,"retrieved_excerpts":excerpts}
        r=self.call(p)
        if not r or "relevant_rules" not in r:
            r={"policy_name":fname,"relevant_rules":excerpts,"evidence":[{"source":fname,"excerpt":x} for x in excerpts],
               "approval_required":kind!="POLICY_QUESTION","uncertainty":"No LLM interpretation; showing retrieved excerpts."}
        r["source_document"]=fname
        return r

class EligibilityAgent(BaseAgent):
    name="EligibilityAgent"
    prompt="Explain the deterministic result. Return JSON explanation and next_step. Do not alter the decision."
    def run(self,kind,employee,days,policy):
        balance={"EMP001":10,"EMP002":2,"EMP003":0}.get(employee,0)
        if kind=="ANNUAL_LEAVE":
            decision="ELIGIBLE" if days and days>0 and balance>=days else "NOT_ELIGIBLE"
            reason=f"Balance {balance}; requested {days} day(s)."
        elif kind in ["ATTENDANCE","REMOTE_WORK"]:
            decision="REVIEW_REQUIRED"; reason="Manager/HR review is required."
        else: decision="NOT_APPLICABLE"; reason="Policy question only."
        result={"decision":decision,"reason":reason,"available_balance":balance,"requested_days":days}
        exp=self.call({"deterministic_result":result,"policy_rules":policy.get("relevant_rules",[])})
        result["explanation"]=exp.get("explanation",reason) if exp else reason
        return result

class RequestAgent(BaseAgent):
    name = "RequestAgent"

    def run(self, s):
        # Only validate information the employee must provide.
        # Manager approval is a later human decision, not a missing input.
        # Submission date is system metadata, not an employee input.
        required = ["employee_id"]
        if s["request_type"] == "ANNUAL_LEAVE":
            required += ["start_date", "end_date", "requested_days"]

        missing = [field for field in required if not s.get(field)]

        if s["eligibility"]["decision"] not in ["ELIGIBLE", "REVIEW_REQUIRED"]:
            missing.append("eligibility_not_satisfied")

        return {
            "ready": len(missing) == 0,
            "missing_fields": missing,
            "reference": "HR-" + uuid.uuid4().hex[:8].upper()
        }

class ApprovalAgent(BaseAgent):
    name="ApprovalAgent"
    prompt="Determine approval route only. JSON: approval_required, approver_role, routing_reason. Never approve or reject."
    def run(self,s):
        r=self.call({"request_type":s["request_type"],"eligibility":s["eligibility"],"policy":s["policy"]})
        return r if r and "approval_required" in r else {"approval_required":s["request_type"]!="POLICY_QUESTION",
            "approver_role":"LINE_MANAGER","routing_reason":"Authorized human review is required."}

class OrchestratorAgent:
    def __init__(self):
        self.agents=[ClassifierAgent(),PolicyAgent(),EligibilityAgent(),RequestAgent(),ApprovalAgent()]
    def handoff(self,rid,agent,inp,out):
        log_run(rid,agent.name,inp,out); log_audit(rid,"HANDOFF_TO_"+agent.name,{"input_fields":list(inp)})
    def run(self,employee,text,confirmed):
        rid="HR-"+uuid.uuid4().hex[:10].upper()
        s={"request_id":rid,"employee_id":employee,"request_text":text,"request_type":"UNKNOWN","status":"PROCESSING","approval_status":"NOT_STARTED"}
        a=self.agents[0]; cls=a.run(text); s.update(cls); s["classification"]=cls
        self.handoff(rid,a,{"request_text":text},cls); save_state(s)
        a=self.agents[1]; pol=a.run(s["request_type"],text); s["policy"]=pol
        self.handoff(rid,a,{"request_type":s["request_type"],"request_text":text},pol); save_state(s)
        a=self.agents[2]; elig=a.run(s["request_type"],employee,s.get("requested_days"),pol); s["eligibility"]=elig
        self.handoff(rid,a,{"employee_id":employee,"requested_days":s.get("requested_days"),"policy_rules":pol.get("relevant_rules",[])},elig); save_state(s)
        a=self.agents[3]; prep=a.run(s); s["request_preparation"]=prep
        self.handoff(rid,a,{"request_type":s["request_type"],"eligibility":elig,"dates":[s.get("start_date"),s.get("end_date")]},prep)
        a=self.agents[4]; route=a.run(s); s["approval_routing"]=route
        self.handoff(rid,a,{"request_type":s["request_type"],"eligibility":elig},route)
        if not prep["ready"]: s["status"]="NEEDS_INFORMATION"
        elif not confirmed: s["status"]="AWAITING_EMPLOYEE_CONFIRMATION"
        elif route["approval_required"]: s["status"]="PENDING_MANAGER_APPROVAL"; s["approval_status"]="PENDING"
        else: s["status"]="SUBMITTED"
        save_state(s); log_audit(rid,"WORKFLOW_FINISHED",{"status":s["status"]})
        return s
