#!/usr/bin/env python3
"""Integration smoke: actual CLI, dependency source reads, and real Python API tests.

Default mode fetches the immutable upstream Git commits; --fixture exercises the
same bootstrap and invocation code on local synthetic repositories. The driver is
scripted, not an LLM or an independent agent team. No reviewer sign-off is faked.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'engineering-factory/scripts'))
import factory as f
import activation as a

SCRIPT=ROOT/'engineering-factory/scripts/factory.py'

TEST='''import json
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError
from threading import Thread
from app import make_server

class TaskAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server();cls.thread=Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def test_tasks_json(self):
        with urlopen(self.url+"/tasks",timeout=3) as response:
            self.assertEqual(response.status,200)
            self.assertEqual(response.headers.get_content_type(),"application/json")
            self.assertEqual(json.load(response),[{"id":1,"title":"Write tests","done":False}])
    def test_unknown_route(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.url+"/missing",timeout=3)
        self.assertEqual(error.exception.code,404)

if __name__=="__main__":unittest.main()
'''
STUB='''from http.server import BaseHTTPRequestHandler, HTTPServer
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_error(404)
def make_server():
    return HTTPServer(("127.0.0.1",0),Handler)
'''
APP='''import json
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/tasks":
            self.send_error(404)
            return
        data=json.dumps([{"id":1,"title":"Write tests","done":False}]).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

def make_server():
    return HTTPServer(("127.0.0.1",0),Handler)
'''

def run_cli(*args):
    p=subprocess.run([sys.executable,str(SCRIPT),*map(str,args)],capture_output=True,text=True,timeout=240)
    if p.returncode:raise RuntimeError(f'{args[0]} failed: {p.stderr}')
    return p.stdout


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--fixture',action='store_true');parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=True)
    reg=f.load(f.REGISTRY);project=f.load(ROOT/'examples/backend-only.json');pl=f.plan(project,reg)
    state=output/'state';product=output/'product';product.mkdir(exist_ok=True)
    config=output/'project.json';f.dump(config,project)
    if args.fixture:
        sys.path.insert(0,str(ROOT/'tests'));from test_activation import fixture_catalog
        cat=fixture_catalog(state,pl,reg);result=a.bootstrap(state,reg,pl,cat,product,'codex',True)
    else:
        result=json.loads(run_cli('bootstrap','--project',config,'--state',state,'--project-root',product,'--runtime','codex'))
    run=Path(result['run_directory']);manifest=f.load(run/'manifest.json');dispatch=f.load(run/'dispatch.json')
    # Exercise the actual backend and QA assignments; invoke every selected
    # dependency for these roles. Other roles are not impersonated by the driver.
    roles=['backend','qa'];tasks=[];invocations=[]
    for role in roles:
        task='DEMO-'+role;tasks.append({'role':role,'task':task})
        for spec in dispatch['roles'][role]:
            cmd=[task if x=='TASK_ID' else x for x in spec['command']]
            p=subprocess.run(cmd,capture_output=True,text=True,timeout=30,check=True)
            assert 'BEGIN UPSTREAM TEXT' in p.stdout and 'END UPSTREAM TEXT' in p.stdout
            # Hash/record the actual invocation output, never publish upstream text.
            invocations.append({'role':role,'unit':spec['unit'],'output_sha256':f.digest(p.stdout.encode()),'source':manifest['sources'][spec['unit']]})
            for rc in spec['required_references']:
                rp=subprocess.run([task if x=='TASK_ID' else x for x in rc],capture_output=True,text=True,timeout=30,check=True)
                assert 'BEGIN UPSTREAM TEXT' in rp.stdout
                invocations.append({'role':role,'unit':spec['unit'],'reference':rc[-1],'output_sha256':f.digest(rp.stdout.encode())})
        if role=='backend':
            # TDD: actual failing HTTP contract test first, then minimal code.
            (product/'test_app.py').write_text(TEST);(product/'app.py').write_text(STUB)
            red=subprocess.run([sys.executable,'-m','unittest','-v'],cwd=product,capture_output=True,text=True,timeout=30)
            (output/'red.log').write_text(red.stdout+red.stderr)
            assert red.returncode!=0 and 'HTTP Error 404' in red.stderr and 'test_unknown_route' in red.stderr
            (product/'app.py').write_text(APP)
            green=subprocess.run([sys.executable,'-m','unittest','-v'],cwd=product,capture_output=True,text=True,timeout=30)
            (output/'green.log').write_text(green.stdout+green.stderr)
            assert green.returncode==0 and 'Ran 2 tests' in green.stderr
            evidence='app.py'
        else:
            qa=subprocess.run([sys.executable,'-m','unittest','-v'],cwd=product,capture_output=True,text=True,timeout=30)
            (product/'qa.log').write_text(qa.stdout+qa.stderr);assert qa.returncode==0
            evidence='qa.log'
        # Driver acknowledgements demonstrate the receipt contract, not LLM
        # application or independent reviewer authentication. Explicitly label.
        for uid in pl['assignments'][role]['units']:
            run_cli('ack','--run',run,'--role',role,'--task',task,'--unit',uid,'--artifact-root',product,'--artifact',evidence,'--guidance',f'Scripted smoke adapter exercised {uid}; checked source read and actual HTTP test artifact; no LLM claim.')
        audit=json.loads(run_cli('audit','--run',run,'--role',role,'--task',task,'--artifact-root',product))
        assert len(audit['units'])==len(pl['assignments'][role]['units'])
    # Do not grant full project sign-off: remaining roles were not invoked.
    try:a.audit_run(run,tasks,product)
    except f.FactoryError as exc:blocked=str(exc)
    else:raise AssertionError('Incomplete team must not pass run audit')
    report={'mode':'local_fixture' if args.fixture else 'live_upstream_git','run_id':result['run_id'],'installed_repositories':result['installed_repositories'],'installed_units':result['installed_units'],'native_wrappers':len(result['native_wrappers']),'invocations':invocations,'invoked_roles':roles,'red_exit':red.returncode,'green_exit':green.returncode,'qa_exit':qa.returncode,'actual_http_tests':2,'full_team_audit':'blocked as expected: '+blocked,'agent_runtime':'scripted harness, not live LLM agents','status':'smoke_passed'}
    f.dump(output/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k!='invocations'},indent=2));print('Invocation reads:',len(invocations))

if __name__=='__main__':main()
