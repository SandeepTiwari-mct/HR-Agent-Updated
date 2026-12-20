import json
from .db import db,init,log_audit

def run_once():
    init()
    with db() as c:
        r=c.execute("SELECT * FROM events WHERE status='QUEUED' ORDER BY rowid LIMIT 1").fetchone()
        if not r: return {"processed":False,"message":"Queue is empty"}
        ev=dict(r)
        c.execute("UPDATE events SET status='PROCESSING',attempts=attempts+1 WHERE id=?",(ev["id"],)); c.commit()
    try:
        payload=json.loads(ev["payload"])
        # A webhook-submitted HR request is handed to the multi-agent orchestrator.
        from .workflow import process_request
        result=process_request(payload["employee_id"],payload["request_text"],confirmed=True)
        log_audit(result["request_id"],"WEBHOOK_WORKER_COMPLETED",
                  {"source_event":ev["id"],"workflow_status":result["status"]})
        with db() as c:
            c.execute("UPDATE events SET status='COMPLETED',error=NULL WHERE id=?",(ev["id"],)); c.commit()
        return {"event_id":ev["id"],"status":"COMPLETED","request_id":result["request_id"],
                "workflow_status":result["status"]}
    except Exception as e:
        with db() as c:
            n=c.execute("SELECT attempts,max_attempts FROM events WHERE id=?",(ev["id"],)).fetchone()
            status="DLQ" if n["attempts"]>=n["max_attempts"] else "QUEUED"
            c.execute("UPDATE events SET status=?,error=? WHERE id=?",(status,str(e),ev["id"])); c.commit()
        return {"event_id":ev["id"],"status":status,"error":str(e)}
