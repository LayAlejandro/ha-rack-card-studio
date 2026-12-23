#!/usr/bin/env python3
"""Read-only SNMP discovery of one authorized agent using Net-SNMP."""
import argparse
import collections
import ipaddress
import math
import time
from dataclasses import dataclass
import datetime as dt
import os
from pathlib import Path
import re
import shutil
import json
import tempfile
import threading
import sys
from contextlib import contextmanager
import subprocess

VALUE = re.compile(r'^\s*(\.\d+(?:\.\d+)*)\s*=\s*(.*)$')
CATALOG = re.compile(r'^\s*"([^"]+)"\s+"(\.?\d+(?:\.\d+)*)"')
HEADER = re.compile(r'^\s*([\w-]+)::([\w-]+)\s*$')
EXCEPTION = re.compile(r'^(?:No Such (?:Object|Instance)|No more variables|End of MIB)', re.I)
IDENTITY = ['.1.3.6.1.2.1.1.' + str(i) + '.0' for i in (1,2,3)]
GROUPS = {1:'system',2:'interfaces',3:'address translation',4:'IP',5:'ICMP',6:'TCP',7:'UDP',8:'EGP',10:'transmission',11:'SNMP',16:'RMON',17:'bridge',25:'host resources',31:'interface extensions',33:'UPS',47:'entity',99:'entity sensors',105:'power Ethernet',127:'link aggregation',131:'entity state',43:'printer',229:'energy object',230:'power attributes',233:'battery'}

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')

def run(args, timeout):
    start = now()
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, check=False)
        return start, now(), r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        def decode(x): return x.decode('utf-8','replace') if isinstance(x,bytes) else x or ''
        return start, now(), 124, decode(e.stdout), decode(e.stderr)+'\nLocal timeout; partial output retained.\n'
    except OSError as e:
        return start, now(), 125, '', str(e)

def metadata(result):
    start,end,code,out,err=result
    return f'Started: {start}\nExit code: {code}\nFinished: {end}\nDiagnostics:\n{err or "(none)"}\n'

def parse_values(text):
    records=[]; diagnostics=[]; current=None
    for line in text.splitlines():
        m=VALUE.match(line)
        if m:
            current=None
            if EXCEPTION.match(m[2]): diagnostics.append(line); continue
            current=[m[1],line]; records.append(current)
        elif current is not None and (line.startswith((' ','\t','"')) or current[1].count('"') % 2 == 1) and not EXCEPTION.match(line.strip()):
            current[1]+='\n'+line
        else:
            diagnostics.append(line); current=None
    return records, diagnostics

def parse_catalog(text):
    return {'.'+m[2].lstrip('.'):m[1] for line in text.splitlines() if (m:=CATALOG.match(line))}

def definitions(text):
    blocks={}; name=None
    for line in text.splitlines():
        if m:=HEADER.match(line):
            name=m[1]+'::'+m[2]; blocks[name]=[line]
        elif name: blocks[name].append(line)
    return {k:'\n'.join(v) for k,v in blocks.items()}

def classify(oid, catalog):
    arcs=oid.strip('.').split('.')
    private=arcs[:5]==['1','3','6','1','4']
    if private:
        n=7 if len(arcs)>=7 and arcs[5]=='1' else min(6,len(arcs))
        group='Private enterprise '+arcs[6] if n==7 else 'Private branch'
    elif arcs[:6]==['1','3','6','1','2','1'] and len(arcs)>6:
        n=7; group='MIB-2 / '+GROUPS.get(int(arcs[6]),'group '+arcs[6])
    else:
        n=min(6,len(arcs)); group='Other standard or registered branch'
    prefix='.'+'.'.join(arcs[:n]); symbol=None
    for i in range(len(arcs),n-1,-1):
        candidate='.'+'.'.join(arcs[:i])
        if candidate in catalog: prefix=candidate; symbol=catalog[candidate]; symbol=symbol.get('object') if isinstance(symbol,dict) else symbol; break
    return private,group,prefix,symbol


VERSION = '2.1.1'
SCHEMA = 1
MIB2 = '.1.3.6.1.2.1'
ENTERPRISES = '.1.3.6.1.4.1'
UPTIME = IDENTITY[2]
# Individual columns or small groups keep useful data near the start of a run.
SECTIONS = {
    'system': ('1', 'System information'),
    'link-status': ('2.2.1.8', 'Interface operational status'),
    'link-speed': ('31.1.1.1.15', 'Interface high-speed (Mbps)'),
    'link-admin': ('2.2.1.7', 'Interface administrative status'),
    'link-name': ('31.1.1.1.1', 'Interface name'),
    'link-speed-legacy': ('2.2.1.5', 'Interface speed (bps)'),
    'link-description': ('2.2.1.2', 'Interface description'),
    'link-alias': ('31.1.1.1.18', 'Interface alias'),
    'interfaces': ('2', 'Additional interface details and counters'),
    'interface-extensions': ('31', 'Additional interface extensions'),
    'vlan-pvid': ('17.7.1.4.5.1.1', 'Q-BRIDGE-MIB port PVID'),
    'vlans': ('17.7', 'Q-BRIDGE-MIB VLAN information'),
    'bridge-ports': ('17.1.4', 'Bridge-port to interface mapping'),
    'bridge': ('17', 'Additional bridging information'),
    'lag': ('127', 'Link aggregation'),
    'poe-port': ('105.1.1', 'PoE port information'),
    'poe-status': ('105.1.1.1.6', 'PoE detection status per port'),
    'poe-admin': ('105.1.1.1.3', 'PoE administrative state per port'),
    'poe-power': ('105.1.3', 'PoE main power information'),
    'entity-sensors': ('99', 'Physical sensor values'),
    'entity-inventory': ('47.1.1', 'Physical inventory'),
    'entity-state': ('131', 'Physical entity state'),
    'ups-ident': ('33.1.1', 'UPS identification'),
    'ups-battery': ('33.1.2', 'UPS battery'),
    'ups-input': ('33.1.3', 'UPS input'),
    'ups-output': ('33.1.4', 'UPS output'),
    'ups-bypass': ('33.1.5', 'UPS bypass'),
    'ups-alarms': ('33.1.6', 'UPS alarms'),
    'ups-config': ('33.1.9', 'UPS configuration (read only)'),
    'host-system': ('25.1', 'Host system resources'),
    'host-storage': ('25.2', 'Host storage and memory'),
    'host-devices': ('25.3.2', 'Host device inventory'),
    'host-processor': ('25.3.3', 'Host processor load'),
    'host-disks': ('25.3.6', 'Host disks'),
    'host-partitions': ('25.3.7', 'Host partitions'),
    'host-filesystems': ('25.3.8', 'Host filesystems'),
    'host-processes': ('25.4', 'Host running software (optional)'),
    'host-process-performance': ('25.5', 'Host process performance (optional)'),
    'ip': ('4', 'IP information (can contain large tables)'),
    'routing': ('4.24', 'IP forwarding/routing tables (optional)'),
    'tcp': ('6', 'TCP information (optional)'),
    'udp': ('7', 'UDP information (optional)'),
    'printer': ('43', 'Printer MIB'),
    'power-energy': ('229', 'Energy object monitoring'),
    'power-attributes': ('230', 'Power attributes'),
    'power-battery': ('233', 'Battery monitoring'),
}
LINK = ('link-status','link-speed','link-admin','link-name','link-speed-legacy','link-description','link-alias')
PHYSICAL = ('entity-sensors','entity-state','entity-inventory')
HOST = ('host-storage','host-processor','host-disks','host-devices','host-system','host-partitions','host-filesystems')
PROFILES = {
    'identity': (),
    'generic': ('system',*PHYSICAL),
    'switch': ('link-status','link-speed','poe-power','poe-status','vlan-pvid',*PHYSICAL,'link-admin','link-name','link-speed-legacy','link-description','link-alias','bridge-ports','poe-admin','poe-port','vlans','lag','system'),
    'ups': ('ups-ident','ups-battery','ups-input','ups-output','ups-bypass','ups-alarms','ups-config',*PHYSICAL,'system'),
    'nas': (*HOST,*PHYSICAL,*LINK,'system'),
    'server': (*HOST,*PHYSICAL,*LINK,'system'),
    'router': (*LINK,*PHYSICAL,'system','ip','routing'),
    'access-point': (*LINK,*PHYSICAL,'system'),
    'pdu': (*PHYSICAL,'power-energy','power-attributes','power-battery','system'),
    'environment': (*PHYSICAL,'system'),
    'printer': ('printer',*PHYSICAL,'system'),
}
# No inference from enterprise number alone: vendors make multiple device types.
PATTERNS = {
    'ups': r'\b(?:ups|uninterruptible power supply|smart[- ]?ups|back[- ]?ups)\b',
    'nas': r'\b(?:nas|network attached storage|diskstation|rackstation|truenas|freenas)\b',
    'switch': r'\b(?:switch|switching|jetstream|T1600G-52PS)\b',
    'router': r'\b(?:router|routing gateway)\b',
    'access-point': r'\b(?:access point|wireless ap|wlan ap)\b',
    'pdu': r'\b(?:pdu|power distribution unit)\b',
    'environment': r'\b(?:environmental monitor|environmental sensor|temperature monitor)\b',
    'printer': r'\b(?:printer|laserjet|officejet)\b',
    'server': r'\b(?:server|proliant|poweredge)\b',
}

@dataclass(frozen=True)
class Section:
    name: str
    root: str
    description: str
    exact: bool = False

class StopDiscovery(Exception):
    pass

class BudgetReached(StopDiscovery):
    pass


def numeric(oid):
    return tuple(map(int, oid.strip('.').split('.')))


def under(oid, root):
    a, b = numeric(oid), numeric(root)
    return a[:len(b)] == b


def valid_oid(oid):
    return bool(re.fullmatch(r'\.(?:0|1|2)(?:\.(?:0|[1-9][0-9]{0,9})){1,127}', oid)) and all(x <= 4294967295 for x in numeric(oid))


def narrow_root(oid):
    # Never permit whole-tree, whole-MIB-2 or all-enterprise walks.
    return valid_oid(oid) and ((under(oid, MIB2) and len(numeric(oid)) >= 7) or
        (under(oid, ENTERPRISES) and len(numeric(oid)) >= 8) or
        (under(oid, '.1.3.6.1') and len(numeric(oid)) >= 7 and
         numeric(oid)[4] not in (2,4)) or
        (under(oid, '.1.2.840') and len(numeric(oid)) >= 5))


# Candidate private objects for the T1600G-52PS. The equipment may expose only a subset.
TPLINK = '.1.3.6.1.4.1.11863.6.'
TPLINK_GETS = ('56.1.1.1.1.0','56.1.1.1.3.0','56.1.1.1.4.0')
TPLINK_WALKS = tuple('56.1.1.2.1.1.'+str(i) for i in (2,3,4,7,8,9,10,11)) + tuple('58.1.4.1.'+str(i) for i in (2,3,4,5)) + tuple('9.1.3.2.1.'+str(i) for i in (3,4,5))

class CommunicationFailure(Exception):
    pass

class ObjectFailure(Exception):
    pass


def ip_address(value):
    addr=ipaddress.ip_address(value)
    if addr.is_multicast or addr.is_unspecified or getattr(addr,'scope_id',None) or str(addr)=='255.255.255.255':
        raise ValueError('Use one unicast, unscoped IP address')
    return str(addr)


def filename(ip, token):
    if not re.fullmatch(r'[a-z0-9]+',token):
        raise ValueError('Identifier must contain lowercase ASCII letters and digits only')
    return ip.replace('.','_').replace(':','_')+'_'+token+'.json'


def atomic_save(path, data):
    fd,tmp=tempfile.mkstemp(prefix='.'+path.stem+'_',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=False,allow_nan=False,indent=2)
            f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        try:
            d=os.open(path.parent,os.O_RDONLY|getattr(os,'O_DIRECTORY',0))
            try: os.fsync(d)
            finally: os.close(d)
        except OSError: pass
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


@contextmanager
def device_lock(ip):
    # One lock per IP across output directories in this Terminal environment.
    lock=Path(tempfile.gettempdir())/('rcs_snmp_'+ip.replace('.','_').replace(':','_')+'_lock')
    try: lock.mkdir(mode=0o700)
    except FileExistsError: raise StopDiscovery('IP locked by another run (or stale lock): '+str(lock)) from None
    try:
        (lock/'pid').write_text(str(os.getpid()))
        yield
    finally:
        (lock/'pid').unlink(missing_ok=True); lock.rmdir()


class Activity:
    """Display timers without issuing requests. Redirected logs get periodic lines."""
    def __init__(self):
        self.start=time.monotonic(); self.label='Starting'; self.since=self.start
        self.deadline=None; self.count=0; self.values=0; self.stop=threading.Event(); self.mutex=threading.Lock()
        self.thread=threading.Thread(target=self.loop,daemon=True)
    def __enter__(self): self.thread.start(); return self
    def __exit__(self,*_): self.stop.set(); self.thread.join(); self.clear()
    def clear(self):
        if sys.stdout.isatty(): print('\r'+' '*150+'\r',end='',flush=True)
    def set(self,label,seconds=None):
        with self.mutex:
            if self.label!=label or self.deadline is not None or seconds is not None: self.since=time.monotonic()
            self.label=label; self.deadline=self.since+seconds if seconds is not None else None
    def say(self,text):
        with self.mutex: self.clear(); print(text,flush=True)
    def loop(self):
        last=0
        while not self.stop.wait(1):
            with self.mutex:
                t=time.monotonic(); elapsed=t-self.since
                if self.deadline is None and elapsed<30: continue
                if self.deadline is not None and self.deadline-self.since<30: continue
                if not sys.stdout.isatty() and t-last<30: continue
                timer=f'{max(0,math.ceil(self.deadline-t))}s remaining' if self.deadline is not None else f'{int(elapsed)}s elapsed'
                msg=f'{self.label} | {timer} | values: {self.values} | requests: {self.count} | total: {int(t-self.start)}s'
                print(('\r' if sys.stdout.isatty() else '')+msg,end=('   ' if sys.stdout.isatty() else '\n'),flush=True); last=t


def record_value(oid,line):
    raw=VALUE.match(line).group(2) if '\n' not in line else line.split('=',1)[1].lstrip()
    m=re.match(r'^([A-Za-z][A-Za-z0-9 -]*):\s*(.*)$',raw,re.S)
    typ,val=(m[1],m[2]) if m else (None,raw)
    return {'oid':oid,'snmp_type':typ,'raw_value':val,'raw_response':line,'retrieved_at':now()}


def object_meta(oid, symbol, detail):
    header=HEADER.match(detail.splitlines()[0]) if detail else None
    def field(pattern):
        m=re.search(pattern,detail,re.M); return m[1].strip() if m else None
    syntax=field(r'^\s*SYNTAX[ \t]+([^\n{]+(?:\{[^}]*\})?)')
    enums={m[1]:int(m[2]) for m in re.finditer(r'([\w-]+)\s*\(\s*(-?\d+)\s*\)',syntax or '')}
    notification=bool(re.search(r'^\s*\S+\s+(?:NOTIFICATION-TYPE|TRAP-TYPE)\b',detail,re.M))
    return {'oid':oid,'mib':header[1] if header else None,'object':header[2] if header else symbol,
            'access':field(r'^\s*(?:MAX-ACCESS|ACCESS)\s+(\S+)'),'syntax':syntax,
            'units':field(r'^\s*UNITS\s+"([^"]*)"'),'enumerations':enums,
            'description':field(r'^\s*DESCRIPTION\s+"([^\"]*)"'), # multiline descriptions handled below
            'index_definition':field(r'^\s*(?:INDEX|AUGMENTS)\s+(\{[^}]*\})'),
            'notification':notification,'definition':detail or None}


def identify(data):
    desc=data.get(IDENTITY[0],{}).get('raw_value','')
    matches=[n for n,p in PATTERNS.items() if re.search(p,desc,re.I)]
    obj=data.get(IDENTITY[1],{}).get('raw_value','')
    match=re.search(r'(?<![\d.])\.?1\.3\.6\.1\.4\.1\.(\d+)(?:\.|\s|$)',obj)
    return (matches[0] if len(matches)==1 else 'identity'),(ENTERPRISES+'.'+match[1] if match else None),desc


def new_data(ip,token):
    return {'schema_version':SCHEMA,'tool_version':VERSION,'ip':ip,'identifier':token,'created_at':now(),
            'updated_at':now(),'status':'pending','reason':None,'identity':{},'settings':{},
            'standard':{},'private':{},'mib_catalog':{},'notifications':{},'progress':{},'errors':[],
            'statistics':{'requests':0,'responses':0,'runs':0,'elapsed_seconds':0}}


class Store:
    def __init__(self,path,data): self.path=path; self.data=data
    def save(self): self.data['updated_at']=now(); atomic_save(self.path,self.data)
    def value(self,oid,line):
        rec=record_value(oid,line)
        private,group,root,symbol=classify(oid,self.data['mib_catalog'])
        rec.update(group=group,object_oid=root if symbol else None,instance=oid[len(root):].lstrip('.') if symbol else None)
        self.data['private' if private else 'standard'][oid]=rec
        if oid in IDENTITY: self.data['identity'][oid]=rec
    def error(self,kind,message,oid=None):
        self.data['errors'].append({'at':now(),'kind':kind,'oid':oid,'message':message}); self.save()
    def add(self,section):
        key=('get:' if section.exact else 'walk:')+section.root
        self.data['progress'].setdefault(key,{'name':section.name,'root':section.root,'description':section.description,'exact':section.exact,'status':'pending','cursor':section.root,'attempts':0,'oids':[],'started_at':None,'finished_at':None})
        return key


def catalog(a,store,activity):
    activity.set('Reading local MIB catalog')
    opts=['-m',a.mibs]
    if a.mib_dir: opts+=['-M','+'+os.pathsep.join(str(x.resolve()) for x in a.mib_dir)]
    r=run(['snmptranslate',*opts,'-Tz'],60)
    symbols=parse_catalog(r[3]); keys=sorted(symbols,key=numeric)
    if r[2] or not symbols: store.error('catalog','Local MIB catalog failed or returned no objects'); return False
    if r[4].strip(): store.error('catalog','Local MIB catalog reported diagnostics; inspect MIB imports locally')
    good=not bool(r[4].strip())
    if a.max_definitions and len(keys)>a.max_definitions:
        keys=keys[:a.max_definitions]; good=False; store.error('catalog','Local definition limit reached; catalog incomplete')
    for offset in range(0,len(keys),100):
        batch=keys[offset:offset+100]
        activity.set(f'Local MIB definitions {offset+1}-{offset+len(batch)} / {len(keys)}')
        rr=run(['snmptranslate',*opts,'-Td','-OS',*batch],60)
        blocks=definitions(rr[3]); by_symbol=collections.defaultdict(list)
        for name,block in blocks.items(): by_symbol[name.split('::')[-1]].append(block)
        if rr[2] or rr[4].strip(): good=False; store.error('catalog','Local MIB translation reported errors or diagnostics')
        for oid in batch:
            matches=by_symbol[symbols[oid].split('::')[-1]]
            detail=matches[0] if len(matches)==1 else ''
            if not detail: good=False
            meta=object_meta(oid,symbols[oid],detail)
            store.data['mib_catalog'][oid]=meta
            if meta['notification']: store.data['notifications'][oid]=meta
        store.save()
    # Re-enrich values captured before a MIB was available; retain original timestamps.
    for table in ('standard','private','identity'):
        for oid,rec in store.data[table].items():
            _,group,root,symbol=classify(oid,store.data['mib_catalog'])
            rec.update(group=group,object_oid=root if symbol else None,instance=oid[len(root):].lstrip('.') if symbol else None)
    store.save(); return good


def plan(a, profile, enterprise, desc, metadata):
    sections=[]
    if a.scope in ('standard','both'):
        for n in dict.fromkeys(a.section or PROFILES[profile]):
            sections.append(Section(n,MIB2+'.'+SECTIONS[n][0],SECTIONS[n][1]))
        sections += [Section('explicit-root',r,'User-selected subtree') for r in a.root]
        if a.exhaustive:
            sections += [Section('extended-standard',r,'Explicit broad registered subtree') for r in ('.1.3.6.1.2','.1.3.6.1.3','.1.3.6.1.5','.1.3.6.1.6','.1.3.6.1.7','.1.2.840')]
    if a.scope in ('private','both'):
        sections += [Section('private-root',r,'User-selected manufacturer subtree') for r in a.private_root]
        if profile!='identity' and not a.section and not a.root and not a.private_root and not a.get and not a.exhaustive:
            if profile=='switch' and re.search(r'\bT1600G-52PS\b',desc,re.I) and enterprise==ENTERPRISES+'.11863':
                sections += [Section('tplink-candidate',TPLINK+r,'T1600G-52PS candidate object',True) for r in TPLINK_GETS]
                sections += [Section('tplink-candidate',TPLINK+r,'T1600G-52PS candidate column') for r in TPLINK_WALKS]
            if enterprise:
                # Only readable object definitions in the identified enterprise; not notification or table container definitions.
                sections += [Section('vendor-mib-object',oid,'Readable local manufacturer MIB object') for oid,m in metadata.items() if under(oid,enterprise) and not m['notification'] and m['access'] in ('read-only','read-write','read-create')]
        if a.include_enterprise and enterprise: sections.append(Section('enterprise',enterprise,'Explicit enterprise walk'))
        if a.exhaustive: sections.append(Section('all-private','.1.3.6.1.4','Explicit broad private subtree'))
    sections += [Section('explicit-get',r,'User-selected exact instance',True) for r in a.get]
    return sections


class Session:
    def __init__(self,a,store,activity,invoke=run,clock=time.monotonic,sleep=time.sleep):
        self.a,self.store,self.activity=a,store,activity
        self.invoke,self.clock,self.sleep=invoke,clock,sleep
        self.start=clock(); self.last_end=None; self.requests=0; self.last_uptime=None
        self.failures=0; self.last_cpu=None; self.health_oid=None; self.slow_pending=False
        self.target='udp6:['+a.target+']' if ':' in a.target else a.target
        self.common=['-v',a.version,'-On','-Oe','-Ot','-t',str(a.request_timeout),'-r',str(a.retries),'-m','','-Cf']
        if a.context: self.common+=['-n',a.context]
    def remaining(self):
        return self.a.max_seconds-(self.clock()-self.start) if self.a.max_seconds else math.inf
    def budget(self):
        if self.slow_pending: raise StopDiscovery('Configured slow-response threshold reached')
        if self.remaining()<=0 or self.a.max_requests and self.requests>=self.a.max_requests:
            raise BudgetReached('Configured execution budget reached')
    def wait(self,seconds,label):
        self.budget(); actual=min(seconds,self.remaining())
        self.activity.set(label,actual); self.sleep(actual); self.budget()
    def request(self,method,oid):
        self.budget()
        if self.last_end is not None:
            delay=max(0,self.a.delay-(self.clock()-self.last_end))
            if delay: self.sleep(min(delay,self.remaining())); self.budget()
        start=self.clock(); timeout=self.a.request_timeout*(self.a.retries+1)+2
        if self.remaining()<timeout:
            # Do not misclassify a deliberate deadline as equipment failure.
            raise BudgetReached('Insufficient remaining execution time for next command')
        self.requests+=1; self.activity.count=self.requests
        self.store.data['statistics']['requests']+=1
        r=self.invoke([method,*self.common,self.target,oid],timeout)
        self.last_end=self.clock()
        if r[2] or r[4].strip():
            # No raw command/config diagnostics (may contain credentials). Distinguish v1 noSuchName.
            err=r[4]+'\n'+r[3]
            if self.a.version=='1' and re.search(r'noSuchName|no such name',err,re.I):
                self.failures=0; self.store.data['statistics']['responses']+=1; self.store.save(); return None
            if r[2]==124 or re.search(r'timeout|no response',err,re.I): raise CommunicationFailure('SNMP response timeout')
            if r[2]==125: raise StopDiscovery('Unable to execute Net-SNMP command')
            raise ObjectFailure('Net-SNMP command error/diagnostic (exit '+str(r[2])+')')
        records,other=parse_values(r[3])
        if not records:
            if any(EXCEPTION.match(x.strip()) or (VALUE.match(x) and EXCEPTION.match(VALUE.match(x)[2])) for x in other):
                self.failures=0; self.store.data['statistics']['responses']+=1; self.store.save(); return None
            raise ObjectFailure('Empty or unrecognized SNMP response')
        if len(records)!=1 or not valid_oid(records[0][0]) or any(x.strip() for x in other): raise ObjectFailure('Unexpected response format')
        returned,line=records[0]
        if method=='snmpget' and returned!=oid or method=='snmpgetnext' and numeric(returned)<=numeric(oid): raise ObjectFailure('Unexpected or non-increasing OID')
        self.failures=0; self.store.data['statistics']['responses']+=1
        # Caller commits value and cursor together. Boundary values are not in selected scope.
        if self.a.slow_response and self.last_end-start>=self.a.slow_response:
            self.slow_pending=True; self.store.error('slow-response','Configured slow-response threshold reached',oid)
        return returned,line
    def recover(self,oid,exc):
        self.failures+=1
        self.store.error('communication',str(exc),oid)
        while self.failures<self.a.failure_limit:
            self.wait(self.a.recovery_delay,f'Communication failures {self.failures}/{self.a.failure_limit}; waiting to check responsiveness')
            previous=self.failures
            try:
                probe=self.health_oid or UPTIME
                r=self.request('snmpget',probe)
                if r is None: raise ObjectFailure('Responsiveness OID has no value')
                self.store.value(*r); self.store.save()
                if probe==UPTIME and self.check_ticks(r): self.health_oid=UPTIME
                self.activity.say('Equipment responding; continuing discovery.'); return
            except (CommunicationFailure,ObjectFailure) as e:
                self.failures=previous+1; self.store.error('communication',str(e),probe)
        raise StopDiscovery('Consecutive communication failure limit reached; manual recovery and resumption required')
    def check_ticks(self,r):
        rec=record_value(*r); m=re.fullmatch(r'\(?([0-9]+)\)?(?:\s+.*)?',rec['raw_value'])
        if not m or int(m[1])>4294967295: return False
        ticks=int(m[1])
        if self.last_uptime is not None and ticks<self.last_uptime:
            self.store.error('uptime','sysUpTime decreased; restart or counter rollover possible',UPTIME)
            raise StopDiscovery('Uptime rollback; inspect equipment and resume manually')
        self.last_uptime=ticks; return True
    def health(self):
        if not self.a.health_every or self.health_oid!=UPTIME: return
        try:
            r=self.request('snmpget',UPTIME)
            if r is None: raise ObjectFailure('Previously readable uptime unavailable')
            self.store.value(*r); self.store.save(); self.check_ticks(r)
        except CommunicationFailure as e: self.recover(UPTIME,e)
        except ObjectFailure as e:
            self.store.error('health',str(e),UPTIME); raise StopDiscovery('Uptime health check failed') from None
    def cpu_guard(self):
        if not self.a.cpu_oid: return
        if self.last_cpu is not None and self.clock()-self.last_cpu<self.a.cpu_every: return
        while True:
            try:
                r=self.request('snmpget',self.a.cpu_oid)
                if r is None: raise ObjectFailure('CPU guard unavailable')
                self.store.value(*r); self.store.save()
                raw=record_value(*r)['raw_value'].strip().strip('"')
                m=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)\s*%?',raw)
                if not m or not 0<=float(m[1])<=100: raise ObjectFailure('CPU guard must report percent 0-100')
                self.last_cpu=self.clock()
                if float(m[1])<=self.a.cpu_threshold: return
                self.wait(self.a.cpu_recovery,f'CPU {m[1]}% exceeds {self.a.cpu_threshold}%; polling suspended')
            except CommunicationFailure as e: self.recover(self.a.cpu_oid,e)
            except ObjectFailure as e:
                self.store.error('cpu',str(e),self.a.cpu_oid); raise StopDiscovery('CPU guard unavailable; polling suspended') from None
    def identity(self):
        self.activity.set('Reading system identity')
        for oid in IDENTITY:
            try:
                r=self.request('snmpget',oid)
                if r:
                    self.store.value(*r); self.store.save()
                    if self.health_oid is None: self.health_oid=oid
                    if oid==UPTIME and self.check_ticks(r): self.health_oid=oid
            except CommunicationFailure as e: self.recover(oid,e)
            except ObjectFailure as e: self.store.error('identity',str(e),oid)
        if self.health_oid is None: raise StopDiscovery('No usable system identification response; no walk performed')
    def walk(self,p):
        p['status']='in-progress'; p['started_at']=now(); self.store.save()
        count=0
        try:
            while True:
                self.budget(); self.cpu_guard()
                self.activity.set(f"Walking {p['name']} {p['root']}"); self.activity.values=len(p['oids'])
                if self.a.branch_seconds and count and self.clock()-self.branch_start>=self.a.branch_seconds: raise BudgetReached('Branch duration limit reached')
                if self.a.max_values and count>=self.a.max_values: raise BudgetReached('Section value limit reached')
                if count and self.a.health_every and count%self.a.health_every==0: self.health()
                r=self.request('snmpget' if p['exact'] else 'snmpgetnext',p['cursor'])
                if r is None or not under(r[0],p['root']):
                    p['status']='completed' if p['oids'] else 'empty'; break
                self.store.value(*r)
                if r[0] not in p['oids']: p['oids'].append(r[0])
                p['cursor']=r[0]; count+=1; self.activity.values=len(p['oids'])
                if p['exact']: p['status']='completed'
                self.store.save()
                if p['exact']: break
            p['finished_at']=now(); self.store.save(); self.health()
            if self.slow_pending: self.budget()
        except (CommunicationFailure,ObjectFailure) as e:
            p['attempts']+=1; p['status']='failed'; p['finished_at']=now()
            self.store.error('object',str(e),p['root'])
            if isinstance(e,CommunicationFailure): self.recover(p['cursor'],e)
        except (StopDiscovery,KeyboardInterrupt):
            if p['status']=='in-progress': p['status']='interrupted'
            self.store.save(); raise


def parser():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument('--tool-version',action='version',version=VERSION)
    ap.add_argument('--list-profiles',action='store_true')
    ap.add_argument('--target',help='One authorized IP address')
    ap.add_argument('--identifier',help='Lowercase letters and digits only; prompted if omitted')
    ap.add_argument('--output',type=Path,default=Path('snmp-discovery'),help='Shared private output directory')
    ap.add_argument('--version',choices=('1','2c','3'),default='3')
    ap.add_argument('--profile',choices=('auto',*PROFILES),default='auto')
    ap.add_argument('--scope',choices=('standard','private','both'),default='both')
    ap.add_argument('--section',choices=tuple(SECTIONS),action='append',default=[])
    for name in ('root','private-root','get'): ap.add_argument('--'+name,action='append',default=[])
    ap.add_argument('--include-enterprise',action='store_true',help='Explicit broad walk of identified enterprise')
    ap.add_argument('--exhaustive',action='store_true',help='Explicit broad standard/private branches according to scope')
    modes=ap.add_mutually_exclusive_group()
    modes.add_argument('--recover-failed',action='store_true')
    modes.add_argument('--reset-failed-attempts',action='store_true',help='Reset counters only; no network requests')
    modes.add_argument('--fresh',action='store_true')
    modes.add_argument('--catalog-only',action='store_true')
    for name,default,typ in [('delay',1,float),('branch-delay',5,float),('request-timeout',10,float),('retries',0,int),('slow-response',0,float),('failure-limit',3,int),('recovery-delay',300,float),('branch-seconds',0,float),('max-requests',0,int),('max-seconds',0,float),('max-values',0,int),('health-every',20,int),('cpu-threshold',50,float),('cpu-recovery',120,float),('cpu-every',60,float),('max-definitions',0,int)]:
        ap.add_argument('--'+name,type=typ,default=default,help='Seconds or count as applicable; zero disables optional limits')
    ap.add_argument('--cpu-oid',help='Known exact CPU utilization OID (percent 0-100)')
    ap.add_argument('--context',help='Optional SNMPv3 context')
    ap.add_argument('--mib-dir',type=Path,action='append',default=[])
    ap.add_argument('--mibs',default='ALL')
    ap.add_argument('--catalog',action='store_true')
    ap.add_argument('--config-dir',type=Path)
    return ap


def main(argv=None):
    ap=parser(); a=ap.parse_args(argv)
    if a.list_profiles:
        for name,sections in PROFILES.items(): print(name+': '+(', '.join(sections) or 'identity only'))
        for n,(r,d) in SECTIONS.items(): print(n+': '+MIB2+'.'+r+' ('+d+')')
        return 0
    try:
        a.target=ip_address(a.target or input('Equipment IP: ').strip())
        a.identifier=a.identifier or input('Equipment identifier (lowercase letters/digits): ').strip()
        name=filename(a.target,a.identifier)
    except (ValueError,EOFError) as e: ap.error(str(e) or 'IP and identifier required')
    if not all(math.isfinite(v) and v>=0 for v in (a.delay,a.branch_delay,a.request_timeout,a.retries,a.slow_response,a.failure_limit,a.recovery_delay,a.branch_seconds,a.max_requests,a.max_seconds,a.max_values,a.health_every,a.cpu_threshold,a.cpu_recovery,a.cpu_every,a.max_definitions)) or not (a.delay>=.5 and a.request_timeout>0 and a.failure_limit>=1 and a.recovery_delay>0 and a.cpu_every>0 and a.cpu_recovery>0 and 0<=a.cpu_threshold<=100): ap.error('Invalid timing or count; minimum request delay 0.5s')
    if a.context and a.version!='3': ap.error('--context requires SNMPv3')
    if any(not narrow_root(r) or under(r,ENTERPRISES) for r in a.root) or any(not narrow_root(r) or not under(r,ENTERPRISES) for r in a.private_root) or any(not narrow_root(r) for r in a.get) or a.cpu_oid and not valid_oid(a.cpu_oid): ap.error('Use valid narrow numeric roots/instances; broad discovery requires explicit option')
    if a.scope=='standard' and (a.private_root or a.include_enterprise or any(under(r,'.1.3.6.1.4') for r in a.get)) or a.scope=='private' and (a.section or a.root or any(not under(r,'.1.3.6.1.4') for r in a.get)): ap.error('OID selections conflict with scope')
    if a.catalog_only and (a.root or a.private_root or a.get or a.section or a.exhaustive or a.include_enterprise or a.cpu_oid): ap.error('Catalog-only does not perform remote selections')
    if any(not p.is_dir() for p in a.mib_dir) or a.config_dir and not a.config_dir.is_dir(): ap.error('MIB/config directory does not exist')
    local=a.catalog or bool(a.mib_dir) or a.catalog_only
    executables=[] if a.reset_failed_attempts else (([] if a.catalog_only else ['snmpget','snmpgetnext'])+(['snmptranslate'] if local else []))
    if not all(shutil.which(x) for x in executables): ap.error('Required Net-SNMP tools unavailable; see installation instructions')
    os.umask(0o077); a.output.mkdir(mode=0o700,parents=True,exist_ok=True); path=a.output/name
    if a.config_dir: os.environ['SNMPCONFPATH']=str(a.config_dir.resolve())
    os.environ['LC_ALL']='C'
    try:
        with device_lock(a.target), Activity() as activity:
            exists=path.exists()
            if exists:
                print(('Replace' if a.fresh else 'Reuse')+' '+str(path)+'; verify the IP still belongs to your intended equipment.')
                if input('Re-enter equipment identifier to confirm: ').strip()!=a.identifier: print('Cancelled; existing JSON unchanged.'); return 1
            if not exists and (a.recover_failed or a.reset_failed_attempts): raise StopDiscovery('No existing discovery file')
            data=new_data(a.target,a.identifier) if not exists or a.fresh else json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data,dict) or data.get('schema_version')!=SCHEMA or data.get('ip')!=a.target or data.get('identifier')!=a.identifier or any(not isinstance(data.get(k),dict) for k in ('identity','settings','standard','private','mib_catalog','notifications','progress','statistics')) or not isinstance(data.get('errors'),list): raise StopDiscovery('Incompatible or mismatched JSON; existing file preserved')
            store=Store(path,data)
            if a.reset_failed_attempts:
                for p in data['progress'].values():
                    if p['status']=='failed': p['attempts']=0
                store.save(); print('Failed object counters reset; results and errors retained.'); return 0
            data['tool_version']=VERSION; data['statistics']['runs']+=1; store.save()
            local_ok=True
            if local:
                data['catalog_status']='in-progress'; store.save()
                local_ok=catalog(a,store,activity)
                data['catalog_status']='complete' if local_ok else 'partial'; store.save()
            if a.catalog_only:
                print('Local catalog saved: '+str(path)); return 0 if local_ok else 2
            if a.recover_failed and not any(p['status']=='failed' and p['attempts']<3 and (a.scope=='both' or under(p['root'],'.1.3.6.1.4')==(a.scope=='private')) for p in data['progress'].values()):
                print('No eligible failed objects; no equipment queries made.'); return 2 if any(p['status'] not in ('completed','empty') for p in data['progress'].values()) else 0
            data['settings']={k:v for k,v in vars(a).items() if k not in ('config_dir','mib_dir','output','identifier','target','context')}
            session=Session(a,store,activity); data['status']='in-progress'; data['reason']=None; store.save()
            status='complete'; reason='Selected objects finished'; selected=[]
            try:
                session.identity()
                session.budget()
                inferred,enterprise,desc=identify(data['identity']); profile=inferred if a.profile=='auto' else a.profile
                data['settings']['selected_profile']=profile
                if a.include_enterprise and not enterprise:
                    status='limited'; reason='No enterprise identified; explicit enterprise walk not performed'
                explicit=bool(a.section or a.root or a.private_root or a.get or a.exhaustive or a.include_enterprise or a.profile!='auto')
                planned=None
                if not a.recover_failed:
                    if not data['progress'] or explicit:
                        planned={store.add(section) for section in plan(a,profile,enterprise,desc,data['mib_catalog'])}
                    if profile=='identity' and a.profile=='auto' and not (a.section or a.root or a.private_root or a.get or a.exhaustive or a.include_enterprise) and not data['progress']:
                        status='limited'; reason='Equipment type uncertain; select an explicit profile'
                selected=[p for key,p in data['progress'].items() if (p['status']=='failed' and p['attempts']<3 if a.recover_failed else (planned is None or key in planned) and p['status'] in ('pending','interrupted','in-progress'))]
                if a.scope!='both': selected=[p for p in selected if (under(p['root'],'.1.3.6.1.4'))==(a.scope=='private')]
                store.save()
                for i,p in enumerate(selected):
                    activity.say(f"Object {i+1}/{len(selected)}: {p['name']} {p['root']} (saved values {len(p['oids'])})")
                    session.branch_start=session.clock(); session.walk(p)
                    if i+1<len(selected) and a.branch_delay: session.wait(a.branch_delay,'Waiting between objects')
            except BudgetReached as e: status='suspended'; reason=str(e)
            except (StopDiscovery,KeyboardInterrupt) as e: status='suspended'; reason=str(e) or 'Interrupted by operator'
            finally:
                if status=='complete' and (not local_ok or any(p['status'] not in ('completed','empty') for p in data['progress'].values())): status='partial'; reason='Outstanding failed or pending objects, or incomplete local catalog'
                data['status']=status; data['reason']=reason; data['statistics']['elapsed_seconds']+=round(session.clock()-session.start,3); store.save()
            activity.say(f'{status}: {reason}. Progress saved: {path}'); return 0 if status=='complete' else 2
    except (StopDiscovery,KeyboardInterrupt,EOFError,OSError,ValueError,KeyError,TypeError) as e:
        print('Stopped: '+(str(e) or 'operator interruption')+'; existing checkpoint retained where saved.',file=sys.stderr); return 1


if __name__=='__main__': raise SystemExit(main())
