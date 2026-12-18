"""Adversarial Chromium coverage for the current shipped frontend."""
import os, shutil, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from unit_rack_browser import setup_page
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.views import component_view
from custom_components.rackcardstudio.registry.catalog import generic_records

ALT='alternate_state_demo_mode_alert_'

def fixture():
    with tempfile.TemporaryDirectory() as d:
        ops=RegistryOperations(RegistryStore(Path(d)/'r.json'))
        def p(name,components,**kw):return {'category':'panels','type':'custom','record':{'panel_name':name,'components':components,**kw}}
        def text(text='Primary'):return {'kind':'text','text':text,'width':40,'height':10,ALT+'text':'Active'}
        def action(id,trigger,primary='demo',states=None):return {'id':id,'trigger':trigger,'action':'select_state','primary':primary,'secondary':'mode','states':states or ['alert']}
        ops.execute('create',request_id='forensic-browser-fixture',items=[
            p('Lifecycle',[text()],actions=[action('action01','custom')]),
            p('Different identity',[text()]),
            p('Styles',[text()],css_file='/local/old.css'),
            p('Circle',[{'kind':'indicator','icon':'generic-status-circle-standard-border-1px','color':'#00FF00','border_color':'#FF0000',ALT+'border_color':'#0000FF'}]),
            p('Gestures',[text()],actions=[action('action01','tap','tap'),action('action02','double_tap','double'),action('action03','hold','hold')]),
            p('Double only',[text()],actions=[action('action01','double_tap','double')]),
            p('Tap only',[text()],actions=[action('action01','tap','tap')]),
            p('Bindings',[{'kind':'table','html':'<table><tr><td data-color="config">{{config}}</td></tr></table>','width':80,'height':20,'bindings':{'config':{'entity':'sensor.primary',ALT+'entity':'sensor.alternate','colors':{'alternate_state_a_b_c_text':'#FF0000'}}}}],actions=[action('action01','custom')]),
            {'category':'ethernet_ports','type':'rj45','record':{'port_name':'VLAN port','entities':{'pvid':'sensor.pvid','status':'sensor.status'}}},
            p('Port panel',[{'kind':'port','port_id':'epc_rj45_1'}]),
            p('Nested port panel',[],panels=[{'panel_id':'panel_custom_9'}]),
            {'category':'clusters','type':'swi','record':{'cluster_name':'Native switch','columns':1,'ports':{'R01C01':{'port_id':'epc_rj45_1'}},ALT+'border_color':'#FF0000'}},
            {'category':'clusters','type':'custom','record':{'cluster_name':'Custom switch','panels':[{'panel_id':'panel_custom_10'}]}},
            {'category':'clusters','type':'con','record':{'cluster_name':'Console limit','columns':1,'port_type':'rj45','show_port_numbers':False,'information_areas':[{'position':'below','type':'image','height':104,'source':'/local/example.png'}]}},
            {'category':'units','type':'equip','record':{'unit_name':'VLAN unit','vlans':[{'id':1,'name':'Default','color':'#CCCCCC'},{'id':42,'name':'Data','color':'#FF0000'}],'clusters':[{'cluster_id':'cid_swi_1'},{'cluster_id':'cid_custom_2','horizontal_offset':100}]}},
        ])
        s=ops.store.read();return {'views':{i:component_view(s,ops.schemas,i,lambda _:True) for cat,group in s['components'].items() if cat!='ethernet_ports' for i in group},'catalog':{cat:list(records.values())+list(generic_records(ops.schema,cat).values()) for cat,records in s['components'].items()},'revision':s['revision']}

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=setup_page(browser,fixture());errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
        checks=page.evaluate(r'''async()=>{
          const checks=[],check=(v,msg)=>{if(!v)throw Error(msg);checks.push(msg);},sleep=ms=>new Promise(r=>setTimeout(r,ms));
          const {PSTContext,contextFor,resolved}=await import(moduleUrl('pst-controls.js'));
          const mount=async(kind,id,options={})=>{const card=document.createElement('rackcardstudio-'+kind);card.setConfig({[kind+'_id']:id,...options});card.hass=mockHass;document.querySelector('#test').append(card);await waitFor(()=>card.shadowRoot.querySelector(kind==='panel'?'.panel-content':kind==='cluster'?'.outer':'.rcs-'+kind)||card.shadowRoot.querySelector('[role=alert]'));return card;};
          const notify=()=>{for(const cb of callbacks)cb({});};
          const text=card=>card.shadowRoot.querySelector('.component-text')?.textContent;
          const action={id:'action01',primary:'demo',secondary:'mode',states:['alert']};
          // F05: fresh authorized snapshot is required after deletion for both renderer types.
          const p=await mount('panel','panel_custom_1');const pView=fixture.views.panel_custom_1;
          delete fixture.views.panel_custom_1;notify();await waitFor(()=>p.shadowRoot.querySelector('[role=alert]'));
          contextFor(p).activate('test',action);await sleep(30);check(!p.shadowRoot.querySelector('.panel-content')&&!!p.shadowRoot.querySelector('[role=alert]'),'F05 Panel cannot resurrect after deletion');
          fixture.views.panel_custom_1=pView;notify();await waitFor(()=>text(p)==='Active');check(true,'F05 Panel recovers from a fresh authorized view');
          p.setConfig({panel_id:'panel_custom_2'});await waitFor(()=>text(p)==='Primary');check(contextFor(p).groups.size===0,'F08 new Panel identity resets owned PST context');
          p.setConfig({panel_id:'panel_custom_2'});await waitFor(()=>text(p)==='Primary');contextFor(p).activate('test',action);await waitFor(()=>text(p)==='Active');p.setConfig({panel_id:'panel_custom_2'});await waitFor(()=>text(p)==='Active');check(true,'F08 same-identity refresh preserves state');p.remove();
          const cl=await mount('cluster','cid_swi_1');const cView=fixture.views.cid_swi_1;delete fixture.views.cid_swi_1;notify();await waitFor(()=>cl.shadowRoot.querySelector('[role=alert]'));contextFor(cl).activate('test',action);await sleep(30);check(!cl.shadowRoot.querySelector('.outer')&&!!cl.shadowRoot.querySelector('[role=alert]'),'F05 Cluster cannot resurrect after deletion');fixture.views.cid_swi_1=cView;notify();await waitFor(()=>cl.shadowRoot.querySelector('.outer'));check(true,'F05 Cluster recovers from a fresh authorized view');cl.remove();
          // F06: hold both successful and failed CSS replies until a newer render is present.
          const originalFetch=window.fetch;let pending=[];window.fetch=(url,options)=>url==='/local/old.css'?new Promise((resolve,reject)=>pending.push({resolve,reject})):originalFetch(url,options);
          const css=await mount('panel','panel_custom_3');await waitFor(()=>pending.length>0);
          const view=fixture.views.panel_custom_3;view.panel.css_file='';view.panel.css='.component-text{color:blue}';view.panel.components[0].text='New';notify();await waitFor(()=>text(css)==='New'&&getComputedStyle(css.shadowRoot.querySelector('.component-text')).color==='rgb(0, 0, 255)');
          for(const [i,request] of pending.entries()){if(i%2)request.reject(Error('obsolete CSS failure'));else request.resolve(new Response('.component-text{color:red}'));}await sleep(70);check(text(css)==='New'&&getComputedStyle(css.shadowRoot.querySelector('.component-text')).color==='rgb(0, 0, 255)','F06 stale CSS successes and failures cannot affect newer Panel');css.remove();
          // Cluster uses the same guard, including invalidation by a newer registry view.
          pending=[];cView.cluster.css_file='/local/old.css';const styled=await mount('cluster','cid_swi_1');await waitFor(()=>pending.length>0);cView.cluster.css_file='';cView.cluster.css='.cluster{background-color:blue!important}';notify();await waitFor(()=>getComputedStyle(styled.shadowRoot.querySelector('.cluster')).backgroundColor==='rgb(0, 0, 255)');for(const request of pending)request.resolve(new Response('.cluster{background-color:red!important}'));await sleep(60);check(getComputedStyle(styled.shadowRoot.querySelector('.cluster')).backgroundColor==='rgb(0, 0, 255)','F06 stale Cluster CSS discarded');styled.remove();window.fetch=originalFetch;
          // F03/F04/F10: actual table binding names and literal state keys.
          mockHass.states['sensor.primary']={state:'42',attributes:{}};mockHass.states['sensor.alternate']={state:'alternate_state_a_b_c_text',attributes:{}};
          const binding=await mount('panel','panel_custom_8');const cell=()=>binding.shadowRoot.querySelector('td');await waitFor(()=>cell()?.textContent==='42');binding.dispatchEvent(new CustomEvent('rcs-action'));await waitFor(()=>cell()?.textContent==='alternate_state_a_b_c_text');check(cell().style.color==='rgb(255, 0, 0)','F03/F10 literal config binding and alternate-shaped state color render');
          const bv=fixture.views.panel_custom_8.panel.components[0].bindings.config;delete bv.entity;notify();await sleep(50);check(cell().textContent==='alternate_state_a_b_c_text','F04 permitted alternate remains visible when primary removed');binding.remove();
          const ctx=new PSTContext();ctx.activate('test',action);const literal={colors:{alternate_state_demo_mode_alert_text:'#FF0000',config:'#123456'},bindings:{config:{entity:'sensor.primary',alternate_state_demo_mode_alert_entity:'sensor.alternate'}}};const rr=resolved(literal,ctx);check(rr.colors.alternate_state_demo_mode_alert_text==='#FF0000'&&rr.bindings.config.entity==='sensor.alternate','F10 resolver distinguishes structural fields and literal maps');
          // F07: real port SVG colors, across a predefined cluster and two nested Panels.
          mockHass.states['sensor.pvid']={state:'42',attributes:{}};mockHass.states['sensor.status']={state:'connected',attributes:{}};
          const unit=await mount('unit','unit_equip_1');const clusters=()=>[...unit.shadowRoot.querySelectorAll('rackcardstudio-cluster')];const native=await waitFor(()=>clusters()[0]?.shadowRoot.querySelector('rj45-port-graphic'));
          const nested=await waitFor(()=>clusters()[1]?.shadowRoot.querySelector('rackcardstudio-panel')?.shadowRoot.querySelector('rackcardstudio-panel')?.shadowRoot.querySelector('rj45-port-graphic'));
          const bg=port=>port.svg.style.getPropertyValue('--ethernet-port-bg');await waitFor(()=>native.svg&&nested.svg);check(bg(native)==='#FF0000'&&bg(nested)==='#FF0000','F07 VLAN color inherited through nested Panels');mockHass.states['sensor.pvid']={state:'1',attributes:{}};unit.hass=mockHass;await waitFor(()=>bg(native)==='#CCCCCC'&&bg(nested)==='#CCCCCC');check(true,'F07 live VLAN update matches across both paths');unit.remove();
          // F13: indicator border is native, never a second rectangular outline.
          const circle=await mount('panel','panel_custom_4');const slot=()=>circle.shadowRoot.querySelector('.component-indicator');const svg=()=>slot().querySelector('span').shadowRoot.querySelector('svg');check(getComputedStyle(slot()).outlineStyle==='none'&&svg().style.getPropertyValue('--generic-status-border-color')==='#FF0000','F13 primary circle border uses only native zone');contextFor(circle).activate('test',action);await waitFor(()=>svg().style.getPropertyValue('--generic-status-border-color')==='#0000FF');check(getComputedStyle(slot()).outlineStyle==='none'&&svg().getBoundingClientRect().width===12,'F13 alternate border preserves native dimensions and has no slot outline');circle.remove();
          // F16: dashboard-only alignment cannot clip content.
          const con=await mount('cluster','cid_con_3');check(!!con.shadowRoot.querySelector('.outer'),'F16 exact-height Console renders without reserve');con.setConfig({cluster_id:'cid_con_3',reserve_number_rows:[1]});await waitFor(()=>con.shadowRoot.querySelector('[role=alert]'));check(!con.shadowRoot.querySelector('.outer'),'F16 overflowing reserved row is rejected rather than clipped');con.remove();
          // O01: click-pair arbitration is independent of platform dblclick timing.
          const gestures=await mount('panel','panel_custom_5');const click=card=>card.shadowRoot.querySelector('.panel-content').click();const root=()=>gestures.shadowRoot.querySelector('.panel-content');const g=contextFor(gestures);click(gestures);await sleep(100);check(g.serial===0,'O01 single tap waits for double interval');click(gestures);root().dispatchEvent(new MouseEvent('dblclick',{bubbles:true,composed:true}));await sleep(550);check(g.serial===1&&g.groups.has('double_mode')&&!g.groups.has('tap_mode'),'O01 recognized double executes only double action');click(gestures);await sleep(550);check(g.serial===2&&g.groups.has('tap_mode'),'O01 isolated tap executes after interval');click(gestures);root().dispatchEvent(new MouseEvent('dblclick',{bubbles:true,composed:true}));await sleep(550);check(g.serial===3,'O01 late native double event does not execute double action');root().dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,composed:true,button:0,clientX:1,clientY:1}));await sleep(600);root().dispatchEvent(new PointerEvent('pointerup',{bubbles:true,composed:true,button:0}));click(gestures);await sleep(550);check(g.serial===4&&g.groups.has('hold_mode'),'O01 recognized hold suppresses tap');gestures.remove();
          const double=await mount('panel','panel_custom_6'),d=contextFor(double);click(double);await sleep(550);check(d.serial===0,'O01 double-only single click is inert');click(double);click(double);await sleep(30);check(d.serial===1,'O01 double-only pair executes');double.remove();const tap=await mount('panel','panel_custom_7'),t=contextFor(tap);click(tap);check(t.serial===1,'O01 tap-only action executes immediately');tap.remove();
          return checks;
        }''')
        if errors:raise AssertionError(errors)
        for check in checks:print('PASS',check)
        print(f'{len(checks)} forensic browser tests passed');browser.close()

if __name__=='__main__':main()
