# Wallpaper release checklist

## 2026-12-16

- [x] Review repository description and image license summary in `README.md`.
- [x] Validate all 100 collection JPEGs decode at their declared 1920×1080 or 3840×2160 dimensions.
- [x] Validate all 29 logo PNGs decode and include full transparency.
- [x] Publish the reviewed asset revision (`833dc3a`, tag `collection-4`), update the SunshineOS source pin and package recipes, and verify the 2026-D signed package channel.
- [ ] Verify SunshineOS consumes the published wallpaper revision before the next ISO build.
- [x] Recompose Eliz, Eirwen, and Midra's five collection roles against Sol's corresponding compositions; inspect a contact sheet and validate every collection image at 1920×1080 and 3840×2160.
- [x] Publish the recomposed collection revision: `d7b1d79` is the current `main` and `origin/main`.
- [x] Pin `sunshine-art-collection` to `d7b1d79`; package `1.2.0-3` is present in the signed `repo-2026d` channel.
- [x] Review all ten Suns' collection contact sheet and wallpaper-4 motifs: each collection keeps the abstract, ASCII, minimal, professional, and unique roles; Eliz's pink sunflower, Eirwen's clustered blue flowers, and Midra's black-centered flame flower fit the shared composition.
- [x] Add a restrained logo-minimal role for all ten Suns from their transparent edition marks; retain an unrelated single-object dark still life as the minimal role.
- [x] Replace desk scenes with sparse indoor architecture in the special Sun collections; bring Betelgeuse and Capella into the same no-desk interior rule.
- [ ] Inspect the revised ten-Sun contact sheet, validate all 120 collection images and all logo PNG transparency, then publish the asset and package revisions.
- [ ] Verify the newly built and boot-tested ISO loads the signed `sunshine-art-collection` package and exposes the correct installed wallpapers.
