from xml.etree.ElementTree import fromstring

from dataset_gate.contracts import parse_contract
from dataset_gate.data import read_text
from dataset_gate.exporters.junit import render
from dataset_gate.run import run_validation


def test_xml_semantics():
    report = {
        "contract": "A&B",
        "summary": {"errors": 1},
        "results": [
            {
                "id": "e",
                "check": "type",
                "severity": "error",
                "passed": False,
                "failed": 1,
                "checked": 3,
                "message": "<bad>",
            },
            {
                "id": "w",
                "check": "type",
                "severity": "warning",
                "passed": False,
                "failed": 1,
                "checked": 3,
                "message": "warn",
            },
        ],
    }
    root = fromstring(render(report))
    assert root.attrib["failures"] == "1"
    assert len(root.findall(".//failure")) == 1 and len(root.findall(".//system-out")) == 1


def test_junit_replaces_only_characters_forbidden_in_xml():
    contract = parse_contract(
        {
            "version": 1,
            "name": "Sales\x0bQ4\t&\n📊",
            "rules": [
                {"id": "required", "check": "not_null", "column": "id\x00<old>"},
                {"id": "hint", "check": "not_null", "column": "x\ufffe", "severity": "warning"},
            ],
        }
    )
    report = run_validation(read_text("other\n1\n"), contract)

    root = fromstring(render(report))

    assert root.get("name") == "Sales\ufffdQ4\t&\n📊"
    assert root.get("failures") == "1"
    assert root.findtext("testcase/failure") == "1/1: Missing column: id\ufffd<old>"
    assert root.findtext("testcase/system-out") == "1/1: Missing column: x\ufffd"
    assert report["contract"] == contract.name
