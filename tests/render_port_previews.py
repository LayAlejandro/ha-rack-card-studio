"""Documentation-only previews, rendered from the actual port module in Chromium."""
from browser_resources import ROOT,serve
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import os,shutil
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':760,'height':450},device_scale_factor=2,reduced_motion='reduce')
    serve(page,'<!doctype html><body style="margin:0;font:14px Arial;background:#fff;color:#222"><main id="test"></main></body>')
    page.evaluate(r'''async()=>{await import(moduleUrl('ethernet-port.js'));window.draw=(medium,animate=false,phase=false)=>{const m=document.querySelector('#test');m.replaceChildren();m.style.cssText='width:740px;padding:16px;box-sizing:border-box';const h=document.createElement('h1');h.style.fontSize='20px';h.textContent=medium.toUpperCase()+' · integrated port graphics';m.append(h);for(const [label,colors] of [['Default',{ 'link-status':'#00CC66','alternate-status':'#FF9900'}],['Custom colors',{'port-bg':'#334455','outer-outline':'#999999','jack-bg':'#E6E6E6','jack-outline':'#CCCCCC','pill-bg':'#224488','pill-text':'#FFFFFF','trunk-status':'#00CC66','link-status':'#FF9900','alternate-status':'#AA55CC'}]]){const row=document.createElement('div');row.style.cssText='padding:12px;display:flex;align-items:center;gap:24px;background:#f0f2f4;margin-bottom:8px';const text=document.createElement('div');text.textContent=label;text.style.width='110px';row.append(text);for(const orientation of ['above','below']){const p=document.createElement(medium+'-port-graphic');p.setConfig({port:24,registry_mode:true,entities:{},definition_record:true,orientation,graphic_style:'integrated',zone_overrides:Object.fromEntries(Object.entries(colors).map(([k,v])=>[k,{color:animate&&phase&&k==='link-status'?'#999999':v}])),pill_labels:{top:{text:'1'},bottom:{text:'G'},number:{text:'24'}}});p.hass={states:{}};const col=document.createElement('div');col.style.cssText='display:flex;align-items:center;gap:16px';col.append(p);const l=document.createElement('span');l.textContent=orientation;col.append(l);row.append(col);}m.append(row);}};}''')
    for medium in ('rj45','sfp'):
        page.evaluate('(medium)=>draw(medium)',medium);page.locator('#test').screenshot(path=str(ROOT/f'examples/media/active-{medium}.png'))
    page.emulate_media(reduced_motion='no-preference');page.evaluate('()=>draw("rj45",true)');frames=[]
    for i in range(8):
        page.evaluate("phase=>draw('rj45',true,phase)",bool(i%2))
        frames.append(Image.open(BytesIO(page.locator('#test').screenshot())).convert('RGB'))
    frames[0].save(ROOT/'examples/media/active-port-activity.gif',save_all=True,append_images=frames[1:],duration=150,loop=0)
    shutil.copyfile(ROOT/'examples/media/active-port-activity.gif',ROOT/'custom_components/rackcardstudio/frontend/rackcardstudio-example.gif');browser.close()
