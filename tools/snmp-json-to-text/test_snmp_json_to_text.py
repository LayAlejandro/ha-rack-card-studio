import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
import snmp_json_to_text as c


def data():
    oid='.1.3.6.1.2.1.1.3.0'
    return {'schema_version':1,'tool_version':'2.1','ip':'192.0.2.10','identifier':'test1','statistics':{'requests':3},'standard':{oid:{'raw_value':'123','snmp_type':'Timeticks','object_oid':oid[:-2],'instance':'0','raw_response':oid+' = Timeticks: 123'}},'private':{},'identity':{},'mib_catalog':{oid[:-2]:{'object':'sysUpTime','mib':'SNMPv2-MIB','units':'hundredths of a second'}},'notifications':{},'progress':{'walk:.1.3.6.1.2.1.1':{'status':'completed','oids':[oid]},'walk:.1.3.6.1.4.1.1':{'status':'failed','oids':[]}},'errors':[{'kind':'communication','message':'timeout'}]}

class Tests(unittest.TestCase):
    def test_all(self):
        text=c.render(data()); self.assertIn('sysUpTime',text); self.assertIn('Timeticks',text); self.assertIn('ERROR HISTORY',text); self.assertIn('timeout',text); self.assertIn('hundredths of a second',text)
    def test_outstanding(self):
        text=c.render(data(),'outstanding'); self.assertIn('failed',text); self.assertNotIn('completed',text)
    def test_errors_only(self):
        text=c.render(data(),'errors'); self.assertIn('timeout',text); self.assertNotIn('sysUpTime',text)
    def test_schema(self):
        with self.assertRaises(ValueError): c.render({'schema_version':99})
    def test_output_no_clobber(self):
        with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            p=Path(tmp)/'a.json'; p.write_text(json.dumps(data())); old=p.read_bytes()
            self.assertEqual(c.main([str(p)]),0); t=p.with_suffix('.txt'); self.assertTrue(t.is_file()); self.assertEqual(p.read_bytes(),old)
            with self.assertRaises(SystemExit): c.main([str(p)])
            self.assertEqual(c.main([str(p),'--overwrite']),0)
            with self.assertRaises(SystemExit): c.main([str(p),'--output',str(p),'--overwrite'])
            self.assertEqual(p.read_bytes(),old)

if __name__=='__main__': unittest.main()
