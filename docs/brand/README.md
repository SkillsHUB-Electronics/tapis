# Tapis brand

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="tapis-logo-white-360.png">
    <img src="tapis-logo-360.png" width="180" alt="Tapis logo: app icon above the tapis wordmark">
  </picture>
</p>

All files have a transparent background. Use the **navy** versions on light backgrounds and the
**white** versions on dark backgrounds. Do not redraw, recolour, stretch or put the logo on a busy
photo.

| File | What it is | Use it for |
|---|---|---|
| [`tapis-icon.png`](tapis-icon.png) | App icon alone, 512 px | Avatars, app stores, favicons, anywhere square |
| [`tapis-icon-full.png`](tapis-icon-full.png) | App icon alone, full resolution | Print, large renders |
| [`tapis-wordmark.png`](tapis-wordmark.png) | "tapis" wordmark alone, navy | Brand name on light backgrounds |
| [`tapis-wordmark-white.png`](tapis-wordmark-white.png) | Wordmark alone, white letters | Brand name on dark backgrounds |
| [`tapis-logo.png`](tapis-logo.png) | Icon above wordmark, navy | The full logo on light backgrounds |
| [`tapis-logo-white.png`](tapis-logo-white.png) | Icon above wordmark, white letters | The full logo on dark backgrounds |
| `tapis-logo-360.png`, `tapis-logo-white-360.png` | The stacked logo at 360 px | README header (light / dark mode) |
| [`social-preview.png`](social-preview.png) | 1280 x 640 card | GitHub **Settings > Social preview** |

## Colours

| Name | Hex | Where |
|---|---|---|
| Navy | `#01214E` to `#005EA5` | Icon tile (gradient), wordmark letters |
| Teal | `#5BF9E5` to `#01C6BE` | Sound wave, lower half of the T, dot of the i |
| White | `#FFFFFF` | Top of the T, wordmark on dark backgrounds |

## Regenerating

The master artwork is [`source/tapis-logo-master.png`](source/tapis-logo-master.png) (icon above
wordmark on white). Every file here and every logo the app uses is made from it:

```
python tools/brand_assets.py
```

It removes the white background (soft edges are un-mixed from white, so there is no white halo),
splits icon and wordmark, and writes `docs/brand/`, `noise_filter/assets/` (`icon.png`,
`icon_small.png`, `icon.ico`, `wordmark*.png`), the installer images
`packaging/windows/wizard-*.bmp` and the sample review page logo
`cloud/worker/src/review_logo.js`. To change the logo, replace the master and run the script; do
not edit the generated files by hand.
