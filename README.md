# KosiFlix Android

KosiFlix is an Android mobile streaming client based on the MIT-licensed Plavio open-source project. This repository is for Android phones; Android TV is outside the scope of this build.

## Project direction

- App identity: KosiFlix
- Platform: Android phones (mobile flavor)
- Visual direction: AMOLED black with purple and red accents
- Core experience: movie and series catalogs, addon/provider management, search, details, watchlist, continue watching, and built-in playback
- Language priorities: Hindi and English audio/subtitles where a configured provider supplies them
- Content policy: configure only sources and services that you are authorized to access. The app does not grant rights to third-party streams or media.

## Build on GitHub Actions

The KosiFlix Android Mobile Build workflow runs on pushes to main and can also be started manually from the Actions tab. It builds the mobile debug APK, runs unit tests and lint, checks source hygiene, and uploads the APK and reports as a workflow artifact.

Expected APK location: app/build/outputs/apk/mobile/debug/app-mobile-debug.apk

## Build locally (optional)

Requirements: JDK 17, Android SDK Platform 35, and Gradle 8.10.2.

    ./gradlew :app:assembleMobileDebug :app:testMobileDebugUnitTest

## Upstream and license

This project is derived from Plavio (https://github.com/PlavioMedia/Plavio). The upstream project is distributed under the MIT License. The upstream copyright and license notice are retained in this repository; see LICENSE. Third-party dependencies and assets remain subject to their own licenses.
