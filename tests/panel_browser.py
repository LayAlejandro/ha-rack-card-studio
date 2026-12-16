"""Optional Chromium DOM tests for Panel Card (Playwright + Chromium).
Run: python tests/panel_browser.py
HA's card helper and registry WebSocket are mocked; layout uses the real browser.
"""
import os, re, shutil, base64, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
from browser_resources import serve


def main():
    with sync_playwright() as playwright:
        executable = os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser')
        browser = playwright.chromium.launch(executable_path=executable, headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        page = browser.new_page(viewport={'width': 900, 'height': 900})
        serve(page,'<html><head><base href="https://ha.example/"></head><body style="margin:0;font-family:Arial"><div id="test"></div></body></html>')
        # One-pixel GIF and optional tiny locally generated video fixtures.
        gif=base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7')
        page.route('https://ha.example/local/test.gif', lambda route: route.fulfill(status=200,content_type='image/gif',body=gif))
        for name,w,h,color in [('primary',20,10,'red'),('matching',20,10,'green'),('wide',21,10,'blue'),('tall',20,11,'blue')]:
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="100%" height="100%" fill="{color}"/></svg>'
            page.route(f'https://ha.example/local/{name}.svg',lambda route,request,svg=svg:route.fulfill(status=200,content_type='image/svg+xml',body=svg))
        page.route('https://ha.example/local/missing.svg',lambda route:route.fulfill(status=404,body='Missing'))
        with tempfile.TemporaryDirectory() as tmp:
            if shutil.which('ffmpeg'):
                for ext,codec,mime in [('mp4','libx264','video/mp4'),('webm','libvpx','video/webm')]:
                    fixture=Path(tmp)/f'test.{ext}'
                    args=['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=blue:s=16x16:r=10:d=1','-an','-c:v',codec,'-pix_fmt','yuv420p']
                    if ext=='mp4':args+=['-movflags','+faststart']
                    subprocess.run(args+[str(fixture)],check=True,capture_output=True)
                    body=fixture.read_bytes()
                    page.route(f'https://ha.example/local/test.{ext}',lambda route,request,body=body,mime=mime:route.fulfill(status=200,content_type=mime,body=body))
                page.evaluate('window.videoFixtures=true')
        page.evaluate("async()=>{Object.assign(window,await import(moduleUrl('rackcardstudio-panel.js')));}")
        result = page.evaluate(r'''async () => {
          const results=[];
          const check=(condition,label)=>{if(!condition)throw Error(label);results.push(label);};
          const wait=async fn=>{for(let i=0;i<500;i++){if(fn())return;await new Promise(r=>setTimeout(r,10));}throw Error('Timed out waiting for render');};
          const b={panel_id:'panel_table_1',panel_type:'table',panel_name:'Status example',layout_width:170,layout_height:100,background_color:'transparent'};
          const binding={entity:'sensor.test:temp',colors:{'42':'#00CC66'},fallback_color:'#999999'};
          const html='<table style="width:100%;font-size:12px"><tr><th colspan="2" style="color:blue">Status</th></tr><tr><td>Temp</td><td data-color="temp">{{temp}}</td></tr><tr><td><span onclick="window.bad=1" style="position:fixed;color:red">{{unsafe}}</span></td><td><img src="x" onerror="window.bad=1"><script>window.bad=1</script><svg onload="window.bad=1"></svg><ha-icon icon="mdi:server"></ha-icon><rcs-icon icon="rackcardstudio:connector-usb-c"></rcs-icon></td></tr></table>';
          const p={...b,components:[{x:0,y:0,width:170,height:100,html,css:'td { font-weight: bold; } td { position: fixed; } @media all { td { color: green; } }',bindings:{temp:binding,unsafe:{entity:'sensor.unsafe',colors:{},fallback_color:'#999999'}}}]};
          const cardConfig={type:'button',entity:'light.test',tap_action:{action:'toggle'}};
          const cardPanel={...b,panel_id:'panel_card_2',panel_type:'card',layout_width:230,layout_height:148,components:[{x:0,y:0,width:230,height:148,config:cardConfig}]};
          const mediaPanel={...b,panel_id:'panel_media_3',panel_type:'media',layout_height:148,components:[{x:0,y:0,width:85,height:148,source:'/local/test.gif',media_type:'image',fit:'cover',horizontal_alignment:'left',vertical_alignment:'bottom',alt:'Test image'},{x:85,y:0,width:85,height:148,source:'/local/test.mp4',media_type:'video',fit:'stretch',horizontal_alignment:'center',vertical_alignment:'center',alt:'Test video',autoplay:true,loop:true,muted:true,controls:false}]};
          let registry={panel_table_1:p,panel_card_2:cardPanel,panel_media_3:mediaPanel};let callbacks=new Set(),queries=[];
          const connection={subscribeMessage:async callback=>{callbacks.add(callback);return ()=>callbacks.delete(callback);}};
          const hass={connection,states:{'sensor.test':{state:'ok',attributes:{temp:42}},'sensor.unsafe':{state:'<img src=x onerror=window.bad=1>',attributes:{}}},callWS:async m=>{queries.push(m);if(!registry[m.component_id])throw Error('Not found');return {revision:1,panel:structuredClone(registry[m.component_id])};}};
          const mount=async id=>{const el=document.createElement('rackcardstudio-panel');el.setConfig({panel_id:id});el.hass=hass;document.getElementById('test').append(el);await wait(()=>el.shadowRoot.querySelector('.panel-content'));return el;};
          const table=await mount('panel_table_1');const root=table.shadowRoot;await wait(()=>root.querySelector('table'));
          const outer=root.querySelector('.panel-content'),content=outer;
          check(outer.getBoundingClientRect().width===170&&outer.getBoundingClientRect().height===100,'content-derived panel total dimensions');
          check(content.getBoundingClientRect().width===170&&content.getBoundingClientRect().height===100,'exact usable dimensions');
          check(root.querySelector('td[data-color]')===null&&root.querySelectorAll('td')[1].textContent==='42','entity attribute text');
          check(root.querySelectorAll('td')[1].style.color==='rgb(0, 204, 102)','conditional color');
          check(root.querySelector('th').colSpan===2&&root.querySelector('th').style.color==='blue','merged cells and inline CSS');
          check(getComputedStyle(root.querySelector('td')).fontWeight==='700'&&getComputedStyle(root.querySelector('td')).position==='static','scoped CSS and restricted declarations');
          check(root.querySelector('ha-icon')?.getAttribute('icon')==='mdi:server'&&!!root.querySelector('svg'),'MDI and bundled icon');
          check(!root.querySelector('img')&&!root.querySelector('script')&&!root.querySelector('[onclick]')&&!window.bad,'unsafe tags and handlers stripped');
          check(root.querySelector('td span').style.position===''&&root.querySelector('td span').textContent.includes('<img'),'position stripped, entity strings remain text');
          const oldTable=root.querySelector('table');table.hass={...hass,states:{...hass.states,'sensor.test':{state:'ok',attributes:{temp:43}}}};
          check(root.querySelectorAll('td')[1].textContent==='43'&&root.querySelectorAll('td')[1].style.color==='rgb(153, 153, 153)'&&root.querySelector('table')===oldTable,'live update without rebuilding DOM');
          registry.panel_table_1={...p,layout_height:316};for(const cb of callbacks)cb();await wait(()=>table.panel?.layout_height===316);
          const resized=root.firstElementChild.firstElementChild;check(resized.getBoundingClientRect().height===316,'content-derived Panel resize');
          registry.panel_table_1={...registry.panel_table_1,components:[{...p.components[0],bindings:{}}]};for(const cb of callbacks)cb();await wait(()=>root.querySelectorAll('td')[1]?.textContent==='Unavailable');check(true,'permission-filtered binding unavailable');
          let seenConfig,seenHass,clicked=0,created=0;class TestChild extends HTMLElement{set hass(h){seenHass=h;}connectedCallback(){this.addEventListener('click',()=>clicked++);this.style.height='40px';}}customElements.define('test-panel-child',TestChild);
          window.loadCardHelpers=async()=>({createCardElement:config=>{created++;seenConfig=config;return document.createElement('test-panel-child');}});
          const card=await mount('panel_card_2');await wait(()=>card.shadowRoot.querySelector('test-panel-child'));const child=card.shadowRoot.querySelector('test-panel-child');child.click();check(JSON.stringify(seenConfig)===JSON.stringify(cardConfig)&&seenHass===hass&&clicked===1,'HA card delegated config, hass, interaction');
          card.hass={...hass,states:{}};check(seenHass===card._hass&&created===1&&child.style.height==='40px','native card retained on hass update');
          // Test media creation without depending on availability of network media files.
          const img=mediaContent(mediaPanel.components[0]),video=mediaContent(mediaPanel.components[1]);check(img.tagName==='IMG'&&img.style.objectFit==='cover'&&img.style.objectPosition==='left bottom'&&img.alt==='Test image','image fit and alignment');
          check(video.tagName==='VIDEO'&&video.style.objectFit==='fill'&&video.autoplay&&video.loop&&video.muted&&!video.controls&&video.playsInline,'video options and stretch');
          const media=await mount('panel_media_3');await wait(()=>media.shadowRoot.querySelector('img')?.naturalWidth===1);check(true,'image loaded inside the media panel');
          if(window.videoFixtures){const player=media.shadowRoot.querySelector('video');await wait(()=>player.readyState>=2);check(player.videoWidth===16,'MP4 decoded in the media panel');await player.play();await wait(()=>player.currentTime>0);check(true,'muted video playback');const webm=mediaContent({...mediaPanel.components[1],source:'/local/test.webm'});document.body.append(webm);await wait(()=>webm.readyState>=2);check(webm.videoWidth===16,'WebM decoded');webm.remove();}
          media.remove();
          const imagePanel={...b,panel_id:'panel_media_4',panel_type:'media',layout_width:20,layout_height:10,default_action_id:'action01',actions:[{id:'action01',trigger:'custom',action:'select_state',primary:'demo',secondary:'mode',states:['matching','wide','tall','missing','default']}],components:[{x:0,y:0,width:20,height:10,source:'/local/primary.svg',media_type:'image',fit:'contain',horizontal_alignment:'center',vertical_alignment:'center',alt:'PST image',alternate_state_demo_mode_matching_source:'/local/matching.svg',alternate_state_demo_mode_wide_source:'/local/wide.svg',alternate_state_demo_mode_tall_source:'/local/tall.svg',alternate_state_demo_mode_missing_source:'/local/missing.svg'}]};
          registry.panel_media_4=imagePanel;const pst=await mount('panel_media_4');const current=()=>pst.shadowRoot.querySelector('img');const source=()=>current()?.getAttribute('src');
          const activate=()=>pst.dispatchEvent(new CustomEvent('rcs-action'));let warnings=0;const warn=console.warn;console.warn=(...args)=>{if(String(args[0]).startsWith('RackCardStudio alternate Panel image'))warnings++;warn(...args);};
          await wait(()=>source()==='/local/primary.svg'&&current().naturalWidth===20);
          activate();await wait(()=>source()==='/local/matching.svg');check(current().naturalWidth===20&&current().naturalHeight===10,'PST replaces Panel image with matching intrinsic dimensions');
          activate();await wait(()=>warnings===1);check(source()==='/local/primary.svg','PST rejects alternate image with different width');
          activate();await wait(()=>warnings===2);check(source()==='/local/primary.svg','PST rejects alternate image with different height');
          activate();await wait(()=>warnings===3);check(source()==='/local/primary.svg','PST keeps primary when alternate image cannot load');
          activate();await wait(()=>source()==='/local/primary.svg'&&current().naturalWidth===20);check(current().getBoundingClientRect().width===20&&current().getBoundingClientRect().height===10,'PST default restores primary image and fixed allocation');
          pst.remove();console.warn=warn;

          check(panelDimensions({...b,layout_height:326}).height===326&&panelDimensions({...b,layout_height:494}).height===494,'free Panel dimensions');
          check(queries.every(q=>q.type==='rackcardstudio/view'),'scoped shared registry transport');
          table.remove();card.remove();await wait(()=>callbacks.size===0);check(true,'unsubscribe when all panels removed');
          const invalid=document.createElement('rackcardstudio-panel');let rejected=false;try{invalid.setConfig({panel_id:'panel_table_0'});}catch(e){rejected=true;}check(rejected,'invalid ID rejected');
          return results;
        }''')
        for label in result:
            print('PASS', label)
        print(f'{len(result)} browser DOM tests passed')
        browser.close()

if __name__=='__main__':main()
