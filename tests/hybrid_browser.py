"""Actual Chromium interaction checks for the custom Panel/Cluster and PST example."""
import os, shutil, tempfile, yaml
from pathlib import Path
from playwright.sync_api import sync_playwright
from unit_rack_browser import ROOT, setup_page
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.views import component_view

def fixture():
    with tempfile.TemporaryDirectory() as d:
        o=RegistryOperations(RegistryStore(Path(d)/'r.json'));o.execute('import',**yaml.safe_load((ROOT/'examples/custom-layout.yaml').read_text())['data']);s=o.store.read()
        return {'views':{i:component_view(s,o.schemas,i,lambda _:True) for group in s['components'].values() for i in group},'catalog':{cat:list(records.values()) for cat,records in s['components'].items()},'revision':s['revision']}

def main():
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=setup_page(b,fixture());errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        checks=page.evaluate(r'''async()=>{
          const result=[],check=(v,msg)=>{if(!v)throw Error(msg);result.push(msg);};
          const rack=await mountCard('rack','rack_bottom_1'),cluster=await waitFor(()=>rack.shadowRoot.querySelector('rackcardstudio-cluster'));
          const display=await waitFor(()=>cluster.shadowRoot.querySelector('rackcardstudio-panel'));
          const text=()=>display.shadowRoot.querySelector('.component-text')?.textContent;
          const selector=()=>display.shadowRoot.querySelector('rackcardstudio-panel');
          await waitFor(()=>text()==='Speed'&&selector()?.shadowRoot.querySelector('.panel-content'));
          const rect=el=>`${el.getBoundingClientRect().width}x${el.getBoundingClientRect().height}`;
          check(rect(cluster.shadowRoot.querySelector('.outer'))==='84x158'&&rect(display.shadowRoot.querySelector('.panel-content'))==='80x46','Custom Cluster uses content width and fixed allocated height');
          const svg=()=>display.shadowRoot.querySelector('.component-indicator span').shadowRoot.querySelector('svg');
          check(rect(svg())==='10x6','Native XS indicator');
          const activate=()=>selector().shadowRoot.querySelector('.panel-content').click();
          activate();await waitFor(()=>text()==='PoE'&&selector()?.shadowRoot.querySelector('.panel-content'));
          check(svg().style.getPropertyValue('--generic-status-color')==='#FF9900','Nested Panel tap selects PST and updates indicator');
          check(rack.shadowRoot.querySelector('.rcs-unit-face').style.borderColor==='rgb(255, 153, 0)','Alternate Unit border color');
          activate();await waitFor(()=>text()==='Speed'&&selector()?.shadowRoot.querySelector('.panel-content'));check(svg().style.getPropertyValue('--generic-status-color')==='#00CC66','Default restores primary');
          selector().dispatchEvent(new CustomEvent('rcs-action'));await waitFor(()=>text()==='PoE');check(true,'Default action can be dispatched by DOM event');
          const {PSTContext,resolved}=await import(moduleUrl('pst-controls.js'));const c=new PSTContext();
          const action=(id,primary,states)=>({id,primary,secondary:'mode',states});const a=action('a','one',['poe','default']),z=action('z','two',['off','undefined']),other=action('q','unrelated',['test']);
          const obj={color:'green',appearance:{text:'Speed',alternate_state_one_mode_poe_text:'PoE'},alternate_state_two_mode_off_color:'black'};
          c.activate('p',a);check(resolved(obj,c).appearance.text==='PoE','Alternate nested property resolves');c.activate('q',z);check(resolved(obj,c).color==='black'&&resolved(obj,c).appearance.text==='Speed','Last relevant controller wins across appearance fields');c.activate('r',other);check(resolved(obj,c).color==='black','Unrelated controller ignored');c.activate('q',z);check(resolved(obj,c).color==='green','Undefined alternate restores primary');
          const shared=action('b','one',['errors','poe']);c.activate('p',shared);check(c.groups.get('one_mode').state==='errors','Independent action sequence starts at first entry');c.activate('p',a);check(c.groups.get('one_mode').state==='default','Original sequence independent of another selector');
          rack.remove();const fresh=await mountCard('rack','rack_bottom_1');await waitFor(()=>fresh.shadowRoot.querySelector('rackcardstudio-cluster')?.shadowRoot.querySelector('rackcardstudio-panel')?.shadowRoot.querySelector('.component-text')?.textContent==='Speed');check(true,'Rack reload starts with primary definition');return result;
        }''')
        if errors:raise AssertionError(errors)
        for c in checks:print('PASS',c)
        print(f'{len(checks)} hybrid browser tests passed');b.close()
if __name__=='__main__':main()
