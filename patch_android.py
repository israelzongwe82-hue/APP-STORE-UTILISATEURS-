from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET

root = Path(__file__).parent
package_path = Path("com/israelzongwe/appstoreadmins")
java_root = root / "android/app/src/main/java" / package_path
java_root.mkdir(parents=True, exist_ok=True)
shutil.copy2(root / "native/android/NativeApkInstallerPlugin.java", java_root / "NativeApkInstallerPlugin.java")
main = java_root / "MainActivity.java"
if not main.exists():
    raise SystemExit("MainActivity.java introuvable : vérifiez capacitor.config.json.")
source = main.read_text(encoding="utf-8")
if "NativeApkInstallerPlugin" not in source:
    source = source.replace(
        "import com.getcapacitor.BridgeActivity;",
        "import com.getcapacitor.BridgeActivity;\nimport com.israelzongwe.appstoreadmins.NativeApkInstallerPlugin;"
    )
    source, count = re.subn(
        r"(public class MainActivity extends BridgeActivity\s*\{)",
        r"\1\n    @Override\n    public void onCreate(android.os.Bundle savedInstanceState) {\n        registerPlugin(NativeApkInstallerPlugin.class);\n        super.onCreate(savedInstanceState);\n    }",
        source, count=1
    )
    if count != 1:
        raise SystemExit("Impossible d'enregistrer NativeApkInstallerPlugin dans MainActivity.java.")
    main.write_text(source, encoding="utf-8")
manifest = root / "android/app/src/main/AndroidManifest.xml"
xml = manifest.read_text(encoding="utf-8")
permission = '<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />'
if permission not in xml:
    xml, count = re.subn(r"(<manifest\b[^>]*>)", r"\1\n    " + permission, xml, count=1)
    if count != 1:
        raise SystemExit("Impossible de trouver la balise ouvrante <manifest>.")
ET.fromstring(xml)
manifest.write_text(xml, encoding="utf-8")
print("Plugin natif enregistré et manifeste Android valide.")
