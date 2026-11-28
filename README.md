# FreeCleaner

Current package: 1.2.0.0-build-60 — Audit fixes: optimizes Programs scanning, reduces risky leftover detection, adds scan budgets, and blocks unsafe AppData deletion paths more aggressively.


## Current source and Windows 11 compatibility

FreeCleaner prepares the Qt theme and main window before the first visible frame. It opens directly to Home. Keyboard shortcuts **Alt+1–7** switch pages and **Ctrl+F** focuses the search field in Cleaner, Programs, or Optimizer. The motion setting controls switch and progress transitions.


- Analyze estimates the logical size of files in the selected cache folders. Clean asks for confirmation, then makes one deletion pass. The result shows deleted file size, skipped items and errors. Stop cancels the remaining work after the active Windows command returns.
- The temporary-file targets are `%LOCALAPPDATA%\Temp` and `%WINDIR%\Temp`. The latter is opt-in and needs elevation. Busy files and directory links are skipped during cleanup.
- The Installed programs view reads Windows uninstall records and shows the size reported by each installer when available. It can open installation folders.
- Windows manages Prefetch, update downloads and rollback data. To remove a previous installation deliberately, use Windows **Settings → System → Storage → Temporary files**.

### Redirected TEMP folders

Open **Cleaner → TEMP rules** to save an age threshold for a dedicated TEMP or TMP folder registered in Windows. Rules cover the SystemData layout with `TEMP\\User\\<SID>` and `TEMP\\System` on fixed local drives. To use a saved rule, select it in Cleaner and run Analyze or Clean. The rule uses each file’s last modification time and keeps the folders intact. System TEMP rules require elevation.

The installer starts FreeCleaner using the original user's context when available. An update keeps the verified installation directory and reuses the previous shortcut selection. Setup stores the default language in the installation registry, which the app reads when the user has no language preference. Uninstall removes installer-owned registry values and keeps user files.

| Environment | Verification |
| --- | --- |
| Windows 11 25H2 / 26H2 x64 | Target for desktop and packaged-app smoke tests |
| AtlasOS on Windows 11 25H2 x64 | Target for a separate smoke test using the installed Atlas playbook and its options |
| Windows on ARM | Current release workflow produces an x64 package. A native ARM64 build requires its own packaging and verification |
| GitHub Actions quality job | Windows Server 2022 x64 with Python 3.13. Exercises source-level tests and does not cover Windows 11 or an Atlas desktop |

The compatibility smoke test covers standard-user and elevated launch, Ukrainian UI, temporary files, locked files, directory junctions, unavailable Windows components, and installer updates. See the [Microsoft Windows release list](https://learn.microsoft.com/en-us/windows/release-health/supported-versions-windows-client) and [Atlas supported Windows versions](https://docs.atlasos.net/install-faq/windows-editions/).

## 1.2.0.0 build-52 — Installer update mode and recent release changelog

- Installer detects an existing FreeCleaner installation and switches into update mode.
- Update mode reuses the existing installation folder and skips shortcut/directory steps that are only needed for first install.
- Installer records install mode and installed version for future maintenance.
- The app fetches the latest 5 GitHub releases and builds the update changelog from their tags and notes.
- Update dialog now shows recent release history instead of only the latest release body.
- Release notes are cleaned into short readable lines before they are shown in the UI.


## 1.2.0.0 build-49 — Localization cleanup

- Replaced the old QMessageBox update prompt with a non-blocking FreeCleaner-styled update window.
- Added version comparison cards, installer asset details, release notes and the exact local update path.
- Added live download progress with percentage, downloaded/total size, speed and estimated time remaining.
- Added cancellation support for active update downloads.
- Kept GitHub Release open action available directly from the update window.
- The installer is launched only after the download finishes and the UI clearly shows the handoff state.
- Failed/cancelled downloads can be retried from the same window.


## Build 27 highlights

- Removed the per-file PowerShell cleanup fallback that caused `Test-Path -LiteralPath $args[0]` errors on Windows 11 when locked temp files were encountered.
- Cleanup now stays native: Python file removal, extended-path handling, and `MoveFileExW` scheduling for reboot-delete where appropriate. No cmd.exe/PowerShell recursion is used for normal temp-file deletion.
- Locked/in-use temp files are classified as `skipped_busy` instead of application errors, keeping `errors.log` focused on real FreeCleaner failures.
- `system.log` still records full cleanup totals, remaining files, skipped busy items, scheduled reboot deletes, and elapsed time for QA/debugging.
- Powercfg status probing reuses the active scheme GUID cache and stops probing `/GETACVALUEINDEX` after `/QUERY` proves an OEM setting block is hidden.
- Dynamic tick toggling is now idempotent: if BCDEdit already has the desired value, FreeCleaner logs a no-op instead of writing the same boot option repeatedly.
- Toggle and background QThreads are no longer parented to the main window, reducing cross-thread QObject ownership warnings during worker cleanup.

## Build 25 highlights

- `system.log` now includes a per-launch session id, process snapshot, Qt/FreeCleaner environment flags, command context, return code, stdout/stderr and elapsed time for system calls.
- Optional Windows probes are no longer written as application errors when the OS simply does not expose a setting. Their raw answers still stay in `system.log` for QA.
- BCDEdit status detection now falls back from `bcdedit /enum {current}` to plain `bcdedit /enum` and `bcdedit /enum all`, fixing the Windows 11 “specified entry type is invalid” case from the uploaded logs.
- Power profile status detection now falls back from `/GETACVALUEINDEX` to `/QUERY` and parses both output formats.
- Admin-only optimizer switches stay clickable in non-admin mode so the user gets an admin-required message instead of dead-looking controls.
- Startup/source launch path stays windowed through `app.pyw`/`pythonw`; packaged `.exe` remains `console=False`.
- Added `FreeCleaner.pyw` as a no-console source launcher for Windows double-click testing.

![Platform](https://img.shields.io/badge/platform-Windows%2010%20%2F%2011-blue)
![Python](https://img.shields.io/badge/python-3.x-green)
![License](https://img.shields.io/badge/license-MIT-black)
![Status](https://img.shields.io/badge/status-active%20development-brightgreen)

FreeCleaner is a lightweight Windows desktop utility focused on cleaning temporary and non-essential files in a simple, clear, and privacy-friendly way.

The project is designed around a local-first workflow, understandable actions, and a clean desktop experience without unnecessary clutter.

---

## Overview

FreeCleaner helps users remove junk data, temporary files, and other low-value leftovers that build up over time on Windows systems.

The main goal of the project is not to become a bloated "all-in-one miracle optimizer," but to stay:

- simple
- readable
- local-first
- user-controlled
- practical for everyday use

The gaming optimizer controls the current user's Game Mode preference, pointer acceleration, and Windows power plans. It includes direct access to the Windows pages for Game Mode, Captures, and Graphics.

---

## Features

- Clean temporary and non-essential files
- Expanded Windows, browser, app, launcher, shader cache, Windows log, ProgramData/SystemTemp and packaged-app temp cleanup
- Safer cleanup traversal that skips symlinks/junctions instead of following them
- Windows gaming preferences, power plans, and read-only gaming, streaming and OneDrive diagnostics
- Conservative registry leftovers cleanup for clearly broken Open With/Application, App Paths and startup entries, with registry backup before deletion
- UI filtering that hides empty sections and keeps large task lists easier to scan
- Full Qt / PySide6 interface with Home, Cleaner, Optimizer, Registry Safety, Diagnostics and Settings areas
- Cleaner dashboard shows the system drive label, letter and free/total capacity.
- Per-run QA logs are recreated in the FreeCleaner user-data `logs/` folder: `startup.log`, `app.log`, `errors.log`, `actions.log`, `security.log`, `system.log` and `qa.log`. `system.log` keeps raw Windows/HTTP/registry responses for debugging.
- Checkboxes for cleanup modules with dynamic selected-size estimates and instant switch-style controls for optimizer/registry tweaks initialized from real status
- Manual registry backup and guided restore flow for optimizer registry changes
- Local-first workflow
- Privacy-friendly design
- Built-in access to bundled project documents
- Support for custom language packs
- Lightweight structure focused on clarity and usability

---

## Why FreeCleaner

Many cleanup tools become overloaded with ads, confusing controls, background behavior, or unnecessary features.

FreeCleaner is built with a different approach:

- predictable behavior
- clear interface
- understandable cleanup actions
- no intentional hidden data collection
- easier customization and localization

In short: it tries to clean the PC, not the user’s patience.

---

## Screenshots

Add your screenshots here after publishing visuals for the project.

![Main Window](https://raw.githubusercontent.com/CraftRom/FreeCleaner/refs/heads/main/assets/screenshots/main-window.png)

---



## Cleanup scope notes

FreeCleaner targets rebuildable caches, temporary folders, logs and dumps. Newer cleanup coverage includes CryptnetUrlCache, IconCache.db, Windows user caches, Windows Update / WaaSMedic logs, setup/upgrade logs, WMI diagnostic ETL logs, ProgramData temp, Windows SystemTemp, DeviceMetadataCache, additional Delivery Optimization cache locations and conservative Microsoft Store packaged-app temp folders.

Registry cleanup is deliberately narrow. It does not touch COM, services, drivers, uninstall entries, shell extensions or broad file associations. It only removes clearly broken application/open-with/startup records that point to missing executable files and creates a registry backup first.


## OneDrive handling

FreeCleaner treats OneDrive as a background-impact component, not as a normal junk folder.

OneDrive actions are intentionally conservative:

- clean only OneDrive logs, setup logs, crash reports and rebuildable WebView/GPU caches;
- never delete the user's OneDrive sync folders or documents;
- provide a read-only OneDrive report for installed/running/autostart/policy/cache status;
- stop the current OneDrive process and remove current-user startup when the disable action is selected;
- enable the Windows OneDrive sync-blocking policy only when FreeCleaner is running with administrator rights;
- provide a restore action that removes that policy and starts OneDrive again when possible.

Account unlinking and uninstalling are left to the official OneDrive UI because forcing those steps from a cleaner can confuse users and break expected sync behavior.

## Streaming and OBS diagnostics

FreeCleaner includes read-only diagnostics for OBS and streaming workflows. It checks OBS profiles, selected encoders, recording format, Replay Buffer state, recent OBS logs, dropped-frame hints, encoder/rendering overload hints, current CPU/RAM/GPU pressure and a small temporary disk write test.

The diagnostics do not rewrite OBS profiles automatically. That is intentional: changing encoders, scenes, recording paths or containers without user review can break a working streaming setup. The tool reports findings so the user can adjust OBS deliberately.

## Windows 10/11 gaming optimizer notes

FreeCleaner does not assume that Windows secretly throttles older CPUs on purpose. The practical, user-controllable performance limiters are regular Windows policies and security features:

- **Power plans**: FreeCleaner can activate High Performance or Ultimate Performance and verify the result by GUID. Turning either switch off selects Balanced. Power-plan settings are left intact, including settings changed by older FreeCleaner builds. When Ultimate Performance needs to be created, FreeCleaner uses one dedicated scheme GUID and reuses it on subsequent runs.
### Optimizer audit

| Setting | Behavior |
| --- | --- |
| Power plans | Active state comes from the active scheme GUID, independent of display names and locale. Disabled or unavailable plans are distinguished from an unreadable state. Changing a plan verifies the active GUID before reporting success. |
| Game Mode | Reads and changes the documented per-user setting, then reads it back. A missing, unreadable or wrongly typed value is reported as unknown. |
| Pointer acceleration | Reads the active Windows setting through SystemParametersInfo. Changes preserve the two thresholds and use standard acceleration when enabled. |
| Captures and HAGS | Managed in Windows Settings. The diagnostic report shows saved preferences and policy. Windows Settings exposes the HAGS control on supported hardware and drivers. |
| Network throttling, system-wide Power Throttling and MMCSS presets | Removed from the optimizer. The app has no general performance result to verify for these broad presets. Microsoft documents that MMCSS ignores GPU Priority and SFIO Priority and clamps task priority for the High category. |
| Dynamic tick and standby cache purge | Removed from the optimizer. The former is a Windows boot debugging option. Purging the cache through an internal NT call provides no reusable on/off state or verified performance benefit. |

Older registry backups can still be opened from Registry. The diagnostic report labels legacy configuration separately from active settings.

References: [Windows 11 settings](https://learn.microsoft.com/en-us/windows/apps/develop/settings/settings-windows-11), [SystemParametersInfo](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-systemparametersinfow), [HAGS](https://devblogs.microsoft.com/directx/hardware-accelerated-gpu-scheduling/), [MMCSS](https://learn.microsoft.com/en-us/windows/win32/procthread/multimedia-class-scheduler-service), [BCDEdit /set](https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/bcdedit--set).


## Project Structure

A typical structure may look like this:

```text
FreeCleaner/
├─ app.py
├─ freecleaner/
│  ├─ app.py
│  ├─ design.py
│  ├─ logic.py
│  ├─ version_info.py
│  └─ ...
├─ lang/
│  └─ *.json
├─ assets/
│  ├─ icons/
│  └─ screenshots/
├─ LICENSE
├─ PRIVACY_POLICY.txt
└─ README.md
```

---

## Requirements

- Windows 10 or Windows 11, x64
- Python 3.10–3.14 for source runs (the release workflow uses Python 3.13)
- Administrator rights for registry, power policy, DISM, BCDEdit and system cleanup actions
- Project dependencies required by the application

---

## Installation

### Run from source

Make sure Python is installed, then run:

```bash
python app.py
```

If the entry point is different in your setup, run the correct startup file for your project.

### Install dependencies

If the project includes a requirements file:

```bash
pip install -r requirements.txt
```

If not, install the dependencies manually according to the project modules you use.

---

## Build an executable

If you package FreeCleaner into an `.exe`, make sure all required assets are included:

- icons
- language files
- `LICENSE`
- `PRIVACY_POLICY.txt`
- images and other UI resources

Example with PyInstaller:

```bash
pyinstaller FreeCleaner.spec
```

Or:

```bash
pyinstaller --noconfirm --onefile --windowed app.py
```

Adjust the command to fit your real project structure.

---

## Custom Language Packs

FreeCleaner supports external JSON language files.

Each custom language file should include a `NAME` field used as the visible language name in the UI.

Example:

```json
{
  "NAME": "English",
  "app_title": "FreeCleaner",
  "close": "Close"
}
```

### Notes

- Built-in languages may be handled separately from external ones
- External language files should be placed in the correct language folder next to the application
- Translation keys should stay consistent with the application’s expected structure
- User-friendly naming is recommended for public distributions

---

## Documents

FreeCleaner includes bundled project documents that can be opened from the application:

- **LICENSE** — explains how the software may be used and distributed
- **PRIVACY_POLICY.txt** — explains what the app does and does not do with user data

---

## Privacy

FreeCleaner is designed to work locally on the user’s PC.

It does **not** intentionally upload personal files, cleanup results, or private documents to external servers.

Typical operations are performed locally and only for the cleanup actions selected by the user.

For more details, see:

- `PRIVACY_POLICY.txt`
- `LICENSE`

---

## Main Principles

- **Local first** — cleanup happens on the user’s device
- **User control** — the user decides what to run
- **Clear UI** — no hidden magic and no unnecessary clutter
- **Readable documentation** — bundled documents are easy to access
- **Extensible languages** — translations can be added through JSON files

---

## Current Focus

Current development priorities include:

- improving UI clarity
- expanding safe cleanup targets without touching personal data
- refining quick profiles so they do not duplicate each other
- improving cleanup safety around protected links, junctions, and system paths
- improving rendering performance
- keeping language packs complete and easy to maintain
- keeping the project lightweight and understandable

---

## Limitations

FreeCleaner is not intended to be:

- a cloud sync utility
- a remote monitoring tool
- an antivirus
- a full replacement for professional enterprise maintenance tools

It is a focused desktop cleanup utility.

---

## FAQ

### Does FreeCleaner upload my files?

No. FreeCleaner is designed as a local-first desktop utility and is not intended to upload your personal files as part of normal usage.

### Does it require an account?

No. FreeCleaner does not require an account for local use.

### Can I add my own language?

Yes. External JSON language packs can be added if they follow the expected translation key structure.

### Is it safe to use?

It is designed to be simple and transparent, but users should always review cleanup actions before confirming deletion.

### Can I build it into an `.exe`?

Yes. A packaged executable can be built with tools such as PyInstaller, as long as required resources are included.

---

## Contributing

Contributions, improvements, bug reports, UI suggestions, and translation updates are welcome.

You can contribute by:

- reporting bugs
- improving translations
- refining the interface
- optimizing performance
- improving documentation

---

## License

This project is licensed under the MIT License.

See the `LICENSE` file for details.

## Supported Windows architecture

FreeCleaner release builds support **64-bit Windows 10 and Windows 11 only**.

- `*-win64.exe` is built with 64-bit Python and Qt/PySide6.
- 32-bit Windows is rejected because the current Qt/PySide6 package has no supported win32 build.
- WOW64 detection is retained only for defensive path handling and diagnostics; it does not imply that a 32-bit release is produced.

## Windows installer builds

The release workflow produces a portable package and an installable setup file:

- `FreeCleaner-<version>-win64-portable.zip` — the complete PyInstaller one-directory package;
- `FreeCleaner-<version>-win64-setup.exe` — installer for 64-bit Windows only;
- `SHA256SUMS.txt` — release asset checksums;
- `SIGNING_STATUS.txt` — publisher and certificate-pin metadata.

The executable is intentionally not published alone because the current PyInstaller profile is a one-directory build and requires the adjacent Qt/Python runtime files.

The installer is built with Inno Setup and includes:

- installation into 64-bit `Program Files`;
- Start Menu shortcut;
- optional Desktop shortcut;
- uninstall entry in Windows “Programs and Features”;
- license page;
- admin privileges, because cleaner functions need system-level access.

Manual installer build after PyInstaller:

```powershell
.\scripts\build_installer.ps1 `
  -ExePath "dist\FreeCleaner\FreeCleaner.exe" `
  -Arch "win64" `
  -Version "0.2.0.0-build-1" `
  -OutputDir "dist"
```


## User-writable runtime data

Installed copies can live under `C:\Program Files`, which is read-only for normal users.
FreeCleaner therefore stores mutable runtime data in the current user's local data folder instead of the installation directory:

- config: `%LOCALAPPDATA%\FreeCleaner\config.json`;
- update downloads: `%LOCALAPPDATA%\FreeCleaner\updates`;
- registry backups: `%LOCALAPPDATA%\FreeCleaner\registry_backups`.

This lets update downloads complete without administrator rights. Windows may still show a UAC prompt when the downloaded installer starts, because replacing files under `Program Files` requires elevation.

## Update asset selection

The in-app updater selects the installer by the current Windows architecture:

- 32-bit Windows is not supported by the PySide6/Qt build.
- 64-bit Windows downloads `FreeCleaner-<version>-win64-setup.exe`.

The updater avoids downloading an incompatible `win64-setup.exe` on 32-bit Windows.

### Update security

Before an installer is launched, FreeCleaner now requires all of the following:

- an HTTPS GitHub release-asset URL and an allowed final redirect host;
- a bounded response size and a matching `Content-Length` when one is supplied;
- a matching release asset size when GitHub provides it;
- a matching SHA-256 digest when GitHub provides an asset digest;
- a valid Authenticode signature from the configured FreeCleaner publisher;
- successful atomic promotion from a temporary `.part` file.

Every release build requires `WINDOWS_SIGNING_CERTIFICATE_BASE64` and `WINDOWS_SIGNING_CERTIFICATE_PASSWORD` GitHub Actions secrets. Missing signing material stops the workflow; unsigned release assets are never published.

During the current verification transition, the workflow supports the project self-signed code-signing certificate as a normal release certificate:

- the certificate is imported into the isolated runner and temporarily trusted only for build-time signature verification;
- the EXE and installer are both Authenticode-signed and validated before publication;
- the certificate SHA-256 fingerprint and subject are embedded into the packaged updater;
- on user machines, the updater accepts an otherwise-untrusted self-signed chain only when the exact embedded SHA-256 certificate pin, self-signed subject/issuer, and expected publisher all match;
- a same-name replacement certificate is rejected because publisher-name matching alone is never sufficient;
- the release contains `SIGNING_STATUS.txt` and `SHA256SUMS.txt`;
- GitHub Release publication proceeds normally after signature and checksum verification.

Windows SmartScreen can still warn about a self-signed certificate because it is not part of the public Windows trust chain. This does not weaken FreeCleaner's certificate pinning, but the certificate should be replaced with the verified CA-issued key once verification is complete.

To create the temporary self-signed release secrets without OpenSSL or third-party programs, run:

```bat
scripts\create_self_signed_release_certificate.bat
```

The generator now removes the original certificate, re-imports the exported PFX, and verifies that the PFX still contains a private key and the Code Signing EKU before writing the secret files. Copy the complete contents of both generated files into the matching repository Actions secrets, replace both old values together, and then delete the local `signing-secrets` directory. Do not paste a filename or file path as a secret value.

Before replacing the temporary self-signed certificate with the verified CA-issued certificate, publish one transition release signed by the current certificate while setting `WINDOWS_NEXT_SIGNING_CERTIFICATE_SHA256` to the SHA-256 fingerprint of the future certificate. That transition build embeds both pins, allowing the next release to rotate certificates without breaking in-app updates.

## Adaptive scan/clean threading

FreeCleaner now chooses worker counts dynamically instead of using fixed limits:

- Scan starts around half of logical CPU threads because scanning is mostly disk-bound.
- Cleaning starts at logical CPU threads minus two to keep Windows responsive.
- During work, each batch re-checks CPU and RAM pressure through Windows APIs and reduces workers on loaded systems.
- No extra runtime dependency is required in the packaged build; source runs require Python 3.10–3.14 on 64-bit Windows 10/11.

## Diagnostics dashboard

FreeCleaner includes a read-only **Diagnostics** tab for gaming and streaming checks.
It does not change OBS profiles, Windows registry values, power plans, scenes, or recording settings automatically.

The dashboard shows cards for:

- OBS profiles, stream/record encoders, recording format, Replay Buffer and recent overload/NVENC issues;
- Windows Game Mode, Captures/Game DVR, HAGS, active power plan and per-app GPU preference entries;
- quick write-speed test for the OBS recording folder or the system temp folder;
- dropped-frame warnings found in recent OBS logs;
- practical recommendations that avoid unsafe one-click tweak behavior.


## Cleanup engine and conflict handling

Recent stability improvements focus on doing less duplicate work while keeping cleanup safe:

- directory task paths are normalized and cached so analysis and cleanup do not repeatedly resolve the same targets;
- scan and clean operations use one adaptive worker pool per run phase instead of repeatedly creating short-lived pools;
- OneDrive disable actions run before cache cleanup when selected, which reduces locked files without deleting synced user data;
- mutually exclusive optimizer actions are resolved before execution, including competing power plans;
- the OneDrive cleanup category is included in analysis summaries so estimates no longer fall into an untranslated/mixed category.

The cleaner still preserves target root folders, skips symlinks/junctions/reparse points, and avoids deleting user documents or OneDrive sync folders.

## Modern Qt UI performance layer

The UI layer now uses PySide6/Qt instead of the old legacy UI frontend:

- one Qt application layer (`freecleaner.qt_app`) is used for startup and builds;
- cleanup work stays off the UI thread through `QThread` workers;
- cleanup modules use checkbox rows, while optimizer/settings actions use switch controls;
- task rows cache translated title/description text for search and filtering;
- registry switches sync against the real current registry state before display;
- admin-only and unsupported actions have separate visual states instead of looking broken.

## Earlier Qt migration — Qt UI rebuild

- Primary frontend moved to PySide6/Qt.
- Removed Quick profiles completely.
- Rebuilt the interface into Cleaner, Optimizer, Registry safety, Diagnostics and Settings pages.
- Cleanup modules use checkboxes; optimizer tweaks use switch controls.
- Registry tweak switches read current registry state and show whether the target value is already applied.
- Registry backup/restore is now a dedicated safety page.

## Earlier Qt build — full Qt migration polish

- Added a Qt splash screen for startup.
- Updated the UI closer to a modern NVIDIA-App-style layout: compact left rail, dark surfaces, green active accent, right-side toggles and flat section rows.
- Restored visible app functions in the Qt interface: license, privacy policy, update check, admin relaunch, config folder, diagnostics, registry backup and registry restore.
- Added visual status pills for available, admin-only, applied and unavailable actions.
- Added animated switches and page fade transitions.
- Updated runtime requirement to the PySide6 6.11.x line on Python 3.10+ x64/ARM64 supported wheels.


## Build 17 notes

- Startup now uses a lightweight Qt bootstrap so the splash appears before heavy imports.
- High DPI policy is applied before `QApplication`, removing the Qt warning.
- Splash and toast animations no longer use unsafe signal disconnects.
- Side navigation uses generated original SVG icons in `assets/icons/nav`.
- Optimizer switches execute immediately; the old duplicate “apply selected tweaks” button was removed.
- Cleaner checkbox changes update selected count and estimated selected cleanup size dynamically.
- Diagnostics now uses separate system/gaming/streaming/OneDrive cards.


## Build 19

- Removed the grey main-window flash behind the splash by delaying the main window show until the splash fade starts closing.
- Guarded Qt high-DPI setup so it is never called after QApplication already exists.
- Added `app.pyw` for source GUI launches without a console window on Windows.
- Centralized hidden subprocess startup options for Windows helper commands.
- Fixed optimizer toggles that stayed visually disabled after a worker finished.
- Deferred registry/power status sync until controls are re-enabled.
- Admin-only optimizer toggles remain clickable and revert with a clear admin-required message instead of looking broken.
- Improved power-plan recognition using `powercfg /GETACVALUEINDEX` for AC settings when available.



## 0.2.1.0 build-37 — Home tiles, UI animations and nav icon stability

- Made every Home dashboard block a full clickable navigation card instead of relying on a small text link.
- Added lightweight fade-in/fade-out animations for page switches, toast notifications, Home cards and filtered task rows.
- Added `FREECLEANER_DISABLE_UI_ANIMATIONS=1` as a fallback for problematic GPU/Qt environments.
- Cached and re-applied side navigation icons after minimize/restore/application state changes to prevent missing icons.
- Kept fallback glyphs for nav buttons if an SVG/PNG asset cannot be loaded.


## 0.2.1.0 build-36 — Home header admin button cleanup

- Removed the duplicate admin access status pill from the Home hero header.
- Kept the administrator action button in the same header position.
- Left other admin status indicators and settings controls unchanged.

## 0.2.1.0 build-35 — CI PySide6 packaging compatibility

- Fixed GitHub Actions dependency installation by moving release builds from Python 3.8 to Python 3.13.
- Removed the unsupported Windows x86/win32 build matrix entry for the Qt/PySide6 package.
- Kept `PySide6==6.11.1` but now installs it only on supported Python `>=3.10,<3.15` runtimes.
- Switched dependency install commands to `python -m pip ...` so the workflow always uses the selected setup-python interpreter.
- Updated release documentation to describe the current x64-only Windows build path.



## 0.2.1.0 build-45 — Native splash name/version and paint stability

- Shows the application name and exact package version directly on the native startup splash.
- Fixes Win32 GDI paint API prototypes so 64-bit HBRUSH/HFONT handles are not truncated during `WM_PAINT`.
- Prevents repeated ctypes callback tracebacks from escaping splash painting.
- Keeps the quiet native splash visible while PySide6 and Qt modules are prepared.

## 0.2.1.0 build-41 — Native splash Python 3.13 handle fix

- Fixed native Win32 splash creation on Python 3.13 where `ctypes.wintypes.HCURSOR` may be missing.
- Added explicit fallback handle aliases for `HICON`, `HCURSOR`, `HBRUSH`, `HWND` and `HINSTANCE`.
- Pinned Win32 API return types and arguments for 64-bit-safe `HWND`/GDI handle usage.
- Fixed `LoadCursorW(IDC_ARROW)` so the integer resource is passed as a raw pointer, not as a Unicode string.
- Prevented the app from falling back to the flickery Qt splash because of Python ctypes metadata differences.

## 0.2.1.0 build-40 — Quiet native Qt startup splash

- show a silent native Win32 splash before importing PySide6/Qt modules;
- keep the splash visible while QApplication, QtWidgets and the full FreeCleaner UI are prepared;
- prevent the splash from disappearing during “Підготовка модулів Qt…”;
- avoid taskbar/activation flicker by using a no-activate toolwindow splash;
- close the splash only after the main Qt window is constructed and ready to show;
- keep a Qt splash fallback for non-Windows/source environments.

## 0.2.1.0 build-39 — Startup splash flicker guard

- Kept the bootstrap splash as a single native splash window without Tool/topmost owner transitions.
- Processed one safe paint pass before heavy Qt module import so the splash is stable during startup.
- Delayed global Qt stylesheet application until after the splash is closed and before the main window is shown.
- Reworded the startup progress sequence so Qt module preparation is displayed before importing the full UI.
- Reduced QPA startup logging noise that could surface as transient background activity in source/debug runs.

## 0.2.1.0 build-38 — Settings UX, config toggles and UI polish

- Rebuilt Settings into clearer Interface, Startup, Safety, Notifications, Info and License tabs.
- Added UI controls for settings that were previously only configurable through config keys or environment flags: UI animations, animation duration, startup status sync, startup update gate and background worker limit.
- Kept existing controls for auto update checks, heavy-action confirmations, compact UI logs and notification behavior, but moved them into more logical sections.
- Runtime flags now apply from config at startup and update live where safe.
- Added clickable setting cards with hover/pressed states and lightweight fade-in polish.
- Background diagnostics/update/registry job limit is now configurable from Settings instead of being hardcoded.
- Compact event log mode now hides noisy helper command lines from the visible UI log while retaining full disk logs for QA.