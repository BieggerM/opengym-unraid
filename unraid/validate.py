#!/usr/bin/env python3
"""Check the local template contract before running the CA portal's own scanner."""
from pathlib import Path
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent.parent
profile = ET.parse(root / "ca_profile.xml").getroot()
assert profile.tag == "CommunityApplications"
assert profile.findtext("Profile", "").strip(), "ca_profile.xml needs a non-empty Profile"
assert (root / "LICENSE").is_file()

def validate_template(path, required_fields, required_targets, required_vars):
    template = ET.parse(path).getroot()
    assert template.tag == "Container" and template.get("version") == "2", path.name
    for field in required_fields:
        value = template.findtext(field, "").strip()
        assert value and "YOUR_" not in value, f"{path.name}: Missing or placeholder {field}"
    assert template.findtext("Privileged") == "false", path.name
    assert template.findtext("Network") == "bridge", path.name
    configs = template.findall("Config")
    keys = [(config.get("Type"), config.get("Target")) for config in configs]
    assert len(keys) == len(set(keys)), f"{path.name}: Duplicate template config targets"
    for target in required_targets:
        assert target in keys, f"{path.name}: Missing target {target}"
    for variable in required_vars:
        entry = next(config for config in configs if config.get("Target") == variable)
        assert entry.get("Required") == "true", f"{path.name}: {variable} must be Required=true"
    return template


main_template = validate_template(
    root / "templates/opengym.xml",
    ("Name", "Repository", "Support", "Project", "Overview", "Icon", "TemplateURL", "WebUI"),
    (("Port", "8080"), ("Path", "/data")),
    ("ORIGIN", "RP_ID"),
)
assert "[PORT:8080]" in main_template.findtext("WebUI")

validate_template(
    root / "templates/opengym-mcp.xml",
    ("Name", "Repository", "Registry", "Support", "Project", "Overview", "Icon", "TemplateURL"),
    (("Variable", "OPENGYM_API_URL"), ("Variable", "ORIGIN")),
    ("OPENGYM_API_URL", "ORIGIN"),
)
print("Unraid XML: OK (run Validate and Scan in the CA portal before submission)")
