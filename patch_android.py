from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET

root = Path(__file__).parent

# Copier le plugin Java
java_root = root / 'android/app/src/main/java/com/israelzongwe/appstore'
java_root.mkdir(parents=True, exist_ok=True)

shutil.copy2(
    root / 'native/android/NativeApkInstallerPlugin.java',
    java_root / 'NativeApkInstallerPlugin.java'
)

# Enregistrer le plugin dans MainActivity
main = java_root / 'MainActivity.java'

if not main.exists():
    raise SystemExit('MainActivity.java introuvable.')

source = main.read_text(encoding='utf-8')

if 'NativeApkInstallerPlugin' not in source:
    source = source.replace(
        'import com.getcapacitor.BridgeActivity;',
        'import com.getcapacitor.BridgeActivity;\n'
        'import com.israelzongwe.appstore.NativeApkInstallerPlugin;'
    )

    source, count = re.subn(
        r'(public class MainActivity extends BridgeActivity\s*\{)',
        r'\1\n    @Override\n'
        r'    public void onCreate(android.os.Bundle savedInstanceState) {\n'
        r'        registerPlugin(NativeApkInstallerPlugin.class);\n'
        r'        super.onCreate(savedInstanceState);\n'
        r'    }',
        source,
        count=1
    )

    if count != 1:
        raise SystemExit('Erreur lors de l’enregistrement du plugin.')

    main.write_text(source, encoding='utf-8')

# Corriger AndroidManifest.xml
manifest = root / 'android/app/src/main/AndroidManifest.xml'
xml = manifest.read_text(encoding='utf-8')

permission = '<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />'

if permission not in xml:
    xml, count = re.subn(
        r'(<manifest\b[^>]*>)',
        r'\1\n    ' + permission,
        xml,
        count=1
    )

    if count != 1:
        raise SystemExit('Balise manifest introuvable.')

# Vérifier la validité XML
ET.fromstring(xml)

manifest.write_text(xml, encoding='utf-8')

print('Plugin natif enregistré et manifeste Android valide.')
