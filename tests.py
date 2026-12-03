"""Integration and model-invariant tests. Uses temporary SQLite databases."""
import tempfile
import unittest
from datetime import date,timedelta
from pathlib import Path
from sqlalchemy import select
from app import create_app,Base,User
from simulation import run,validate

class ModelTests(unittest.TestCase):
    def test_known_fifo_wait_and_parallel_capacity(self):
        a=dict(students=20,prepared_portions=20,serving_points=2,service_seconds=120,seats=24,dining_minutes=3,pattern='all_at_once')
        r=run(a)
        self.assertEqual(r['summary']['avg_wait'],9)
        self.assertEqual(r['summary']['completion_minutes'],23)
        a['serving_points']=4
        r=run(a)
        self.assertEqual(r['summary']['avg_wait'],4)
        self.assertEqual(r['summary']['completion_minutes'],13)
    def test_resource_and_timing_invariants(self):
        for seed in [0,5,999]:
            r=run(dict(students=350,seats=18,serving_points=2,prepared_portions=350,seed=seed))
            for p in r['people']:
                self.assertLessEqual(p['arrival'],p['start']);self.assertLessEqual(p['start'],p['finish'])
                self.assertLessEqual(p['finish'],p['seated']);self.assertLessEqual(p['seated'],p['leave'])
            self.assertLessEqual(r['summary']['peak_seats'],18)
            self.assertTrue(all(t['occupied']<=18 and t['queue']>=0 and t['seat_queue']>=0 for t in r['timeline']))
    def test_food_accounting_and_empty_service(self):
        r=run(dict(students=100,prepared_portions=70))
        self.assertEqual(r['summary']['unserved'],30);self.assertEqual(len(r['people']),70)
        r=run(dict(students=100,prepared_portions=120))
        self.assertEqual(r['summary']['leftover_portions'],20)
        r=run(dict(prepared_portions=0));self.assertEqual(r['summary']['served'],0)
        self.assertTrue(r['timeline'])
    def test_repeatability(self):self.assertEqual(run(dict(seed=9)),run(dict(seed=9)))
    def test_invalid_settings_rejected(self):
        for value in [True,float('nan'),-1,1001,'100',3.5]:
            with self.assertRaises(ValueError):validate(dict(students=value))
        with self.assertRaises(ValueError):validate(dict(pattern='invalid'))

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.url='sqlite:///'+str(Path(self.tmp.name)/'test.db')
        self.app=create_app(self.url,testing=True);Base.metadata.create_all(self.app.extensions['engine'])
        self.a=self.app.test_client();self.b=self.app.test_client();self.manager=self.app.test_client()
        self.ta=self.a.get('/api/session').json['csrf'];self.tb=self.b.get('/api/session').json['csrf'];self.tm=self.manager.get('/api/session').json['csrf']
        for client,token,email in [(self.a,self.ta,'a@example.test'),(self.b,self.tb,'b@example.test'),(self.manager,self.tm,'manager@example.test')]:
            r=client.post('/api/register',json=dict(name='Test User',email=email,password='test-password-123',role='manager'),headers={'X-CSRF-Token':token})
            self.assertEqual(r.status_code,201)
        self.ta=self.a.get('/api/session').json['csrf'];self.tb=self.b.get('/api/session').json['csrf'];self.tm=self.manager.get('/api/session').json['csrf']
        with self.app.extensions['Session']() as db:
            u=db.scalar(select(User).where(User.email=='manager@example.test'));u.role='manager';db.commit()
    def tearDown(self):self.app.extensions['engine'].dispose();self.tmp.cleanup()
    def post(self,path,body,client=None,token=None,method='POST'):
        return (client or self.a).open('/api'+path,method=method,json=body,headers={'X-CSRF-Token':token or self.ta})
    def meal(self,**overrides):
        d=dict(day=(date.today()+timedelta(days=1)).isoformat(),period='Lunch',status='planned',menu='Rice, dal and vegetables',expected=100,prepared=110,prepared_kg=30,actual_served=0,leftover_kg=0,plate_waste_kg=0,queue=0,occupied=0,notes='Test record')
        d.update(overrides);return d
    def test_auth_roles_csrf_and_password_hash(self):
        self.assertEqual(self.app.test_client().get('/api/meals').status_code,401)
        self.assertEqual(self.a.post('/api/simulate',json={}).status_code,403)
        self.assertEqual(self.a.get('/api/session').json['user']['role'],'student')
        self.assertEqual(self.post('/meals',self.meal()).status_code,403)
        with self.app.extensions['Session']() as db:
            self.assertNotEqual(db.scalar(select(User)).password,'test-password-123')
    def test_private_scenario_crud_and_export(self):
        r=self.post('/scenarios',dict(name='Baseline',settings=dict(students=30)));self.assertEqual(r.status_code,201);sid=r.json['scenario']['id']
        self.assertEqual(len(self.a.get('/api/scenarios').json['scenarios']),1)
        self.assertEqual(self.b.get('/api/scenarios').json['scenarios'],[])
        self.assertEqual(self.b.get(f'/api/scenarios/{sid}/export').status_code,404)
        self.assertEqual(self.post(f'/scenarios/{sid}',dict(name='Improved',settings=dict(serving_points=4)),method='PATCH').status_code,200)
        out=self.a.get(f'/api/scenarios/{sid}/export');self.assertEqual(out.status_code,200);self.assertIn(b'Assumptions',out.data)
        self.post(f'/scenarios/{sid}',dict(name='=UNTRUSTED()',settings={}),method='PATCH')
        self.assertIn(b"'=UNTRUSTED()",self.a.get(f'/api/scenarios/{sid}/export').data)
        self.assertEqual(self.post(f'/scenarios/{sid}',{},method='DELETE').status_code,200)
    def test_meal_attendance_workflow_and_consistency(self):
        r=self.post('/meals',self.meal(),self.manager,self.tm);self.assertEqual(r.status_code,201);mid=r.json['meal']['id']
        self.assertEqual(self.post('/meals',self.meal(),self.manager,self.tm).status_code,409)
        self.assertEqual(self.post(f'/meals/{mid}/attendance',dict(attending=True)).status_code,200)
        self.assertEqual(self.post(f'/meals/{mid}/attendance',dict(attending=False)).status_code,200)
        self.post(f'/meals/{mid}/attendance',dict(attending=True),self.b,self.tb)
        meal=self.a.get('/api/meals').json['meals'][0];self.assertEqual(meal['confirmations'],1);self.assertIs(meal['attending'],False)
        self.assertNotIn('email',str(meal))
        self.assertEqual(self.post(f'/meals/{mid}',{},self.manager,self.tm,method='DELETE').status_code,409)
        self.assertEqual(self.post(f'/meals/{mid}',self.meal(status='serving',queue=9,occupied=35),self.manager,self.tm,method='PATCH').status_code,200)
        self.assertEqual(self.post(f'/meals/{mid}/attendance',dict(attending=True)).status_code,409)
        closed=self.meal(status='closed',actual_served=98,leftover_kg=3,plate_waste_kg=2)
        self.assertEqual(self.post(f'/meals/{mid}',closed,self.manager,self.tm,method='PATCH').json['meal']['recorded_waste_kg'],5)
    def test_bad_food_weights_and_counts(self):
        for d in [self.meal(actual_served=999),self.meal(leftover_kg=40),self.meal(prepared=-2),self.meal(day='bad')]:
            self.assertEqual(self.post('/meals',d,self.manager,self.tm).status_code,400)
    def test_feedback_visibility_and_permissions(self):
        r=self.post('/feedback',dict(category='Queue',message='The lunch queue is long.'));fid=r.json['id']
        self.assertEqual(len(self.a.get('/api/feedback').json['feedback']),1)
        self.assertEqual(self.b.get('/api/feedback').json['feedback'],[])
        self.assertEqual(len(self.manager.get('/api/feedback').json['feedback']),1)
        self.assertEqual(self.post(f'/feedback/{fid}',dict(resolved=True),method='PATCH').status_code,403)
        self.assertEqual(self.post(f'/feedback/{fid}',dict(resolved=True),self.manager,self.tm,method='PATCH').status_code,200)
        self.assertEqual(self.post(f'/feedback/{fid}',{},self.b,self.tb,method='DELETE').status_code,404)
        self.assertEqual(self.post(f'/feedback/{fid}',{},method='DELETE').status_code,200)
    def test_logout_and_invalid_login(self):
        self.post('/logout',{});self.assertEqual(self.a.get('/api/scenarios').status_code,401)
        self.ta=self.a.get('/api/session').json['csrf']
        self.assertEqual(self.post('/login',dict(email='a@example.test',password='wrong')).status_code,401)
        self.assertEqual(self.post('/login',dict(email='a@example.test',password='test-password-123')).status_code,200)
    def test_data_survives_app_restart(self):
        self.post('/scenarios',dict(name='Persistent baseline',settings={}))
        other=create_app(self.url,testing=True)
        with other.extensions['Session']() as db:
            from app import Scenario
            self.assertEqual(db.scalar(select(Scenario)).name,'Persistent baseline')
        other.extensions['engine'].dispose()
    def test_security_headers_and_validation(self):
        r=self.a.get('/api/session');self.assertEqual(r.headers['Cache-Control'],'no-store');self.assertEqual(r.headers['X-Frame-Options'],'DENY')
        self.assertEqual(self.post('/simulate',dict(seats=0)).status_code,400)

if __name__=='__main__':unittest.main(verbosity=2)
