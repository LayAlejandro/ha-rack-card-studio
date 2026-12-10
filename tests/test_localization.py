import json,re,unittest
from pathlib import Path
import yaml
from custom_components.rackcardstudio.registry.messages import message,error_details
ROOT=Path(__file__).resolve().parents[1]
def read(path):
    def unique(pairs):
        result=dict(pairs)
        if len(result)!=len(pairs): raise AssertionError('Duplicate JSON keys')
        return result
    return json.loads(path.read_text(),object_pairs_hook=unique)
def flatten(node,path=()):
    if isinstance(node,dict):
        for k,v in node.items(): yield from flatten(v,path+(k,))
    else: yield path,node
class LocalizationTests(unittest.TestCase):
    def test_catalogs(self):
        for directory in [ROOT/'www/translations',ROOT/'custom_components/rackcardstudio/translations']:
            en=dict(flatten(read(directory/'en.json')));es=dict(flatten(read(directory/'es.json')))
            self.assertEqual(en.keys(),es.keys())
            for key,value in en.items():
                self.assertIsInstance(value,str);self.assertIsInstance(es[key],str)
                self.assertEqual(set(re.findall(r'\{\w+\}',value)),set(re.findall(r'\{\w+\}',es[key])),key)
    def test_native_service_fields(self):
        directory=ROOT/'custom_components/rackcardstudio'
        service=yaml.safe_load((directory/'services.yaml').read_text());catalog=read(directory/'translations/en.json')['services']
        self.assertEqual(service.keys(),catalog.keys())
        for key in service:self.assertEqual(service[key].get('fields',{}).keys(),catalog[key].get('fields',{}).keys())
    def test_error_metadata(self):
        catalog=read(ROOT/'custom_components/rackcardstudio/translations/en.json')['exceptions']
        key=next(k for k,v in catalog.items() if '{p1}' in v['message'] and set(re.findall(r'\{(\w+)\}',v['message']))=={'p1'})
        value=message(key,p1='ABC');self.assertIn('ABC',value)
        self.assertEqual(error_details(ValueError(value)),{'translation_domain':'rackcardstudio','translation_key':key,'translation_placeholders':{'p1':'ABC'}})
