"""Offline regression tests: simulated Net-SNMP only."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import snmp_walkthrough as s

ROOT=s.MIB2+'.2.2.1.8'

def result(text='',code=0,err=''): return ('start','finish',code,text,err)
def value(oid,val='INTEGER: 1'): return result(f'{oid} = {val}\n')
def failure(): return result(code=1,err='Timeout: No Response')
class Clock:
    t=0
    def now(self): return self.t
    def sleep(self,n): self.t+=n
class Activity:
    count=0; values=0
    def set(self,*a): pass
    def say(self,*a): pass

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'test.json'; self.data=s.new_data('192.0.2.10','switch1'); self.store=s.Store(self.path,self.data)
    def session(self,responses,*extra):
        args=s.parser().parse_args(['--target','192.0.2.10',*extra]); clock=Clock(); calls=[]
        def invoke(cmd,timeout):
            calls.append((clock.now(),cmd,timeout)); clock.sleep(.1); return responses.pop(0)
        return s.Session(args,self.store,Activity(),invoke,clock.now,clock.sleep),calls,clock
    def section(self): return self.data['progress'][self.store.add(s.Section('link-status',ROOT,''))]
    def test_defaults(self):
        a=s.parser().parse_args([]); self.assertEqual((a.delay,a.branch_delay,a.request_timeout,a.retries,a.failure_limit,a.recovery_delay,a.cpu_recovery,a.cpu_every,a.cpu_threshold,a.health_every),(1,5,10,0,3,300,120,60,50,20)); self.assertEqual((a.max_requests,a.max_seconds,a.max_values,a.branch_seconds,a.slow_response),(0,0,0,0,0)); self.assertEqual(a.scope,'both'); self.assertEqual(s.VERSION,'2.1.1')
    def test_filename(self):
        self.assertEqual(s.filename(s.ip_address('2001:0db8:0:0::1'),'x1'),'2001_db8__1_x1.json'); self.assertEqual(s.filename('192.0.2.10','abc1'),'192_0_2_10_abc1.json')
        for token in ('','ABC','a_b','a-b','../x','é'):
            with self.assertRaises(ValueError): s.filename('192.0.2.10',token)
    def test_ip(self):
        for ip in ('foo.example','192.0.2.0/24','192.0.2.1-3','0.0.0.0','224.0.0.1','ff02::1','fe80::1%eth0','255.255.255.255'):
            with self.assertRaises(ValueError): s.ip_address(ip)
    def test_profiles(self):
        for text,expected in [('Smart-UPS','ups'),('Synology DiskStation','nas'),('JetStream switch','switch'),('NAS server','identity'),('Linux appliance','identity'),('PowerEdge server','server'),('Broadband router','router'),('Wireless access point','access-point'),('Managed PDU','pdu'),('Environmental monitor','environment'),('LaserJet printer','printer')]:
            self.assertEqual(s.identify({s.IDENTITY[0]:{'raw_value':text}})[0],expected)
    def test_private_selection(self):
        a=s.parser().parse_args([]); plan=s.plan(a,'switch',s.ENTERPRISES+'.11863','T1600G-52PS switch',{}); self.assertTrue(any(x.root==s.TPLINK+s.TPLINK_GETS[0] and x.exact for x in plan)); self.assertFalse(any(x.root==s.ENTERPRISES+'.11863' for x in plan))
    def test_explicit_exhaustive(self):
        a=s.parser().parse_args(['--exhaustive','--scope','private']); p=s.plan(a,'ups',None,'',{}); self.assertEqual([x.root for x in p],['.1.3.6.1.4'])
    def test_catalog_readable_only(self):
        a=s.parser().parse_args([]); root=s.ENTERPRISES+'.123.1'; meta={root:{'notification':False,'access':'read-only'},root+'.2':{'notification':True,'access':'read-only'},root+'.3':{'notification':False,'access':'not-accessible'}}
        p=s.plan(a,'nas',s.ENTERPRISES+'.123','NAS',meta); self.assertEqual([x.root for x in p if s.under(x.root,s.ENTERPRISES)],[root])
    def test_pacing(self):
        q,c,_=self.session([value(s.UPTIME,'Timeticks: 1'),value(s.UPTIME,'Timeticks: 2')]); q.request('snmpget',s.UPTIME); q.request('snmpget',s.UPTIME); self.assertAlmostEqual(c[1][0]-c[0][0],1.1); self.assertEqual(c[0][1][c[0][1].index('-r')+1],'0'); self.assertEqual(c[0][2],12)
    def test_resume_cursor(self):
        p=self.section(); q,c,_=self.session([value(ROOT+'.9')],'--max-values','1')
        with self.assertRaises(s.BudgetReached): q.walk(p)
        self.assertEqual(json.loads(self.path.read_text())['progress']['walk:'+ROOT]['cursor'],ROOT+'.9'); self.assertEqual(p['status'],'interrupted'); self.assertEqual(p['attempts'],0)
        q,c,_=self.session([value(ROOT+'.10'),value(s.MIB2+'.3.1')]); q.walk(p); self.assertEqual(c[0][1][-1],ROOT+'.9'); self.assertEqual(p['status'],'completed'); self.assertEqual(len(self.data['standard']),2)
    def test_recovery_wait_and_three_failures(self):
        q,c,clock=self.session([failure(),failure()]); q.health_oid=s.UPTIME
        with self.assertRaisesRegex(s.StopDiscovery,'failure limit'): q.recover(ROOT,s.CommunicationFailure('timeout'))
        self.assertEqual(len(c),2); self.assertEqual(q.failures,3); self.assertGreaterEqual(clock.t,600)
    def test_missing_probe_does_not_reset_failure_limit(self):
        q,c,_=self.session([result(s.UPTIME+' = No Such Instance\n')]*2)
        with self.assertRaises(s.StopDiscovery): q.recover(ROOT,s.CommunicationFailure('timeout'))
        self.assertEqual(q.failures,3)
    def test_successful_probe_continues(self):
        q,c,clock=self.session([value(s.UPTIME,'Timeticks: 123')]); q.health_oid=s.UPTIME; q.recover(ROOT,s.CommunicationFailure('timeout')); self.assertEqual(q.failures,0); self.assertGreaterEqual(clock.t,300)
    def test_failed_object_preserves_values(self):
        p=self.section(); q,c,_=self.session([value(ROOT+'.1'),failure(),value(s.UPTIME,'Timeticks: 123')]); q.health_oid=s.UPTIME; q.walk(p); self.assertEqual(p['status'],'failed'); self.assertEqual(p['attempts'],1); self.assertEqual(p['cursor'],ROOT+'.1'); self.assertIn(ROOT+'.1',self.data['standard'])
    def test_nonincreasing_is_failed(self):
        q,c,_=self.session([value(ROOT)]); p=self.section(); q.walk(p); self.assertEqual(p['status'],'failed'); self.assertEqual(p['attempts'],1)
    def test_empty_is_not_failed(self):
        q,c,_=self.session([result(ROOT+' = No more variables available in this MIB View\n')]); p=self.section(); q.walk(p); self.assertEqual(p['status'],'empty'); self.assertEqual(p['attempts'],0)
    def test_exact_get(self):
        p=self.data['progress'][self.store.add(s.Section('get',s.UPTIME,'',True))]; q,c,_=self.session([value(s.UPTIME,'Timeticks: 5')]); q.walk(p); self.assertEqual(p['status'],'completed'); self.assertEqual(c[0][1][0],'snmpget')
    def test_uptime_rollback(self):
        q,c,_=self.session([value(s.UPTIME,'Timeticks: 1')]); q.health_oid=s.UPTIME; q.last_uptime=100
        with self.assertRaises(s.StopDiscovery): q.health()
    def test_cpu_wait(self):
        cpu=ROOT+'.1'; q,c,clock=self.session([value(cpu,'INTEGER: 67'),value(cpu,'INTEGER: 40')],'--cpu-oid',cpu); q.cpu_guard(); self.assertGreaterEqual(clock.t,120); self.assertEqual(len(c),2); q.cpu_guard(); self.assertEqual(len(c),2)
    def test_budget_no_request(self):
        q,c,_=self.session([],'--max-seconds','1'); p=self.section()
        with self.assertRaises(s.BudgetReached): q.walk(p)
        self.assertEqual(len(c),0); self.assertEqual(p['attempts'],0)
    def test_slow_response_preserves_value(self):
        q,c,_=self.session([value(ROOT+'.1')],'--slow-response','.05'); p=self.section()
        with self.assertRaises(s.StopDiscovery): q.walk(p)
        self.assertEqual(p['cursor'],ROOT+'.1'); self.assertIn(ROOT+'.1',self.data['standard'])
    def test_metadata(self):
        detail='TEST-MIB::example\nexample OBJECT-TYPE\n SYNTAX INTEGER { up(1),\n down(2) }\n MAX-ACCESS read-only\n UNITS "percent"\n DESCRIPTION "Example\n object"\n INDEX { ifIndex }'; m=s.object_meta(ROOT,'example',detail); self.assertEqual(m['enumerations'],{'up':1,'down':2}); self.assertEqual(m['units'],'percent'); self.assertEqual(m['mib'],'TEST-MIB'); self.assertEqual(m['access'],'read-only'); self.assertIn('object',m['description'])
    def test_lock(self):
        with s.device_lock('192.0.2.10'):
            with self.assertRaises(s.StopDiscovery):
                with s.device_lock('192.0.2.10'): pass
        with s.device_lock('192.0.2.10'): pass
    def test_reset_only_and_confirmation(self):
        p=self.section(); p.update(status='failed',attempts=3); path=Path(self.temp.name)/s.filename('192.0.2.10','switch1'); s.atomic_save(path,self.data)
        argv=['--target','192.0.2.10','--identifier','switch1','--output',self.temp.name,'--reset-failed-attempts']
        with patch('builtins.input',return_value='wrong'),contextlib.redirect_stdout(io.StringIO()): self.assertEqual(s.main(argv),1)
        self.assertEqual(json.loads(path.read_text())['progress']['walk:'+ROOT]['attempts'],3)
        with patch('builtins.input',return_value='switch1'),patch.object(s,'run',side_effect=AssertionError('network access')),contextlib.redirect_stdout(io.StringIO()): self.assertEqual(s.main(argv),0)
        self.assertEqual(json.loads(path.read_text())['progress']['walk:'+ROOT]['attempts'],0)
    def test_atomic_preserves_on_failure(self):
        self.store.save(); before=self.path.read_bytes(); self.data['bad']=float('nan')
        with self.assertRaises(ValueError): self.store.save()
        self.assertEqual(before,self.path.read_bytes()); self.assertEqual(list(Path(self.temp.name).iterdir()),[self.path])

    def test_full_main_resume_and_recover(self):
        # Real orchestration, simulated only at command boundary. Zero branch delay, fake clock for pacing.
        args=['--target','192.0.2.10','--identifier','switch1','--output',self.temp.name,'--profile','identity','--root',ROOT,'--health-every','0','--max-values','1']
        identity=[value(s.IDENTITY[0],'STRING: Switch'),value(s.IDENTITY[1],'OID: .1.3.6.1.4.1.11863.1'),value(s.UPTIME,'Timeticks: 12')]
        original=s.Session.__init__
        def execute(argv,responses):
            calls=[]; clock=Clock()
            def invoke(cmd,timeout): calls.append(cmd); return responses.pop(0)
            def init(obj,a,store,activity): original(obj,a,store,activity,invoke,clock.now,clock.sleep)
            with patch.object(s.Session,'__init__',init),patch.object(s.shutil,'which',return_value='/fake/tool'),patch('builtins.input',return_value='switch1'),contextlib.redirect_stdout(io.StringIO()): status=s.main(argv)
            self.assertFalse(responses); return status,calls
        status,calls=execute(args,identity+[value(ROOT+'.1')]); self.assertEqual(status,2)
        path=Path(self.temp.name)/s.filename('192.0.2.10','switch1'); self.assertEqual(json.loads(path.read_text())['progress']['walk:'+ROOT]['cursor'],ROOT+'.1')
        status,calls=execute(args[:-2],identity+[value(ROOT+'.2'),value(s.MIB2+'.3.1')]); self.assertEqual(status,0); self.assertEqual(calls[3][-1],ROOT+'.1')
        status,calls=execute(args[:-2],identity.copy()); self.assertEqual(status,0); self.assertEqual(len(calls),3)
        d=json.loads(path.read_text()); self.assertEqual(len(d['progress']['walk:'+ROOT]['oids']),2); self.assertEqual(len(list(Path(self.temp.name).iterdir())),1)
        d['progress']['walk:'+ROOT].update(status='failed',attempts=3); s.atomic_save(path,d)
        status,calls=execute(['--target','192.0.2.10','--identifier','switch1','--output',self.temp.name,'--recover-failed'],[]); self.assertEqual(status,2); self.assertEqual(len(calls),0)
    def test_offline_catalog_no_network(self):
        oid=s.ENTERPRISES+'.11863.6.3.2.3'; block='TEST-MIB::fan\nfan NOTIFICATION-TYPE\n STATUS current\n DESCRIPTION "Fan state changed"\n ::= { example 3 }\n'
        responses=[result(f'"fan" "{oid}"\n'),result(block)]
        calls=[]
        def invoke(cmd,timeout): calls.append(cmd); return responses.pop(0)
        argv=['--target','192.0.2.10','--identifier','switch1','--output',self.temp.name,'--catalog-only']
        with patch.object(s,'run',invoke),patch.object(s.shutil,'which',return_value='/fake/tool'),contextlib.redirect_stdout(io.StringIO()): self.assertEqual(s.main(argv),0)
        self.assertTrue(all(c[0]=='snmptranslate' for c in calls)); self.assertEqual(len(calls),2)
        d=json.loads((Path(self.temp.name)/s.filename('192.0.2.10','switch1')).read_text()); self.assertIn(oid,d['notifications']); self.assertFalse(d['standard']); self.assertFalse(d['private'])

if __name__=='__main__': unittest.main()
