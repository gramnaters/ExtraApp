#!/usr/bin/env python3
"""
ExtraApp APK downloader — APKPure official app API (no Cloudflare bypass needed).

Adapted from gramnaters/zeo/scripts/download_apk.py.
Uses APKPure's tapi.pureapk.com API (get_app_detail + get_app_his_version) to fetch
direct download URLs without any bot challenge. If the asset is an XAPK (base APK +
config.* split APKs), merges it into a single APK via REAndroid/APKEditor.

Environment variables / CLI args:
  PACKAGE_NAME    Android package name (e.g. com.google.android.apps.antigravity)
  OUTPUT          Output APK path (e.g. temp/antigravity.apk)
  TARGET_VERSION  Desired version name, prefix, or "latest" (default: "latest")
  ARCH            Target ABI: arm64-v8a, arm-v7a/armeabi-v7a, x86_64, all (default: "arm64-v8a")
  APKEDITOR_JAR   Path to APKEditor jar (default: "temp/apkeditor.jar", auto-downloaded if absent)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

API_DETAIL_URL = "https://tapi.pureapk.com/v3/get_app_detail"
API_HISTORY_URL = "https://tapi.pureapk.com/v3/get_app_his_version"
API_HEADERS = {
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 13; Pixel 5 Build/TQ3A.230901.001); APKPure/3.20.34 (Aegon)",
    "Ual-Access-Businessid": "projecta",
    "Ual-Access-ProjectA": (
        '{"device_info":{"abis":["x86_64","arm64-v8a","x86","armeabi-v7a","armeabi"],'
        '"android_id":"50f838123d9a9c94","brand":"google","country":"United States",'
        '"country_code":"US","imei":"","language":"en-US","manufacturer":"Google",'
        '"mode":"Pixel 5","os_ver":"33","os_ver_name":"13","platform":1,'
        '"product":"redfin","screen_height":1080,"screen_width":1920},'
        '"host_app_info":{"build_no":"468","channel":"",'
        '"md5":"6756e53158d6f6c013650a40d8f1147b","pkg_name":"com.apkpure.aegon",'
        '"sdk_ver":"3.20.34","version_code":3203427,"version_name":"3.20.34"}}'
    ),
    "Connection": "Keep-Alive",
}


def log(msg: str) -> None:
    print(f"  {msg}", flush=True)


def err(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr, flush=True)


def _api_get_json(url: str, timeout: int = 30) -> dict | None:
    req = urllib.request.Request(url, headers=API_HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception as e:
        err(f"APKPure API request failed ({url}): {e}")
        return None


def _http_get(url: str, timeout: int = 600):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=timeout)


def get_app_entries(package: str) -> list[dict]:
    """Return candidate version dicts from both get_app_detail and get_app_his_version."""
    entries: list[dict] = []
    q = f"package_name={urllib.request.quote(package)}&hl=en"

    detail = _api_get_json(f"{API_DETAIL_URL}?{q}")
    if detail and detail.get("app_detail"):
        ad = detail["app_detail"]
        if ad.get("version_name") and (ad.get("asset") or {}).get("urls"):
            entries.append(ad)

    hist = _api_get_json(f"{API_HISTORY_URL}?{q}")
    if hist and hist.get("version_list"):
        entries.extend(hist["version_list"])

    return entries


def select_version(entries: list[dict], target_version: str) -> tuple[str | None, list[dict]]:
    """Pick the best matching version name and return all variant entries for it."""
    if not entries:
        return None, []

    if not target_version or target_version.lower() in ("latest", "auto"):
        ver = (entries[0].get("version_name") or "").strip()
        variants = [e for e in entries if (e.get("version_name") or "").strip() == ver]
        return ver, variants

    # 1. Exact match
    exact = [e for e in entries if (e.get("version_name") or "").strip() == target_version]
    if exact:
        return target_version, exact

    # 2. Same release branch prefix (e.g. 2026.11.02.*)
    parts = target_version.split(".")
    if len(parts) >= 3:
        prefix = ".".join(parts[:3]) + "."
        prefixed = [e for e in entries if (e.get("version_name") or "").strip().startswith(prefix)]
        if prefixed:
            ver = (prefixed[0].get("version_name") or "").strip()
            log(f"Exact version {target_version} not found; using closest same-branch version {ver}")
            variants = [e for e in prefixed if (e.get("version_name") or "").strip() == ver]
            return ver, variants

    # 3. Fallback to latest
    ver = (entries[0].get("version_name") or "").strip()
    log(f"Target version {target_version} not found; falling back to latest {ver}")
    variants = [e for e in entries if (e.get("version_name") or "").strip() == ver]
    return ver, variants


def xapk_has_arch(path: str, arch: str) -> bool:
    """Check whether the XAPK contains a config.<arch>.apk native split."""
    if arch in ("all", "universal", ""):
        return True
    underscore = arch.replace("-", "_")
    want = f"config.{underscore}.apk"
    try:
        with zipfile.ZipFile(path, "r") as z:
            return any(n.endswith(want) for n in z.namelist())
    except Exception:
        return False


def ensure_apkeditor(jar_path: str) -> str:
    if os.path.exists(jar_path) and os.path.getsize(jar_path) > 100_000:
        return jar_path
    os.makedirs(os.path.dirname(os.path.abspath(jar_path)), exist_ok=True)
    log(f"Downloading APKEditor to {jar_path} ...")
    req = urllib.request.Request(
        "https://api.github.com/repos/REAndroid/APKEditor/releases/latest",
        headers={"User-Agent": "ExtraApp-Builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        release = json.loads(resp.read().decode("utf-8"))
    asset_url = release["assets"][0]["browser_download_url"]
    with _http_get(asset_url, timeout=120) as resp, open(jar_path, "wb") as f:
        shutil.copyfileobj(resp, f)
    log(f"APKEditor ready ({os.path.getsize(jar_path) / 1024 / 1024:.1f} MB)")
    return jar_path


def download_file(url: str, output: str) -> None:
    log(f"Downloading ({url[:75]}...)")
    with _http_get(url, timeout=600) as resp, open(output, "wb") as f:
        shutil.copyfileobj(resp, f)
    size = os.path.getsize(output) if os.path.exists(output) else 0
    if size < 1_000_000:
        raise RuntimeError(f"download too small ({size} bytes)")
    log(f"Downloaded {size / 1024 / 1024:.1f} MB")


def merge_via_apkeditor(xapk_path: str, output_apk: str, jar_path: str) -> None:
    ensure_apkeditor(jar_path)
    cmd = ["java", "-jar", jar_path, "m", "-i", xapk_path, "-o", output_apk, "-f"]
    log(f"Merging XAPK with APKEditor -> {output_apk} ...")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if result.returncode != 0:
        err("APKEditor merge failed")
        if result.stdout:
            log(result.stdout[-2000:])
        if result.stderr:
            log(result.stderr[-2000:])
        sys.exit(1)
    if not os.path.exists(output_apk) or os.path.getsize(output_apk) < 5_000_000:
        err("merged APK too small or missing")
        sys.exit(1)
    log(f"Merged APK ready: {output_apk} ({os.path.getsize(output_apk) / 1024 / 1024:.1f} MB)")


def main() -> int:
    package = os.environ.get("PACKAGE_NAME", "").strip()
    output_apk = os.environ.get("OUTPUT", "").strip()
    target_version = os.environ.get("TARGET_VERSION", "latest").strip()
    target_arch = os.environ.get("ARCH", "arm64-v8a").strip().lower()
    if target_arch == "arm-v7a":
        target_arch = "armeabi-v7a"
    apkeditor_jar = os.environ.get("APKEDITOR_JAR", "temp/apkeditor.jar").strip()

    if not package or not output_apk:
        err("PACKAGE_NAME and OUTPUT environment variables are required")
        return 1

    print(f"=== ExtraApp APK downloader (APKPure API) ===", flush=True)
    print(f"  Package:     {package}", flush=True)
    print(f"  Target ver:  {target_version}", flush=True)
    print(f"  Target arch: {target_arch}", flush=True)

    entries = get_app_entries(package)
    if not entries:
        err(f"APKPure API returned no entries for {package}")
        return 1

    version_name, variants = select_version(entries, target_version)
    if not version_name or not variants:
        err(f"Could not resolve a version for {package}")
        return 1
    log(f"Selected version: {version_name} ({len(variants)} variant(s))")

    os.makedirs(os.path.dirname(os.path.abspath(output_apk)), exist_ok=True)
    tmp_dl = output_apk + ".dl"
    chosen_type = "XAPK"
    chosen = False

    # Prefer plain APK if target_arch is "all", otherwise prefer matching XAPK/APK
    if target_arch in ("all", "universal"):
        variants = sorted(variants, key=lambda v: 0 if ((v.get("asset") or {}).get("type", "").upper() == "APK") else 1)

    for v in variants:
        asset = v.get("asset") or {}
        asset_type = (asset.get("type") or "XAPK").upper()
        for url in asset.get("urls") or []:
            if not url:
                continue
            try:
                download_file(url, tmp_dl)
            except Exception as e:
                err(f"Download failed: {e}")
                continue
            if asset_type == "APK" or xapk_has_arch(tmp_dl, target_arch):
                chosen = True
                chosen_type = asset_type
                log(f"Matched variant type={asset_type} arch={target_arch}")
                break
            log(f"Variant lacks {target_arch} native libs — trying next")
            os.remove(tmp_dl)
        if chosen:
            break

    if not chosen:
        if os.path.exists(tmp_dl):
            log("No exact arch match — using last downloaded file")
        else:
            err(f"No usable APK/XAPK downloaded for {package} {version_name}")
            return 1

    if chosen_type == "APK":
        shutil.move(tmp_dl, output_apk)
        log(f"APK ready: {output_apk} ({os.path.getsize(output_apk) / 1024 / 1024:.1f} MB)")
    else:
        merge_via_apkeditor(tmp_dl, output_apk, apkeditor_jar)
        os.remove(tmp_dl)

    with open(output_apk + ".version", "w") as f:
        f.write(version_name)

    print(f"=== SUCCESS: {package} {version_name} -> {output_apk} ===", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
