"""Optional Chromium DOM tests for Panel Card (Playwright + Chromium).
Run: python tests/panel_browser.py
HA's card helper and registry WebSocket are mocked; layout uses the real browser.
"""
import os, re, shutil, base64, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MODULES = ['rackcardstudio-registry.js', 'rackcardstudio-icons.js', 'ethernet-port-translations.js', 'rackcardstudio-panel.js']


def main():
    with sync_playwright() as playwright:
        executable = os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser')
        browser = playwright.chromium.launch(executable_path=executable, headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        page = browser.new_page(viewport={'width': 900, 'height': 900})
        page.set_content('<html><head><base href="https://ha.example/"></head><body style="margin:0;font-family:Arial"><div id="test"></div></body></html>')
        # One-pixel GIF and optional tiny locally generated video fixtures.
        gif=base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7')
        page.route('https://ha.example/local/test.gif', lambda route: route.fulfill(status=200,content_type='image/gif',body=gif))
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
        for module in MODULES:
            code = (ROOT/'www'/module).read_text()
            code = re.sub(r'^\s*(?:import|export) .*;\s*$', '', code, flags=re.M)
            page.add_script_tag(content=code)
        result = page.evaluate(r'''async () => {
          const results=[];
          const check=(condition,label)=>{if(!condition)throw Error(label);results.push(label);};
          const wait=async fn=>{for(let i=0;i<500;i++){if(fn())return;await new Promise(r=>setTimeout(r,10));}throw Error('Timed out waiting for render');};
          const b={panel_id:'panel_table_1',panel_type:'table',panel_name:'Status example',width:180,unit_size:1,show_border:true,border_width:1,border_color:'#999999',border_radius:2,padding_inside:2,padding_outside:2,background_color:'transparent'};
          const binding={entity:'sensor.test:temp',colors:{'42':'#00CC66'},fallback_color:'#999999'};
          const html='<table style="width:100%;font-size:12px"><tr><th colspan="2" style="color:blue">Status</th></tr><tr><td>Temp</td><td data-color="temp">{{temp}}</td></tr><tr><td><span onclick="window.bad=1" style="position:fixed;color:red">{{unsafe}}</span></td><td><img src="x" onerror="window.bad=1"><script>window.bad=1</script><svg onload="window.bad=1"></svg><ha-icon icon="mdi:server"></ha-icon><rcs-icon icon="rackcardstudio:connector-usb-c"></rcs-icon></td></tr></table>';
          const p={...b,components:[{x:0,y:0,width:170,height:100,html,css:'td { font-weight: bold; } td { position: fixed; } @media all { td { color: green; } }',bindings:{temp:binding,unsafe:{entity:'sensor.unsafe',colors:{},fallback_color:'#999999'}}}]};
          const cardConfig={type:'button',entity:'light.test',tap_action:{action:'toggle'}};
          const cardPanel={...b,panel_id:'panel_card_2',panel_type:'card',width:240,components:[{x:0,y:0,width:230,height:148,config:cardConfig}]};
          const mediaPanel={...b,panel_id:'panel_media_3',panel_type:'media',components:[{x:0,y:0,width:85,height:148,source:'/local/test.gif',media_type:'image',fit:'cover',horizontal_alignment:'left',vertical_alignment:'bottom',alt:'Test image'},{x:85,y:0,width:85,height:148,source:'/local/test.mp4',media_type:'video',fit:'stretch',horizontal_alignment:'center',vertical_alignment:'center',alt:'Test video',autoplay:true,loop:true,muted:true,controls:false}]};
          let registry={panel_table_1:p,panel_card_2:cardPanel,panel_media_3:mediaPanel};let callbacks=new Set(),queries=[];
          const connection={subscribeMessage:async callback=>{callbacks.add(callback);return ()=>callbacks.delete(callback);}};
          const hass={connection,states:{'sensor.test':{state:'ok',attributes:{temp:42}},'sensor.unsafe':{state:'<img src=x onerror=window.bad=1>',attributes:{}}},callWS:async m=>{queries.push(m);if(!registry[m.component_id])throw Error('Not found');return {revision:1,panel:structuredClone(registry[m.component_id])};}};
          const mount=async id=>{const el=document.createElement('rackcardstudio-panel');el.setConfig({panel_id:id});el.hass=hass;document.getElementById('test').append(el);await wait(()=>el.shadowRoot.querySelector('div > div > div > div'));return el;};
          const table=await mount('panel_table_1');const root=table.shadowRoot;await wait(()=>root.querySelector('table'));
          const outer=root.firstElementChild.firstElementChild,frame=outer.firstElementChild,content=frame.firstElementChild;
          check(outer.getBoundingClientRect().width===180&&outer.getBoundingClientRect().height===158,'1U panel total dimensions');
          check(content.getBoundingClientRect().width===170&&content.getBoundingClientRect().height===148,'exact usable dimensions');
          check(root.querySelector('td[data-color]')===null&&root.querySelectorAll('td')[1].textContent==='42','entity attribute text');
          check(root.querySelectorAll('td')[1].style.color==='rgb(0, 204, 102)','conditional color');
          check(root.querySelector('th').colSpan===2&&root.querySelector('th').style.color==='blue','merged cells and inline CSS');
          check(getComputedStyle(root.querySelector('td')).fontWeight==='700'&&getComputedStyle(root.querySelector('td')).position==='static','scoped CSS and restricted declarations');
          check(root.querySelector('ha-icon')?.getAttribute('icon')==='mdi:server'&&!!root.querySelector('svg'),'MDI and bundled icon');
          check(!root.querySelector('img')&&!root.querySelector('script')&&!root.querySelector('[onclick]')&&!window.bad,'unsafe tags and handlers stripped');
          check(root.querySelector('td span').style.position===''&&root.querySelector('td span').textContent.includes('<img'),'position stripped, entity strings remain text');
          const oldTable=root.querySelector('table');table.hass={...hass,states:{...hass.states,'sensor.test':{state:'ok',attributes:{temp:43}}}};
          check(root.querySelectorAll('td')[1].textContent==='43'&&root.querySelectorAll('td')[1].style.color==='rgb(153, 153, 153)'&&root.querySelector('table')===oldTable,'live update without rebuilding DOM');
          registry.panel_table_1={...p,show_border:false,unit_size:4};for(const cb of callbacks)cb();await wait(()=>table.panel?.unit_size===4);
          const resized=root.firstElementChild.firstElementChild;check(resized.getBoundingClientRect().height===662&&resized.firstElementChild.firstElementChild.getBoundingClientRect().height===652,'4U and hidden border preserve geometry');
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
          check(panelDimensions({...b,unit_size:2}).height===326&&panelDimensions({...b,unit_size:3}).height===494,'2U and 3U dimensions');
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
