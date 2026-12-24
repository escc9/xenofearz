# Legal / Clean-Room Sanitation (Working Notes)

**Not legal advice.** For commercial release, obtain qualified legal review.

## Goal
Honor classic JRPG mechanics/feel while creating an original game with no Square Enix IP/assets.

## Do not copy into the product
- Names, logos, trademarks (Xenogears, character/place names, etc.)
- Story text, dialogue, scripts, lore, item/ability names as shipped
- Maps, layouts-as-art, 2D/3D art, sprites, textures, UI art, fonts
- Music, SFX, voice, FMV/STR assets
- Original code/binaries/compiled data files
- ROM images or extracted proprietary assets

## Allowed (with discipline)
- Original code written from clean-room whitesheets.
- Original data tables authored independently (numbers/mechanics re-expressed).
- Generic mechanical concepts (turn-based commands, status effects, etc.).
- Behavioral descriptions derived from observation/reverse engineering, documented as evidence.

## Process controls
- **Two-lane workflow:** analysis/evidence lane -> whitesheet -> fresh implementation lane.
- **No asset imports:** build pipeline rejects known original formats/names/hashes.
- **Rename everything:** use original project terminology.
- **Evidence tags:** Verified/Inferred/Hypothesis/Unknown; no copied text blocks.
- **Review gate:** PR checklist confirms no proprietary strings/assets.

## PR checklist
- [ ] No original names/strings/assets
- [ ] No copied tables/text from ROM
- [ ] Behavior sourced from whitesheet with evidence ref
- [ ] New code/data is original
- [ ] Tests use synthetic/original fixtures
