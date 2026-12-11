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
        frontend=ROOT/'custom_components/rackcardstudio/frontend/translations'
        native=ROOT/'custom_components/rackcardstudio/translations'
        for directory in [frontend,native]:
            en=dict(flatten(read(directory/'en.json')))
            for path in sorted(directory.glob('*.json')):
                with self.subTest(catalog=str(path)):
                    values=dict(flatten(read(path)))
                    regional=directory==frontend and '-' in path.stem
                    self.assertTrue(values.keys()<=en.keys())
                    if not regional:self.assertEqual(en.keys(),values.keys())
                    for key,value in values.items():
                        self.assertIsInstance(value,str);self.assertTrue(value.strip())
                        self.assertEqual(sorted(re.findall(r'\{\w+\}',en[key])),sorted(re.findall(r'\{\w+\}',value)),key)
    def test_locale_compatibility_copies(self):
        directory=ROOT/'custom_components/rackcardstudio/translations'
        for alias,source in [('es-419','es'),('pt-BR','pt'),('zh-Hans','zh')]:
            self.assertEqual(read(directory/f'{alias}.json'),read(directory/f'{source}.json'))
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
