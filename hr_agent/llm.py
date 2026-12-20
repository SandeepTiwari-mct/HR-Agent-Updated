import os,json
from .config import OPENAI_API_KEY,OPENAI_MODEL
def ask_json(system,payload):
    if not OPENAI_API_KEY: return None
    from openai import OpenAI
    client=OpenAI(api_key=OPENAI_API_KEY)
    r=client.chat.completions.create(model=OPENAI_MODEL,temperature=0.1,response_format={"type":"json_object"},
        messages=[{"role":"system","content":system},{"role":"user","content":json.dumps(payload,ensure_ascii=False)}])
    return json.loads(r.choices[0].message.content)
