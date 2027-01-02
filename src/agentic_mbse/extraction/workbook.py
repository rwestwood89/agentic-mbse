"""Identify standard OOXML worksheet parts without opening the worksheets."""

import io
import json
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from agentic_mbse.extraction.zip_inventory import inventory, json_fence

MAX_METADATA = 2 * 1024**2
CONTENT = "{http://schemas.openxmlformats.org/package/2006/content-types}"
LINKS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DOCUMENT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
BOOK = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PARTS = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml": "xlsx",
    "application/vnd.ms-excel.sheet.macroEnabled.main+xml": "xlsm",
}
SHEET = "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"


class _NoDoctype(ET.TreeBuilder):
    def doctype(self, name: str, pubid: str | None, system: str | None) -> None:
        raise ValueError("workbook declarations are unsupported")


def _xml(z: ZipFile, path: str, tag: str) -> ET.Element:
    if z.getinfo(path).file_size > MAX_METADATA:
        raise ValueError("workbook metadata limit exceeded")
    root = ET.fromstring(z.read(path), parser=ET.XMLParser(target=_NoDoctype()))
    if root.tag != tag:
        raise ValueError("unexpected workbook metadata")
    return root


def _unique(root: ET.Element, tag: str, key: str) -> dict[str, ET.Element]:
    result = {}
    for item in root.findall(tag):
        value = item.attrib[key]
        if not value or value in result:
            raise ValueError("ambiguous workbook metadata")
        result[value] = item
    return result


def document(raw: bytes, expected: str) -> tuple[str, str]:
    """Validate the member inventory first. Parse only the three bounded XML parts."""
    members = json.loads(inventory(raw))
    sizes = {m["name"]: m["bytes"] for m in members}
    try:
        with ZipFile(io.BytesIO(raw)) as z:
            types = _unique(
                _xml(z, "[Content_Types].xml", CONTENT + "Types"), CONTENT + "Override", "PartName"
            )
            kind = PARTS[types["/xl/workbook.xml"].attrib["ContentType"]]
            if expected not in (kind, "workbook"):
                raise ValueError("workbook type mismatch")
            links = _unique(
                _xml(z, "xl/_rels/workbook.xml.rels", LINKS + "Relationships"),
                LINKS + "Relationship",
                "Id",
            )
            workbook = _xml(z, "xl/workbook.xml", BOOK + "workbook")
            sheets = []
            paths = set()
            names = set()
            for sheet in workbook.findall(f"{BOOK}sheets/{BOOK}sheet"):
                name = sheet.attrib["name"]
                link = links[sheet.attrib[f"{{{DOCUMENT}}}id"]]
                target = link.attrib["Target"]
                path = target[1:] if target.startswith("/") else "xl/" + target
                state = sheet.get("state", "visible")
                if (
                    not name
                    or not name.isprintable()
                    or name.casefold() in names
                    or state not in ("visible", "hidden", "veryHidden")
                    or path in paths
                    or not path.startswith("xl/worksheets/")
                    or not sizes.get(path)
                    or link.get("TargetMode", "Internal") != "Internal"
                    or link.get("Type") != DOCUMENT + "/worksheet"
                    or types["/" + path].get("ContentType") != SHEET
                ):
                    raise ValueError("ambiguous or unsupported worksheet")
                sheets.append(dict(name=name, state=state, path=path))
                names.add(name.casefold())
                paths.add(path)
            if not sheets:
                raise ValueError("workbook has no worksheets")
    except (ET.ParseError, LookupError) as exc:
        raise ValueError("invalid workbook metadata") from exc
    doc = json.dumps(dict(format=kind, sheets=sheets, members=members), indent=2, sort_keys=True)
    return kind, (
        "Excel worksheet inventory and member SHA-256 hashes. Cells and macros are unparsed.\n\n"
        + json_fence(doc)
    )
