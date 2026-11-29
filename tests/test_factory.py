import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'engineering-factory/scripts/factory.py'
spec=importlib.util.spec_from_file_location('factory',SCRIPT)
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
REG=f.load(f.REGISTRY)
FULL=f.load(ROOT/'examples/full-stack.json')
BACK=f.load(ROOT/'examples/backend-only.json')
NATIVE=f.load(ROOT/'examples/native-ios.json')

def run_git(path,*args):
    return subprocess.check_output(['git','-C',str(path),*args],stderr=subprocess.STDOUT).decode().strip()

def seed(state,r,pl,repo,extra=None):
    """Create a local bare repository using synthetic Markdown; never contact GitHub."""
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        run_git(root,'init','-q');run_git(root,'config','user.name','Fixture');run_git(root,'config','user.email','fixture@example.invalid')
        for uid in f.repo_units(pl,r,repo):
            path=r['units'][uid]['path'].removeprefix('**/')
            p=root/path;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text('# Fixture source '+path+'\nReference only.\n')
        if extra:extra(root)
        run_git(root,'add','.');run_git(root,'commit','-qm','Fixture')
        commit=run_git(root,'rev-parse','HEAD');target=f.cache_path(state,repo)
        target.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['git','clone','--bare','-q',str(root),str(target)],check=True)
        return commit

class Planner(unittest.TestCase):
    def test_full_stack(self):
        p=f.plan(FULL,REG);self.assertEqual(len(p['assignments']),12)
        self.assertEqual(p['orchestrator'],'factory')
        self.assertEqual(p['waves'][2]['batches'],[['backend','mobile','web']])
        self.assertIn('native_ios',p['required_checks']);self.assertIn('native_android',p['required_checks'])
        self.assertIn('founder_board',p['assignments']['product']['units'])
    def test_backend_only(self):
        p=f.plan(BACK,REG);self.assertNotIn('web',p['assignments']);self.assertNotIn('mobile',p['assignments'])
        self.assertFalse(any(x.startswith('expo_') for x in p['required_units']))
        self.assertNotIn('impeccable',p['required_units']);self.assertNotIn('founder_board',p['required_units'])
    def test_native_does_not_load_expo(self):
        p=f.plan(NATIVE,REG);self.assertIn('native_ios',p['required_checks']);self.assertNotIn('native_android',p['required_checks'])
        self.assertFalse(any(x.startswith('expo_') for x in p['required_units']))
    def test_scoped_skill_composition(self):
        p=f.plan(FULL,REG)
        self.assertIn('impeccable',p['assignments']['web']['units'])
        self.assertNotIn('impeccable',p['assignments']['backend']['units'])
        self.assertNotIn('expo_router',p['assignments']['web']['units'])
        self.assertTrue(all(a['units'][0]=='agency_'+role for role,a in p['assignments'].items()))
    def test_conflicting_scopes_serialize(self):
        p=copy.deepcopy(FULL);p['scopes']={'backend':['apps/shared'],'web':['apps/shared/ui']}
        groups=f.plan(p,REG)['waves'][2]['batches']
        self.assertFalse(any('web' in g and 'backend' in g for g in groups))
    def test_parallel_limit(self):
        p=copy.deepcopy(FULL);p['max_parallel']=1
        self.assertTrue(all(len(g)==1 for w in f.plan(p,REG)['waves'] for g in w['batches']))
    def test_contract_scope_rejected(self):
        p=copy.deepcopy(FULL);p['scopes']={'backend':['contracts']}
        with self.assertRaises(f.FactoryError):f.plan(p,REG)
    def test_invalid_inputs(self):
        for changes in [{'mobile_stack':'none'},{'max_parallel':0},{'surfaces':['web','web']},{'scopes':{'backend':['../secret']}},{'mobile_targets':[]},{'max_parallel':True}]:
            with self.subTest(changes=changes),self.assertRaises(f.FactoryError):f.plan({**FULL,**changes},REG)
    def test_registry_denied_unit(self):
        r=copy.deepcopy(REG);r['units']['agency_orchestrator']=r['units']['agency_product']
        with self.assertRaises(f.FactoryError):f.validate_registry(r)
    def test_duplicate_capability_owner(self):
        r=copy.deepcopy(REG);r['units']['competing_tdd']=r['units']['sp_implementation']
        with self.assertRaises(f.FactoryError):f.validate_registry(r)
    def test_lifecycle_ownership(self):
        r=copy.deepcopy(REG);r['units']['sp_debugging']['capability']='lifecycle'
        with self.assertRaises(f.FactoryError):f.validate_registry(r)
    def test_untrusted_origin(self):
        r=copy.deepcopy(REG);r['repositories']['agency']['url']='file:///tmp/evil'
        with self.assertRaises(f.FactoryError):f.validate_registry(r)
    def test_bad_path(self):
        for p in ('/absolute','../outside','x/../../escape','x\\y','.git/config','a//b'):
            with self.subTest(path=p),self.assertRaises(f.FactoryError):f.safe_rel(p)
    def test_scope_override(self):
        p={**BACK,'scopes':{'backend':['src/server']}}
        self.assertEqual(f.plan(p,REG)['assignments']['backend']['scope'],['src/server'])
    def test_registry_valid(self):
        self.assertEqual(f.validate_registry(REG)['version'],2)

class SupplyChain(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.state=Path(self.tmp.name)/'state';self.plan=f.plan(FULL,REG)
    def test_unapproved_dependencies_fail_closed(self):
        with self.assertRaisesRegex(f.FactoryError,'Unapproved required units'):f.prepare(self.state,REG,self.plan)
    def test_approval_requires_review(self):
        sha='a'*40
        with self.assertRaisesRegex(f.FactoryError,'Inspect candidate'):f.approve(self.state,REG,self.plan,'agency',sha,sha)
    def test_wrong_confirmation(self):
        with self.assertRaisesRegex(f.FactoryError,'explicitly repeat'):f.approve(self.state,REG,self.plan,'agency','a'*40,'b'*40)
    def test_candidate_modified(self):
        sha=seed(self.state,REG,self.plan,'agency');f.candidate(self.state,REG,self.plan,'agency',sha)
        path=self.state/'candidates/agency'/sha/'agency_backend.md';path.write_text('Changed after review')
        with self.assertRaisesRegex(f.FactoryError,'Review copy changed'):f.approve(self.state,REG,self.plan,'agency',sha,sha)
    def test_missing_source(self):
        def extra(root): (root/REG['units']['agency_backend']['path']).unlink()
        sha=seed(self.state,REG,self.plan,'agency',extra)
        with self.assertRaisesRegex(f.FactoryError,'missing or ambiguous'):f.candidate(self.state,REG,self.plan,'agency',sha)
    def test_symlink_source(self):
        def extra(root):
            p=root/REG['units']['agency_backend']['path'];p.unlink();p.symlink_to('/etc/passwd')
        sha=seed(self.state,REG,self.plan,'agency',extra)
        with self.assertRaisesRegex(f.FactoryError,'Non-regular'):f.candidate(self.state,REG,self.plan,'agency',sha)
    def test_ambiguous_source(self):
        def extra(root):
            p=root/'other/bmad-agent-pm/SKILL.md';p.parent.mkdir(parents=True);p.write_text('ambiguous')
        r=copy.deepcopy(REG);r['units']['bmad_prd']['path']='**/bmad-agent-pm/SKILL.md'
        sha=seed(self.state,r,self.plan,'bmad',extra)
        with self.assertRaisesRegex(f.FactoryError,'ambiguous'):f.candidate(self.state,r,self.plan,'bmad',sha)
    def test_mutable_pin_rejected(self):
        with self.assertRaises(f.FactoryError):f.candidate(self.state,REG,self.plan,'agency','main')
    def test_missing_path_after_expanding_project(self):
        plan=f.plan(BACK,REG);sha=seed(self.state,REG,plan,'agency');f.candidate(self.state,REG,plan,'agency',sha);f.approve(self.state,REG,plan,'agency',sha,sha)
        with self.assertRaisesRegex(f.FactoryError,'Unapproved required units'):f.prepare(self.state,REG,self.plan)
    def test_full_lifecycle_and_native_config(self):
        for repo in REG['repositories']:
            sha=seed(self.state,REG,self.plan,repo)
            f.candidate(self.state,REG,self.plan,repo,sha)
            f.approve(self.state,REG,self.plan,repo,sha,sha)
        project=Path(self.tmp.name)/'product';project.mkdir()
        output=f.prepare(self.state,REG,self.plan,codex_project=project)
        run=Path(output['directory']);manifest=f.load(output['manifest'])
        self.assertEqual(len(manifest['sources']),len(self.plan['required_units']))
        for uid,source in manifest['sources'].items():
            self.assertEqual(hashlib.sha256((run/'sources'/f'{uid}.md').read_bytes()).hexdigest(),source['sha256'])
        for role in self.plan['assignments']:
            cfg=tomllib.loads((project/'.codex/agents'/f'ef_{role}.toml').read_text())
            self.assertEqual(cfg['name'],'ef_'+role);self.assertIn('Factory is sole orchestrator',cfg['developer_instructions'])
            self.assertIn('agency_'+role,cfg['developer_instructions'])
        self.assertEqual(f.prepare(self.state,REG,self.plan,codex_project=project)['run_id'],output['run_id'])
        # Protect user config.
        (project/'.codex/agents/ef_web.toml').write_text('user owned config')
        with self.assertRaisesRegex(f.FactoryError,'Refusing to overwrite'):f.prepare(self.state,REG,self.plan,codex_project=project)
        # Refuse tampered lock even if repository and commit still match.
        lock=f.get_lock(self.state);lock['repositories']['agency']['files']['agency_backend']['sha256']='0'*64
        f.dump(self.state/'dependencies.lock.json',lock)
        with self.assertRaisesRegex(f.FactoryError,'Pin mismatch'):f.prepare(self.state,REG,self.plan)
    def test_fetch_uses_only_approved_url_and_sha(self):
        sha='a'*40
        with patch.object(f,'ensure_bare',return_value=Path('/tmp/test-bare')),patch.object(f,'git',side_effect=[b'',(sha+'\n').encode()]) as git:
            self.assertEqual(f.fetch(self.state,REG,'agency',sha),sha)
            call=git.call_args_list[0]
            self.assertIn(REG['repositories']['agency']['url'],call.args)
            self.assertIn('--no-recurse-submodules',call.args);self.assertIn(sha,call.args)
            self.assertTrue(call.kwargs['network'])

class Evidence(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.p=f.plan(FULL,REG);self.rev='a'*40
        self.ev={'revision':self.rev,'checks':[],'reviews':[],'unresolved_blockers':[]}
        for check in self.p['required_checks']:
            artifact=check+'.log';(self.root/artifact).write_text('synthetic test log for verifier fixture\n')
            self.ev['checks'].append({'id':check,'status':'passed','exit_code':0,'command':'fixture command','revision':self.rev,'artifact':artifact,'sha256':f.digest((self.root/artifact).read_bytes())})
        for role in self.p['required_reviewers']:
            artifact=role+'.review';(self.root/artifact).write_text('synthetic independent reviewer record\n')
            self.ev['reviews'].append({'role':role,'reviewer':'fixture-'+role,'verdict':'pass','revision':self.rev,'artifact':artifact,'sha256':f.digest((self.root/artifact).read_bytes())})
    def check(self):return f.verify(self.p,self.ev,self.rev,self.root)
    def test_pass_no_release_authority(self):self.assertFalse(self.check()['release_authorized'])
    def test_missing_native(self):
        self.ev['checks']=[c for c in self.ev['checks'] if c['id']!='native_ios']
        with self.assertRaisesRegex(f.FactoryError,'Missing checks'):self.check()
    def test_failed_check(self):
        self.ev['checks'][0]['exit_code']=1
        with self.assertRaisesRegex(f.FactoryError,'Non-passing'):self.check()
    def test_blocked_check(self):
        self.ev['checks'][0]['status']='blocked'
        with self.assertRaises(f.FactoryError):self.check()
    def test_stale_review(self):
        self.ev['reviews'][0]['revision']='b'*40
        with self.assertRaises(f.FactoryError):self.check()
    def test_reviewer_not_independent(self):
        self.ev['reviews'][1]['reviewer']=self.ev['reviews'][0]['reviewer']
        with self.assertRaisesRegex(f.FactoryError,'distinct'):self.check()
    def test_duplicate_check(self):
        self.ev['checks'].append(self.ev['checks'][0])
        with self.assertRaisesRegex(f.FactoryError,'Duplicate'):self.check()
    def test_blocker(self):
        self.ev['unresolved_blockers']=['emulator unavailable']
        with self.assertRaisesRegex(f.FactoryError,'Unresolved'):self.check()
    def test_tampered_evidence(self):
        (self.root/self.ev['checks'][0]['artifact']).write_text('tampered')
        with self.assertRaisesRegex(f.FactoryError,'hash mismatch'):self.check()
    def test_path_escape(self):
        self.ev['checks'][0]['artifact']='../secret'
        with self.assertRaises(f.FactoryError):self.check()
    def test_symlink_escape(self):
        outside=self.root.parent/'not-in-evidence';outside.write_text('private');self.addCleanup(outside.unlink)
        (self.root/'link').symlink_to(outside);self.ev['checks'][0]['artifact']='link'
        with self.assertRaises(f.FactoryError):self.check()

class CLI(unittest.TestCase):
    def test_cli_plan(self):
        p=subprocess.run([sys.executable,str(SCRIPT),'plan','--project',str(ROOT/'examples/full-stack.json')],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['orchestrator'],'factory')
    def test_cli_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=subprocess.run([sys.executable,str(SCRIPT),'prepare','--project',str(ROOT/'examples/full-stack.json'),'--state',tmp],capture_output=True,text=True)
            self.assertEqual(p.returncode,2);self.assertIn('BLOCKED',p.stderr)
            self.assertFalse((Path(tmp)/'runs').exists())

if __name__=='__main__':unittest.main()
