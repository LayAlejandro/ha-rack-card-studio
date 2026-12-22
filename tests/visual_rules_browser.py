"""Exercise direct state/attribute rendering and graphical rules in Chromium."""
import os
import shutil
import sys
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from unit_rack_browser import setup_page
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.views import component_view


def fixture():
    with tempfile.TemporaryDirectory() as d:
        ops=RegistryOperations(RegistryStore(Path(d)/'r.json'))
        condition={'entity':'sensor.equipment:uptime','operator':'gte','threshold':0}
        rule={'conditions':[condition],'color':'#00FF66','percentage_sources':[{'entity':'sensor.equipment:rx'},{'entity':'sensor.equipment:tx'}],'background':'#303538'}
        alt='alternate_state_demo_mode_poe_'
        ops.execute('create',request_id='visual-browser',items=[
            {'category':'ethernet_ports','type':'rj45','record':{'port_name':'Example Port','entities':{'admin_status':'sensor.equipment:admin','status':'sensor.equipment:link','speed':'sensor.equipment:speed','alias':'sensor.equipment:alias','rx_utilization_calculated':'sensor.equipment:rx','tx_utilization_calculated':'sensor.equipment:tx'},'entity_units':{'speed':'bps'},'zone_overrides':{'link-status':{'color':'#303538','percentage':0,'rules':[{'conditions':[{'entity':'sensor.equipment:speed','operator':'gte','threshold':1000000000},{'entity':'sensor.equipment:link','operator':'eq','value':'Connected'}],'color':'#00FF66','percentage_sources':[{'entity':'sensor.equipment:rx'},{'entity':'sensor.equipment:tx'}],'background':'#303538'}]}},alt+'zone_overrides':{'link-status':{'color':'#303538','percentage':0,'rules':[{'conditions':[{'entity':'sensor.equipment:poe','operator':'eq','value':'On'}],'color':'#FFCC00'}]}}}},
            {'category':'panels','type':'custom','record':{'panel_name':'Live data','components':[
                {'kind':'indicator','icon':'generic-status-circle-standard-border-1px','color':'#999999','rules':[rule],alt+'rules':[{'conditions':[condition],'color':'#FFCC00'}]},
                {'kind':'text','x':12,'width':60,'height':10,'entity':'sensor.equipment:alias'},
                {'kind':'table','x':0,'y':15,'width':100,'height':20,'html':'<table><tr><td data-color="power">{{power}}</td></tr></table>','bindings':{'power':{'entity':'sensor.equipment:uptime','colors':{'0':'#0000FF'},'rules':[{'conditions':[condition],'color':'#00FF66'}]}}},
                {'kind':'port','x':0,'y':40,'port_id':'epc_rj45_1','port_number':1}],
                'actions':[{'id':'action01','trigger':'custom','primary':'demo','secondary':'mode','states':['poe','default']}]}}
        ])
        state=ops.store.read();return {'views':{'panel_custom_1':component_view(state,ops.schemas,'panel_custom_1',lambda _:True)},'catalog':{},'revision':state['revision']}


def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=setup_page(browser,fixture());page.emulate_media(reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        checks=page.evaluate(r'''async()=>{
          const result=[],check=(value,label)=>{if(!value)throw Error(label);result.push(label);};
          const p=document.createElement('rackcardstudio-panel');p.setConfig({panel_id:'panel_custom_1'});
          const data={admin:'Enabled',link:'Connected',speed:1000000000,uptime:0,rx:100,tx:20,alias:'Unknown device',poe:'On'};
          mockHass.states['sensor.equipment']={state:'Unknown',attributes:data};p.hass=mockHass;document.querySelector('#test').append(p);
          const root=p.shadowRoot;await waitFor(()=>root.querySelector('.panel-content')&&root.querySelector('rj45-port-graphic')?.svg);
          const indicator=()=>root.querySelector('.component-indicator span').shadowRoot.querySelector('svg');
          const led=()=>indicator().style.getPropertyValue('--generic-status-color');const port=()=>root.querySelector('rj45-port-graphic');const link=()=>port().svg.style.getPropertyValue('--ethernet-link-status');
          check(led()==='#00FF66','Numeric uptime zero is a matching reading despite unknown parent state');
          check(root.querySelector('.component-text').textContent==='Unknown device','Named attribute is literal text');
          check(root.querySelector('td').textContent==='0'&&root.querySelector('td').style.color==='rgb(0, 255, 102)','Table rules use raw attributes and precede exact maps');
          check(link()==='#00FF66','Direct port rule works on unknown parent state');
          port().shadowRoot.querySelector('button').click();await waitFor(()=>port().shadowRoot.querySelector('dialog')?.open);let dialog=port().shadowRoot.querySelector('dialog');check(dialog.textContent.includes('1 Gbps')&&dialog.textContent.includes('Unknown device'),'Popup preserves attribute and explicit units');
          mockHass.states['sensor.equipment']={state:'unavailable',attributes:{...data,speed:100000000,uptime:15}};p.hass=mockHass;
          check(led()==='#00FF66'&&link()==='#303538','Attributes update independently of unavailable parent');
          check(dialog.textContent.includes('100 Mbps'),'Open popup updates on hass change');
          dialog.close();
          p.dispatchEvent(new CustomEvent('rcs-action',{detail:{action_id:'action01'}}));await waitFor(()=>led()==='#FFCC00'&&link()==='#FFCC00');check(true,'PST alternate rule list for Panel and Ethernet');
          p.dispatchEvent(new CustomEvent('rcs-action',{detail:{action_id:'action01'}}));await waitFor(()=>led()==='#00FF66'&&link()==='#303538');check(true,'PST restores primary rules');
          mockHass.states['sensor.equipment']={state:'unknown',attributes:{}};p.hass=mockHass;check(led()==='#999999'&&root.querySelector('td').textContent==='Unavailable','Absent attributes use configured fallback');
          mockHass.states['sensor.equipment']={state:'unknown',attributes:data};p.hass=mockHass;
          window.visualCard=p;window.visualSvg=indicator();window.visualChecks=result;
          return result;
        }''')
        page.emulate_media(reduced_motion='no-preference')
        page.wait_for_function("visualSvg.style.getPropertyValue('--generic-status-color')==='#303538'")
        checks.append('Panel indicator blinks using maximum available percentage')
        page.emulate_media(reduced_motion='reduce');page.wait_for_function("visualSvg.style.getPropertyValue('--generic-status-color')==='#00FF66'");checks.append('Reduced motion stops an existing animation')
        page.emulate_media(reduced_motion='no-preference');page.wait_for_function("visualSvg.style.getPropertyValue('--generic-status-color')==='#303538'")
        old=page.evaluate("()=>{visualCard.remove();return visualSvg.style.getPropertyValue('--generic-status-color')}")
        page.wait_for_timeout(600);assert page.evaluate("visualSvg.style.getPropertyValue('--generic-status-color')")==old;checks.append('Detached Panel animation is cancelled')
        assert not errors,errors
        for c in checks:print('PASS',c)
        print(f'{len(checks)} visual rule browser tests passed');browser.close()

if __name__=='__main__':main()
