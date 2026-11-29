import base64
import contextlib
import copy
import io
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'engineering-factory/scripts'))
import factory as f
import activation as a
from test_factory import seed

REG=f.load(f.REGISTRY)
CAT=f.load(a.CATALOG)
BACK=f.load(ROOT/'examples/backend-only.json')
FULL=f.load(ROOT/'examples/full-stack.json')
SCRIPT=ROOT/'engineering-factory/scripts/factory.py'


def fixture_catalog(state,pl,registry=REG):
    """Local Git trees, not upstream code. Only the transport is substituted."""
    cat=copy.deepcopy(CAT)
    for uid in cat['units']:
        cat['units'][uid].pop('required_refs',None)
    for repo in sorted({registry['units'][u]['repo'] for u in pl['required_units']}):
        def extra(root):
            if repo=='superpowers':
                p=root/'skills/test-driven-development/writing-good-tests.md'
                if p.parent.exists():
                    p.write_text('# Fixture test reference\nAssert behavior.\n')
                    (p.parent/'dangerous.sh').write_text('exit 77\n')
        sha=seed(state,registry,pl,repo,extra)
        cat['repositories'][repo]['commit']=sha
        for uid in f.repo_units(pl,registry,repo):
            _,data=f.blob(f.cache_path(state,repo),sha,registry['units'][uid]['path'])
            cat['units'][uid]['blob']=a.git_blob_id(data)
        if repo=='superpowers' and 'sp_implementation' in pl['required_units']:
            docs=a.docs_for_unit(f.cache_path(state,repo),sha,registry['units']['sp_implementation']['path'])
            cat['units']['sp_implementation']['required_refs']={'writing-good-tests.md':a.git_blob_id(docs['writing-good-tests.md'])}
    return cat


def snapshot_from_fixture(state,pl,cat,path):
    units={}
    for uid in pl['required_units']:
        u=cat['units'][uid];sha=cat['repositories'][u['repo']]['commit'];cache=f.cache_path(state,u['repo'])
        name,data=f.blob(cache,sha,u['path']);docs=a.docs_for_unit(cache,sha,name)
        units[uid]={'path':name,'commit':sha,'base64':base64.b64encode(data).decode(),'refs':{k:base64.b64encode(docs[k]).decode() for k in u.get('required_refs',{})}}
    f.dump(path,{'version':1,'units':units});return path


class Activation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture_tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.fixture_tmp.cleanup)
        cls.fixture_state=Path(cls.fixture_tmp.name)/'state';cls.fixture_plan=f.plan(BACK,REG)
        cls.fixture_cat=fixture_catalog(cls.fixture_state,cls.fixture_plan)
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.state=self.root/'state';self.project=self.root/'product';self.project.mkdir()
        shutil.copytree(self.fixture_state,self.state)
        self.plan=copy.deepcopy(self.fixture_plan);self.cat=copy.deepcopy(self.fixture_cat)
    def boot(self,**kwargs):
        return Path(a.bootstrap(self.state,REG,self.plan,self.cat,offline=True,**kwargs)['run_directory'])
    def call(self,cmd,*args,success=True):
        r=subprocess.run([sys.executable,str(SCRIPT),cmd,*map(str,args)],capture_output=True,text=True)
        self.assertEqual(r.returncode,0 if success else 2,r.stderr);return r.stdout if success else r.stderr
    def complete(self,run,role='backend',task='TASK1',include_refs=True):
        (self.project/'artifact.md').write_text('Actual artifact\n')
        for uid in self.plan['assignments'][role]['units']:
            args=['--run',run,'--role',role,'--task',task,'--unit',uid]
            output=self.call('invoke',*args);self.assertIn('BEGIN UPSTREAM TEXT',output)
            if include_refs:
                for ref in self.cat['units'][uid].get('required_refs',{}):
                    self.call('invoke',*args,'--reference',ref)
            self.call('ack',*args,'--artifact-root',self.project,'--artifact','artifact.md','--guidance','Applied fixture technique to actual artifact.')
        return ['--run',run,'--role',role,'--task',task,'--artifact-root',self.project]
    def test_catalog_real_paths_complete(self):
        a.validate_catalog(REG,CAT);self.assertEqual(len(CAT['units']),27)
        self.assertTrue(all(not v['path'].startswith('**/') for v in CAT['units'].values()))
    def test_automatic_install_and_native_wrappers(self):
        # No inspect/approve/legacy lock required.
        run=self.boot(project_root=self.project,runtime='codex');act=f.load(run/'activation.json')
        self.assertEqual(set(act['units']),set(self.plan['required_units']));self.assertFalse((self.state/'dependencies.lock.json').exists())
        self.assertEqual(len(list((self.project/'.agents/skills').glob('*/SKILL.md'))),len(self.plan['required_units']))
        self.assertIn('invoke --run',(run/'agents/backend.md').read_text())
        self.assertTrue((run/'installed/sp_implementation/writing-good-tests.md').exists());self.assertFalse((run/'installed/sp_implementation/dangerous.sh').exists())
        self.assertEqual(self.boot(project_root=self.project,runtime='codex'),run)
    def test_claude_wrappers(self):
        self.boot(project_root=self.project,runtime='claude');self.assertTrue(list((self.project/'.claude/skills').glob('*/SKILL.md')))
    def test_connector_snapshot_same_entrypoints_without_git(self):
        snap=snapshot_from_fixture(self.state,self.plan,self.cat,self.root/'snapshot.json');new=self.root/'no-git'
        out=a.bootstrap(new,REG,self.plan,self.cat,snapshot=snap)
        self.assertEqual(out['provider'],'connector_snapshot');self.assertFalse((new/'cache').exists());self.assertEqual(out['installed_units'],len(self.plan['required_units']))
    def test_snapshot_hash_rejected(self):
        snap=snapshot_from_fixture(self.state,self.plan,self.cat,self.root/'snapshot.json');data=f.load(snap);data['units']['agency_backend']['base64']='YQ==';f.dump(snap,data)
        with self.assertRaisesRegex(f.FactoryError,'Catalog blob mismatch'):a.bootstrap(self.root/'other',REG,self.plan,self.cat,snapshot=snap)
    def test_bad_catalog_pin_rejected(self):
        self.cat['units']['agency_backend']['blob']='0'*40
        with self.assertRaisesRegex(f.FactoryError,'Catalog blob mismatch'):self.boot()
    def test_missing_offline_source(self):
        with self.assertRaisesRegex(f.FactoryError,'Offline cache missing'):a.bootstrap(self.root/'empty',REG,self.plan,self.cat,offline=True)
    def test_invoke_cli_and_audit(self):
        run=self.boot();args=self.complete(run)
        result=json.loads(self.call('audit',*args));self.assertEqual(set(result['units']),set(self.plan['assignments']['backend']['units']))
    def test_audit_rejects_missing_required_reference(self):
        args=self.complete(self.boot(),include_refs=False)
        self.assertIn('Missing required reference invocation',self.call('audit',*args,success=False))
    def test_audit_rejects_missing_invocation(self):
        run=self.boot();self.assertIn('Missing invocation',self.call('audit','--run',run,'--role','backend','--task','TASK1','--artifact-root',self.project,success=False))
    def test_unassigned_unit_rejected(self):
        run=self.boot();self.assertIn('not assigned',self.call('invoke','--run',run,'--role','backend','--task','TASK1','--unit','bmad_prd',success=False))
    def test_tampered_entrypoint_rejected(self):
        run=self.boot();(run/'installed/sp_implementation/SKILL.md').write_text('fake')
        self.assertIn('tampered',self.call('invoke','--run',run,'--role','backend','--task','TASK1','--unit','sp_implementation',success=False))
    def test_changed_artifact_rejected(self):
        run=self.boot();args=self.complete(run);(self.project/'artifact.md').write_text('changed');self.assertIn('Changed task artifact',self.call('audit',*args,success=False))
    def test_verify_needs_invocations(self):
        r=subprocess.run([sys.executable,str(SCRIPT),'verify','--project',str(ROOT/'examples/backend-only.json'),'--evidence','unused','--revision','a'*40,'--evidence-root',str(self.root)],capture_output=True,text=True)
        self.assertEqual(r.returncode,2);self.assertIn('requires --run',r.stderr)
    def test_run_audit_requires_all_roles(self):
        run=self.boot();self.complete(run)
        with self.assertRaisesRegex(f.FactoryError,'every assigned role'):a.audit_run(run,[{'role':'backend','task':'TASK1'}],self.project)
    def test_full_stack_offline_install(self):
        state=self.root/'full';pl=f.plan(FULL,REG);cat=fixture_catalog(state,pl)
        out=a.bootstrap(state,REG,pl,cat,offline=True)
        self.assertEqual(out['installed_units'],27);self.assertEqual(out['installed_repositories'],7)

if __name__=='__main__':unittest.main()
