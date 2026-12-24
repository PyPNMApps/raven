# RAVEN branding assets

| Role | Dark | Light |
| --- | --- | --- |
| Primary banner | `raven-logo-dark.png` | `raven-logo-light.png` |
| Application icon | `raven-icon-dark.png` | `raven-icon-light.png` |

The light banner uses the supplied light-blue variant. The
[asset inventory](../development/documentation-review.md#retired-artwork)
records how to retrieve the alternate white banner and retired copies.
These are PNG originals, not
vector artwork. README and embedded Qt resources choose light/dark automatically.

`tools/branding/generate.py --output NEW_DIRECTORY` regenerates theme icons,
Windows ICO (16/24/32/48/64/128/256), macOS ICNS and WiX BMPs into a new directory.
It reads `raven-icon-source.png`, the transparent icon master. Its exterior
background was removed with the built-in image-editing tool; the monitor screen
and magnifier artwork remain filled. Both themes use this same silhouette,
without cropping the opaque primary banners. The generator rejects opaque
exterior corners and preserves alpha through PNG, ICO and ICNS conversion.
Review icons against light and dark backgrounds at small sizes before
copying the two active PNG icons and native packaging files to their
checked-in locations. Generate review copies under `local/`. The two
generated theme favicons duplicate the tracked Windows icon. Packaging uses `packaging/windows/raven.ico` and
`packaging/macos/raven.icns`; banners and native icons have separate purposes.

The source ZIP is retained locally in ignored `development/raven-rebrand/`.
Application screenshots are captured from the actual Qt window; see
[the screenshot guide](../development/screenshots.md).

The sidebar blends the displayed logo edges into the active theme in QML. Fade
bounds follow `Image.paintedWidth` and `paintedHeight` so aspect-fit padding cannot
leave a rectangular seam. Verify both dark and light themes after changing logo
layout; preserve the original README PNGs and artwork lettering.
