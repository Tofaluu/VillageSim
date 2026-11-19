"""X2/T1/T3: real Unreal model compatibility through a recording local proxy; restores editor environment and user save."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading
import time
import urllib.request

import test_in_engine as te


@te.locked_suite
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True)
    args = parser.parse_args()
    state = te.ue("import unreal; print('IDLE_EDITOR' if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None else 'ACTIVE_PIE')")
    if 'IDLE_EDITOR' not in state:
        raise RuntimeError('Need an idle editor; not disturbing an active play session')
    env = te.ue("import os,json; print('MODEL_ENV='+json.dumps({k:os.environ.get(k) for k in ('VILLAGE_LLM_MODEL','VILLAGE_OLLAMA_URL','VILLAGE_LLM_BACKEND')}))")
    old = json.loads(re.search(r'MODEL_ENV=(\{.*\})',env).group(1))
    recorded = []

    class Proxy(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            body = self.rfile.read(int(self.headers['Content-Length']))
            data = json.loads(body)
            if self.path == '/api/chat':
                recorded.append({'model':data.get('model'),'think':data.get('think'),
                                 'context':data.get('options',{}).get('num_ctx')})
            try:
                request = urllib.request.Request('http://127.0.0.1:11434'+self.path,body,{'Content-Type':'application/json'})
                with urllib.request.urlopen(request,timeout=100) as reply:
                    content = reply.read()
                self.send_response(200)
                self.send_header('Content-Type','application/json')
                self.end_headers()
                self.wfile.write(content)
            except Exception as error:
                self.send_error(502,str(error))

    server = ThreadingHTTPServer(('127.0.0.1',0),Proxy)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    te.backup_user_save()
    run = te.Run()
    try:
        te.ue("import os; os.environ['VILLAGE_LLM_MODEL']=%r; os.environ['VILLAGE_OLLAMA_URL']=%r; os.environ['VILLAGE_LLM_BACKEND']='ollama'" %
              (args.model,'http://127.0.0.1:%d'%server.server_port))
        te.ue("import unreal; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        time.sleep(8)
        run.check('X2 selected model reached the real backend', 'LLM backend: ollama:'+args.model in run.new_log())
        for npc,line,event in [
            ('blacksmith','Do you have any work for me?','offered'),
            ('blacksmith',"Yes, I'll do it.",'accepted'),
            ('blacksmith','Here, take 3 iron ore.','completed'),
            ('elder','Can I buy 2 bread?','quoted'),
            ('elder','ill take 1, how much?','quoted'),
            ('elder',"I'll take one",'traded'),
        ]:
            appraisal,reply = run.say(npc,line,timeout=90)
            run.check('T1/T3 %s %s'%(npc,event),te.event_of(appraisal)==event and bool(reply),str(appraisal)[:150])
        run.check('X2 actual C++ requests disable thinking at 4K context', bool(recorded) and
                  all(x=={'model':args.model,'think':False,'context':4096} for x in recorded),str(recorded))
        chunk = run.new_log()
        print('Output guard activity:',len(re.findall('guard:',chunk)))
    finally:
        try:
            te.end_pie_and_restore()
        finally:
            te.ue("import os\nfor k,v in %r.items():\n    if v is None: os.environ.pop(k,None)\n    else: os.environ[k]=v" % old)
            server.shutdown()
            server.server_close()
    bad = [x for x in run.results if not x[1]]
    print('%d/%d engine model checks passed'%(len(run.results)-len(bad),len(run.results)))
    return int(bool(bad))


if __name__ == '__main__':
    raise SystemExit(main())
