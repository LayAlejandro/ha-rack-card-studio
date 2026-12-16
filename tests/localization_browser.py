"""Chromium tests for locale catalogs and per-user language selection."""
import os,shutil
from playwright.sync_api import sync_playwright
from unit_rack_browser import setup_page,build_fixture

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=setup_page(browser,build_fixture())
        results=page.evaluate(r'''async()=>{
          const checks=[],check=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
          const i18n=globalThis.RackCardStudioTranslations,helper='input_select.rackcardstudio_language_testuser';
          const h=(value,locale='es',id='testuser')=>({...mockHass,user:{id,is_admin:false},locale:{language:locale},states:{...mockHass.states,...(value===undefined?{}:{[helper]:{state:value}})}});
          window.testCatalogs['es-mx.json']={'Port':'Puerto MX'};
          window.testCatalogs['fr.json']={'Port':'Port FR'};
          check(await i18n.resolve(h('en'),{language:'es'},'es')==='en','helper has highest priority');
          check(await i18n.resolve(h('auto'),{language:'es'},'en')==='en','auto helper bypass and parent priority');
          check(await i18n.resolve(h('unavailable'),{language:'en'})==='en','unavailable helper bypass');
          check(await i18n.resolve(h('zz-ZZ'),{language:'es'})==='es','unsupported helper bypass');
          check(await i18n.resolve(h(undefined),{})==='es','HA profile language');
          check(await i18n.resolve(h(undefined,'zz'),{})==='en','English fallback');
          check(await i18n.resolve(h('en','es','otheruser'),{})==='es','independent user preference');
          check(await i18n.resolve(h('ES-mX'),{})==='es-mx'&&i18n.translate('Port','es-mx')==='Puerto MX','regional case normalization');
          check(i18n.translate('Close','es-mx')===i18n.translate('Close','es')&&i18n.translate('Close','es')!=='Close','regional key fallback');
          check(await i18n.resolve(h('fr'),{})==='fr'&&i18n.translate('Close','fr')==='Close','additional locale and English key fallback');
          check(await i18n.resolve(h('es-AR'),{})==='es-ar'&&i18n.translate('Port','es-ar')===i18n.translate('Port','es'),'base-language fallback');
          check(i18n.validate('auto')&&i18n.validate('en-US')&&!i18n.validate('input_select.test'),'configuration syntax');
          const rack=document.createElement('rackcardstudio-rack');rack.setConfig({rack_id:'rack_bottom_1',language:'es'});rack.hass=h('en');document.querySelector('#test').append(rack);
          const cluster=await waitFor(()=>rack.shadowRoot.querySelectorAll('rackcardstudio-cluster')[1]);await waitFor(()=>cluster.shadowRoot.querySelector('.cluster')&&cluster.localeLanguage==='en');
          const panel=await waitFor(()=>rack.shadowRoot.querySelector('rackcardstudio-cluster')?.shadowRoot.querySelector('rackcardstudio-panel'));await waitFor(()=>panel.localeLanguage==='en'&&panel.shadowRoot.querySelector('td'));
          const table=panel.shadowRoot.querySelector('td'),grid=cluster.shadowRoot.querySelector('.cluster');
          const port=grid.querySelector('rj45-port-graphic,sfp-port-graphic');
          check(Boolean(port)&&port.config.language==='en','nested port inherits helper');
          rack.hass=h('es-MX');await waitFor(()=>cluster.localeLanguage==='es-mx'&&panel.localeLanguage==='es-mx'&&port.config.language==='es-mx');
          check(cluster.shadowRoot.querySelector('.cluster')===grid&&panel.shadowRoot.querySelector('td')===table,'live language change preserves geometry and table');
          check(port.shadowRoot.querySelector('button').getAttribute('aria-label').startsWith('Puerto MX'),'live port accessibility label');
          const popup=globalThis.EthernetPortPopup.open(cluster.shadowRoot,{registry_mode:true,tabs:true,groups:[{name:'General',sensors:[{explicit:true,field:'status',name:'Connection Status',entity:'sensor.example_missing'}]},{name:'Optical',sensors:[{explicit:true,field:'status',name:'Connection Status',entity:'sensor.example_missing'}]}]},missingHass(), 'Port 01',()=>null,{port:1,language:'en'});
          function missingHass(){return h('en');}
          const tabs=popup.dialog.querySelectorAll('[role=tab]');tabs[1].click();popup.setLanguage('es-mx','Puerto MX 01');
          check(popup.dialog.open&&tabs[1].getAttribute('aria-selected')==='true'&&popup.dialog.querySelector('strong').textContent==='Puerto MX 01','open popup retains selected tab during language switch');
          check(popup.dialog.textContent.includes(i18n.translate('Connection Status','es-mx')),'open popup translates labels');popup.dialog.close();
          const missing=h('es-MX');delete missing.states['sensor.example_temperature'];rack.hass=missing;await waitFor(()=>table.textContent===i18n.translate('Unavailable','es-mx'));
          check(true,'nested panel localized missing state');
          const native={connection:{},callWS:async request=>({resources:{'component.rackcardstudio.exceptions.sample.message':request.language.startsWith('es')?'Falta {p1}':'Missing {p1}'}})};
          check(await i18n.describeError({translation_domain:'rackcardstudio',translation_key:'sample',translation_placeholders:{p1:'ABC'}},'es-mx',native)==='Falta ABC','native structured error and placeholder');
          rack.remove();return checks;
        }''')
        browser.close()
        for item in results: print('PASS '+item)
        print(f'{len(results)} localization browser tests passed')
if __name__=='__main__':main()
