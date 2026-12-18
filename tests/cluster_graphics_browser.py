"""Real Chromium checks and documentation previews for new cluster graphics.

Run `python tests/cluster_graphics_browser.py --previews` to regenerate the
new gallery sheets and the passive connector preview.
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path
import yaml
from playwright.sync_api import sync_playwright
from browser_resources import ROOT, serve
sys.path.insert(0,str(ROOT))
from custom_components.rackcardstudio.registry.cluster_rules import cluster_dimensions
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.views import component_view


def fixture():
    with tempfile.TemporaryDirectory() as d:
        ops=RegistryOperations(RegistryStore(Path(d)/'registry.json'))
        result=ops.execute('import',**yaml.safe_load((ROOT/'examples/cluster-information-areas.yaml').read_text())['data'])
        state=ops.store.read()
        return [{'alias':r['alias'],'view':component_view(state,ops.schemas,r['id'],lambda _:True),
                 'size':cluster_dimensions(state['components']['clusters'][r['id']])}
                for r in result['results'] if r['id'].startswith('cid_')]


def check_cluster_graphics(browser, previews=False):
    page=browser.new_page(viewport={'width':850,'height':850},device_scale_factor=1,reduced_motion='reduce')
    errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
    page.route('https://ha.example/local/cluster-label-strip.svg',lambda route:route.fulfill(status=200,content_type='image/svg+xml',body=(ROOT/'examples/media/cluster-label-strip.svg').read_bytes()))
    serve(page,'<!doctype html><html><head><meta charset="utf-8"><base href="https://ha.example/"></head><body style="margin:0;font:14px Arial,sans-serif;color:#20252b;background:#fff"><main id="test"></main></body></html>')
    checks=page.evaluate(r'''async examples=>{
      await import(moduleUrl('ethernet-port.js'));await import(moduleUrl('ethernet-port-popup.js'));
      const module=await import(moduleUrl('ethernet-network-cluster.js'));window.clusterModule=module;
      const results=[],check=(value,label)=>{if(!value)throw Error(label);results.push(label);};
      const size=e=>[e.getBoundingClientRect().width,e.getBoundingClientRect().height].join('x');
      const wait=async fn=>{for(let i=0;i<300;i++){if(fn())return;await new Promise(r=>setTimeout(r,10));}throw Error('Timed out');};
      window.demoHass={states:{},user:{is_admin:false},language:'en'};
      const m=document.querySelector('#test');m.style.cssText='padding:20px;width:810px;box-sizing:border-box';
      window.makeTitle=title=>{m.replaceChildren();const h=document.createElement('h1');h.textContent=title;h.style.cssText='font-size:23px;margin:0 0 16px';m.append(h);return m;};
      window.makeGroup=(parent,title)=>{const s=document.createElement('section');s.style.cssText='padding:14px;margin:0 0 10px;background:#f0f2f4;border-radius:6px';const h=document.createElement('h2');h.textContent=title;h.style.cssText='font-size:15px;margin:0 0 10px';s.append(h);parent.append(s);return s;};
      window.mountDemo=(parent,view)=>{const card=document.createElement('rackcardstudio-cluster');card.setConfig({cluster_id:view.cluster.cluster_id});card.hass=demoHass;parent.append(card);card.snapshot=view;card.renderSnapshot(view);return card;};
      makeTitle('Cluster information areas');window.demoCards={};
      const labels={above:'Above · numbers, live link indicators and row direction',below:'Below · SFP with circular indicators',between:'Between · port numbers and direction',image:'Above · local image strip',passive:'Patch panel · status-free RJ45',mixed:'Console · mixed connector heights'};
      for(const entry of examples){const section=makeGroup(m,labels[entry.alias]);const card=mountDemo(section,entry.view);demoCards[entry.alias]=card;
        const outer=card.shadowRoot.querySelector('.outer');check(size(outer)===entry.size.join('x'),entry.alias+' renderer dimensions match Python registry');
        check(JSON.stringify(module.clusterDimensions(entry.view.cluster))===JSON.stringify({width:entry.size[0],height:entry.size[1]}),entry.alias+' JavaScript geometry matches Python');}
      const a=demoCards.above.shadowRoot;const info=a.querySelector('.information-area');
      check(info.textContent.includes('12345678')&&info.querySelectorAll('svg').length===8&&info.textContent.includes('▲▼'),'External table aligns each physical port with its number, indicator and arrow');
      const ports=[...a.querySelectorAll('rj45-port-graphic')];check(ports.length===8&&ports.every(p=>size(p)==='52x42'&&size(p.shadowRoot.querySelector('button'))==='52x42'&&size(p.svg)==='52x42'),'Status-free RJ45 artwork and hit targets are exactly 52x42');
      check(ports.every(p=>!p.svg.querySelector('#ethernet-link-status')&&!p.svg.querySelector('#ethernet-alternate-status')&&!p.svg.querySelector('#ethernet-trunk-status')),'Status-free graphics omit all three integrated status zones');
      const external=ports[0].externalIndicators[0].svg;check(external.style.getPropertyValue('--ethernet-link-status')==='#00CC66','External indicator consumes assigned port definition color');
      check([...demoCards.below.shadowRoot.querySelectorAll('sfp-port-graphic')].every(p=>size(p)==='62x44'),'Status-free SFP artwork is exactly 62x44');
      check([...demoCards.passive.shadowRoot.querySelectorAll('.port-stack svg')].every(p=>size(p)==='52x42'),'Passive patch panel uses new 52x42 artwork');
      const consoleSvg=[...demoCards.mixed.shadowRoot.querySelectorAll('.port-stack svg')];check(consoleSvg.map(size).join(',')==='62x44,32x11,52x42,62x44','Mixed console uses actual connector heights');
      const image=demoCards.image.shadowRoot.querySelector('img');await image.decode();check(size(image)==='208x16','Image area decodes at allocated geometry');
      // Exercise real color changes and reduced-motion behavior on the external indicator.
      const updated=structuredClone(examples.find(e=>e.alias==='above').view);updated.definitions.find(d=>d.port_id===updated.cluster.ports.R01C01.port_id).zone_overrides['link-status']={color:'#123456',percentage:80,background:'#999999'};
      updated.definitions.find(d=>d.port_id===updated.cluster.ports.R01C01.port_id).entities={status:'sensor.demo_status'};
      const temp=document.createElement('div');m.append(temp);const animated=mountDemo(temp,updated);const ap=animated.shadowRoot.querySelector('rj45-port-graphic'),ext=ap.externalIndicators[0].svg;
      check(ext.style.getPropertyValue('--ethernet-link-status')==='#123456','External indicator honors custom color under reduced motion');
      check(ap.config.graphic_style==='status_free'&&ap.config.popup!==null,'Active status-free port retains definition and popup');
      animated.remove();temp.remove();
      window.demoExamples=examples;return results;
    }''',fixture())
    if previews:
        page.locator('#test').screenshot(path=str(ROOT/'examples/media/cluster-information-areas.png'))
    page.emulate_media(reduced_motion='no-preference')
    checks.extend(page.evaluate(r'''async()=>{
      const m=document.querySelector('#test');const updated=structuredClone(demoExamples[0].view);updated.definitions.find(d=>d.port_id===updated.cluster.ports.R01C01.port_id).zone_overrides['link-status']={color:'#00CC66',background:'#999999',percentage:100};
      const card=mountDemo(m,updated),p=card.shadowRoot.querySelector('rj45-port-graphic'),svg=p.externalIndicators[0].svg;
      const initial=svg.style.getPropertyValue('--ethernet-link-status');let changed=false;for(let i=0;i<80;i++){await new Promise(r=>setTimeout(r,20));if(svg.style.getPropertyValue('--ethernet-link-status')!==initial){changed=true;break;}}
      if(!changed)throw Error('External indicator did not blink');card.remove();const stopped=svg.style.getPropertyValue('--ethernet-link-status');await new Promise(r=>setTimeout(r,550));if(svg.style.getPropertyValue('--ethernet-link-status')!==stopped)throw Error('Detached indicator continued blinking');return ['External indicator blinks with real renderer timing','Detached indicator animation stops'];
    }'''))
    if previews:
        page.emulate_media(reduced_motion='reduce')
        page.evaluate(r'''()=>{const m=makeTitle('Ethernet port graphics');for(const medium of ['rj45','sfp']){const s=makeGroup(m,medium.toUpperCase());const line=document.createElement('div');line.style.cssText='display:flex;gap:28px;align-items:flex-end';s.append(line);for(const style of ['integrated','status_free'])for(const orientation of ['above','below']){const d=document.createElement('div');d.style.cssText='display:flex;flex-direction:column;align-items:center;gap:8px;min-width:145px';const p=document.createElement(medium+'-port-graphic');p.setConfig({port:1,registry_mode:true,entities:{},orientation,graphic_style:style,default_colors:{'jack-outline':'#666666'},popup:null});p.hass=demoHass;d.append(p);const label=document.createElement('span');label.textContent=(style==='integrated'?'Integrated':'Status-free')+' · '+orientation;d.append(label);const dims=document.createElement('small');dims.textContent=(medium==='rj45'?52:62)+' × '+(medium==='rj45'?(style==='integrated'?52:42):(style==='integrated'?54:44))+' px';d.append(dims);line.append(d);}}}''')
        page.locator('#test').screenshot(path=str(ROOT/'examples/media/ethernet-status-free.png'))
        page.evaluate(r'''()=>{const m=makeTitle('Generic status indicators');const variants=[['Rectangle','rectangle',''],['Circle','circle',''],['Circle · 1 px border','circle','-border-1px'],['Circle · 2 px border','circle','-border-2px']];for(const [label,kind,suffix] of variants){const s=makeGroup(m,label);const line=document.createElement('div');line.style.cssText='display:grid;grid-template-columns:repeat(4,1fr);gap:8px';s.append(line);for(const size of (kind==='rectangle'?['xxs','xs','small','standard','large','xlarge']:['small','standard','large','xlarge'])){const col=document.createElement('div');col.style.cssText='display:flex;flex-direction:column;align-items:center;gap:8px';const row=document.createElement('div');row.style.cssText='display:flex;align-items:center;gap:8px;height:26px';for(const color of ['#999999','#00CC66','#FF9900']){const node=document.createElement('span');node.innerHTML=RackCardStudioIcons.svg(`rackcardstudio:generic-status-${kind}-${size}${suffix}`);node.style.setProperty('--generic-status-color',color);node.style.setProperty('--generic-status-border-color','#444444');row.append(node);}col.append(row);const text=document.createElement('span');text.textContent=size==='xlarge'?'Extra large':size[0].toUpperCase()+size.slice(1);col.append(text);line.append(col);}}}''')
        page.locator('#test').screenshot(path=str(ROOT/'examples/media/generic-status-indicators.png'))
        page.evaluate(r'''()=>{const m=makeTitle('Passive connector graphics');for(const custom of [false,true]){const s=makeGroup(m,custom?'Custom outline and background':'Default colors');const grid=document.createElement('div');grid.style.cssText='display:grid;grid-template-columns:repeat(4,1fr);gap:8px';s.append(grid);for(const kind of ['rj45','sfp','db9','db9-with-screws','usb-a','usb-mini-b','usb-micro-b','usb-c']){const col=document.createElement('div');col.style.cssText='display:flex;flex-direction:column;align-items:center;gap:8px';const title=document.createElement('small');title.textContent=kind.toUpperCase();col.append(title);for(const orientation of ['above','below'])col.append(clusterModule.passiveGraphic(kind,orientation,custom?{outline:'#336699',bg:'#DAE9F8'}:{outline:'#666666',bg:'#FFFFFF'}));grid.append(col);}}}''')
        page.locator('#test').screenshot(path=str(ROOT/'examples/media/passive-connectors.png'))
        with tempfile.TemporaryDirectory() as d:
            ops=RegistryOperations(RegistryStore(Path(d)/'registry.json'))
            ops.execute('import',**yaml.safe_load((ROOT/'examples/panel-registry.yaml').read_text())['data'])
            panels=list(ops.store.read()['components']['panels'].values())
        page.route('https://ha.example/rackcardstudio/assets/rackcardstudio-example.gif',lambda route:route.fulfill(status=200,content_type='image/gif',body=(ROOT/'custom_components/rackcardstudio/frontend/rackcardstudio-example.gif').read_bytes()))
        page.evaluate(r'''async panels=>{
          await import(moduleUrl('rackcardstudio-panel.js'));const m=makeTitle('Panel Card examples');const section=makeGroup(m,'Table, embedded Home Assistant card and media');const line=document.createElement('div');line.style.cssText='display:flex;gap:12px;align-items:flex-start;flex-wrap:wrap';section.append(line);
          // The HA card helper is simulated; the actual Panel renderer owns its allocated rectangle.
          window.loadCardHelpers=async()=>({createCardElement:config=>{const card=document.createElement('div');card.style.cssText='box-sizing:border-box;height:148px;background:#fff;border:1px solid #ccc;border-radius:8px;color:#222;padding:12px';const title=document.createElement('strong');title.textContent='Equipment information';const body=document.createElement('p');body.textContent='Native Home Assistant card (simulated).';card.append(title,body);return card;}});
          for(const panel of panels){const col=document.createElement('div');const label=document.createElement('h3');label.textContent=panel.panel_type==='table'?'Table':panel.panel_type==='card'?'Embedded HA card':'Media';label.style.cssText='font-size:13px;margin:0 0 8px';col.append(label);const card=document.createElement('rackcardstudio-panel');card.style.width=panel.layout_width+'px';card.setConfig({panel_id:panel.panel_id});card.hass={...demoHass,states:{'sun.sun':{state:'above_horizon',attributes:{}}}};col.append(card);line.append(col);await card.renderPanel(panel);for(const image of card.shadowRoot.querySelectorAll('img'))await image.decode();}
        }''',panels)
        page.locator('#test').screenshot(path=str(ROOT/'examples/media/panel-examples.png'))
    if errors:raise AssertionError(errors)
    page.close()
    for check in checks:print('PASS',check)
    print(f'{len(checks)} Cluster graphics browser tests passed')
    return len(checks)


def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        check_cluster_graphics(browser,'--previews' in sys.argv)
        browser.close()


if __name__=='__main__':main()
