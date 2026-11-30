package com.israelzongwe.appstore;

import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Environment;
import android.database.Cursor;
import android.provider.Settings;
import android.webkit.URLUtil;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "NativeApkInstaller")
public class NativeApkInstallerPlugin extends Plugin {

    @PluginMethod
    public void downloadApk(PluginCall call) {
        String url = call.getString("url");
        String fileName = call.getString("fileName", "application.apk");
        if (url == null || !(url.startsWith("https://") || url.startsWith("http://"))) {
            call.reject("Adresse de téléchargement invalide.");
            return;
        }
        fileName = fileName.replaceAll("[^A-Za-z0-9._-]", "_");
        if (!fileName.toLowerCase().endsWith(".apk")) fileName += ".apk";
        try {
            DownloadManager manager = (DownloadManager) getContext().getSystemService(Context.DOWNLOAD_SERVICE);
            DownloadManager.Request request = new DownloadManager.Request(Uri.parse(url));
            request.setTitle(fileName);
            request.setDescription("Téléchargement depuis APP STORE");
            request.setMimeType("application/vnd.android.package-archive");
            request.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            request.setAllowedOverMetered(true);
            request.setAllowedOverRoaming(false);
            request.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, fileName);
            long id = manager.enqueue(request);
            JSObject result = new JSObject();
            result.put("downloadId", id);
            result.put("fileName", fileName);
            call.resolve(result);
        } catch (Exception e) {
            call.reject("Impossible de démarrer le téléchargement : " + e.getMessage());
        }
    }

    @PluginMethod
    public void getDownloadStatus(PluginCall call) {
        long id = call.getLong("downloadId", -1L);
        if (id < 0) { call.reject("Identifiant de téléchargement invalide."); return; }
        DownloadManager manager = (DownloadManager) getContext().getSystemService(Context.DOWNLOAD_SERVICE);
        Cursor cursor = manager.query(new DownloadManager.Query().setFilterById(id));
        if (cursor == null) { call.reject("Téléchargement introuvable."); return; }
        try {
            if (!cursor.moveToFirst()) { call.reject("Téléchargement introuvable."); return; }
            int status = cursor.getInt(cursor.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS));
            long downloaded = cursor.getLong(cursor.getColumnIndexOrThrow(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR));
            long total = cursor.getLong(cursor.getColumnIndexOrThrow(DownloadManager.COLUMN_TOTAL_SIZE_BYTES));
            int reason = cursor.getInt(cursor.getColumnIndexOrThrow(DownloadManager.COLUMN_REASON));
            JSObject result = new JSObject();
            result.put("status", status == DownloadManager.STATUS_SUCCESSFUL ? "completed" : status == DownloadManager.STATUS_FAILED ? "failed" : status == DownloadManager.STATUS_PAUSED ? "paused" : "running");
            result.put("downloaded", downloaded);
            result.put("total", total);
            result.put("reason", reason);
            if (status == DownloadManager.STATUS_SUCCESSFUL) result.put("uri", manager.getUriForDownloadedFile(id).toString());
            call.resolve(result);
        } catch (Exception e) {
            call.reject("Erreur de lecture du téléchargement : " + e.getMessage());
        } finally { cursor.close(); }
    }


    @PluginMethod
    public void getInstalledAppInfo(PluginCall call) {
        String packageName = call.getString("packageName");
        if (packageName == null || packageName.trim().isEmpty()) { call.reject("Nom de package manquant."); return; }
        try {
            android.content.pm.PackageInfo info;
            if (android.os.Build.VERSION.SDK_INT >= 33) {
                info = getContext().getPackageManager().getPackageInfo(packageName, PackageManager.PackageInfoFlags.of(0));
            } else {
                info = getContext().getPackageManager().getPackageInfo(packageName, 0);
            }
            long versionCode = android.os.Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
            JSObject result = new JSObject();
            result.put("installed", true);
            result.put("packageName", packageName);
            result.put("versionCode", versionCode);
            result.put("versionName", info.versionName == null ? "" : info.versionName);
            call.resolve(result);
        } catch (PackageManager.NameNotFoundException e) {
            JSObject result = new JSObject(); result.put("installed", false); result.put("packageName", packageName); call.resolve(result);
        } catch (Exception e) { call.reject("Impossible de vérifier l’application installée : " + e.getMessage()); }
    }

    @PluginMethod
    public void installApk(PluginCall call) {
        long id = call.getLong("downloadId", -1L);
        if (id < 0) { call.reject("Identifiant de téléchargement invalide."); return; }
        try {
            if (!getContext().getPackageManager().canRequestPackageInstalls()) {
                Intent permission = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + getContext().getPackageName()));
                permission.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                getContext().startActivity(permission);
                JSObject result = new JSObject(); result.put("permissionRequired", true); call.resolve(result); return;
            }
            DownloadManager manager = (DownloadManager) getContext().getSystemService(Context.DOWNLOAD_SERVICE);
            Uri apkUri = manager.getUriForDownloadedFile(id);
            if (apkUri == null) { call.reject("Le fichier APK n'est pas encore disponible."); return; }
            Intent install = new Intent(Intent.ACTION_VIEW);
            install.setDataAndType(apkUri, "application/vnd.android.package-archive");
            install.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            getContext().startActivity(install);
            JSObject result = new JSObject(); result.put("permissionRequired", false); result.put("opened", true); call.resolve(result);
        } catch (Exception e) {
            call.reject("Android n'a pas pu ouvrir l'installateur : " + e.getMessage());
        }
    }
}
