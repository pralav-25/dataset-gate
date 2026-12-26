"""One test case per rule. Warnings appear in system-out and do not fail CI."""

import re
from xml.etree.ElementTree import Element, SubElement, tostring

EXTENSION = "xml"

# ElementTree escapes markup but passes through characters forbidden by XML 1.0.
_INVALID_XML_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def render(report):
    root = Element(
        "testsuite",
        name=report["contract"],
        tests=str(len(report["results"])),
        failures=str(report["summary"]["errors"]),
    )
    for result in report["results"]:
        case = SubElement(root, "testcase", name=result["id"], classname=result["check"])
        if not result["passed"]:
            tag = "failure" if result["severity"] == "error" else "system-out"
            child = SubElement(case, tag)
            child.text = f"{result['failed']}/{result['checked']}: {result['message']}"
    xml = tostring(root, encoding="unicode", xml_declaration=True)
    return _INVALID_XML_CHARS.sub("\ufffd", xml) + "\n"
