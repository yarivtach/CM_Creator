#!/usr/bin/env python3
"""
מוסיף/מעדכן מקטעים בקובץ Constraint-Manager XML בהתאם לחישובים.
@author: Yariv
"""

from xml.etree import ElementTree as ET
from pathlib import Path
import shutil
import datetime


# -------------------------------------------------------------------------
#  PUBLIC API
# -------------------------------------------------------------------------
def update_constraint_xml(template_xml: Path,
                          target_xml: Path,
                          **params):
    """
    מעתיק את template_xml ל-target_xml ומוסיף/מעדכן בו מקטעים.

    Parameters
    ----------
    template_xml : Path
        קובץ XML בסיסי ש-Allegro ייצא (File → Export → Constraint Manager XML).
    target_xml : Path
        היכן לשמור את הקובץ החדש.
    params : dict
        פרמטרים עם שמות כמו "trace_width_set_1", "clearance_set_2", etc.
        או פרמטרים רגילים כמו "trace_width", "clearance", "impedance".

    Raises
    ------
    ValueError – אם הקובץ הבסיסי לא תקין.
    """

    # 1. Duplicate the base file so the user always has the original
    shutil.copyfile(template_xml, target_xml)

    tree = ET.parse(target_xml)
    root = tree.getroot()

    _ensure_metadata(root)
    
    # Process parameters - handle both old format and new set-based format
    for param_name, value in params.items():
        if param_name.startswith("trace_width"):
            _write_line_width_rule(root, value, param_name)
        elif param_name.startswith("clearance"):
            _write_clearance_rule(root, value, param_name)
        elif param_name.startswith("impedance"):
            _write_impedance_rule(root, value, param_name)

    # Keep pretty formatting
    _indent_xml(root)
    tree.write(target_xml, encoding="utf-8", xml_declaration=True)


# -------------------------------------------------------------------------
#  PRIVATE HELPERS
# -------------------------------------------------------------------------
def _ensure_metadata(root):
    """Adds/updates a <metadata> element with generation time."""
    meta = root.find("metadata")
    if meta is None:
        meta = ET.SubElement(root, "metadata")
    meta.text = f"Generated on {datetime.datetime.now():%Y-%m-%d %H:%M:%S}"


def _write_line_width_rule(root, width_mil, param_name="trace_width"):
    """
    דוגמה ליצירת כלל Width.
    <rule name="LINE_WIDTH" value="6.0" unit="mil"/>
    """
    rule_name = "LINE_WIDTH"
    if "_set_" in param_name:
        set_num = param_name.split("_set_")[1]
        rule_name = f"LINE_WIDTH_SET_{set_num}"
    
    _upsert_rule(root, name=rule_name, value=str(width_mil), unit="mil")


def _write_clearance_rule(root, clearance_mil, param_name="clearance"):
    rule_name = "CLEARANCE"
    if "_set_" in param_name:
        set_num = param_name.split("_set_")[1]
        rule_name = f"CLEARANCE_SET_{set_num}"
    
    _upsert_rule(root, name=rule_name, value=str(clearance_mil), unit="mil")


def _write_impedance_rule(root, z_ohm, param_name="impedance"):
    rule_name = "IMPEDANCE_TARGET"
    if "_set_" in param_name:
        set_num = param_name.split("_set_")[1]
        rule_name = f"IMPEDANCE_TARGET_SET_{set_num}"
    
    _upsert_rule(root, name=rule_name, value=str(z_ohm), unit="ohm")


def _upsert_rule(root, **attrib):
    """
    Adds <rule …/> under <constraint_rules>, or updates if already present.
    """
    container = root.find("constraint_rules")
    if container is None:
        container = ET.SubElement(root, "constraint_rules")

    # Try update existing
    for rule in container.findall("rule"):
        if rule.get("name") == attrib["name"]:
            rule.attrib.update(attrib)
            return

    # Otherwise append new
    ET.SubElement(container, "rule", attrib=attrib)


# -------------------------------------------------------------------------
#  PRETTY PRINT
# -------------------------------------------------------------------------
def _indent_xml(elem, level: int = 0):
    """
    Adds whitespace to make the output XML human-readable.
    """
    indent = "  "
    i = "\n" + level * indent
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + indent
        for child in elem:
            _indent_xml(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = i
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = i
