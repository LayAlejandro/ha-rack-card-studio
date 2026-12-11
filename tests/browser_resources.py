"""Real Chromium ES modules without navigating to an external origin."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def serve(page,html):
    page.set_content(html)
    sources={p.name:p.read_text() for p in (ROOT/'custom_components/rackcardstudio/frontend').glob('*.js')}
    catalogs={p.name:json.loads(p.read_text()) for p in (ROOT/'custom_components/rackcardstudio/frontend/translations').glob('*.json')}
    page.evaluate(r'''({sources,catalogs})=>{
      const originalFetch=window.fetch.bind(window);
      window.fetch=async (url,options)=>{const u=new URL(url,document.baseURI);if(u.origin==='https://rcs-catalog.example'){const value=catalogs[u.pathname.split('/').at(-1)];return new Response(value?JSON.stringify(value):'',{status:value?200:404,headers:{'Content-Type':'application/json'}});}return originalFetch(url,options);};
      window.testCatalogs=catalogs;
      const urls=new Map();
      window.moduleUrl=function moduleUrl(name){if(urls.has(name))return urls.get(name);if(!sources[name])throw Error('Missing module '+name);let code=sources[name].replace(/(from\s+|import\s+)(["'])\.\/([^"'?]+)(?:\?[^"']*)?\2/g,(_,prefix,quote,dep)=>prefix+quote+moduleUrl(dep)+quote);if(name==='rackcardstudio-translations.js')code=code.replace('import.meta.url','"https://rcs-catalog.example/module.js"');const url=URL.createObjectURL(new Blob([code],{type:'application/javascript'}));urls.set(name,url);return url;};
    }''',{'sources':sources,'catalogs':catalogs})
