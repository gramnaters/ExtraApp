# ExtraApp — Morphe microG Builder

Automated Morphe APK builder for **microG Gmail** and **Antigravity (Morphe)**.

Credits to [j-hc](https://github.com/j-hc/revanced-magisk-module), [Morphe](https://github.com/MorpheApp), [bearinmindcat/morphe-patches](https://github.com/bearinmindcat/morphe-patches), and [ryuya0124/antigravity-microg-patches](https://github.com/ryuya0124/antigravity-microg-patches).

## Apps Included

| App | Package ID | Patches Source | Target Version | Obtainium |
| --- | --- | --- | --- | --- |
| **microG Gmail** | `org.ungoogled.android.gm.microg` | [bearinmindcat/morphe-patches](https://github.com/bearinmindcat/morphe-patches) | `2026.11.02.1012472355.Release` | [![Add](https://img.shields.io/badge/Add-Obtainium-9b58dc?style=for-the-badge&logo=Obtainium&logoColor=white)](https://apps.obtainium.imranr.dev/redirect?r=obtainium://app/%7B%22id%22%3A%22org.ungoogled.android.gm.microg%22%2C%22url%22%3A%22https%3A%2F%2Fgithub.com%2Fgramnaters%2FExtraApp%22%2C%22author%22%3A%22gramnaters%22%2C%22name%22%3A%22microG%20Gmail%22%2C%22additionalSettings%22%3A%22%7B%5C%22includePrereleases%5C%22%3Afalse%2C%5C%22fallbackToOlderReleases%5C%22%3Atrue%2C%5C%22sortMethodChoice%5C%22%3A%5C%22date%5C%22%2C%5C%22versionDetection%5C%22%3Afalse%2C%5C%22apkFilterRegEx%5C%22%3A%5C%22gmail-morphe%5C%22%2C%5C%22autoApkFilterByArch%5C%22%3Atrue%7D%22%7D) |
| **Antigravity (Morphe)** | `com.google.android.apps.antigravity.morphe` | [ryuya0124/antigravity-microg-patches](https://github.com/ryuya0124/antigravity-microg-patches) | `2026.12.18.1048586977` | [![Add](https://img.shields.io/badge/Add-Obtainium-9b58dc?style=for-the-badge&logo=Obtainium&logoColor=white)](https://apps.obtainium.imranr.dev/redirect?r=obtainium://app/%7B%22id%22%3A%22com.google.android.apps.antigravity.morphe%22%2C%22url%22%3A%22https%3A%2F%2Fgithub.com%2Fgramnaters%2FExtraApp%22%2C%22author%22%3A%22gramnaters%22%2C%22name%22%3A%22Antigravity%20(Morphe)%22%2C%22additionalSettings%22%3A%22%7B%5C%22includePrereleases%5C%22%3Afalse%2C%5C%22fallbackToOlderReleases%5C%22%3Atrue%2C%5C%22sortMethodChoice%5C%22%3A%5C%22date%5C%22%2C%5C%22versionDetection%5C%22%3Afalse%2C%5C%22apkFilterRegEx%5C%22%3A%5C%22antigravity-morphe%5C%22%2C%5C%22autoApkFilterByArch%5C%22%3Atrue%7D%22%7D) |
| **MicroG RE** | `app.morphe.android.gms` | [MorpheApp/MicroG-RE](https://github.com/MorpheApp/MicroG-RE) | Latest | [![Add](https://img.shields.io/badge/Add-Obtainium-9b58dc?style=for-the-badge&logo=Obtainium&logoColor=white)](https://apps.obtainium.imranr.dev/redirect?r=obtainium://app/%7B%22id%22%3A%22app.morphe.android.gms%22%2C%22url%22%3A%22https%3A%2F%2Fgithub.com%2FMorpheApp%2FMicroG-RE%22%2C%22author%22%3A%22Morphe%22%2C%22name%22%3A%22MicroG%20RE%22%7D) |

You can also bulk-import all three apps in Obtainium using [`obtainium-config.json`](./obtainium-config.json).

## Usage

* Customize [`config.toml`](./config.toml) (see [`CONFIG.md`](./CONFIG.md))
* APKs are fetched automatically via [`scripts/download_apk.py`](./scripts/download_apk.py) using APKPure's official app API (`tapi.pureapk.com`, adapted from [`gramnaters/zeo`](https://github.com/gramnaters/zeo)) and merged with `REAndroid/APKEditor` — no Cloudflare bypass needed.
* Run the build [workflow](../../actions/workflows/build.yml) or execute `./build.sh config.toml` locally
* Grab your patched APKs from [releases](../../releases)

## Requirements

* Install [Morphe MicroG-RE](https://github.com/MorpheApp/MicroG-RE/releases/latest) (`8.0+` recommended) for sign-in on non-root devices.
* For local builds: `jq`, `zip`, `curl`, `python3`, and Java (`21+`).
* **Switching from Morphe Manager:** Uninstall the locally patched app once before installing from Obtainium/Releases (different signing key). Future updates from Obtainium will install in place.
