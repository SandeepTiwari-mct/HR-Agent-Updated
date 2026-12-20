import json, sqlite3
from pathlib import Path
from .config import DB_PATH

def db():
    Path(DB_PATH).parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB_PATH,timeout=20); c.row_factory=sqlite3.Row
    return c

def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, employee TEXT, request TEXT, state TEXT, status TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, task_id TEXT, agent TEXT, input_json TEXT, output_json TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, task_id TEXT, event TEXT, detail TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS approvals(task_id TEXT PRIMARY KEY, manager TEXT, decision TEXT, comments TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, task_id TEXT, payload TEXT, status TEXT DEFAULT 'QUEUED', attempts INTEGER DEFAULT 0, max_attempts INTEGER DEFAULT 3, error TEXT)")
        c.commit()

def save_state(s):
    with db() as c:
        c.execute("INSERT INTO tasks(id,employee,request,state,status) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET state=excluded.state,status=excluded.status",
                  (s["request_id"],s["employee_id"],s["request_text"],json.dumps(s),s["status"]))
        c.commit()

def log_run(rid,name,inp,out):
    with db() as c:
        c.execute("INSERT INTO runs(task_id,agent,input_json,output_json) VALUES(?,?,?,?)",
                  (rid,name,json.dumps(inp),json.dumps(out,default=str))); c.commit()

def log_audit(rid,event,detail):
    with db() as c:
        c.execute("INSERT INTO audit(task_id,event,detail) VALUES(?,?,?)",(rid,event,json.dumps(detail))); c.commit()

def get_tasks():
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM tasks ORDER BY created DESC")]

def get_runs(rid):
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM runs WHERE task_id=? ORDER BY id",(rid,))]

def get_events():
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM events ORDER BY rowid DESC")]

def get_audit():
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM audit ORDER BY id DESC")]

def approve(rid,manager,decision,comments):
    with db() as c:
        row=c.execute("SELECT state FROM tasks WHERE id=?",(rid,)).fetchone()
        if not row: return
        s=json.loads(row["state"]); s["status"]=decision; s["approval_status"]=decision
        s["manager"]=manager; s["manager_comments"]=comments
        c.execute("UPDATE tasks SET state=?,status=? WHERE id=?",(json.dumps(s),decision,rid))
        c.execute("INSERT INTO approvals(task_id,manager,decision,comments) VALUES(?,?,?,?) ON CONFLICT(task_id) DO UPDATE SET manager=excluded.manager,decision=excluded.decision,comments=excluded.comments",
                  (rid,manager,decision,comments)); c.commit()
    log_audit(rid,"MANAGER_"+decision,{"manager":manager,"comments":comments})

def enqueue(eid,rid,payload):
    with db() as c:
        c.execute("INSERT OR IGNORE INTO events(id,task_id,payload) VALUES(?,?,?)",(eid,rid,json.dumps(payload))); c.commit()
