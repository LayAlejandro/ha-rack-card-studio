"""JetStream read-only, profile-driven Home Assistant SNMP sensor backend v1.3.

Install as custom_components/jetstream_backend/sensor.py. The scheduler, cache,
health engine and SNMP transport are deliberately independent of frontend code.
"""
from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
import ipaddress
import json
import logging
import math
import os
from pathlib import Path
import re
import tempfile
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)
DOMAIN = "jetstream_backend"
VERSION = "1.3.0"
GROUPS = {
    "fast": (0, 60), "slow": (0, 1800), "infrequent": (0, 21600),
}
COUNTERS = ("rx_errors", "tx_errors", "rx_discards", "tx_discards",
            "rx_total_packets", "tx_total_packets")
CORE_COUNTERS = set(COUNTERS)
POE_FAULTS = {"Overload", "Short", "Nonstandard PD", "High Voltage", "Low Voltage",
              "Hardware Fault", "Overtemperature"}
OPTICAL_METRICS = ("temperature", "voltage", "bias_current", "rx_power", "tx_power")
RECONNECT_FIELDS = {"speed", "last_connection_change", "poe_status", "optical_module_status",
                    "optical_loss_signal", "optical_tx_fault", "poe_device_requested_power"}
MISSING = object()


def utc(ts=None):
    return datetime.fromtimestamp(time.time() if ts is None else ts, timezone.utc).isoformat()


def atomic_json(path, data):
    atomic_text(path, json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")


def atomic_text(path, text):
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        # Best-effort directory fsync, including support for HA bind mounts.
        try:
            dfd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        except OSError:
            pass
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def oid_tuple(value):
    return tuple(int(x) for x in str(value).strip(".").split("."))


def valid_oid(value):
    return isinstance(value, str) and re.fullmatch(r"\d+(?:\.\d+)+", value) is not None


CABLE_PAIR_LABEL_DEFAULTS = {k: k.upper() for k in "abcd"}
REFERENCE_VLAN_NAME_DEFAULTS = {'key01': 'Default / Native LAN', 'key02': 'Corporate / Data', 'key03': 'VoIP Phones', 'key04': 'Guest Wi-Fi', 'key05': 'IoT Devices', 'key06': 'Infrastructure Management', 'key07': 'Security Cameras', 'key08': 'Server Zone', 'key09': 'DMZ', 'key10': 'POS / Payments'}


def presentation_labels(profile):
    """Return validated, non-translatable presentation metadata; no SNMP reads."""
    out = {}
    for name, defaults in (("cable_pair_labels", CABLE_PAIR_LABEL_DEFAULTS),
                           ("reference_vlan_names", REFERENCE_VLAN_NAME_DEFAULTS)):
        custom = profile.get(name, {})
        if not isinstance(custom, dict) or any(k not in defaults or not isinstance(v, str) for k, v in custom.items()):
            raise ValueError("Invalid presentation mapping: " + name)
        out[name] = {**defaults, **custom}
    return out


def validate_profile(p):
    presentation_labels(p)
    if p.get("schema") != 1 or not re.fullmatch(r"[a-z0-9_]+", p.get("profile_id", "")):
        raise ValueError("Invalid profile schema or profile ID")
    if not p.get("ports") or len(p["ports"]) > 4096:
        raise ValueError("Profile must define physical ports explicitly")
    seen = set()
    for port in p["ports"]:
        n = port["number"]
        if not isinstance(n, int) or n < 1 or n in seen or port["medium"] not in ("copper", "sfp"):
            raise ValueError("Invalid or duplicate port")
        if not isinstance(port.get("ifindex"), int) or port["ifindex"] < 1:
            raise ValueError("Invalid ifIndex")
        seen.add(n)
    keys = set()
    cpu = []
    for f in p["fields"]:
        k = (f["scope"], f["key"])
        if k in keys or f["scope"] not in ("switch", "port") or not re.fullmatch(r"[a-z0-9_]+", f["key"]):
            raise ValueError("Invalid or duplicate field")
        keys.add(k)
        if f["group"] not in (*GROUPS, "guard", "config", "on_demand") or (f.get("oid") and not valid_oid(f["oid"])):
            raise ValueError("Invalid polling group or OID")
        if f["group"] == "guard":
            cpu.append(f)
        if f["scope"] == "port" and f.get("oid"):
            for port in p["ports"]:
                if applicable(f, port):
                    port_oid(f, port)
    if len(cpu) != 1 or cpu[0]["scope"] != "switch" or cpu[0]["key"] != "cpu_5_seconds" or not cpu[0].get("oid"):
        raise ValueError("A directly mapped CPU guard is mandatory")
    uptime = [f for f in p["fields"] if f["scope"] == "switch" and f["key"] == "uptime" and f.get("oid")]
    if len(uptime) != 1 or uptime[0]["kind"] != "ticks":
        raise ValueError("A TimeTicks uptime object is mandatory")
    tables = set()
    for t in p["tables"]:
        if t["key"] in tables or t["group"] != "config" or not t["columns"] or not 1 <= t["max_rows"] <= 65536:
            raise ValueError("Invalid table definition")
        tables.add(t["key"])
        if t.get("count_oid") and not valid_oid(t["count_oid"]):
            raise ValueError("Invalid table count OID")
        if len({c["key"] for c in t["columns"]}) != len(t["columns"]):
            raise ValueError("Duplicate table column")
        if any(not valid_oid(c["oid"]) for c in t["columns"]):
            raise ValueError("Invalid table OID")
    proto = p["protocol"]
    # Hard bounds prevent accidental aggressive polling through a malformed profile.
    if not (1 <= int(proto["max_varbinds"]) <= 32 and 1 <= int(proto["bulk_repetitions"]) <= 24
            and 1 <= float(proto["timeout"]) <= 10 and 0 <= int(proto["retries"]) <= 1
            and proto["cpu_threshold"] == 50 and proto["cpu_recheck_seconds"] == 120):
        raise ValueError("Invalid SNMP safety settings")
    return p


def applicable(f, port):
    return f.get("applies", "all") == "all" or f.get("applies") == port["medium"] or (f.get("applies") == "poe" and port.get("poe", False))


def port_oid(f, port):
    index = port.get("indexes", {}).get(f.get("index"), port.get(f.get("index")))
    suffix = str(index)
    if not re.fullmatch(r"\d+(?:\.\d+)*", suffix):
        raise ValueError("Missing or invalid explicit port index")
    return f["oid"] + "." + suffix


def number(raw):
    if isinstance(raw, bool):
        return MISSING
    if isinstance(raw, int):
        return raw
    if isinstance(raw, float):
        return raw if math.isfinite(raw) else MISSING
    s = str(raw).strip()
    if re.fullmatch(r"[+-]?\d+", s):
        return int(s)
    if re.fullmatch(r"[+-]?(?:\d+\.\d*|\.\d+)", s):
        x = float(s)
        return x if math.isfinite(x) else MISSING
    return MISSING


def text_value(raw):
    if isinstance(raw, bytes):
        try:
            return raw.decode("utf-8").strip("\x00").strip()
        except UnicodeDecodeError:
            return MISSING
    return str(raw).strip()


def quantity(raw, unit):
    s = text_value(raw)
    if s is MISSING:
        return MISSING
    m = re.fullmatch(r"\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*([\w°µμ/]+)\s*", s, re.I)
    if not m:
        return MISSING  # No guessed scale or units for DDM DisplayStrings.
    v = float(m[1])
    if not math.isfinite(v):
        return MISSING
    u = m[2].lower().replace("μ", "µ")
    units = {"°C": {"c": 1, "°c": 1, "degc": 1}, "V": {"v": 1, "mv": .001},
             "mA": {"ma": 1, "µa": .001, "ua": .001, "a": 1000},
             "dBm": {"dbm": 1}}
    if unit == "dBm" and u in ("mw", "uw", "µw"):
        mw = v if u == "mw" else v / 1000
        return 10 * math.log10(mw) if mw > 0 else MISSING
    factor = units.get(unit, {}).get(u)
    return round(v * factor, 12) if factor is not None else MISSING


def decode(raw, f):
    if raw is MISSING or raw is None:
        return MISSING
    kind = f["kind"]
    if kind == "mac":
        if isinstance(raw, bytes) and len(raw) == 6:
            return ":".join(f"{x:02X}" for x in raw)
        s = text_value(raw)
        if s is MISSING:
            return MISSING
        if re.fullmatch(r"(?:[0-9a-fA-F]{1,2}[:-]){5}[0-9a-fA-F]{1,2}", s):
            return ":".join(f"{int(x,16):02X}" for x in re.split(r"[:-]",s))
        if re.fullmatch(r"(?:0x)?[0-9a-fA-F]{12}",s):
            s = s.removeprefix("0x")
            return ":".join(s[i:i+2].upper() for i in range(0,12,2))
        return MISSING
    if kind == "text":
        return text_value(raw)
    if kind == "quantity":
        return quantity(raw, f.get("unit"))
    if kind == "percent":
        s = text_value(raw)
        if s is MISSING:
            return MISSING
        m = re.search(r"([+-]?\d+(?:\.\d+)?)\s*%\s*$", s)
        n = number(m[1]) if m else MISSING
        return n if n is not MISSING and 0 <= n <= 100 else MISSING
    n = number(raw)
    if n is MISSING:
        return MISSING
    if kind == "enum":
        return f.get("enum", {}).get(str(n), MISSING)
    if kind == "ticks":
        return n / 100 if isinstance(n, int) and n >= 0 else MISSING
    if kind == "int" and not isinstance(n, int):
        return MISSING
    if f.get("counter_bits") and not 0 <= n < 2 ** f["counter_bits"]:
        return MISSING
    if n < f.get("min", 0) or n > f.get("max", math.inf):
        return MISSING
    return n if f.get("scale", 1) == 1 else round(n * f["scale"], 12)


def parse_ports(value, ports):
    """Decode TP-Link stack/slot/port lists or explicit simple numeric ranges.
    Unknown formats are not interpreted as empty memberships.
    """
    if isinstance(value, list):
        return sorted(set(value)) if all(isinstance(n,int) and n in ports for n in value) else None
    if not isinstance(value,str):
        return None
    s = value.strip()
    if s.lower() in ("", "---", "--", "none"):
        return []
    out = set()
    for part in re.split(r"\s*[,;]\s*",s):
        m = re.fullmatch(r"(?:(\d+/\d+/))?(\d+)(?:\s*[-–]\s*(?:(\d+/\d+/))?(\d+))?",part)
        if not m or (m[1] and m[3] and m[1] != m[3]):
            return None
        start,end = int(m[2]),int(m[4] or m[2])
        if end < start or end-start > len(ports):
            return None
        for n in range(start,end+1):
            if n not in ports:
                return None
            out.add(n)
    return sorted(out)


def parse_membership(value, ports):
    """Keep physical ports and LAG identifiers separate; expand only known groups."""
    if isinstance(value,list):
        p=parse_ports(value,ports)
        return (p,[]) if p is not None else (None,None)
    if not isinstance(value,str):
        return None,None
    if value.strip().lower() in ("","---","--","none"):
        return [],[]
    physical=[];groups=set()
    for token in re.split(r"\s*[,;]\s*",value.strip()):
        m=re.fullmatch(r"LAG\s*(\d+)(?:\s*[-–]\s*(?:LAG\s*)?(\d+))?",token,re.I)
        if m:
            a,b=int(m[1]),int(m[2] or m[1])
            if not 1<=a<=b<=65535 or b-a>4096:return None,None
            groups.update(range(a,b+1))
        else:
            physical.append(token)
    p=parse_ports(",".join(physical),ports)
    return (p,sorted(groups)) if p is not None else (None,None)


def parse_vlan_ids(value):
    if isinstance(value, int):
        return [value] if 1 <= value <= 4094 else None
    return parse_ports(value, set(range(1,4095)))


def lag_id(value):
    if isinstance(value,int):
        return value if value > 0 else None
    if isinstance(value,str):
        m=re.fullmatch(r"(?:LAG\s*)?(\d+)",value.strip(),re.I)
        if m and int(m[1]) > 0:
            return int(m[1])
    return None


def new_cache(profile, host):
    return {"schema":1,"profile_id":profile["profile_id"],"host":host,"values":{},"health":{},
            "groups":{},"boot":{"generation":0},"saved_at":None}


def value_key(scope, name, port=None):
    return f"switch.{name}" if scope == "switch" else f"port.{port}.{name}"


class Cache:
    def __init__(self,path,profile,host):
        self.path=Path(path)
        self.profile=profile
        self.host=host
        self.data=new_cache(profile,host)
        self.load_error=None

    def load(self,legacy_path=None):
        if self.path.exists():
            try:
                data=json.loads(self.path.read_text(encoding="utf-8"))
                if data.get("schema") != 1 or data.get("profile_id") != self.profile["profile_id"] or data.get("host") != self.host:
                    raise ValueError("Cache belongs to another profile or host")
                if not all(isinstance(data.get(k),dict) for k in ("values","health","groups","boot")):
                    raise ValueError("Invalid cache structure")
                self.data=data
                return
            except (OSError,ValueError,TypeError,AttributeError) as exc:
                # Do not overwrite a corrupt or foreign cache silently.
                self.load_error=type(exc).__name__
                raise ValueError("Existing cache cannot be safely loaded; back it up before retrying") from None
        if legacy_path and self.profile["profile_id"]=="tplink_t1600g_52ps_v4" and self.host==os.environ.get("JETSTREAM_LEGACY_HOST"):
            self.import_topology(legacy_path)

    def import_topology(self,path):
        try:
            old=json.loads(Path(path).read_text(encoding="utf-8"))
            if not old.get("ok"):
                return
            ts=datetime.fromisoformat(old["last_refresh"]).timestamp()
            ports={p["number"] for p in self.profile["ports"]}
            for key in ("vlans","lags"):
                rows=old.get(key)
                if not isinstance(rows,list):
                    continue
                normalized=[]
                for r in rows:
                    row=dict(r)
                    if key=="lags" and row.get("type")=="LACP":row["type"]="Dynamic"
                    for col in ("tagged","untagged","members"):
                        if col in row:
                            row[col+"_raw"]=row[col]
                            row[col],row[col+"_lags"]=parse_membership(row[col],ports)
                    normalized.append(row)
                self.put("table."+key,normalized,ts,source="legacy_topology")
            for p in ports:
                for name,oldkey in (("pvid","port_pvids"),("lag_membership","port_lags")):
                    v=old.get(oldkey,{}).get(str(p),MISSING)
                    if v is not MISSING and v is not None:
                        self.put(value_key("port",name,p),v,ts,source="legacy_topology")
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            return

    def get(self,key,default=None):
        return self.data["values"].get(key,{}).get("value",default)

    def record(self,key):
        return self.data["values"].get(key)

    def put(self,key,value,ts,source="snmp",raw=MISSING):
        if value is MISSING or value is None:
            return False
        r={"value":value,"updated":ts,"generation":self.data["boot"].get("generation",0),"source":source}
        if raw is not MISSING:
            r["raw"]=raw
        self.data["values"][key]=r
        return True

    def derived(self,key,value,ts):
        # Explicitly unavailable derived values are not fabricated and do not retain
        # a now-invalid derivation. Direct SNMP failures never delete cached values.
        if value is None or value is MISSING:
            self.data["values"].pop(key,None)
        else:
            old=self.record(key)
            if not old or old.get("value") != value:
                self.put(key,value,ts,source="derived")

    def save(self):
        self.data["saved_at"]=time.time()
        atomic_json(self.path,self.data)


class PollError(Exception):
    """Only controlled, credential-free error messages may be written to disk."""


class SnmpTransport:
    def __init__(self,config,profile):
        self.config=config
        self.profile=profile
        self.engine=None

    async def open(self):
        from pysnmp.hlapi.v3arch import asyncio as snmp
        self.snmp=snmp
        self.engine=snmp.SnmpEngine()
        c=self.config
        auths={"sha":snmp.usmHMACSHAAuthProtocol,"md5":snmp.usmHMACMD5AuthProtocol}
        privs={"des":snmp.usmDESPrivProtocol,"aes":snmp.usmAesCfb128Protocol}
        self.auth=snmp.UsmUserData(c["username"],str(c["auth_key"]),str(c["priv_key"]),
                                  authProtocol=auths[c.get("auth_protocol","sha")],
                                  privProtocol=privs[c.get("priv_protocol","des")])
        self.context=snmp.ContextData()
        p=self.profile["protocol"]
        self.target=await snmp.UdpTransportTarget.create((c["host"],int(c.get("port",161))),
                    timeout=float(p["timeout"]),retries=int(p["retries"]))

    def close(self):
        if self.engine:
            self.engine.close_dispatcher()
            self.engine=None

    def object(self,oid):
        if not valid_oid(oid):
            raise PollError("Invalid request OID")
        return self.snmp.ObjectType(self.snmp.ObjectIdentity(oid))

    @staticmethod
    def primitive(v):
        from pysnmp.proto import rfc1902, rfc1905
        from pyasn1.type.univ import Integer as Asn1Integer
        if isinstance(v,(rfc1905.NoSuchObject,rfc1905.NoSuchInstance)):
            return MISSING
        if isinstance(v,rfc1905.EndOfMibView):
            return None
        if isinstance(v,rfc1902.IpAddress):
            return v.prettyPrint()
        if isinstance(v,Asn1Integer):
            return int(v)
        if isinstance(v,rfc1902.OctetString):
            return v.asOctets()
        return v.prettyPrint()

    async def _request(self,operation,oids,repetitions=0):
        if self.engine is None:
            await self.open()
        args=[self.engine,self.auth,self.target,self.context]
        objects=[self.object(o) for o in oids]
        try:
            if operation=="get":
                call=self.snmp.get_cmd(*args,*objects,lookupMib=False)
            elif operation=="bulk":
                call=self.snmp.bulk_cmd(*args,0,repetitions,*objects,lookupMib=False)
            else:
                raise PollError("Only GET and GETBULK are permitted")
            timeout=self.profile["protocol"]["timeout"]*(self.profile["protocol"]["retries"]+2)+2
            err,status,index,binds=await asyncio.wait_for(call,timeout=timeout)
        except asyncio.TimeoutError:
            self.close()
            raise PollError("SNMP request deadline exceeded") from None
        except asyncio.CancelledError:
            self.close()
            raise
        except PollError:
            raise
        except Exception as exc:
            raise PollError("SNMP request failed: "+type(exc).__name__) from None
        if err:
            raise PollError("SNMP communication error: "+type(err).__name__)
        if status:
            raise PollError(f"SNMP protocol error {int(status)} at binding {int(index)}")
        if not binds:
            raise PollError("Empty SNMP protocol response")
        return [(str(name.prettyPrint()).lstrip("."),self.primitive(v)) for name,v in binds]

    async def get(self,oids):
        pairs=await self._request("get",oids)
        out=dict(pairs)
        if set(out)!=set(oids) or len(pairs)!=len(oids):
            raise PollError("GET response did not match requested OIDs")
        return out

    async def bulk(self,cursor,repetitions):
        return await self._request("bulk",[cursor],repetitions)


@dataclass
class TableWork:
    spec: dict
    column: int=0
    cursor: str|None=None
    values: dict=field(default_factory=dict)
    count: int|None=None
    counted: bool=False

    async def step(self,transport,repetitions):
        """One bounded request per step. No table is published before completion."""
        t=self.spec
        if t.get("count_oid") and not self.counted:
            raw=(await transport.get([t["count_oid"]]))[t["count_oid"]]
            n=number(raw) if raw is not MISSING and raw is not None else MISSING
            if not isinstance(n,int) or not 0<=n<=t["max_rows"]:
                raise PollError("Invalid or unavailable table row count")
            self.count=n; self.counted=True
            return False
        col=t["columns"][self.column]
        root=oid_tuple(col["oid"])
        cursor=self.cursor or col["oid"]
        records=self.values.setdefault(col["key"],{})
        binds=await transport.bulk(cursor,repetitions)
        done=False
        for name,raw in binds:
            if raw is MISSING:
                raise PollError("Table object unavailable")
            if raw is None:
                done=True;break
            oid=oid_tuple(name)
            if oid[:len(root)]!=root:
                done=True;break
            if oid<=oid_tuple(cursor) or len(oid)==len(root):
                raise PollError("Non-increasing table OID")
            val=decode(raw,col)
            if val is MISSING:
                raise PollError("Invalid table column value")
            records[oid[len(root):]]=val
            cursor=name
            if len(records)>t["max_rows"]:
                raise PollError("Table row safety limit exceeded")
        if not done:
            self.cursor=cursor
            return False
        self.column+=1
        self.cursor=None
        return self.column==len(t["columns"])

    def rows(self,ports):
        t=self.spec
        keys=[set(self.values.get(c["key"],{})) for c in t["columns"]]
        if not keys or any(k!=keys[0] for k in keys):
            raise PollError("Incomplete or inconsistent table columns")
        if self.count is not None and len(keys[0])!=self.count:
            raise PollError("Table count mismatch")
        by_index={p["ifindex"]:p["number"] for p in ports}
        physical={p["number"] for p in ports}
        rows=[]
        for idx in sorted(keys[0]):
            r={c["key"]:self.values[c["key"]][idx] for c in t["columns"]}
            if t["index"]=="ifindex":
                if len(idx)!=1 or idx[0] not in by_index:
                    continue
                r["port"]=by_index[idx[0]]
            elif t["index"]=="id":
                if len(idx)!=1:
                    raise PollError("Unexpected table index")
                if "id" in r and r["id"]!=idx[0] or "secondary_vlan" in r and r["secondary_vlan"]!=idx[0]:
                    raise PollError("Table row index and identifier differ")
            else:
                r["index"]=list(idx)
            for c in ("tagged","untagged","members"):
                if c in r:
                    r[c+"_raw"]=r[c]
                    r[c],r[c+"_lags"]=parse_membership(r[c],physical)
                    if t["key"]=="lags" and c=="members" and re.fullmatch(r"\d+",str(r[c+"_raw"]).strip()):
                        # A bare count is ambiguous in this MIB's member DisplayString.
                        # Resolve from the direct per-port LAG membership, not port number.
                        r[c]=None
            if "secondary_vlans" in r:
                r["secondary_vlans_raw"]=r["secondary_vlans"]
                r["secondary_vlans"]=parse_vlan_ids(r["secondary_vlans"])
            rows.append(r)
        return rows


@dataclass
class Job:
    group: str
    work: deque
    fresh: set=field(default_factory=set)
    missing: int=0
    successful: int=0
    failed: int=0
    generation: int=0
    started: float=0.0
    uptime_samples: int=0


def threshold_level(delta,limits):
    errors=[]; discards=[]; fault=[]
    for k,den in (("rx_errors","rx_total_packets"),("tx_errors","tx_total_packets")):
        d=delta.get(k)
        if d is None:
            continue
        packets=delta.get(den)
        ratio=(100*d/packets) if isinstance(packets,int) and packets>0 else None
        if d>=limits["fault_errors"] or (d>=limits["fault_error_min"] and ratio is not None and ratio>=limits["fault_error_percent"]):
            fault.append(f"{k.replace('_',' ').upper()}: {d:,} new")
        elif d>=limits["warning_errors"] or (d>=limits["warning_error_min"] and ratio is not None and ratio>=limits["warning_error_percent"]):
            errors.append(f"{k.replace('_',' ').upper()}: {d:,} new")
    for k in ("rx_discards","tx_discards"):
        if delta.get(k,0)>=limits["warning_discards"]:
            discards.append(f"{k.replace('_',' ').upper()}: {delta[k]:,} new")
    # Evaluate independent counters.
    return fault,errors,discards


def advance_counter_health(h,current,fresh,ts,generation,limits):
    """Update one port's counter health once per completed slow cycle.

    All core counters must be valid for recovery. CRC is not used.
    A missed interval or decreasing counter establishes a new baseline, never a
    fabricated delta. Partial valid intervals may raise, but not clear, health.
    """
    old=h.get("baseline")
    fresh={k for k in fresh if isinstance(current.get(k),int) and not isinstance(current[k],bool)}
    snapshot={k:current[k] for k in fresh}
    h.setdefault("counter_level","Unknown")
    h.setdefault("counter_reasons",[])
    h.setdefault("warning_streak",0)
    h.setdefault("normal_streak",0)
    h["last_counter_attempt"]=ts
    if not old or old.get("generation")!=generation:
        if CORE_COUNTERS<=fresh:
            h["baseline"]={"values":snapshot,"timestamp":ts,"generation":generation}
        h["warning_streak"]=0;h["normal_streak"]=0
        h["counter_coverage"]=False
        return
    elapsed=ts-old["timestamp"]
    nominal=limits["interval_seconds"]; tol=limits["interval_tolerance_seconds"]
    if 0 <= elapsed<nominal-tol:
        return  # A manual early sample must not shorten the 30-minute interval.
    if elapsed>nominal+tol or elapsed<0:
        if CORE_COUNTERS<=fresh:
            h["previous"]=old;h["baseline"]={"values":snapshot,"timestamp":ts,"generation":generation}
        h["warning_streak"]=0;h["normal_streak"]=0;h["counter_coverage"]=False
        return
    prior=old["values"]
    required=set(CORE_COUNTERS)
    decreased={k for k in fresh & set(prior) if snapshot[k]<prior[k]}
    delta={k:snapshot[k]-prior[k] for k in fresh & set(prior) if k not in decreased}
    complete=required<=set(delta) and not (required & decreased)
    # A full fresh sample establishes a new baseline even after a reset/rollover.
    if CORE_COUNTERS<=fresh:
        h["previous"]=old;h["baseline"]={"values":snapshot,"timestamp":ts,"generation":generation}
    h["last_delta"]=delta;h["last_interval_seconds"]=elapsed;h["counter_coverage"]=complete
    if decreased:
        # A reset or rollover is not evidence of a good or bad 30-minute interval.
        h["warning_streak"]=0;h["normal_streak"]=0;h["counter_coverage"]=False
        return
    fault,errors,discards=threshold_level(delta,limits)
    # If packet counters reset, percentages for that direction are omitted by
    # threshold_level; valid independent absolute errors still provide evidence.
    level=h["counter_level"]
    if fault:
        h.update(counter_level="Fault",counter_reasons=fault+errors+discards,normal_streak=0)
        h["warning_streak"]=0
    elif errors or discards:
        h["normal_streak"]=0
        h["warning_streak"]=h["warning_streak"]+1 if errors and complete else 0
        if level=="Fault" or h["warning_streak"]>=limits["warning_intervals_to_fault"]:
            h["counter_level"]="Fault"
            h["counter_reasons"]=errors+discards+(["Error warning persisted for three valid intervals"] if h["warning_streak"]>=limits["warning_intervals_to_fault"] else ["Counter fault awaiting recovery"])
        else:
            h["counter_level"]="Warning";h["counter_reasons"]=errors+discards
    elif complete:
        h["warning_streak"]=0
        if level=="Fault":
            h.update(counter_level="Warning",counter_reasons=["Recovering from counter fault"],normal_streak=0)
        elif level=="Warning":
            h["normal_streak"]+=1
            if h["normal_streak"]>=limits["recovery_intervals"]:
                h.update(counter_level="Healthy",counter_reasons=[],normal_streak=0)
        else:
            h.update(counter_level="Healthy",counter_reasons=[],normal_streak=0)
    else:
        # Missing or reset data never increments recovery or escalation.
        h["warning_streak"]=0;h["normal_streak"]=0


def optical_alarm(v,low_alarm,low_warn,high_warn,high_alarm):
    xs=(v,low_alarm,low_warn,high_warn,high_alarm)
    if any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) for x in xs):
        return None
    if not low_alarm<=low_warn<=high_warn<=high_alarm:
        return None
    if v<=low_alarm: return "Low Alarm"
    if v>=high_alarm: return "High Alarm"
    if v<=low_warn: return "Low Warning"
    if v>=high_warn: return "High Warning"
    return "Normal"


def normalized(s):
    return re.sub(r"[^a-z0-9]","",s.lower()) if isinstance(s,str) else ""


def poe_reference(port,values,profile):
    def positive(x):
        return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>0
    manual=profile.get("device_max_watts",{}).get(str(port))
    requested=values.get("poe_device_requested_power")
    cls=values.get("poe_class")
    maximum=profile.get("poe_class_max_watts",{}).get(str(cls)) if isinstance(cls,int) and not isinstance(cls,bool) else None
    limit=values.get("poe_limit")
    for x in (manual,requested,maximum,limit):
        if positive(x):
            return min(x,limit) if positive(limit) else x
    return None


def evaluate_health(port,v,h,ts):
    """Evaluate explicit diagnostic signals and persistent counter state."""
    admin=v.get("admin_status");link=v.get("status")
    faults=[];warnings=[]
    if v.get("loopback_enabled")!="Disabled" and normalized(v.get("loopback_state")) in ("loop","loopback","loopdetected","loopbackdetected","yes","detected"):
        faults.append("Loop detected")
    if v.get("dldp_enabled")!="Disabled" and v.get("dldp_neighbor")=="Unidirectional":
        faults.append("DLDP unidirectional link")
    if v.get("poe_status") in POE_FAULTS:
        faults.append("PoE: "+v["poe_status"])
    if normalized(v.get("stp_fault")) in ("fault","error","detected","yes","true"):
        faults.append("Explicit STP fault")
    if port["medium"]=="sfp":
        if normalized(v.get("optical_tx_fault")) in ("yes","true","fault","txfault","1","asserted"):
            faults.append("Optical transmitter fault")
        if link=="Connected" and normalized(v.get("optical_loss_signal")) in ("yes","true","loss","los","1","asserted","lossofsignal"):
            faults.append("Optical loss of signal")
        if link=="Connected" and normalized(v.get("optical_module_status")) in ("notready","datanotready","fault","error"):
            faults.append("Optical module not ready")
        for k in OPTICAL_METRICS:
            a=v.get("optical_"+k+"_alarm")
            # Low receive power on an intentionally unconnected SFP is no signal,
            # not a failed cable or optical link. An explicit TX/module fault still counts.
            if k=="rx_power" and link!="Connected" and not port.get("expected_optical_link",False) and isinstance(a,str) and a.startswith("Low"):
                continue
            if a and a.endswith("Alarm"):
                faults.append(k.replace("_"," ").title()+": "+a)
            elif a and a.endswith("Warning"):
                warnings.append(k.replace("_"," ").title()+": "+a)
    # Disconnected ports never contribute cable warnings or faults.
    if port["medium"]=="copper" and link=="Connected":
        pairs=[(p,v.get("cable_"+p.lower()+"_status")) for p in "ABCD"]
        if not any(s is not None for _,s in pairs):
            pairs=[("",v.get("cable_status_single") or v.get("cable_status"))]
        speed=v.get("speed")
        data_pairs=port.get("data_pairs_100",[])
        for p,s in pairs:
            ns=normalized(s); label="Cable"+(" pair "+p if p else "")
            if ns in ("short","shortcircuit"):
                faults.append(label+": Short")
            elif ns in ("openshort","shortopen","crosstalk"):
                warnings.append(label+": "+str(s))
            elif ns=="open" and (isinstance(speed,(int,float)) and speed>=1_000_000_000 or p in data_pairs or not p):
                warnings.append(label+": Open")
    counter=h.get("counter_level","Unknown")
    if counter=="Fault": faults.extend(h.get("counter_reasons",[]))
    if counter=="Warning": warnings.extend(h.get("counter_reasons",[]))
    if admin=="Disabled":
        status="Disabled"; reasons=[]
    elif faults:
        status="Fault";reasons=faults+warnings
    elif warnings:
        status="Warning";reasons=warnings
    elif link in ("Disconnected","Not Present","Lower Layer Down","Dormant") and admin=="Enabled":
        status="Idle";reasons=[]
    elif admin!="Enabled" or link!="Connected" or counter!="Healthy" or not h.get("counter_coverage",False):
        status="Unknown";reasons=["Insufficient current health information"]
    else:
        status="Healthy";reasons=[]
    if h.get("status")!=status:
        h["last_status_change"]=ts
    h["status"]=status;h["reasons"]=list(dict.fromkeys(reasons))
    return status,h["reasons"]


class Backend:
    def __init__(self,profile,cache,transport,config_dir,notify=None,clock=time.time,sleep=asyncio.sleep):
        self.profile=validate_profile(profile)
        self.cache=cache; self.transport=transport; self.dir=Path(config_dir)
        self.notify=notify or (lambda:None); self.clock=clock; self.sleep=sleep
        self.ports={p["number"]:p for p in profile["ports"]}
        self.fieldmap={(f["scope"],f["key"]):f for f in profile["fields"]}
        self.cpu=self.fieldmap[("switch","cpu_5_seconds")]
        self.uptime=self.fieldmap[("switch","uptime")]
        self.jobs={}; self.turns=deque(); self.sessions={}; self.session_sequences={}
        self.next_due={}; self.anchor=clock(); self.started=False; self.stopping=False
        self.paused_until=0; self.pause_reason=None; self.state="Starting"
        self.startup_failures=0; self.last_failure=None; self.last_guard=None
        self.wakeup=asyncio.Event(); self.task=None; self._save_lock=asyncio.Lock()
        self.viewer_active=False; self.ready_ports=set(); self.poe_ready=set(); self.link_attempts={}; self.poe_attempts={}; self.resume_due={}; self.regular_failures=0
        self._reboot_detected=False; self._priority_streak=0; self._last_priority=None
        self._last_config=None
        # Old cache may contain CRC baselines; do not carry their warnings forward.
        for k in list(self.cache.data["values"]):
            if k.endswith(".crc_errors"): self.cache.data["values"].pop(k,None)
        for h in self.cache.data["health"].values():
            h.pop("crc_seen",None)
            for k in ("baseline","previous","last_delta"):
                if isinstance(h.get(k),dict):
                    h[k].pop("crc_errors",None)
                    if isinstance(h[k].get("values"),dict): h[k]["values"].pop("crc_errors",None)
            if any("CRC" in str(r).upper() for r in h.get("counter_reasons",[])):
                h.update(counter_level="Unknown",counter_reasons=[],counter_coverage=False,warning_streak=0,normal_streak=0)
        self.reset_schedule(self.anchor)

    def reset_schedule(self,anchor):
        self.anchor=anchor
        self.next_due={}
        # Fixed staggered per-port slots; skipped slots are not compressed.
        # All intervals are multiples of the fast interval. Place slow phases
        # halfway and rare phases a quarter of the way between fast slots.
        # Distinct nominal phases avoid category collisions; the one worker
        # still serializes any work delayed by I/O or explicit requests.
        spacing=GROUPS["fast"][1]/(len(self.ports)+1)
        for g,(_,period) in GROUPS.items():
            units=[None]+list(self.ports)
            if g=="infrequent": units=list(self.ports)
            for i,p in enumerate(units):
                ideal=period*i/len(units)
                phase=ideal if g=="fast" else (math.floor(ideal/spacing+1e-9)+(.5 if g=="slow" else .25))*spacing
                self.next_due[(g,p)]=anchor+phase

    def field_value(self,scope,k,p=None):
        return self.cache.get(value_key(scope,k,p))

    def port_values(self,p):
        return {f["key"]:self.field_value("port",f["key"],p) for f in self.profile["fields"]
                if f["scope"]=="port" and applicable(f,self.ports[p])}

    def snapshot_switch(self):
        return {f["key"]:self.field_value("switch",f["key"]) for f in self.profile["fields"] if f["scope"]=="switch"}

    def expanded_lags(self,rows):
        membership={p:self.field_value("port","lag_membership",p) for p in self.ports}
        complete=all(v is not None and (lag_id(v) is not None or v in ("---","","None","--")) for v in membership.values())
        result=[]
        for row in rows:
            r=dict(row)
            from_ports=[p for p,v in membership.items() if lag_id(v)==r.get("id")]
            if from_ports or isinstance(r.get("members"),list):
                # Configured table membership and observed per-port membership are
                # distinct evidence. Preserve both; do not drop inactive members.
                r["members_reported"]=r.get("members")
                r["members"]=sorted(set(from_ports)|set(r.get("members") or []))
            elif complete and str(r.get("members_raw","")).strip() in ("0", "---", ""):
                r["members"]=[]
            result.append(r)
        return result

    def expanded_vlans(self,rows,lags):
        groups={r.get("id"):r.get("members") for r in self.expanded_lags(lags or [])}
        result=[]
        for row in rows:
            r=dict(row)
            for k in ("tagged","untagged"):
                ports=r.get(k);group_ids=r.get(k+"_lags",[])
                if ports is None or group_ids is None or any(groups.get(g) is None for g in group_ids):
                    r[k]=None
                else:
                    r[k]=sorted(set(ports)|{p for g in group_ids for p in groups[g]})
            result.append(r)
        return result

    def snapshot_topology(self):
        out={t["key"]:self.cache.get("table."+t["key"]) for t in self.profile["tables"]}
        out["ok"]=out.get("vlans") is not None and out.get("lags") is not None
        if out.get("vlans") is not None:
            out["vlans"]=self.expanded_vlans(out["vlans"],out.get("lags"))
        if out.get("lags") is not None:
            out["lags"]=self.expanded_lags(out["lags"])
        out["port_settings"]=[{ "port":p,**{k:self.field_value("port",k,p) for k in ("pvid","acceptable_frames","ingress_filtering","vlan_priority")}} for p in self.ports]
        out["lacp_ports"]=None
        if out.get("lags") is not None:
            dynamic={r["id"] for r in out["lags"] if r.get("type")=="Dynamic"}
            members={p:r["id"] for r in out["lags"] if r.get("type")=="Dynamic" for p in (r.get("members") or [])}
            rows=[];unknown=False
            for p in self.ports:
                group=lag_id(self.field_value("port","lacp_channel",p))
                group=group if group in dynamic else members.get(p)
                if group is None:
                    continue
                rows.append({"port":p,"group":group,"priority":self.field_value("port","lacp_priority",p),"status":self.field_value("port","lacp_status",p)})
            if any(r.get("type")=="Dynamic" and r.get("members") is None for r in out["lags"]):unknown=True
            out["lacp_ports"]=None if unknown and not rows else rows
        return out

    async def persist(self):
        # Serialize disk writers even on cancellation. Each wire batch is
        # committed atomically; suspended/failed jobs retain the previous data.
        async with self._save_lock:
            task=asyncio.create_task(asyncio.to_thread(self.cache.save))
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                try:await task
                except OSError:pass
                raise
            except OSError as exc:
                self.state="Cache write failed"
                _LOGGER.error("JetStream cache write failed: %s",type(exc).__name__)
        self.notify()

    async def error(self,stage,exc):
        self.last_failure=utc(self.clock())
        # Never include configuration dictionaries, credentials, arbitrary exception reprs or traceback.
        detail=str(exc) if isinstance(exc,PollError) else type(exc).__name__
        msg=f"{self.last_failure}\nStage: {stage}\nError: {detail}\n"
        try:
            await asyncio.to_thread(atomic_text,self.dir/"jetstream_topology_error.txt",msg)
        except OSError:
            _LOGGER.error("Unable to save JetStream error report")
        _LOGGER.warning("JetStream %s: %s",stage,detail)

    def pause(self,reason):
        self.pause_reason=reason;self.paused_until=self.clock()+120;self.state="Suspended"

    async def guard(self):
        """Exactly one fresh CPU read before every regular request.
        No other requests are made if CPU is >50%, unavailable, or a scan is running.
        """
        now=self.clock()
        if now<self.paused_until:
            return False
        if await asyncio.to_thread((self.dir/".jetstream_mib_walk.lock").exists):
            self.pause("MIB discovery lock present")
            await self.persist();return False
        try:
            raw=(await self.transport.get([self.cpu["oid"]]))[self.cpu["oid"]]
            cpu=decode(raw,self.cpu)
            if cpu is MISSING or not isinstance(cpu,(int,float)) or not 0<=cpu<=100:
                raise PollError("CPU utilization unavailable")
            ts=self.clock();self.last_guard=ts
            self.cache.put("switch.cpu_5_seconds",cpu,ts)
            if cpu>50:
                self.pause("CPU above 50%")
                await self.persist();return False
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            self.pause("CPU readiness unavailable")
            await self.error("CPU readiness",exc)
            await self.persist();return False
        self.pause_reason=None;self.paused_until=0;self.state="Running"
        return True

    def handle_uptime(self,raw,ts):
        """Use actual polled sysUpTime, not a locally extrapolated sensor value."""
        if not isinstance(raw,int) or not 0<=raw<2**32:
            return False
        b=self.cache.data["boot"]
        prior=b.get("ticks");prior_ts=b.get("observed_at")
        reboot=False
        if isinstance(prior,int) and isinstance(prior_ts,(int,float)):
            elapsed=ts-prior_ts
            if 0<=elapsed<2**32/100:
                expected=(prior+round(elapsed*100))%(2**32)
                # Tolerate modest device clock drift and scheduling jitter. Near-wrap
                # progression is not a reboot. A large backwards jump is.
                diff=min(abs(raw-expected),2**32-abs(raw-expected))
                tolerance=max(3000,round(elapsed*100*.005))
                if diff>tolerance and (raw<prior or raw/100<elapsed-30):
                    reboot=True
        if reboot:
            b["generation"]=int(b.get("generation",0))+1
            b["last_reboot_detected"]=ts
            for h in self.cache.data["health"].values():
                h.pop("baseline",None);h.pop("previous",None);h.pop("last_delta",None)
                h["warning_streak"]=0;h["normal_streak"]=0;h["counter_coverage"]=False
                # Retain the prior displayed state; do not carry its historical counter fault into new hardware epoch.
                h["counter_level"]="Unknown";h["counter_reasons"]=[]
            self._reboot_detected=True
        b["ticks"]=raw;b["observed_at"]=ts
        self.cache.put("switch.uptime",raw/100,ts,raw=raw)
        return reboot

    def active_viewers(self):
        now=self.clock()
        self.sessions={k:t for k,t in self.sessions.items() if t>now}
        self.session_sequences={k:v for k,v in self.session_sequences.items() if v[1]>now}
        return len(self.sessions)

    def viewer(self,session,active,sequence):
        now=self.clock(); old=self.session_sequences.get(session)
        if old is not None and sequence<=old[0]: return
        self.session_sequences[session]=(sequence,now+300)
        if active:self.sessions[session]=now+90
        else:self.sessions.pop(session,None)
        self.wakeup.set()

    def entries(self,fields,p=None):
        scope="switch" if p is None else "port"
        out=[]
        for k in dict.fromkeys(fields):
            f=self.fieldmap.get((scope,k))
            if f and f.get("oid") and (p is None or applicable(f,self.ports[p])):
                out.append((f["oid"] if p is None else port_oid(f,self.ports[p]),value_key(scope,k,p),f,p))
        return out

    def batch(self,entries):
        byoid={}
        for e in entries:byoid.setdefault(e[0],[]).append(e)
        keys=list(byoid); n=self.profile["protocol"]["max_varbinds"]
        return [("get",[e for oid in keys[i:i+n] for e in byoid[oid]]) for i in range(0,len(keys),n)]

    def new_job(self,key,group,work,priority,port=None,automatic=False,requested=None):
        if key in self.jobs:return self.jobs[key]
        job=Job(group,deque(work),generation=self.cache.data["boot"].get("generation",0),started=self.clock())
        job.key=key;job.priority=priority;job.port=port;job.automatic=automatic
        job.requested=self.clock() if requested is None else requested
        job.done=asyncio.get_running_loop().create_future();job.not_before=0
        job.wanted=set();job.skipped=set();job.read_values={};job.counter_sample=False
        self.jobs[key]=job;self.turns.append(key);self.wakeup.set()
        return job

    def request_refresh(self,group="all",initial=False):
        # Both old compatibility service names map to one shared configuration refresh.
        key=("configuration",None)
        if key in self.jobs:return self.jobs[key]
        for j in list(self.jobs.values()):
            if j.automatic:self.cancel_job(j,"Configuration refresh")
        work=[]
        # Read uptime before any counter baselines; then administrative states.
        work+=self.batch(self.entries(["uptime"]))
        # Read the administrative state before any connection-dependent attributes.
        work+=self.batch([e for p in self.ports for e in self.entries(["admin_status"],p)])
        work+=self.batch(self.entries([f["key"] for f in self.profile["fields"] if f["scope"]=="switch" and f["group"]=="config"]))
        fields=[f["key"] for f in self.profile["fields"] if f["scope"]=="port" and f["group"]=="config" and f["key"]!="admin_status" and not f["key"].startswith("optical_")]
        work+=self.batch([e for p in self.ports for e in self.entries(fields,p)])
        work += [("table",TableWork(t)) for t in self.profile["tables"]]
        # Configuration is explicit. Finish with current eligible connection/graphic data.
        work += [("initialize_port",p) for p in self.ports]
        work += self.batch(self.entries(["uptime","system_time","cpu_5_seconds","cpu_1_minute","cpu_5_minutes","memory","poe_consumption","poe_remaining"]))
        job=self.new_job(key,"initialization" if initial else "configuration",work,2 if initial else 3)
        self.ready_ports.clear();self.poe_ready.clear();self.link_attempts.clear();self.resume_due.clear()
        self.notify()
        return job

    def due_record(self,k,period,now=None):
        r=self.cache.record(k)
        return not r or (self.clock() if now is None else now)-r["updated"]>=period

    def group_fields(self,g,p):
        scope="switch" if p is None else "port"
        return [f["key"] for f in self.profile["fields"] if f["scope"]==scope and f["group"]==g and f.get("oid")]

    def connected(self,p):
        return self.field_value("port","admin_status",p)=="Enabled" and self.field_value("port","status",p)=="Connected" and p in self.ready_ports

    def eligible(self,f,p,explicit=False):
        if p is None:return True
        k=f["key"]
        if not applicable(f,self.ports[p]):return False
        if explicit:return True
        if k=="admin_status":return True
        if f["group"]=="config":return True
        if self.field_value("port","admin_status",p)!="Enabled":return False
        if k=="status":return True
        if not self.connected(p):return False
        if k.startswith("poe_") and k!="poe_status":
            return p in self.poe_ready and self.field_value("port","poe_status",p)=="On" and not self.due_record(value_key("port","poe_status",p),21600)
        if k.startswith("lacp_"):
            return self.field_value("port","lag_type",p)=="Dynamic" and lag_id(self.field_value("port","lag_membership",p)) is not None
        return True

    def port_work(self,g,p,initialize=False):
        # Dependency phases are expanded at execution time, after fresh results.
        return [("port_gate",(g,p,initialize))]

    def enqueue_due(self):
        now=self.clock();visible=bool(self.active_viewers())
        if visible and not self.viewer_active:
            self.ready_ports.clear();self.link_attempts.clear()
            # Retain the fixed periodic phase calendar. One catch-up pass, spaced
            # across the first minute, verifies links and refreshes overdue data.
            self.resume_due={p:now+60*(i+1)/(len(self.ports)+1) for i,p in enumerate(self.ports)}
            self.resume_due[None]=now
        if not visible and self.viewer_active:
            for k,j in list(self.jobs.items()):
                if j.automatic or j.group=="on_demand":self.cancel_job(j,"No active viewers")
            self.ready_ports.clear();self.resume_due.clear()
        self.viewer_active=visible
        if not visible:return
        if ("configuration",None) in self.jobs:
            # Initialization refreshes the eligible values itself. Preserve the
            # phase calendar but never queue a duplicate catch-up burst.
            self.resume_due.clear()
            for (g,p),due in list(self.next_due.items()):
                if due<=now:
                    period=GROUPS[g][1]
                    self.next_due[(g,p)]=due+(math.floor((now-due)/period)+1)*period
            return
        for p,due in list(self.resume_due.items()):
            if now<due:continue
            del self.resume_due[p]
            if p is None:
                fs=[k for g,(_,period) in GROUPS.items() for k in self.group_fields(g,None) if self.due_record(value_key("switch",k),period)]
                if self.due_record("switch.cpu_5_seconds",60):fs.insert(0,"cpu_5_seconds")
                work=self.batch(self.entries(fs))
            elif self.field_value("port","admin_status",p)=="Enabled":
                work=self.port_work("resume",p)
            else:work=[]
            if work:self.new_job(("resume",p),"resume",work,5,port=p,automatic=True)
        for p in self.ports:
            # A dependency catch-up is separate from the fixed calendar. An
            # early rare slot must not skip a PoE eligibility check for 6 hours.
            if self.ports[p].get("poe") and self.connected(p) and p not in self.resume_due and all((q,p) not in self.jobs for q in ("resume","infrequent","poe_gate")) and now<self.next_due[("infrequent",p)]:
                if self.due_record(value_key("port","poe_status",p),21600) and (p not in self.poe_attempts or now-self.poe_attempts[p]>=21600):
                    self.new_job(("poe_gate",p),"infrequent",self.batch(self.entries(["poe_status"],p))+[("poe_fields",(p,False,True,True))],5,port=p,automatic=True)
        for (g,p),due in sorted(self.next_due.items(),key=lambda item:item[1]):
            if now<due:continue
            period=GROUPS[g][1]
            # Never replay missed cycles, even after a very long suspension.
            self.next_due[(g,p)]=due+(math.floor((now-due)/period)+1)*period
            if p in self.resume_due or ("resume",p) in self.jobs or (g,p) in self.jobs:continue
            if p is None:
                fs=self.group_fields(g,None)
                if g=="fast":fs=["cpu_5_seconds"]+fs
                # Avoid an immediate duplicate of a just-completed explicit read.
                work=self.batch(self.entries([k for k in fs if self.due_record(value_key("switch",k),min(5,period))],None))
            else:
                if self.field_value("port","admin_status",p)!="Enabled":continue
                # Disconnected ports have no fast/infrequent workload. Their
                # status gate is checked by the slow slot, or a due dependency.
                if g!="slow" and not self.connected(p):continue
                work=self.port_work(g,p)
            if work:self.new_job((g,p),g,work,5,port=p,automatic=True)

    def request_read(self,scope,fields,port=None,explicit=False,tables=()):
        if scope not in ("port","switch","table"):raise ValueError("Invalid scope")
        if scope=="port" and port not in self.ports:raise ValueError("Invalid port")
        if scope!="port" and port is not None:raise ValueError("Port only valid for port scope")
        names=tuple(sorted(set(fields)))
        if not names or len(names)>128:raise ValueError("Invalid field selection")
        if scope=="table":
            specs={t["key"]:t for t in self.profile["tables"]}
            if any(k not in specs for k in names):raise ValueError("Unknown table")
            work=[("table",TableWork(specs[k])) for k in names] if explicit else [];wanted={"table."+k for k in names} if explicit else set()
        else:
            if any((scope,k) not in self.fieldmap for k in names):raise ValueError("Unknown field")
            fs=list(names)
            if not explicit:
                # Automatic/initialization fields are already shared in the cache;
                # a popup asks only for its additional on-demand fields. Config
                # fields only refresh through the explicit configuration button.
                fs=[k for k in fs if self.fieldmap[(scope,k)]["group"]=="on_demand"]
                if port is not None and "cable_distance" in fs:
                    fs.extend(k for k in ("cable_a_distance","cable_b_distance","cable_c_distance","cable_d_distance","cable_distance_single") if (scope,k) in self.fieldmap)
                if port is not None and any(k in fs for k in ("rx_speed","tx_speed")):
                    fs=list(dict.fromkeys(fs+["rx_bytes","tx_bytes"]))
            else:
                if any(not self.fieldmap[(scope,k)].get("oid") for k in fs):raise ValueError("Requested field has no direct active OID")
            es=self.entries(fs,port);wanted={value_key(scope,k,port) for k in names} if explicit else {e[1] for e in es}
            work=self.batch(es)
            if not explicit and port is not None and work:work.insert(0,("popup_gate",port))
            if not explicit and port is not None and any(k in fs for k in ("rx_speed","tx_speed")):
                work += [("speed_sample",port)]
        key=("read" if explicit else "popup",scope,port,names)
        job=self.new_job(key,"automation" if explicit else "on_demand",work,4,port=port)
        job.explicit=explicit;job.wanted=wanted
        return job

    def cancel_job(self,job,reason):
        if self.jobs.get(job.key) is job:self.jobs.pop(job.key,None)
        if not job.done.done():job.done.set_result({"complete":False,"reason":reason,"values":{},"missing":sorted(job.wanted)})

    def take_turn(self):
        ready=[k for k in self.turns if k in self.jobs and self.jobs[k].not_before<=self.clock()]
        self.turns=deque(dict.fromkeys(k for k in self.turns if k in self.jobs))
        if not ready:return None
        priority=min(self.jobs[k].priority for k in ready)
        # Allow other pending work to make progress between long refresh batches.
        if self._last_priority==priority and self._priority_streak>=4:
            lower=[self.jobs[k].priority for k in ready if self.jobs[k].priority>priority]
            if lower:priority=min(lower)
        k=next(k for k in ready if self.jobs[k].priority==priority)
        self.turns.remove(k)
        self._priority_streak=self._priority_streak+1 if self._last_priority==priority else 1
        self._last_priority=priority
        return self.jobs[k]

    async def get_step(self,job,entries):
        # Reuse any valid data fetched by another request since this job was queued.
        # A deliberate second traffic-speed sample has its own freshness cutoff.
        reuse_after=getattr(job,"sample_after",job.requested)
        pending=[]
        for e in entries:
            oid,k,f,p=e
            if job.automatic or job.group=="on_demand":
                if not self.eligible(f,p,False):job.skipped.add(k);continue
            r=self.cache.record(k)
            if r and r.get("source")=="snmp" and r["updated"]>=reuse_after:
                job.fresh.add(k);job.read_values[k]=r["value"]
                if f["key"]=="status" and p is not None:self.ready_ports.add(p)
                if f["key"]=="poe_status" and p is not None and self.connected(p):self.poe_ready.add(p)
                continue
            pending.append(e)
        if not pending:return
        if not await self.guard():raise DeferredRequest()
        if (job.automatic or job.group=="on_demand") and (not self.active_viewers() or self.jobs.get(job.key) is not job):raise ViewerEnded()
        # Revalidate after the awaited CPU guard: a manual refresh can invalidate
        # eligibility or cancel an automatic job while that guard is in flight.
        if job.automatic or job.group=="on_demand":
            eligible=[]
            for e in pending:
                _,k,f,p=e
                if not self.eligible(f,p):job.skipped.add(k);continue
                if f["key"]=="poe_status" and p is not None and p in self.poe_attempts and self.clock()-self.poe_attempts[p]<21600:
                    job.skipped.add(k);continue
                eligible.append(e)
            pending=eligible
        if not pending:return
        # The guard provides a fresh CPU result: don't request that same OID twice.
        oids=list(dict.fromkeys(e[0] for e in pending if e[0]!=self.cpu["oid"]))
        for _,_,f,p in pending:
            if p is not None and f["key"]=="status":self.link_attempts[p]=self.clock()
            if p is not None and f["key"]=="poe_status":
                self.poe_attempts[p]=self.clock();self.poe_ready.discard(p)
        reply=await self.transport.get(oids) if oids else {}
        self.regular_failures=0
        if any(e[0]==self.cpu["oid"] for e in pending):reply[self.cpu["oid"]]=self.cache.get("switch.cpu_5_seconds")
        ts=self.clock()
        for oid,k,f,p in pending:
            raw=reply.get(oid,MISSING);value=decode(raw,f)
            if value is MISSING:
                job.missing+=1
                if f["key"]=="status" and p is not None:self.ready_ports.discard(p)
                if f["key"]=="poe_status" and p is not None:self.poe_ready.discard(p)
                continue
            if f["scope"]=="switch" and f["key"]=="uptime":
                self.handle_uptime(raw,ts);job.uptime_samples+=1
            else:
                prev=self.cache.get(k)
                raw_safe=raw if isinstance(raw,(str,int,float)) else text_value(raw) if isinstance(raw,bytes) else MISSING
                self.cache.put(k,value,ts,raw=raw_safe)
                if f["key"]=="status" and p is not None:
                    self.ready_ports.add(p)
                    if value!=prev:
                        self.poe_ready.discard(p)
                        h=self.cache.data["health"].setdefault(str(p),{})
                        for q in ("baseline","previous","last_delta"):h.pop(q,None)
                        h.update(counter_level="Unknown",counter_reasons=[],counter_coverage=False,warning_streak=0,normal_streak=0)
                        if value=="Connected":
                            job.reconnected=getattr(job,"reconnected",set())|{p}
                if f["key"]=="poe_status" and p is not None and self.connected(p):self.poe_ready.add(p)
            job.fresh.add(k);job.read_values[k]=value;job.successful+=1

    def derive_value(self,scope,k,value,ts,p=None):
        # A later explicit direct MIB mapping takes precedence over a derivation.
        f=self.fieldmap.get((scope,k))
        if f is not None and not f.get("oid") and f.get("derived"):
            self.cache.derived(value_key(scope,k,p),value,ts)

    def derive(self,ts):
        s=self.snapshot_switch()
        hw=s.get("hardware_version")
        model=self.profile.get("model")
        if isinstance(hw,str) and isinstance(model,str) and (hw==model or hw.startswith(model+" ")):
            self.derive_value("switch","model",model,ts)
        else:self.derive_value("switch","model",None,ts)
        b,c=s.get("poe_budget"),s.get("poe_consumption")
        self.derive_value("switch","poe_remaining",max(0,round(b-c,12)) if isinstance(b,(int,float)) and isinstance(c,(int,float)) else None,ts)
        # Management IP is the returned interface matching the configured host,
        # not the configured host presented as a measured address.
        interfaces=self.cache.get("table.management_interfaces")
        if interfaces is not None:
            row=next((r for r in interfaces if r.get("ipv4")==self.cache.host),None)
            for k,col in (("ipv4_address","ipv4"),("subnet_mask","mask")):
                self.derive_value("switch",k,row.get(col) if row else None,ts)
            self.derive_value("switch","management_interface",f"VLAN {row['vlan_id']}" if row and isinstance(row.get("vlan_id"),int) else None,ts)
        vlans=self.cache.get("table.vlans")
        lags=self.cache.get("table.lags")
        private=self.cache.get("table.private_vlan_ports")
        if vlans is not None:vlans=self.expanded_vlans(vlans,lags)
        if lags is not None:lags=self.expanded_lags(lags)
        for p,port in self.ports.items():
            prefix=f"port.{p}.";v=self.port_values(p)
            if vlans is not None:
                for k in ("tagged","untagged"):
                    # A malformed member list is unavailable, never an empty list.
                    ids=[r["id"] for r in vlans if isinstance(r.get(k),list) and p in r[k]]
                    self.cache.derived(prefix+k+"_vlans",None if any(r.get(k) is None for r in vlans) else ids,ts)
            if lags is not None:
                lid=lag_id(v.get("lag_membership"))
                row=next((r for r in lags if r.get("id")==lid or p in (r.get("members") or [])),None)
                self.cache.derived(prefix+"lag_type",row.get("type") if row else ("None" if v.get("lag_membership") in ("---","","None") else None),ts)
            if private is not None:
                row=next((r for r in private if r.get("port")==p),None)
                self.cache.derived(prefix+"private_vlan_role",row.get("role") if row else "None",ts)
                self.cache.derived(prefix+"primary_vlan",row.get("primary_vlan") if row else None,ts)
                self.cache.derived(prefix+"secondary_vlans",row.get("secondary_vlans") if row else [],ts)
            if v.get("port_isolation") is not None:
                isolated_ports,isolated_lags=parse_membership(v["port_isolation"],set(self.ports))
                self.derive_value("port","port_isolation_members",{"ports":isolated_ports,"lags":isolated_lags} if isolated_ports is not None else None,ts,p)
            if port.get("poe"):
                ref=poe_reference(p,v,self.profile)
                watts=v.get("poe_power")
                self.cache.derived(prefix+"poe_blink_reference",ref,ts)
                self.cache.derived(prefix+"poe_blink_percentage",min(100,max(0,100*watts/ref)) if ref and isinstance(watts,(int,float)) else None,ts)
                ps=v.get("poe_status")
                self.cache.derived(prefix+"poe_faults",ps if ps in POE_FAULTS else ("None" if ps is not None else None),ts)
            if port["medium"]=="copper":
                for k in ("status","distance"):
                    parts=[(pair,v.get(f"cable_{pair.lower()}_{k}")) for pair in "ABCD"]
                    vals=[val for _,val in parts if val is not None]
                    self.derive_value("port","cable_"+k,"; ".join(f"{pair}: {val if val is not None else 'N/A'}" for pair,val in parts) if vals else v.get("cable_"+k+"_single"),ts,p)
            if port["medium"]=="sfp":
                for k in OPTICAL_METRICS:
                    k="optical_"+k
                    result=optical_alarm(v.get(k),v.get(k+"_low_alarm"),v.get(k+"_low_warning"),v.get(k+"_high_warning"),v.get(k+"_high_alarm"))
                    self.derive_value("port",k+"_alarm",result,ts,p)
            # Do not recalculate using the pre-derivation snapshot for optical alarms.
            h=self.cache.data["health"].setdefault(str(p),{})
            v=self.port_values(p)
            status,reasons=evaluate_health(port,v,h,ts)
            self.cache.derived(prefix+"health",status,ts)
            self.cache.derived(prefix+"faults",reasons,ts)

    def finish_job(self,job):
        ts=self.clock();p=job.port
        info=self.cache.data["groups"].setdefault(job.group,{})
        info.update(last_attempt=ts,last_attempt_iso=utc(ts),successful=job.successful,missing=job.missing,failed=job.failed)
        if job.successful:info["last_successful_update"]=ts
        if not job.failed and not job.missing:info["last_complete_update"]=ts
        info["status"]="Complete" if not job.failed and not job.missing else "Partial" if job.fresh else "Unavailable"
        self.jobs.pop(job.key,None)
        if job.key==("configuration",None):self._last_config=ts
        values={k:job.read_values[k] for k in job.wanted if k in job.read_values}
        missing=sorted(job.wanted-set(values))
        if not job.done.done():job.done.set_result({"complete":not missing and not job.failed and not job.missing,"values":values,"missing":missing,"failed_batches":job.failed,"finished_at":utc(ts)})

    def prepend(self,job,work):
        job.work.extendleft(reversed(work))

    async def step(self,job):
        # A viewer can disappear while a request is running. Never start another
        # automatic request after the current one has finished in that case.
        if (job.automatic or job.group=="on_demand") and not self.active_viewers():
            self.cancel_job(job,"No active viewers");return
        if not job.work:
            self.finish_job(job);self.derive(self.clock());await self.persist();return
        kind,w=job.work[0]
        try:
            if kind=="get":
                await self.get_step(job,w);job.work.popleft()
            elif kind=="table":
                if not await self.guard():raise DeferredRequest()
                if (job.automatic or job.group=="on_demand") and (not self.active_viewers() or self.jobs.get(job.key) is not job):raise ViewerEnded()
                done=await w.step(self.transport,self.profile["protocol"]["bulk_repetitions"])
                self.regular_failures=0
                if done:
                    rows=w.rows(list(self.ports.values()));k="table."+w.spec["key"]
                    self.cache.put(k,rows,self.clock());job.fresh.add(k);job.read_values[k]=rows;job.successful+=1;job.work.popleft()
            elif kind=="initialize_port":
                p=w;job.work.popleft()
                if self.field_value("port","admin_status",p)=="Enabled":
                    self.prepend(job,[("port_gate",("initialize",p,True))])
            elif kind=="popup_gate":
                p=w;job.work.popleft()
                if self.field_value("port","admin_status",p)=="Enabled" and (p not in self.link_attempts or self.clock()-self.link_attempts[p]>=1800):
                    self.ready_ports.discard(p);self.prepend(job,self.batch(self.entries(["status"],p)))
            elif kind=="port_gate":
                g,p,initial=w;job.work.popleft()
                if self.field_value("port","admin_status",p)=="Enabled":
                    k=value_key("port","status",p)
                    needed=initial or (g=="slow" and (p not in self.link_attempts or self.clock()-self.link_attempts[p]>=5)) or (p not in self.link_attempts and p not in self.ready_ports) or (p in self.link_attempts and self.clock()-self.link_attempts[p]>=1800) or (p not in self.link_attempts and self.due_record(k,1800))
                    if needed:
                        self.ready_ports.discard(p)
                        self.prepend(job,self.batch(self.entries(["status"],p))+[("port_fields",(g,p,initial))])
                    else:self.prepend(job,[("port_fields",(g,p,initial))])
            elif kind=="port_fields":
                g,p,initial=w;job.work.popleft()
                if self.connected(p):
                    new_link=p in getattr(job,"reconnected",set())
                    groups=("fast","slow","infrequent") if initial or new_link or g=="resume" else (g,)
                    fields=[]
                    for q in groups:
                        fields.extend(k for k in self.group_fields(q,p) if k not in ("status","poe_status","poe_class","poe_power") and (initial or new_link or self.due_record(value_key("port",k,p),GROUPS[q][1] if g=="resume" else 5)))
                    work=[]
                    sample_counters="slow" in groups and any(k in COUNTERS for k in fields)
                    if sample_counters:
                        generation=self.cache.data["boot"].get("generation",0)
                        # A fresh system-level uptime sample is shared by all ports.
                        # No separate uptime polling per port.
                    # Optical thresholds are configuration. Fetch only on HA
                    # initialization or manual refresh, and only for active SFPs.
                    if initial and self.ports[p]["medium"]=="sfp":
                        th=[f["key"] for f in self.profile["fields"] if f["scope"]=="port" and f["group"]=="config" and f["key"].startswith("optical_") and f.get("oid")]
                        work+=self.batch(self.entries(th,p))
                    poe_gate=False
                    if self.ports[p].get("poe"):
                        poe_gate="infrequent" in groups and (initial or (self.due_record(value_key("port","poe_status",p),21600) and (p not in self.poe_attempts or self.clock()-self.poe_attempts[p]>=21600)))
                        if not poe_gate and "fast" in groups and self.eligible(self.fieldmap[("port","poe_power")],p) and (initial or new_link or self.due_record(value_key("port","poe_power",p),60 if g=="resume" else 5)):
                            fields.append("poe_power")
                    work+=self.batch(self.entries(fields,p))
                    if sample_counters:work.append(("counter_finish",(p,generation)))
                    if poe_gate:
                        work+=self.batch(self.entries(["poe_status"],p))
                        work+=[("poe_fields",(p,initial,True,"fast" in groups or "infrequent" in groups))]
                    elif self.ports[p].get("poe") and "infrequent" in groups:
                        work+=[("poe_fields",(p,initial,True,False))]
                    self.prepend(job,work)
            elif kind=="poe_fields":
                p,initial,rare,fast=w;job.work.popleft()
                if self.connected(p) and p in self.poe_ready and self.field_value("port","poe_status",p)=="On" and not self.due_record(value_key("port","poe_status",p),21600):
                    fs=[]
                    if rare and (initial or self.due_record(value_key("port","poe_class",p),21600 if job.group=="resume" else 5)):fs.append("poe_class")
                    if fast and (initial or self.due_record(value_key("port","poe_power",p),60 if job.group=="resume" else 5)):fs.append("poe_power")
                    self.prepend(job,self.batch(self.entries(fs,p)))
            elif kind=="counter_finish":
                p,generation=w;job.work.popleft()
                u=self.cache.record("switch.uptime")
                if u and self.clock()-u["updated"]<=GROUPS["slow"][1]+60 and generation==self.cache.data["boot"].get("generation",0):
                    h=self.cache.data["health"].setdefault(str(p),{})
                    fresh={k for k in COUNTERS if value_key("port",k,p) in job.fresh}
                    advance_counter_health(h,self.port_values(p),fresh,self.clock(),generation,self.profile["counter_health"])
            elif kind=="speed_sample":
                p=w;job.work.popleft()
                if self.connected(p):
                    first={k:self.cache.record(value_key("port",k,p)) for k in ("rx_bytes","tx_bytes")}
                    if all(r and value_key("port",k,p) in job.fresh for k,r in first.items()):
                        job.speed_first=first;job.not_before=self.clock()+2;job.sample_after=job.not_before
                        self.prepend(job,self.batch(self.entries(["rx_bytes","tx_bytes"],p))+[("speed_finish",p)])
            elif kind=="speed_finish":
                p=w;job.work.popleft()
                for k,r in job.speed_first.items():
                    cur=self.cache.record(value_key("port",k,p))
                    if cur and cur["updated"]>=job.sample_after and cur["generation"]==r["generation"] and cur["value"]>=r["value"] and cur["updated"]>r["updated"]:
                        self.cache.derived(value_key("port",k.replace("bytes","speed"),p),round(8*(cur["value"]-r["value"])/(cur["updated"]-r["updated"])),self.clock())
            else:raise RuntimeError("Unknown scheduler work item")
        except ViewerEnded:
            self.cancel_job(job,"No active viewers");return
        except DeferredRequest:
            if self.jobs.get(job.key) is job:self.turns.append(job.key)
            return
        except asyncio.CancelledError:raise
        except Exception as exc:
            job.failed+=1;job.work.popleft();await self.error(job.group+" "+kind,exc)
            self.regular_failures+=1
            if self.regular_failures>=3:
                self.pause("Three consecutive regular request failures");self.regular_failures=0
            if kind=="get":
                for _,k,f,p in w:
                    if f["key"]=="status" and p is not None:self.ready_ports.discard(p)
                    if f["key"]=="poe_status" and p is not None:self.poe_ready.discard(p)
        if self.jobs.get(job.key) is not job:
            self.derive(self.clock());await self.persist();return
        if job.work:self.turns.append(job.key)
        else:self.finish_job(job)
        # Only persist after actual wire steps or job completion, not after
        # expanding a local dependency. One writer; cached data survives failures.
        if kind in ("get","table","speed_finish","counter_finish") or not job.work:
            self.derive(self.clock());await self.persist()

    async def wait(self,seconds):
        self.wakeup.clear()
        try:await asyncio.wait_for(self.wakeup.wait(),timeout=max(.01,seconds))
        except asyncio.TimeoutError:pass

    async def run(self):
        self.state="Startup delay";self.notify()
        try:
            deadline=self.anchor+180
            while self.clock()<deadline and not self.jobs and not self.active_viewers() and not self.stopping:
                await self.wait(min(90,deadline-self.clock()))
            if ("configuration",None) not in self.jobs:self.request_refresh(initial=True)
            else:self.jobs[("configuration",None)].priority=2
            self.started=True
            while not self.stopping:
                self.enqueue_due()
                if not self.jobs:
                    self.state="Running" if self.active_viewers() else "Idle - no viewers"
                    self.notify()
                    due=min([*self.next_due.values(),*self.resume_due.values()]) if self.active_viewers() else self.clock()+90
                    expiry=min(self.sessions.values(),default=self.clock()+90)
                    await self.wait(min(90,max(.01,due-self.clock()),max(.01,expiry-self.clock())))
                    continue
                if self.clock()<self.paused_until:
                    await self.wait(min(90,self.paused_until-self.clock()));continue
                job=self.take_turn()
                if job:await self.step(job);await asyncio.sleep(0)
                else:await self.wait(min(1,max(.01,min(j.not_before for j in self.jobs.values())-self.clock())))
        except asyncio.CancelledError:raise
        finally:
            for j in list(self.jobs.values()):self.cancel_job(j,"Backend stopped")
            self.transport.close();self.state="Stopped";await self.persist()

    def schedule_capacity(self):
        counts={}
        for g,(_,period) in GROUPS.items():
            fields=[f for f in self.profile["fields"] if f.get("oid") and (f["group"]==g or g=="fast" and f["group"]=="guard")]
            n=sum(1 if f["scope"]=="switch" else sum(applicable(f,p) for p in self.ports.values()) for f in fields)
            counts[g]={"interval_seconds":period,"values_per_cycle":n,"values_per_day":n*86400//period}
        return counts

    def status_snapshot(self):
        return {"version":VERSION,"schedule_capacity":self.schedule_capacity(),"profile":self.profile["profile_id"],"active_viewers":self.active_viewers(),
                "pause_reason":self.pause_reason,"next_cpu_check":utc(self.paused_until) if self.paused_until else None,
                "last_cpu_check":utc(self.last_guard) if self.last_guard else None,"last_failure":self.last_failure,
                "schedule_epoch":utc(self.anchor),"last_configuration_refresh":utc(self._last_config) if self._last_config else None,
                "next_due":{g:utc(min(v for (q,p),v in self.next_due.items() if q==g)) for g in GROUPS} if self.active_viewers() else {},
                "groups":{k:dict(v) for k,v in self.cache.data["groups"].items()},"active_groups":sorted(set(j.group for j in self.jobs.values())),
                "pending_jobs":len(self.jobs),"cache_saved_at":utc(self.cache.data["saved_at"]) if self.cache.data["saved_at"] else None,
                "boot_generation":self.cache.data["boot"].get("generation",0)}


class DeferredRequest(Exception):
    """CPU/lock protection deferred the current operation; do not lose it."""


class ViewerEnded(Exception):
    """The viewing lease disappeared during a CPU protection request."""


# Home Assistant platform adapter. The pure backend above can be tested without HA.
try:
    import voluptuous as vol
    from homeassistant.components.sensor import PLATFORM_SCHEMA as SENSOR_PLATFORM_SCHEMA, SensorEntity
    from homeassistant.const import EVENT_HOMEASSISTANT_STOP, EVENT_HOMEASSISTANT_STARTED
    from homeassistant.core import callback, SupportsResponse
    from homeassistant.helpers import config_validation as cv
except ImportError:
    SENSOR_PLATFORM_SCHEMA=None

if SENSOR_PLATFORM_SCHEMA is not None:
    PLATFORM_SCHEMA=SENSOR_PLATFORM_SCHEMA.extend({
        vol.Required("host"):cv.string,
        vol.Optional("port",default=161):vol.All(vol.Coerce(int),vol.Range(min=1,max=65535)),
        vol.Required("username"):cv.string,
        vol.Required("auth_key"):cv.string,
        vol.Required("priv_key"):cv.string,
        vol.Optional("auth_protocol",default="sha"):vol.In(["sha","md5"]),
        vol.Optional("priv_protocol",default="des"):vol.In(["des","aes"]),
        vol.Optional("profile",default="jetstream_profile.json"):cv.string,
        vol.Optional("cache",default="jetstream_cache.json"):cv.string,
        vol.Optional("entity_prefix",default="jetstream"):cv.string,
    })

    class SharedSensor(SensorEntity):
        _attr_should_poll=False
        _attr_available=True
        def __init__(self,backend,prefix,suffix,key=None,unit=None,mode=None,port=None):
            self.backend=backend;self.key=key;self.mode=mode;self.port=port
            self._attr_unique_id=f"{prefix}_{suffix}"
            self.entity_id=f"sensor.{prefix}_{suffix}"
            self._attr_name=(prefix+" "+suffix).replace("_"," ").title()
            self._attr_native_unit_of_measurement=unit
            self._last=None;self._ready=False
            self.refresh(force=True,write=False)

        @callback
        def refresh(self,force=False,write=True):
            attrs={}
            if self.mode=="status":
                state=self.backend.state;attrs=self.backend.status_snapshot()
            elif self.mode=="port":
                attrs=self.backend.port_values(self.port)
                state=attrs.get("health")
                attrs={**attrs,"port":self.port,"medium":self.backend.ports[self.port]["medium"],"poe_capable":bool(self.backend.ports[self.port].get("poe"))}
            elif self.mode=="system":
                attrs={**self.backend.snapshot_switch(), **presentation_labels(self.backend.profile)};state=attrs.get("model") or attrs.get("system_name")
            elif self.mode=="topology":
                attrs=self.backend.snapshot_topology()
                state="Available" if any(attrs.get(k) is not None for k in ("vlans","lags","private_vlans")) else None
            else:
                state=self.backend.cache.get(self.key)
                if self._attr_native_unit_of_measurement and not isinstance(state,(int,float)):
                    state=None
                if isinstance(state,(dict,list)) or state is not None and len(str(state))>255:
                    attrs["value"]=state
                    state=len(state) if isinstance(state,(dict,list)) else "See attributes"
            # Avoid writing new HA states for unchanged cached data. The full
            # precise values, timestamps and health counters remain in JSON.
            snapshot=(state,attrs)
            if not force and snapshot==self._last:return
            self._last=snapshot
            self._attr_native_value=state
            self._attr_extra_state_attributes=attrs
            if write and self._ready:
                self.async_write_ha_state()

        async def async_added_to_hass(self):
            await super().async_added_to_hass()
            self._ready=True
            self.refresh(force=True,write=False)

        async def async_will_remove_from_hass(self):
            self._ready=False
            await super().async_will_remove_from_hass()

    async def async_setup_platform(hass,config,async_add_entities,discovery_info=None):
        prefix=config["entity_prefix"]
        if not re.fullmatch(r"[a-z0-9_]+",prefix):
            _LOGGER.error("Invalid JetStream entity prefix");return
        if hass.data.get(DOMAIN):
            _LOGGER.error("Only one JetStream backend instance is permitted in this release");return
        try:
            profile_path=Path(hass.config.path(config["profile"]))
            profile=await hass.async_add_executor_job(lambda:validate_profile(json.loads(profile_path.read_text(encoding="utf-8"))))
            cache=Cache(hass.config.path(config["cache"]),profile,config["host"])
            await hass.async_add_executor_job(cache.load,hass.config.path("jetstream_topology_cache.json"))
        except Exception as exc:
            _LOGGER.error("JetStream profile/cache setup failed: %s",type(exc).__name__);return
        entities=[]
        @callback
        def publish():
            for entity in entities:
                if entity._ready:
                    entity.refresh()
        backend=Backend(profile,cache,SnmpTransport(config,profile),hass.config.config_dir,publish)
        # Derive imported topology without contacting the switch. Health values
        # already stored in cache remain available through the initial delay.
        if not cache.data["saved_at"]:
            backend.derive(time.time())
        for f in profile["fields"]:
            if f["kind"]=="list":continue  # structured lists live on the port sensor
            if f["scope"]=="switch":
                entities.append(SharedSensor(backend,prefix,"switch_"+f["key"],value_key("switch",f["key"]),f.get("unit")))
            else:
                for p in backend.ports.values():
                    if applicable(f,p):
                        entities.append(SharedSensor(backend,prefix,f"port_{p['number']}_{f['key']}",value_key("port",f["key"],p["number"]),f.get("unit")))
        for p in backend.ports:
            entities.append(SharedSensor(backend,prefix,f"port_{p}",mode="port",port=p))
        entities.extend([SharedSensor(backend,prefix,"system",mode="system"),SharedSensor(backend,prefix,"topology",mode="topology"),SharedSensor(backend,prefix,"backend_status",mode="status")])
        hass.data[DOMAIN]=backend
        async_add_entities(entities)

        from homeassistant.exceptions import ServiceValidationError

        async def refresh_service(call):
            backend.request_refresh()
        hass.services.async_register(DOMAIN,"refresh",refresh_service,
            schema=vol.Schema({vol.Optional("group",default="all"):vol.In(["all","config","static"])}))

        async def viewer_service(call):
            # Bind lease to authenticated HA user as well as client tab ID.
            session=(call.context.user_id or "local")+":"+call.data["session"]
            backend.viewer(session,call.data["active"],call.data["sequence"])
        hass.services.async_register(DOMAIN,"viewer",viewer_service,schema=vol.Schema({
            vol.Required("session"):vol.All(str,vol.Length(min=1,max=128)),
            vol.Required("active"):cv.boolean,vol.Required("sequence"):vol.All(vol.Coerce(int),vol.Range(min=0))}))

        read_schema=vol.Schema({vol.Required("scope"):vol.In(["port","switch","table"]),
            vol.Optional("port"):vol.All(vol.Coerce(int),vol.Range(min=1,max=4096)),
            vol.Required("fields"):vol.All([cv.string],vol.Length(min=1,max=128))})
        async def queue_read(call,explicit):
            try:job=backend.request_read(call.data["scope"],call.data["fields"],call.data.get("port"),explicit=explicit)
            except ValueError as exc:raise ServiceValidationError(str(exc)) from None
            return job
        async def popup_service(call):
            await queue_read(call,False)
        hass.services.async_register(DOMAIN,"request",popup_service,schema=read_schema)
        async def read_service(call):
            job=await queue_read(call,True)
            # A calling automation must never proceed based on stale cache. Its
            # bounded wait is independent of the shared job and other callers.
            try:return await asyncio.wait_for(asyncio.shield(job.done),timeout=180)
            except asyncio.TimeoutError:
                return {"complete":False,"values":{},"missing":sorted(job.wanted),"reason":"Read did not complete within 180 seconds"}
        hass.services.async_register(DOMAIN,"read",read_service,schema=read_schema,supports_response=SupportsResponse.ONLY)

        @callback
        def start(_event=None):
            if backend.task is None:
                backend.anchor=time.time();backend.reset_schedule(backend.anchor)
                backend.task=hass.async_create_background_task(backend.run(),"JetStream centralized polling")
        async def stop(_event):
            backend.stopping=True
            if backend.task:
                backend.task.cancel()
                try:await backend.task
                except asyncio.CancelledError:pass
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP,stop)
        if hass.is_running:start()
        else:hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED,start)
