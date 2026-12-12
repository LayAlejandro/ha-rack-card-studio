"""Exercise exact release URLs over HTTP and a populated 42U rack in Chromium.

This server mimics the registered static paths, not HA's HTTP implementation.
Registry and HA state responses are simulated, as in the other browser tests.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit, urljoin
import json, mimetypes, os, shutil, re, tempfile, copy, yaml
from urllib.request import urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright, Error as BrowserError
from unit_rack_browser import ROOT
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.views import component_view
from custom_components.rackcardstudio.frontend_resources import FRONTEND, release_version, resource_url

VERSION=release_version()
BASE=f'/rackcardstudio/{VERSION}/'

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/':
            body=b'<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0}rackcardstudio-rack{display:block;max-width:100%}</style><main id="test"></main>'
            content_type='text/html'
        else:
            if path=='/rackcardstudio/loader.js': relative='loader.js'
            elif path in ('/rackcardstudio/assets/rackcardstudio-placeholder.svg','/rackcardstudio/assets/rackcardstudio-example.gif'): relative=path.split('/')[-1]
            elif path.startswith(BASE):relative=path[len(BASE):]
            else:return self.send_error(404)
            file=(FRONTEND/relative).resolve()
            if not file.is_relative_to(FRONTEND.resolve()) or not file.is_file():return self.send_error(404)
            if relative=='translations/de.json' and self.server.fail_german:
                self.server.fail_german=False;return self.send_error(503)
            body=file.read_bytes();content_type=mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
            if file.suffix=='.js':content_type='text/javascript'
        self.send_response(200);self.send_header('Content-Type',content_type);self.send_header('Cache-Control','no-cache');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)

def populated_fixture():
    """Create 42 distinct Units, with real schema-valid independent dependencies."""
    example=yaml.safe_load((ROOT/'examples/unit-rack-registry.yaml').read_text())['data']['items']
    items=[];placements=[]
    for row in range(1,43):
        if row<=12:
            for original in example[:6]:
                item=copy.deepcopy(original)
                item['alias']+=f'_{row}'
                field={'clusters':'cluster_name','panels':'panel_name','units':'unit_name'}[item['category']]
                item['record'][field]+=f' {row}'
                if item['category']=='units':
                    item['record']['rack_ears']='1u-3hole' if row==1 else '1u-2hole'
                    item['record']['screw_pairs']=[True,True,True] if row==1 else [True,True]
                    item['record']['ear_color']='#FFFFFF' if row==2 else '#000000'
                    for group,key in [('clusters','cluster_id'),('panels','panel_id')]:
                        for position in item['record'][group]: position[key]+=f'_{row}'
                items.append(item)
            alias=f'example_switch_{row}'
        else:
            alias=f'blank_{row}'
            items.append({'category':'units','type':'blank','alias':alias,'record':{'unit_name':f'Blank {row}'}})
        placements.append({'unit_id':'@'+alias,'start_u':row})
    items.append({'category':'racks','type':'bottom','record':{'rack_name':'Performance rack','rack_size':42,'units':placements}})
    with tempfile.TemporaryDirectory() as tmp:
        ops=RegistryOperations(RegistryStore(Path(tmp)/'registry.json'))
        ops.execute('import',request_id='distribution-fixture',items=items)
        state=ops.store.read();views={}
        for category in ('clusters','panels','units','racks'):
            for identifier in state['components'][category]:
                views[identifier]=component_view(state,ops.schemas,identifier,lambda _:True)
        return {'views':views,'rack_id':next(iter(state['components']['racks']))}

def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.fail_german=True
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
            page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
            errors=[]; page.on('pageerror',lambda error: errors.append(str(error)))
            origin=f'http://127.0.0.1:{server.server_port}'
            # Independently walk the actual module graph over HTTP without rewriting any import.
            visited=set()
            def walk(path):
                if path in visited:return
                visited.add(path)
                with urlopen(origin+path,timeout=10) as response:
                    assert response.headers['Content-Type']=='text/javascript'
                    body=response.read().decode()
                for dep in re.findall(r"(?:from\s+|import\s+)[\"']([^\"']+\.js(?:\?v=[0-9.]+)?)[\"']",body):
                    walk(urljoin(path,dep))
            walk('/rackcardstudio/loader.js')
            assert resource_url(VERSION) in visited
            assert len(visited)>=12 and all(path.startswith(BASE) for path in visited if path!='/rackcardstudio/loader.js')
            print(f'PASS HTTP module graph: {len(visited)} original files, all release-scoped')
            for path in ['/rackcardstudio/assets/rackcardstudio-placeholder.svg','/rackcardstudio/assets/rackcardstudio-example.gif',BASE+'translations/en.json']:
                with urlopen(origin+path,timeout=10) as response:assert response.status==200 and response.read()
            print('PASS HTTP bundled media and translation catalog')
            try:
                urlopen(origin+'/rackcardstudio/rackcardstudio_registry.json',timeout=10)
                raise AssertionError('Unexpected registry response')
            except HTTPError as error: assert error.code==404
            print('PASS HTTP registry is outside served paths')
            direct=True
            try:
                page.goto(origin+'/')
            except BrowserError as error:
                if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(error):raise
                direct=False
                print('LIMITATION: Chromium navigation is blocked by sandbox policy; DOM tests use the existing isolated module harness. HTTP graph was verified separately.')
                page.close();errors=[]
                page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
                page.on('pageerror',lambda error: errors.append(str(error)))
                from browser_resources import serve
                serve(page,'<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0}rackcardstudio-rack{display:block;max-width:100%}</style><main id="test"></main>')
                page.evaluate("""()=>{const real=window.fetch;let failed=false;window.fetch=async(...args)=>{if(String(args[0]).includes('/de.json')&&!failed){failed=true;return new Response('',{status:503});}return real(...args);};}""")
            results=page.evaluate(r'''async ({version,fixture,direct})=>{
              const checks=[],check=(condition,label)=>{if(!condition)throw Error(label);checks.push(label);};
              const wait=async fn=>{for(let i=0;i<600;i++){if(fn())return fn();await new Promise(r=>setTimeout(r,20));}throw Error('Timed out');};
              await import(direct?'/rackcardstudio/loader.js':moduleUrl('rackcardstudio.js'));
              const prefix=`/rackcardstudio/${version}/`,i18n=globalThis.RackCardStudioTranslations;
              check(['rackcardstudio-rack','rackcardstudio-unit','rackcardstudio-cluster','rackcardstudio-panel'].every(name=>customElements.get(name)),direct?'Stable loader registers all four cards from versioned HTTP modules':'Single entry point registers all four cards (isolated modules)');
              check(Boolean(customElements.get('rj45-port-graphic')),'Ethernet Port renderer is loaded transitively');
              if(direct){const timing=performance.getEntriesByType('resource').filter(e=>new URL(e.name).pathname.endsWith('.js')&&!new URL(e.name).pathname.endsWith('/loader.js'));
              check(timing.length>=10&&timing.every(e=>new URL(e.name).pathname.startsWith(prefix)),'All module URLs belong to the same release');
              const image=await fetch('/rackcardstudio/assets/rackcardstudio-placeholder.svg');check(image.ok&&(await image.text()).includes('<svg'),'Stable portable media placeholder served');
              check((await fetch('/rackcardstudio/assets/rackcardstudio-example.gif')).ok,'Bundled example GIF served');
              check((await fetch('/rackcardstudio/rackcardstudio_registry.json')).status===404,'Registry is not on the static route');}
              const h={user:{id:'test'},locale:{language:'de'},states:{}};
              check(await i18n.resolve(h)==='en','Transient catalog failure falls back safely');
              await new Promise(r=>setTimeout(r,5100));
              check(await i18n.resolve(h)==='de'&&i18n.translate('Close','de')!=='Close','Transient catalog failure recovers');
              let requestTags=[];const native={connection:{},callWS:async r=>{requestTags.push(r.language);return {resources:{'component.rackcardstudio.exceptions.sample.message':r.language==='es-MX'?'MX {p1}':'Base {p1}'}};}};
              check(await i18n.describeError({translation_domain:'rackcardstudio',translation_key:'sample',translation_placeholders:{p1:'X'}},'es-mx',native)==='MX X'&&requestTags.includes('es-MX'),'Native regional error uses canonical HA tag');
              const {RegistryClient}=await import(direct?prefix+'rackcardstudio-registry.js':moduleUrl('rackcardstudio-registry.js'));let attempts=0,notifies=0,unsub=0;
              const client=new RegistryClient({connection:{subscribeMessage:async()=>{if(++attempts===1)throw Error('offline');return ()=>unsub++;}}});const stop=client.watch(()=>notifies++);
              await wait(()=>notifies===1);stop();check(attempts===2&&unsub===1,'Registry subscription retries and releases successfully');
              const views=fixture.views,rack=views[fixture.rack_id].rack;
              const callbacks=new Set();const hass={connection:{subscribeMessage:async cb=>{callbacks.add(cb);return ()=>callbacks.delete(cb);}},states:{},user:{id:'test',is_admin:false},locale:{language:'en'},callWS:async m=>structuredClone(views[m.component_id])};
              const card=document.createElement('rackcardstudio-rack');card.setConfig({rack_id:rack.rack_id});card.hass=hass;
              const start=performance.now();document.getElementById('test').append(card);
              const root=await wait(()=>card.shadowRoot.querySelector('.rcs-rack'));
              const clusters=[...root.querySelectorAll('rackcardstudio-cluster')];await wait(()=>clusters.length>0&&clusters.every(c=>c.shadowRoot.querySelector('.cluster')));
              const elapsed=Math.round(performance.now()-start);
              const labels=[...root.querySelectorAll('.rcs-u-number')];
              check(root.style.width==='1824px'&&root.style.height===`${42*168+192}px`,'42U frame retains fixed physical dimensions');
              check(root.querySelectorAll('.rcs-unit').length===42&&clusters.length>=24,'42 occupied slots and multiple active clusters render');
              check(labels.length===84&&labels.filter(x=>x.textContent==='39').length===2,'Two-digit U numbers on both sides of all 42 positions');
              check(labels[0].style.color==='rgb(255, 255, 255)'&&labels[2].style.color==='rgb(0, 0, 0)','Number contrast follows the actual mounting ears');
              check(labels.every(n=>n.style.width==='40px'&&n.style.height==='24px'&&parseInt(n.style.left)>=0&&parseInt(n.style.left)+40<=1824),'Numbers remain inside unobstructed rack area');
              check(card.viewport.clientWidth<=390&&card.viewport.scrollWidth===1824,'Narrow viewport permits horizontal scroll with no scaling');
              card.viewport.scrollLeft=1000;check(card.viewport.scrollLeft>0&&document.documentElement.scrollHeight>=42*168,'Horizontal and vertical scrolling accessible');
              const before=root;card.hass={...hass,states:{'sensor.example_temperature':{state:'43',attributes:{}}}};check(card.shadowRoot.querySelector('.rcs-rack')===before,'State update retains populated rack DOM');
              card.remove();await wait(()=>callbacks.size===0);check(callbacks.size===0,'Populated rack releases shared subscription');
              return {checks,elapsed,clusters:clusters.length};
            }''',{'version':VERSION,'fixture':populated_fixture(),'direct':direct})
            assert not errors,errors
            for item in results['checks']:print('PASS '+item)
            print(f"42U populated render: {results['elapsed']} ms; {results['clusters']} active cluster cards (local simulated HA; not a device benchmark)")
            print(f"{len(results['checks'])} distribution browser tests passed")
            browser.close()
    finally:
        server.shutdown();server.server_close();thread.join()

if __name__=='__main__':main()
