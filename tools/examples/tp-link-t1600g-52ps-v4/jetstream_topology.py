#!/usr/bin/env python3
"""Read-only discovery, executed inside Home Assistant Core."""
import asyncio
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STAGE = "initialization"

async def discover():
    global STAGE
    STAGE = "loading dependencies"
    import yaml
    from pysnmp.hlapi.v3arch.asyncio import (SnmpEngine, UsmUserData,
        UdpTransportTarget, ContextData, ObjectType, ObjectIdentity,
        next_cmd, get_cmd, usmHMACSHAAuthProtocol, usmDESPrivProtocol)
    from pysnmp.proto.rfc1905 import EndOfMibView, NoSuchObject, NoSuchInstance
    STAGE = "loading SNMP configuration"
    secrets = yaml.safe_load(Path('/config/secrets.yaml').read_text())
    engine = SnmpEngine()
    auth = UsmUserData(os.environ['SNMP_USERNAME'], str(secrets['example_snmp_auth_key']),
        str(secrets['example_snmp_priv_key']), authProtocol=usmHMACSHAAuthProtocol,
        privProtocol=usmDESPrivProtocol)
    target = await UdpTransportTarget.create((os.environ['SNMP_HOST'], 161), timeout=4, retries=1)
    context = ContextData()
    base = '1.3.6.1.4.1.11863.6.'
    def oid_tuple(x): return tuple(map(int, x.strip('.').split('.')))
    def text(v): return v.prettyPrint().strip()
    async def request(fn, oid):
        global STAGE
        STAGE = f"{fn.__name__} {oid}"
        error, status, index, binds = await fn(engine, auth, target, context,
            ObjectType(ObjectIdentity(oid)), lookupMib=False)
        if error:
            raise RuntimeError(f"SNMP transport error: {error}")
        if status:
            raise RuntimeError(f"SNMP protocol error: {status.prettyPrint()} (index {index})")
        if not binds:
            raise RuntimeError("Empty SNMP response")
        return binds[0]
    async def walk(prefix, limit):
        out = {}; cursor = prefix; root = oid_tuple(prefix)
        for _ in range(limit + 1):
            name, value = await request(next_cmd, cursor)
            if isinstance(value, (EndOfMibView, NoSuchObject, NoSuchInstance)): return out
            key = oid_tuple(name.prettyPrint())
            if key[:len(root)] != root: return out
            if key <= oid_tuple(cursor): raise RuntimeError('Non-increasing OID')
            out[key[len(root):]] = text(value); cursor = name.prettyPrint()
        raise RuntimeError('Discovery exceeded row limit')
    try:
        _, count = await request(get_cmd, '1.3.6.1.2.1.17.7.1.1.4.0')
        expected = int(count)
        _, max_groups = await request(get_cmd, base+'9.1.1.1.0')
        _, balancing = await request(get_cmd, base+'9.1.1.2.0')
        _, priority = await request(get_cmd, base+'9.1.3.1.0')
        vt = await walk(base+'14.1.2.1.1', 24564)
        gt = await walk(base+'9.1.2.3.1', 32)
        lt = await walk(base+'9.1.3.2.1', 260)
        pt = await walk(base+'8.1.1.2.7', 60)
        pv = await walk(base+'14.1.1.1.1.2', 60)
        STAGE = "validating topology tables"
        vids = sorted(k[1] for k in vt if len(k)==2 and k[0]==1)
        gids = sorted(k[1] for k in gt if len(k)==2 and k[0]==1)
        if len(vids)!=expected: raise RuntimeError('VLAN count mismatch')
        vlans = [{'id':i,'name':vt[(2,i)],'tagged':vt[(3,i)],'untagged':vt[(4,i)]} for i in vids]
        lags = [{'id':i,'type':{'1':'Static','2':'LACP'}.get(gt[(2,i)],'Unknown'),
                 'members':gt[(3,i)],'pvid':pv.get((32768+i,)),
                 'reported_members':', '.join(str(k[0]-49152) for k,v in sorted(pt.items()) if len(k)==1 and 49153<=k[0]<=49204 and v==f'LAG{i}')}
                for i in gids]
        lacp_ports = [{'port':k[1]-49152,'group':int(lt[(2,k[1])]),'priority':int(lt[(3,k[1])]),'status_raw':lt[(4,k[1])]} for k in sorted(lt) if len(k)==2 and k[0]==1]
        port_pvids = {str(i): int(pv[(49152+i,)]) for i in range(1,53)}
        port_lags = {str(i): pt[(49152+i,)] for i in range(1,53)}
        return dict(ok=True,vlans=vlans,lags=lags,lacp_ports=lacp_ports,vlan_count=len(vlans),lag_count=len(lags),error='',
                    port_pvids=port_pvids,port_lags=port_lags,lag_max_groups=int(max_groups),
                    lag_load_balancing=int(balancing),lacp_system_priority=int(priority),
                    last_refresh=datetime.now(timezone.utc).isoformat())
    finally:
        engine.close_dispatcher()

CACHE = Path('/config/jetstream_topology_cache.json')


def read_cache():
    try:
        data = json.loads(CACHE.read_text())
        if not data.get('ok'):
            raise ValueError('Invalid cache')
        return data
    except (OSError, ValueError, TypeError, AttributeError):
        return dict(ok=False, vlans=[], lags=[], lacp_ports=[], vlan_count=None,
                    lag_count=None, error='No valid snapshot. Press Refresh VLANs and LAGs.',
                    port_pvids={}, port_lags={}, last_refresh=None,
                    lag_max_groups=None, lag_load_balancing=None, lacp_system_priority=None)


def save_cache(data):
    # Atomic replacement; a failed scan never destroys the previous snapshot.
    with tempfile.NamedTemporaryFile(mode='w', dir=CACHE.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            json.dump(data, f, ensure_ascii=True)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, CACHE)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--read-cache']:
        print(json.dumps(read_cache(), ensure_ascii=True))
    elif sys.argv[1:] == ['--refresh']:
        try:
            result = asyncio.run(asyncio.wait_for(discover(), timeout=50))
            STAGE = 'saving cache'
            save_cache(result)
            print('Topology snapshot saved.')
            try:
                Path('/config/jetstream_topology_error.txt').unlink(missing_ok=True)
            except OSError:
                pass
        except Exception as exc:
            # Do not include secret configuration contents or arbitrary exception text.
            detail = str(exc) if isinstance(exc, (RuntimeError, KeyError, TimeoutError)) and STAGE != "loading SNMP configuration" else ""
            if isinstance(exc, TimeoutError): detail = "50-second discovery deadline exceeded"
            message = f"Topology refresh failed at {STAGE}: {type(exc).__name__}: {detail}"
            print(message, file=sys.stderr)
            try:
                Path('/config/jetstream_topology_error.txt').write_text(message + '\n')
            except OSError:
                pass
            sys.exit(1)
    else:
        print('Use --refresh or --read-cache.', file=sys.stderr)
        sys.exit(2)
