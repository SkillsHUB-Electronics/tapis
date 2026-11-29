# Changelog

All notable changes to Tapis (called Noise Filter before 0.11.0) are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/). Downloads and full release notes are on the
[releases page](https://github.com/SkillsHUB-Electronics/tapis/releases).

## [Unreleased]

## [0.12.1] - 2026-11-29

Accessibility fixes from a WCAG 2.1 AA review of the app and the sample review page.

### Fixed
- **Keyboard focus is visible.** Buttons, check boxes, switches, sliders, tabs, the Start button,
  the Light/Dark/System buttons and the EQ band controls now show a clear ring when reached with Tab.
  Before, only text boxes changed.
- **Screen readers name every control.** The microphone and output device lists, every slider
  (Strength, Mix, High-pass, Gate, Output gain, compressor and limiter), the compressor number boxes
  and each EQ band row ("Band 1, Frequency", "Lock band 1", "Remove band 1") are announced by name.
  The level meter reports its value, and status-bar messages are read out when they appear.
- **Contrast.** White text on blue (Start, the selected tab and theme button) now meets 4.5:1 in
  both themes (it was as low as 2.6:1 in the dark theme). Check-box and text-box outlines, sliders,
  the level meter, the output spectrum and the lock icon meet 3:1, so empty check boxes are visible
  in the dark theme.
- **Small or scaled screens.** The Filter and Equalizer tabs scroll, so the window can be made much
  smaller (minimum height about 340 px instead of 712 px) and nothing is cut off at 125 % or 150 %
  Windows scaling on a 1366 x 768 laptop.
- Tab order follows the screen (devices, Start, then the tabs); the spectrum graphs no longer take
  empty Tab stops. The consent and privacy text of the "Send a noise file" dialog is larger (9 pt).
- Sample review page: darker muted text and buttons (4.5:1), a label for the password box, list rows
  that can be focused and are announced as selected, announced notifications whose Undo stays while
  the pointer or focus is on it, and a "Pintasan keyboard" switch to turn the single-letter
  shortcuts off.

### Added
- Tests that check the theme colours against WCAG contrast and that every control has a name.

## [0.12.0] - 2026-11-29

### Changed
- **New logo.** The app icon is now a navy rounded tile with a "T" and a sound wave, used for the
  window, taskbar, tray (with the green "running" dot), `Tapis.exe`, the installer and the sample
  review page. The header of the window shows the new "tapis" wordmark (white on the dark theme).
- The installer shows the logo on its welcome page and in the header of every page.
- README header uses the stacked logo, with a white-lettered version for GitHub's dark mode.

### Added
- `docs/brand/`: the logo files with transparent backgrounds, kept apart: icon alone, wordmark
  alone, and icon above wordmark, each in navy (light backgrounds) and white (dark backgrounds),
  plus a 1280 x 640 social preview. See [docs/brand/README.md](docs/brand/README.md).
- `tools/brand_assets.py` regenerates every logo file (app icons, `.ico`, installer images, Worker
  logo) from the master artwork in `docs/brand/source/`.

## [0.11.2] - 2026-11-23

### Fixed
- **Room noise refused as "contains voices or music".** The on-PC voice check mistook machine noise
  with a tone (fan blades, air conditioner, fridge compressor, a passing engine) for a voice. When the
  AI model's second opinion is available (always in the installed app), the pitch check now looks for
  syllables and fast intonation instead of any slow pitch drift. Voices are still refused.
- If a voice is heard in only one half of a **Record noise** recording, the clean half (5 s) is offered
  instead of throwing everything away.

## [0.11.1] - 2026-11-23

### Fixed
- **Microphone blocked by Windows.** When Start cannot open the microphone, Tapis now explains
  the cause (Windows privacy switch "Let desktop apps access your microphone", antivirus, mute
  key, device in use by another app, device unplugged) with a button that opens the right Settings
  page. A microphone that only delivers silence (muted or blocked) is detected after a few seconds.
- Laptop microphones that refuse a mono 48 kHz stream (array microphones with audio effects) now
  open in their own channel layout. If exclusive mode fails, the filter falls back to shared mode.
- **Record noise** opens only the microphone, so it works without VB-CABLE and while the output
  device is busy. Start is disabled during the recording. A few dropped 10 ms frames on a busy PC
  no longer throw the recording away.
- **Sending noise samples.** HTTPS is now verified through Windows itself (with Mozilla's roots as
  a fallback), which fixes certificate errors on PCs whose root store is incomplete. Slow or
  dropped connections are retried, and a failure says why (no internet, network filter, too many
  samples, server message) instead of a raw error.

## [0.11.0] - 2026-11-23

### Changed
- **New name: Tapis.** *Tapis* is Javanese for a sieve or filter. The window, tray, installer
  (`Tapis-Setup-<version>.exe`), program (`Tapis.exe`), Start menu and documents use the new name.
- The command-line companion is now `tapisctl` (was `nfctl`); the MCP server is named `tapis`.
  Re-run `tapisctl mcp-config` and paste the new entry into your AI app.
- The repository moved to [github.com/SkillsHUB-Electronics/tapis](https://github.com/SkillsHUB-Electronics/tapis);
  old links redirect.
- `CLAUDE.md` added: a short guide for AI agents on other devices (new names, what kept the old name).
- CI downloads ONNX Runtime with `tools/ci/get_onnxruntime.py`, which falls back to the official NuGet
  package when the GitHub release download fails.

### Updating from Noise Filter
- Run the new setup: it replaces the old installation, moves it to `C:\Program Files\Tapis`,
  removes the old shortcuts and keeps "Start with Windows" on if it was on.
- Settings, downloaded AI models and your sample-sharing ID move from `%APPDATA%\NoiseFilter` to
  `%APPDATA%\Tapis` the first time Tapis starts.

## [0.10.0] - 2026-11-14

### Added
- **Vocal / singing mode** (Filter tab): keeps the harmonics, breath and natural decay of speech
  and singing so the voice no longer sounds dry. Spectral peaks that stand out from the noise keep
  their full level, the adaptive noise estimate never climbs into them (long sung notes are no
  longer learned as noise), high frequencies are cut more gently, gains close more slowly and the
  gate is softer. With the AI model it keeps 10 % of the original sound.
- **Mix** slider (dry/wet, 0-100 %): blends the filtered sound with the time-aligned original.
  70-85 % brings back warmth while keeping most of the noise reduction.
- `nfctl set vocal_mode=on mix=0.8` and the same settings through the MCP server.
- `nf-cli --vocal --mix 0.8`; C API v3 (`nf_config.vocal_mode`, `nf_config.mix`).
- `tools/vocal_compare.py`: before/after audio and spectrum comparison.
- Tooltips on Strength, Mix and Vocal mode explaining what to change when the voice sounds dry.
- Professional repository page: new README with screenshots, `docs/` guides, changelog, roadmap,
  contributing guide, security policy, code of conduct, and issue and pull request templates.
- `tools/readme_screenshots.py` renders the README screenshots from the real app.

## [0.9.0] - 2026-11-14

### Added
- **About** card in Settings: app version, AI model version, copyright, links to GitHub and the issue tracker.
- Privacy policy in English and Bahasa Indonesia, readable in the app and in the repository.
- MIT License for the source code; the bundled AI model is for non-commercial use.
- Third-party notices for Qt/PySide6, FFmpeg, NumPy, ONNX Runtime, VB-CABLE and other components.
- The installer shows the license and installs LICENSE, PRIVACY.md and THIRD_PARTY_NOTICES.md.

## [0.8.0] - 2026-11-14

### Changed
- Full redesign: card layout, large Start/Stop button, tabs with icons, status bar with engine,
  xruns, DSP time, latency and a segmented level meter.
- Light, Dark and System themes.
- Small laptops: tabs scroll instead of being cut off (tested at 1366 × 768, 125 % scaling).

## [0.7.1] - 2026-11-14

### Added
- Per-band lock and a "Lock presets" button in the Equalizer; both are remembered.
- 13 new stackable EQ presets (warmer, brighter, presence, broadcast, less muddy, less nasal,
  de-ess, rumble, fan/AC, headset, laptop mic, online meeting, echoey room).
- Frequency accepts decimals (0.1 Hz steps).

### Fixed
- EQ band fields no longer cut off values such as `-12.5 dB`.

## [0.7.0] - 2026-11-14

### Added
- `nfctl` command line to control the running app (JSON output).
- MCP server (`nfctl mcp`) for AI apps such as Claude Desktop and Claude Code.
- Installer option to add `nfctl` to `PATH`.

## [0.6.1] - 2026-11-14

### Added
- **Record noise…** button: records 10 s of room noise, checks it on the PC, and offers to share it.

## [0.6.0] - 2026-11-13

### Added
- **Send a noise file…**: share a recording (WAV, MP3, M4A, FLAC, OGG, up to 10 min), cut into
  at most five checked 10 s clips.
- Every shared sample is reviewed by a person before it is used for training.

## [0.5.1] - 2026-11-13

### Added
- Combine several EQ presets at once; overlapping bands are merged (up to 8).

## [0.5.0] - 2026-11-13

### Added
- System-tray icon, keep running when closed, start with Windows, resume filtering at launch.
- 8-band parametric equalizer with presets and user presets.
- Compressor and zero-latency limiter.
- Tabs: Filter & Spectrum, Equalizer, Compressor & Limiter, Settings.

### Fixed
- Overlapping controls on small or scaled screens.

## [0.4.0] - 2026-11-13

### Added
- Opt-in sharing of the *Learn noise* recording to help train the AI model (Cloudflare Worker + R2).
- Weekly automatic retraining with accepted samples.

## [0.3.0] - 2026-11-13

### Added
- NFNet AI denoiser, trained in GitHub Actions, with verified automatic model updates.
- "Check for AI model update" button.

## [0.2.0-beta.1] - 2026-11-12

### Added
- nf-core: C++17 realtime core with a native WASAPI engine and C API.
- Offline Windows installer with VB-CABLE bundled.
- App icon.

[Unreleased]: https://github.com/SkillsHUB-Electronics/tapis/compare/v0.12.1...HEAD
[0.12.1]: https://github.com/SkillsHUB-Electronics/tapis/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/SkillsHUB-Electronics/tapis/compare/v0.11.2...v0.12.0
[0.11.2]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.11.2
[0.11.1]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.11.1
[0.11.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.11.0
[0.10.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.10.0
[0.9.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.9.0
[0.8.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.8.0
[0.7.1]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.7.1
[0.7.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.7.0
[0.6.1]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.6.1
[0.6.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.6.0
[0.5.1]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.5.1
[0.5.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.5.0
[0.4.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.4.0
[0.3.0]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.3.0
[0.2.0-beta.1]: https://github.com/SkillsHUB-Electronics/tapis/releases/tag/v0.2.0-beta.1
