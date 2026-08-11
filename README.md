# Kapsalon

Static site for Kapsalon — Freestyle Food, 3855 Decarie Blvd, Montreal.

Two pages, two languages:

| File | |
|---|---|
| `index.html` / `index-fr.html` | Brand landing page |
| `menu.html` / `menu-fr.html` | Ordering menu |

## Editing content

**Never edit the four HTML files — they are generated and will be overwritten.**

Change these instead, then rebuild:

- `data/menu.json` — every category, item, description and price, in both languages
- `data/strings.json` — all other page copy, in both languages

```sh
python3 tools/build.py
```

The build prints a summary and flags anything still unverified — estimated
prices and items awaiting a photo.

### Changing a price

Edit the number in `data/menu.json` and rebuild. Prices are stored once as a
number and formatted per language automatically: `$13.00` in English,
`13,00 $` in French, following Quebec convention.

### Adding a menu item

Add an object to the relevant category's `items` array:

```json
{
  "name": { "en": "Item name", "fr": "Nom de l'item" },
  "desc": { "en": "Description.", "fr": "Description." },
  "price": 12.99,
  "image": "img/menu/item-name.jpg"
}
```

- `desc: null` — no description line
- `price: null` — no price shown
- `image: null` — text-only row (matches items with no photo on the live site)
- `image: null` plus `"photoMissing": true` — dashed placeholder box, for items
  that do have a photo on the live site that we have not captured yet
- `"priceEstimated": true` — marks a price as a guess; the build lists these
  so they don't get forgotten

## Images

`tools/images.py` generates the responsive variants each page needs. Run it
after adding or replacing any photo in `img/`:

```sh
python3 tools/images.py
```

It writes 200px and 390px versions of each menu photo (plus 640/900/1170 for
the hero) in both WebP and JPEG. The pages reference those through `srcset`,
so a phone downloads a small file and a desktop a larger one — mobile image
payload drops roughly 65% versus serving one size to everyone.

Photos are currently cropped from phone screenshots of the live site, so they
are soft at large sizes. Replacing `img/menu/*.jpg` with real source files and
re-running the script is where the visible quality jump will come from.

## The hero video

`index.html` reserves a slot for it. The markup to swap in is written as a
comment in `tools/build.py` next to the hero — replace the `<picture>` with a
`<video>` and rebuild. Keep the clip under about 5 MB, 5–10 seconds, no audio.

## Still outstanding

- Opening hours and phone number — deliberately left blank rather than invented
- Photos for The Classic Waffle, Smoked Salmon Salad and The Classic (dessert)
- Confirmed prices for The Beef Waffle and The Classic (dessert)
- French wording should be reviewed by the client, particularly food terms and
  which product names stay in English

## Not functional

Sign in, Register, Search and the item rows are visual only. On the live site
those are handled by a third-party ordering platform; real ordering needs that
platform's backend or a replacement.
