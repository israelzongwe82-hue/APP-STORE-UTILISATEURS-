from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET

root = Path(__file__).parent
java_root = root / "android/app/src/main/java/com/israelzongwe/appstore"
java_root.mkdir(parents=True, exist_ok=True)

plugin_source = root / "native/android/NativeApkInstallerPlugin.java"
if not plugin_source.is_file():
    raise SystemExit("Plugin natif absent : native/android/NativeApkInstallerPlugin.java")
shutil.copy2(plugin_source, java_root / "NativeApkInstallerPlugin.java")

main = java_root / "MainActivity.java"
if not main.is_file():
    raise SystemExit("MainActivity.java introuvable. Vérifiez appId dans capacitor.config.json.")
source = main.read_text(encoding="utf-8")
import_line = "import com.israelzongwe.appstore.NativeApkInstallerPlugin;"
if import_line not in source:
    source = source.replace(
        "import com.getcapacitor.BridgeActivity;",
        "import com.getcapacitor.BridgeActivity;\n" + import_line,
        1,
    )
if "registerPlugin(NativeApkInstallerPlugin.class)" not in source:
    class_match = re.search(r"public\s+class\s+MainActivity\s+extends\s+BridgeActivity\s*\{", source)
    if not class_match:
        raise SystemExit("Déclaration MainActivity non reconnue ; plugin non enregistré.")
    insertion = "\n    @Override\n    public void onCreate(android.os.Bundle savedInstanceState) {\n        registerPlugin(NativeApkInstallerPlugin.class);\n        super.onCreate(savedInstanceState);\n    }\n"
    pos = class_match.end()
    source = source[:pos] + insertion + source[pos:]
main.write_text(source, encoding="utf-8")

manifest = root / "android/app/src/main/AndroidManifest.xml"
if not manifest.is_file():
    raise SystemExit("AndroidManifest.xml introuvable.")
xml = manifest.read_text(encoding="utf-8")
permissions = [
    "android.permission.REQUEST_INSTALL_PACKAGES",
    "android.permission.QUERY_ALL_PACKAGES",
]
match = re.search(r"<manifest\b[^>]*>", xml)
if not match:
    raise SystemExit("Balise racine <manifest> introuvable dans AndroidManifest.xml.")
for permission in permissions:
    tag = f'<uses-permission android:name="{permission}" />'
    if permission not in xml:
        xml = xml[:match.end()] + "\n    " + tag + xml[match.end():]
        match = re.search(r"<manifest\b[^>]*>", xml)
manifest.write_text(xml, encoding="utf-8")
try:
    ET.fromstring(xml)
except ET.ParseError as exc:
    raise SystemExit(f"AndroidManifest.xml invalide après modification : {exc}")

print("OK : plugin natif enregistré, permissions ajoutées et manifeste XML validé.")
