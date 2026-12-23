#!/usr/bin/env python3
"""Convert a local SNMP walkthrough schema-1 JSON into a sectioned text report."""
import argparse
import json
import os
from pathlib import Path
import tempfile

SECTIONS=('summary','identity','standard','private','notifications','mib-catalog','progress','errors','outstanding')


def render(data, selection='all'):
    if not isinstance(data,dict) or data.get('schema_version')!=1:
        raise ValueError('Unsupported discovery schema; expected schema_version 1')
    required=('ip','identifier','statistics','standard','private','identity','mib_catalog','notifications','progress','errors')
    if any(k not in data for k in required): raise ValueError('Incomplete discovery JSON')
    out=[]
    def heading(name): out.extend(['','='*50,name,'='*50])
    def field(k,v): out.append(f'{k}: '+(json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else 'Not established' if v is None else str(v)))
    def selected(n): return selection in ('all',n)
    out.extend(['SNMP Equipment Walkthrough report',f"Schema: {data['schema_version']}",f"Target: {data['ip']}",f"Identifier: {data['identifier']}",f"Tool version: {data.get('tool_version')}"])
    if selected('summary'):
        heading('SUMMARY'); field('Status',data.get('status')); field('Reason',data.get('reason')); field('Updated',data.get('updated_at'))
        for k,v in data['statistics'].items(): field(k,v)
        field('Standard values',len(data['standard'])); field('Private values',len(data['private']))
        field('Settings',data.get('settings',{})); field('Local catalog status',data.get('catalog_status'))
    for category in ('identity','standard','private'):
        if not selected(category): continue
        heading(category.upper())
        if not data[category]: out.append('No recorded values; this does not establish absence of equipment capabilities.')
        for oid,rec in sorted(data[category].items(),key=lambda x:tuple(map(int,x[0].strip('.').split('.')))):
            meta=data['mib_catalog'].get(rec.get('object_oid'),{})
            out.append('-'*50)
            for k,v in [('MIB',meta.get('mib') or rec.get('group')),('Object',meta.get('object')),('OID',oid),('Object OID',rec.get('object_oid')),('Instance',rec.get('instance')),('Access',meta.get('access')),('SNMP type',rec.get('snmp_type')),('Units',meta.get('units')),('Enumerations',meta.get('enumerations')),('Retrieved',rec.get('retrieved_at')),('Raw value',rec.get('raw_value')),('Raw response',rec.get('raw_response'))]: field(k,v)
    for selection_name,key in [('notifications','notifications'),('mib-catalog','mib_catalog')]:
        if selected(selection_name):
            heading(selection_name.upper())
            for oid,meta in sorted(data[key].items(),key=lambda x:tuple(map(int,x[0].strip('.').split('.')))):
                out.append('-'*50); field('OID',oid)
                for k,v in meta.items():
                    if k!='oid': field(k,v)
    for category in ('progress','outstanding'):
        if selected(category):
            heading(category.upper())
            for key,p in data['progress'].items():
                if category=='outstanding' and p['status'] in ('completed','empty'): continue
                out.append('-'*50); field('Section',key)
                for k,v in p.items():
                    if k=='oids': field('Retrieved values',len(v))
                    else: field(k,v)
    if selected('errors'):
        heading('ERROR HISTORY')
        for e in data['errors']:
            out.append('-'*50)
            for k,v in e.items(): field(k,v)
    return '\n'.join(out)+'\n'


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('--output',type=Path,help='Default: input filename with .txt extension')
    p.add_argument('--section',choices=('all',*SECTIONS),default='all')
    p.add_argument('--overwrite',action='store_true',help='Replace existing text report')
    a=p.parse_args(argv); output=a.output or a.input.with_suffix('.txt')
    try:
        if a.input.resolve()==output.resolve() or output.suffix.lower()!='.txt': raise ValueError('Output must be a separate .txt file')
        if output.exists() and not a.overwrite: raise ValueError('Text output exists; use --overwrite or another name')
        data=json.loads(a.input.read_text(encoding='utf-8')); text=render(data,a.section)
        fd,tmp=tempfile.mkstemp(prefix='.'+output.stem+'_',suffix='.tmp',dir=output.parent)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f: f.write(text); f.flush(); os.fsync(f.fileno())
            if a.overwrite: os.replace(tmp,output)
            else: os.link(tmp,output) # atomic no-clobber on local Linux filesystem
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        print('Report written: '+str(output)); return 0
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as e: p.exit(1,'Error: '+str(e)+'\n')

if __name__=='__main__': raise SystemExit(main())
