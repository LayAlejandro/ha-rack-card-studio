"""Real Chromium tests for Unit/Rack ES modules with a simulated HA connection.

Run from the repository root: python tests/unit_rack_browser.py
Optional: CHROMIUM_PATH=/path/to/chromium
"""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.parse import urlsplit
import yaml
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.views import component_view
from custom_components.rackcardstudio.registry.catalog import generic_records


def build_fixture(extra=True):
    with tempfile.TemporaryDirectory() as tmp:
        ops=RegistryOperations(RegistryStore(Path(tmp)/'registry.json'))
        example=yaml.safe_load((ROOT/'examples/unit-rack-registry.yaml').read_text())
        ops.execute('import',**example['data'])
        if extra:
            # Exercise explicit black versus transparent and a live embedded table.
            ops.execute('update',request_id='browser-fixture-colors',items=[
                {'id':'cid_swi_1','record':{'background_color':'transparent'}},
                {'id':'cid_custom_5','record':{'background_color':'transparent'}},
                {'id':'panel_table_1','record':{'background_color':'transparent','components':[{'width':168,'height':148,'html':'<table><tr><td>{{temp}}</td></tr></table>','bindings':{'temp':{'entity':'sensor.example_temperature'}}}]}},
                {'id':'rack_bottom_1','record':{'bg_color':'#ADB9C1'}}])
        state=ops.store.read()
        views={}
        for cat in ('clusters','panels','units','racks'):
            for identifier in state['components'][cat]:
                views[identifier]=component_view(state,ops.schemas,identifier,lambda _:True)
        return {'views':views,'catalog':{cat:list(records.values())+list(generic_records(ops.schema,cat).values()) for cat,records in state['components'].items()},'revision':state['revision']}


def setup_page(browser,fixture,viewport=None):
    page=browser.new_page(viewport=viewport or {'width':900,'height':900}, device_scale_factor=1)
    from browser_resources import serve
    serve(page,'<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;font:14px Arial,sans-serif}rackcardstudio-unit,rackcardstudio-rack{display:block}</style></head><body><main id="test"></main></body></html>')
    page.evaluate('''async fixture=>{
        window.fixture=fixture;window.callbacks=new Set();window.requests=[];
        const connection={subscribeMessage:async callback=>{window.callbacks.add(callback);return ()=>window.callbacks.delete(callback);}};
        window.mockHass={connection,user:{is_admin:false},states:{'sensor.example_temperature':{state:'42',attributes:{}}},callWS:async m=>{
            window.requests.push(m);
            if(m.type==='rackcardstudio/view'){
                if(!fixture.views[m.component_id])throw Error('Unknown component');
                return structuredClone(fixture.views[m.component_id]);
            }
            const data=m.service_data,results=(fixture.catalog[data.category]||[]).filter(r=>!data.id||Object.values(r).includes(data.id)).filter(r=>!data.type||[r.port_type,r.cluster_type,r.panel_type,r.unit_type,r.rack_type].includes(data.type));
            return {response:{revision:fixture.revision,components:{[data.category]:results}}};
        }};
        window.unitModule=await import(moduleUrl('rackcardstudio-unit.js'));
        window.rackModule=await import(moduleUrl('rackcardstudio-rack.js'));
        window.waitFor=async fn=>{for(let i=0;i<400;i++){const value=fn();if(value)return value;await new Promise(r=>setTimeout(r,10));}throw Error('Timeout');};
        window.mountCard=async (kind,id)=>{const card=document.createElement('rackcardstudio-'+kind);card.setConfig({[kind+'_id']:id});card.hass=window.mockHass;document.querySelector('#test').append(card);await waitFor(()=>card.shadowRoot.querySelector('.rcs-'+kind));return card;};
    }''',fixture)
    return page


def main():
    with sync_playwright() as pw:
        exe=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser')
        browser=pw.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=setup_page(browser,build_fixture())
        errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        checks=page.evaluate(r'''async()=>{
            const results=[];const check=(value,label)=>{if(!value)throw Error(label);results.push(label);};
            const size=e=>[e.getBoundingClientRect().width,e.getBoundingClientRect().height].join('x');
            const style=(e,prop)=>getComputedStyle(e)[prop];
            const decoded=e=>decodeURIComponent(e.src.split(',').slice(1).join(','));
            const fixtureRack=fixture.views.rack_bottom_1.rack;
            const rackCard=await mountCard('rack','rack_bottom_1');const root=rackCard.shadowRoot.querySelector('.rcs-rack');
            const opening=root.querySelector('.rcs-rack-opening');
            check(size(root)==='1824x1200'&&size(opening)==='1824x1008','Rack default total and opening geometry');
            check(root.querySelectorAll('.rcs-rack-post').length===12&&root.querySelectorAll('.rcs-top-frame').length===0&&size(root.querySelector('.rcs-bottom-frame'))==='1824x192','Posts only in actual U positions; 2-inch bottom');
            check(rackCard.viewport.scrollWidth===1824&&rackCard.viewport.clientWidth===900,'Fixed width uses viewport scrollbar');
            check(style(root.querySelector('.rcs-bottom-frame'),'backgroundColor')==='rgb(112, 117, 122)'&&decoded(root.querySelector('.rcs-rack-post')).includes('#70757A'),'One frame color controls frame and post SVG');
            check(style(opening,'backgroundColor')==='rgb(173, 185, 193)'&&decoded(root.querySelector('.rcs-rack-post')).includes('#ADB9C1'),'One Rack BG controls empty area and post holes');
            const eq=root.querySelector('[data-unit-type=equip]');const body=eq.querySelector('.rcs-unit-body');
            check(size(body)==='1632x168'&&size(eq.querySelector('.rcs-unit-content'))==='1622x158','Equipment body and exact 5 px perimeter');
            const ears=[...eq.querySelectorAll('.rcs-ear')];check(ears.length===2&&size(ears[0])==='84x168'&&ears[0].style.left==='12px'&&ears[1].style.left==='1728px','Ear alignment over original post geometry');
            const screws=[...eq.querySelectorAll('.rcs-screw')];check(screws.length===4&&screws.map(x=>x.dataset.pair).join(',')==='1,1,3,3'&&screws[0].style.left==='52px'&&screws[1].style.left==='1736px'&&screws[0].style.top==='6px'&&size(screws[0])==='36x36','Enabled pairs only, exact native screw centers');
            check(decoded(screws[0]).includes('#BFC5CA')&&decoded(ears[0]).includes('#ADB9C1')&&decoded(ears[0]).includes('#000000'),'Rack steel and BG override, Unit ear metal retained');
            const cluster=eq.querySelectorAll('rackcardstudio-cluster')[1],second=eq.querySelectorAll('rackcardstudio-cluster')[2];
            await waitFor(()=>cluster.shadowRoot.querySelector('.cluster')&&second.shadowRoot.querySelector('.cluster'));
            check(style(cluster.shadowRoot.querySelector('.cluster'),'backgroundColor')==='rgb(173, 185, 193)'&&style(second.shadowRoot.querySelector('.cluster'),'backgroundColor')==='rgb(0, 0, 0)','Rack BG replaces transparent cluster only');
            check(style(second.shadowRoot.querySelector('.label'),'color')==='rgb(255, 255, 255)'&&size(second.shadowRoot.querySelector('.outer'))==='426x158','Black cluster label contrast and geometry');
            const panel=await waitFor(()=>eq.querySelector('rackcardstudio-cluster').shadowRoot.querySelector('rackcardstudio-panel'));const table=await waitFor(()=>panel.shadowRoot.querySelector('td'));
            check(table.textContent==='42'&&style(panel.viewport.firstChild,'backgroundColor')==='rgb(173, 185, 193)','Nested panel inherits Rack BG and renders live binding');
            const hass={...mockHass,states:{'sensor.example_temperature':{state:'57',attributes:{}}}};rackCard.hass=hass;
            check(table.textContent==='57'&&panel.shadowRoot.querySelector('td')===table,'Nested hass state propagates without rebuilding table');
            const shelf=root.querySelector('[data-unit-type=shelf]');check(size(shelf.querySelector('.rcs-unit-content'))==='1632x160'&&size(shelf.querySelector('.rcs-shelf-bottom'))==='1800x8','Shelf thickness measured from full bottom; no perimeter');
            check(style(shelf.querySelector('.rcs-unit-body'),'backgroundColor')==='rgb(173, 185, 193)','Shelf exposed background inherits Rack BG');
            const vent=root.querySelector('[data-unit-type=blank] .rcs-unit-body');check(size(vent)==='1632x336'&&vent.style.backgroundSize==='96px 168px'&&vent.style.backgroundRepeat==='repeat'&&decodeURIComponent(vent.style.backgroundImage).includes('#ADB9C1'),'2U vent repeats actual 1U tile with Rack BG holes');
            check(size(root.querySelector('.rcs-cable-face'))==='1632x168'&&decoded(root.querySelector('.rcs-cable-face')).includes('brushOpening1'),'Cable face uses supplied full-height SVG');
            check([...root.querySelectorAll('.rcs-u-number[data-side=left]')].map(x=>x.textContent).join(',')==='1,2,3,4,5,6','Top-to-bottom U numbering');
            const stand=await mountCard('unit','unit_equip_1');const sr=stand.shadowRoot.querySelector('.rcs-unit');
            check(size(sr)==='1800x168'&&sr.querySelectorAll('.rcs-ear').length===2&&!sr.querySelector('.rcs-screw'),'Standalone Unit with ears but no screws or posts');
            check(decoded(sr.querySelector('.rcs-ear')).includes('#E7E8E3')&&style(sr,'backgroundColor')==='rgb(231, 232, 227)','Standalone Unit uses its own opaque BG');
            await waitFor(()=>sr.querySelectorAll('rackcardstudio-cluster')[1].shadowRoot.querySelector('.cluster'));
            check(style(sr.querySelectorAll('rackcardstudio-cluster')[1].shadowRoot.querySelector('.cluster'),'backgroundColor')==='rgba(0, 0, 0, 0)','Standalone cluster transparency remains available');
            const u={...fixture.views.unit_equip_1.unit,rack_ears:'none',screw_pairs:[],clusters:[],panels:[]};
            const noEars=unitModule.renderUnit(u).root;check(noEars.style.width==='1632px'&&!noEars.querySelector('.rcs-ear')&&!noEars.querySelector('.rcs-screw'),'No-ear option');
            for(const [label,el] of [['Mounted',eq],['Standalone',sr]]){
                const frame=el.querySelector('.rcs-unit-face');
                check(frame.style.left==='0px'&&frame.style.width==='1632px'&&frame.style.borderLeftWidth==='0px'&&frame.style.borderRightWidth==='0px'&&frame.style.borderRadius==='0px',`${label} equipment face joins visible ears with no side gap`);
                check(el.querySelector('.rcs-unit-content').style.left==='5px'&&size(el.querySelector('.rcs-unit-content'))==='1622x158',`${label} child origin and usable dimensions unchanged`);
            }
            const invisible={...u,rack_ears:'invisible'};
            for(const rack of [null,fixtureRack]){
                const drawing=unitModule.renderUnit(invisible,{rack}).root;
                const frame=drawing.querySelector('.rcs-unit-face');
                check(drawing.style.width===(rack?'1824px':'1632px')&&!drawing.querySelector('.rcs-ear,.rcs-screw')&&drawing.querySelector('.rcs-unit-body').style.left===(rack?'96px':'0px'),'Invisible ears retain body geometry without mounting graphics');
                check(frame.style.left===`${u.padding_outside}px`&&frame.style.borderLeftWidth===`${u.border_width}px`&&frame.style.borderRightWidth===`${u.border_width}px`,'Invisible ears preserve side borders');
            }
            const rackInvisible=rackModule.renderRack({...fixtureRack,units:[{unit_id:invisible.unit_id,start_u:1}],frame_color:'#FFFFFF'},[invisible],mockHass).root;
            check(rackInvisible.querySelectorAll('.rcs-rack-post').length===12&&!rackInvisible.querySelector('.rcs-ear,.rcs-screw')&&rackInvisible.querySelector('.rcs-u-number').style.color==='rgb(0, 0, 0)','Invisible ears expose rack posts and number contrast uses frame color');
            const solid=unitModule.renderUnit({...fixture.views.unit_blank_5.unit,ridge_thickness:4,bg_color:'#123456'}).root;
            const ridges=solid.querySelectorAll('.rcs-blank-ridge');check(ridges.length===2&&ridges[0].style.height==='4px'&&ridges[1].style.top==='164px'&&ridges[0].style.backgroundColor==='rgb(18, 52, 86)','Solid blank symmetric ridges use Unit BG');
            const types={open:1008,bottom:1200,both:1296,wall:1200,wheels:1296,feet:1296};
            for(const [type,h] of Object.entries(types)){
                const r={...fixtureRack,rack_type:type,units:[]};const drawing=rackModule.renderRack(r,[]).root;check(drawing.style.height===`${h}px`&&drawing.querySelectorAll('.rcs-rack-post').length===12,`${type} frame height and posts`);
                if(type==='wall')check(drawing.querySelectorAll('.rcs-wall-bolt').length===8&&decoded(drawing.querySelector('.rcs-wall-bolt')).includes('Hex head + washer'),'Wall bolts are four per horizontal frame, default washer');
                if(type==='wheels'||type==='feet')check(drawing.querySelectorAll('.rcs-support').length===2&&drawing.querySelector('.rcs-support').style.height==='96px'&&decoded(drawing.querySelector('.rcs-support')).includes('#BFC5CA'),`${type} supports use common steel at native size`);
            }
            const bottom={...fixtureRack,numbering_direction:'bottom_to_top'};const reversed=rackModule.renderRack(bottom,fixture.views.rack_bottom_1.units,mockHass).root;
            check(reversed.querySelector('[data-unit-type=equip]').style.top==='840px'&&[...reversed.querySelectorAll('.rcs-u-number[data-side=left]')].map(x=>x.textContent).join(',')==='6,5,4,3,2,1','Bottom-to-top slot mapping');
            const allImages=[...root.querySelectorAll('img'),...sr.querySelectorAll('img')];await Promise.all(allImages.map(img=>img.decode()));check(allImages.every(img=>img.naturalWidth>0),'All assembled SVG source images decode');
            const snapshotRoot=rackCard.shadowRoot.querySelector('.rcs-rack');for(const cb of callbacks)cb();await new Promise(r=>setTimeout(r,100));check(rackCard.shadowRoot.querySelector('.rcs-rack')===snapshotRoot,'Unchanged registry notifications do not rebuild Rack');
            stand.remove();rackCard.remove();await waitFor(()=>callbacks.size===0);check(callbacks.size===0,'Shared subscription released after nested components disconnect');
            const base={unit_name:'Test',rack_ears:'auto',bg_color:'#123456',face_color:'#334455',screw_pairs:[true,true]};
            for(const [kind,styles,sizes] of [['kvm',[null],[1]],['drawer',[null],[1,2,3,4]],['cable',['dring_4','dring_4_solid','dring_5','dring_5_solid'],[1,2]]]){
              for(const style of styles)for(const u of sizes){
                const unit={...base,unit_type:kind,unit_id:`unit_${kind}_1`,unit_size:u,screw_pairs:Array(2*u).fill(true),cable_manager_style:style,handle_color:'#963B40',eject_color:'#5B5D61',lock_color:'#AEB8C2',strap_color:'#262A2E'};
                document.createElement('rackcardstudio-unit').setConfig({unit_id:unit.unit_id});
                for(const rack of [null,{...fixtureRack,bg_color:'#ABCDEF'}]){
                  const el=unitModule.renderUnit(unit,{rack}).root;document.querySelector('#test').append(el);
                  const face=el.querySelector(`.rcs-${kind}-face`);const ears=[...el.querySelectorAll('.rcs-ear')];
                  await Promise.all([...el.querySelectorAll('img')].map(img=>img.decode()));
                  check(size(face)===`1632x${168*u}`&&face.naturalWidth===1632&&face.naturalHeight===168*u&&decoded(face).includes('#334455')&&ears.length===2&&ears.every(e=>decoded(e).includes('#334455')&&decoded(e).includes(rack?'#ABCDEF':'#123456'))&&el.querySelectorAll('.rcs-screw').length===(rack?4*u:0),`${kind} ${style??''} ${u}U ${rack?'mounted':'standalone'} geometry and inheritance`);
                  if(kind==='cable'&&!style.endsWith('solid'))check(decoded(face).includes(rack?'#ABCDEF':'#123456'),'D-Ring perforation color');
                  el.remove();
                }
              }
            }
            return results;
        }''')
        if errors:raise AssertionError(errors)
        for result in checks:print('PASS',result)
        print(f'{len(checks)} Unit/Rack browser DOM tests passed')
        from cluster_graphics_browser import check_cluster_graphics
        check_cluster_graphics(browser)
        browser.close()


if __name__=='__main__':main()
