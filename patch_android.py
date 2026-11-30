from pathlib import Path
import re, shutil
root = Path(__file__).parent
java_root = root / 'android/app/src/main/java/com/israelzongwe/appstore'
java_root.mkdir(parents=True, exist_ok=True)
shutil.copy2(root / 'native/android/NativeApkInstallerPlugin.java', java_root / 'NativeApkInstallerPlugin.java')
main = java_root / 'MainActivity.java'
if not main.exists():
    raise SystemExit('MainActivity.java introuvable : vérifiez appId et package Android.')
s = main.read_text()
if 'NativeApkInstallerPlugin' not in s:
    s = s.replace('import com.getcapacitor.BridgeActivity;', 'import com.getcapacitor.BridgeActivity;\nimport com.israelzongwe.appstore.NativeApkInstallerPlugin;')
    s = re.sub(r'(public class MainActivity extends BridgeActivity\s*\{)', r'\1\n    @Override\n    public void onCreate(android.os.Bundle savedInstanceState) {\n        registerPlugin(NativeApkInstallerPlugin.class);\n        super.onCreate(savedInstanceState);\n    }', s, count=1)
    main.write_text(s)
manifest = root / 'android/app/src/main/AndroidManifest.xml'
m = manifest.read_text()
permission = '<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />'
query_permission = '<uses-permission android:name="android.permission.QUERY_ALL_PACKAGES" />'
if permission not in m or query_permission not in m:
    additions = ''
    if permission not in m:
        additions += '\n    ' + permission
    if query_permission not in m:
        additions += '\n    ' + query_permission

    # Insérer les permissions dans la balise racine <manifest>.
    match = re.search(r'<manifest\\b[^>]*>', m, flags=re.DOTALL)
    if not match:
        raise SystemExit('Balise <manifest> introuvable dans AndroidManifest.xml.')
    pos = match.end()
    m = m[:pos] + additions + m[pos:]
    manifest.write_text(m)
print('Plugin natif enregistré et permission d’installation ajoutée.')
