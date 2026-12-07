"""Stage 1 regression tests; standard-library unittest."""
import concurrent.futures
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from custom_components.rackcardstudio.registry.identifiers import allocate_id, build_id, parse_id, retype_id
from custom_components.rackcardstudio.registry.validation import (ValidationError, decode_json, load_common_schema,
    validate_name, validate_unique_name, validate_description, validate_fields, validate_json_value)
from custom_components.rackcardstudio.registry.storage import RegistryStore, StorageError, DurabilityError

S = load_common_schema()


def create_port(state, name, type_code="rj45"):
    identifier = allocate_id(S, state["counters"], "ethernet_ports", type_code)
    records = state["components"]["ethernet_ports"]
    name = validate_unique_name(name, records, "port_name", S)
    records[identifier] = {"port_id": identifier, "port_name": name, "port_type": type_code}
    return identifier


class Identifiers(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(build_id(S, "ethernet_ports", "rj45", 1), "epc_rj45_1")
        self.assertEqual(parse_id(S, "cid_pp_9").category, "clusters")
        self.assertEqual(retype_id(S, "epc_rj45_42", "sfp"), "epc_sfp_42")

    def test_invalid(self):
        for value in ("epc_rj45_01", "epc_rj45_-1", "EPC_rj45_1", "epc_rj45_١", "cid_pp_0", "unit_swi_1", "epc_usb_1", "epc_rj45_1\n"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                parse_id(S, value)
        with self.assertRaises(ValidationError):
            build_id(S, "ethernet_ports", "rj45", True)

    def test_generic(self):
        for t in ("rj45", "sfp"):
            self.assertEqual(parse_id(S, f"epc_{t}_0").number, 0)
        with self.assertRaises(ValidationError):
            retype_id(S, "epc_rj45_0", "sfp")


class Validation(unittest.TestCase):
    def test_names(self):
        for value in ("ABC", "A"*32, "Niño #2 & A-B_C. (X): Z, 1", "Jose\u0301"):
            self.assertTrue(validate_name(value, S))
        self.assertEqual(validate_name("Jose\u0301", S), "José")
        for value in ("AB", "x"*33, " ABC", "ABC ", "ABC\n", "A\tBC", "A\u00a0BC", "<abc>", "A'BC", 'A"BC', "A/BC", "A\\BC", "A´BC", "A`BC", "A+BC", "A\u200bBC", "😀abc"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_name(value, S)

    def test_unique(self):
        records = {"a": {"port_name": "Straße"}, "b": {"port_name": "José"}}
        for value in ("STRASSE", "JOSE\u0301"):
            with self.assertRaises(ValidationError):
                validate_unique_name(value, records, "port_name", S)
        self.assertEqual(validate_unique_name("STRASSE", records, "port_name", S, "a"), "STRASSE")

    def test_description(self):
        text = 'Port #1 & "quoted" <b>\r\n\rSecond line'
        self.assertEqual(validate_description(text, S), 'Port #1 & "quoted" <b>\n\nSecond line')
        self.assertEqual(validate_description("", S), "")
        self.assertEqual(len(validate_description("x"*510+"\r\ny", S)), 512)
        for value in ("x"*513, " x", "x ", "\nX", "X\n", " ", "x\tY", "x\x00Y", "x\u200bY"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_description(value, S)

    def test_fields(self):
        rule = {"properties": {"name": {"format":"name"}, "n":{"type":"integer","minimum":1,"maximum":3,"default":2}, "items":{"type":"array","items":{"type":"string"},"default":[]}},"required":["name"]}
        a = validate_fields({"name":"Test"},rule,S)
        a["items"].append("x")
        self.assertEqual(validate_fields({"name":"Test"},rule,S), {"name":"Test","n":2,"items":[]})
        for value in ({}, {"name":"Test","n":True}, {"name":"Test","n":4}, {"name":"Test","unknown":1}):
            with self.assertRaises(ValidationError):
                validate_fields(value,rule,S)

    def test_unsafe_json(self):
        for value in (float("nan"), float("inf"), {1:"x"}, "\ud800", (1,2)):
            with self.assertRaises(ValidationError):
                validate_json_value(value)
        cyclic=[]; cyclic.append(cyclic)
        with self.assertRaises(ValidationError): validate_json_value(cyclic)
        for value in ('{"a":1,"a":2}', '{"a":NaN}'):
            with self.assertRaises(ValidationError): decode_json(value)


class Storage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"registry.json"
        self.store = RegistryStore(self.path)

    def test_read_and_restart(self):
        self.assertEqual(self.store.read()["revision"],0)
        self.assertFalse(self.path.exists())
        state, identifier = self.store.transaction(lambda s:create_port(s,"First port"))
        self.assertEqual(identifier,"epc_rj45_1")
        self.assertEqual(state["revision"],1)
        state["counters"]["ethernet_ports"]=100
        self.assertEqual(RegistryStore(self.path).read()["counters"]["ethernet_ports"],1)
        self.assertEqual(self.store.transaction(lambda s:None)[0]["revision"],1)

    def test_no_reuse(self):
        self.store.transaction(lambda s:create_port(s,"First port"))
        self.store.transaction(lambda s:s["components"]["ethernet_ports"].pop("epc_rj45_1"))
        _, identifier = RegistryStore(self.path).transaction(lambda s:create_port(s,"Second port","sfp"))
        self.assertEqual(identifier,"epc_sfp_2")
        def retired(s):
            s["components"]["ethernet_ports"]["epc_rj45_1"]={"port_id":"epc_rj45_1","port_name":"Retired port","port_type":"rj45"}
        with self.assertRaises(ValidationError): self.store.transaction(retired)
        with self.assertRaises(ValidationError): self.store.transaction(lambda s:s["counters"].update(ethernet_ports=0))

    def test_rollback(self):
        self.store.transaction(lambda s:create_port(s,"First port"))
        before=self.path.read_bytes()
        def fail(s):
            create_port(s,"Another port")
            raise RuntimeError("failed")
        with self.assertRaises(RuntimeError): self.store.transaction(fail)
        with self.assertRaises(ValidationError): self.store.transaction(lambda s:create_port(s,"FIRST PORT"))
        with self.assertRaises(ValidationError): self.store.transaction(lambda s:None, expected_revision=0)
        self.assertEqual(self.path.read_bytes(),before)
        with patch("custom_components.rackcardstudio.registry.storage.os.replace", side_effect=OSError("test")):
            with self.assertRaises(StorageError): self.store.transaction(lambda s:create_port(s,"Another port"))
        self.assertEqual(self.path.read_bytes(),before)
        self.assertFalse(list(self.path.parent.glob("*.tmp")))

    def test_reserved_names_and_category_identity(self):
        with self.assertRaises(ValidationError):
            self.store.transaction(lambda s:create_port(s,"generic RJ45"))
        self.store.transaction(lambda s:create_port(s,"First port"))
        def duplicate_number(s):
            s["components"]["ethernet_ports"]["epc_sfp_1"] = {"port_id":"epc_sfp_1","port_name":"Second port","port_type":"sfp"}
        with self.assertRaises(ValidationError): self.store.transaction(duplicate_number)

    def test_corrupt(self):
        self.path.write_text('{"bad": 1}')
        before=self.path.read_bytes()
        with self.assertRaises(StorageError): self.store.transaction(lambda s:None)
        self.assertEqual(self.path.read_bytes(),before)

    def test_concurrent(self):
        def create(i):
            return RegistryStore(self.path).transaction(lambda s:create_port(s,f"Port {i:02}"))[1]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            identifiers=list(pool.map(create,range(32)))
        self.assertEqual(len(set(identifiers)),32)
        state=self.store.read()
        self.assertEqual(state["revision"],32)
        self.assertEqual(state["counters"]["ethernet_ports"],32)

    def test_retype(self):
        self.store.transaction(lambda s:create_port(s,"First port"))
        def change(s):
            records=s["components"]["ethernet_ports"]
            record=records.pop("epc_rj45_1")
            record.update(port_id="epc_sfp_1",port_type="sfp")
            records["epc_sfp_1"]=record
        state,_=self.store.transaction(change)
        self.assertEqual(state["counters"]["ethernet_ports"],1)

    def test_directory_sync_failure(self):
        import os
        real=os.fsync
        calls=0
        def fail_second(fd):
            nonlocal calls
            calls+=1
            if calls==2: raise OSError("test")
            return real(fd)
        with patch("custom_components.rackcardstudio.registry.storage.os.fsync",side_effect=fail_second):
            with self.assertRaises(DurabilityError): self.store.transaction(lambda s:create_port(s,"First port"))
        self.assertEqual(self.store.read()["revision"],1)

if __name__ == "__main__": unittest.main()
