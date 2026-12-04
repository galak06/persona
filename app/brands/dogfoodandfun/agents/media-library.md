# DogFoodAndFun media library

Real photos and videos of Nalla come first in every post, carousel and reel.
A plain brand card (made by `agents/dff_media.py`) is the fallback; outside
image or video generators are not used for now (Gil, 2026-12-04).

## Where the files are

The binaries never go in git (the repo is public). One copy lives in the
DogFoodAndFun project files, `dogfoodandfun/media/`, and on the Mac the agents
read them from `app/brands/dogfoodandfun/data/media/library/` (gitignored).
Copy new photos into both. The table below is the index the agents choose from.

## Rules

- **No person's face, ever.** Hands, arms, legs or a back are fine; a face is
  not, whoever it is. Gil included, unless he says otherwise in writing.
- **Strip location.** Most phone photos carry GPS in their EXIF. Every image
  and reel must go through `dff_media.py` (slides, `clean`, `reel-from-clip`),
  which re-encodes and drops all metadata. Never upload an original.
- **No place names.** Do not name or caption a city, park or street, and skip
  frames where a sign or building makes the place obvious.
- **Only Nalla is Nalla.** Other dogs and the cat appear only as "a friend";
  never caption another dog as Nalla.
- **Generated images are labelled.** The older Gemini/OpenArt images (below)
  may be reused only as illustrations, never as "Nalla", with no AI-looking alt
  text (the precheck fails that).
- When a post needs a photo the library cannot give (a product in use, a
  specific food), use a brand card and add a `NEEDS GIL: photo of ...` line to
  the run log rather than faking it.

## Index (project files `dogfoodandfun/media/`, December 2026)

Nalla: fluffy black-and-tan shepherd mix, about 50 lb. GPS = has location in EXIF.

| File | What it shows | Best for | Notes |
| --- | --- | --- | --- |
| `IMG-20210226-WA0010.jpg` | Nalla close-up, smiling, blue sky | Hero, carousel cover | Best portrait |
| `IMG-20210226-WA0033.jpg` | Young Nalla lying on grass, close-up | "About Nalla", puppy stories | |
| `2.jpeg`, `3.jpeg`, `4.jpeg`, `7.jpeg` | Nalla sitting indoors, collar, tiled floor | Food and feeding posts, "what Nalla ate" | Clean, neutral |
| `5.jpeg`, `6.jpeg` | Nalla side profile indoors | Grooming, coat posts | |
| `WhatsApp Image 2026-07-12 at 15.23.32.jpeg` | Nalla sitting indoors (2026) | Current-day posts | |
| `20210717_130814.jpg`, `20210717_130817.jpg` | Nalla in a stream, red collar | Summer, cooling, hydration | GPS |
| `IMG-20210717-WA0002.jpeg` | Nalla in a stream on leash | Summer, walks | Person's hand and leg, no face |
| `20210402_122539.jpg` | Nalla on a country road | Walks, GPS trackers | GPS |
| `20210918_183750.jpg`, `20210918_183802.jpg` | Nalla on a dirt trail at sunset | Running, exercise | GPS |
| `20220324_133614.jpg`, `20220324_133700.jpg` | Nalla in yellow wildflowers | Spring, seasonal care | GPS |
| `20240330_175620.jpg` | Nalla on leash in a park | Walks, gear | GPS; buildings in back, crop them |
| `20221130_230138.jpg` | Nalla asleep in her bed | Rest, calm, evening routine | |
| `20250207_122833.jpg` | Nalla with a tabby cat on a beanbag | Lifestyle, multi-pet homes | GPS; person's arm, no face |
| `20211203_123751.jpg` | Nalla and a small white dog on grass | Play, social dogs | GPS; the white dog is not Nalla |
| `20220826_181622.jpg` | A small white dog in water | Not Nalla: do not use as Nalla | GPS |
| `20210121_124044.jpg` | A person holding Nalla as a puppy | **Do not use**: shows a face | |
| `nalla_ig.png` | Nalla in a flower crown with a "Join the Pack" sign | IG profile or pinned post only | Edited graphic |
| `hero_dog_opt.jpg`, `hero_dog_flat.jpg`, `hero_dog2_opt.jpg` | Black-and-white studio dog portrait | Site hero only | Looks generated (sparkle mark); not a real Nalla photo |

Videos (all have audio; run `reel-from-clip`, which drops metadata):

| File | Length | What it shows |
| --- | --- | --- |
| `20210408_073940.mp4` | 29 s | Nalla meets a black-and-white cat on grass, on leash |
| `20260418_123330.mp4` | 18 s | Nalla walking ahead on a brick path, leash view |
| `VID-20210908-WA0029.mp4` | 15 s | Nalla in a eucalyptus grove |
| `WhatsApp Video 2026-04-20 at 08.35.37.mp4`, `08.35.50.mp4`, `08.36.25.mp4`, `08.36.25 (1).mp4` | 21 to 42 s | Morning dirt-trail walk, walker's view; Nalla in some frames | B-roll for running and walking reels |

Other media in the project files (not photos of Nalla):

- `generated/`: Gemini and OpenArt images and one video from earlier tests.
  Illustrations only.
- `Clean images/`: category headers (Food & Diet, Grooming, Lifestyle & Gear,
  Training), two Gemini images and two reel clips.
- `brand-images/`: `IG.png`, `IG_square.png` (profile art).
- `drafts/ig-*/`: 15 finished Instagram carousels (backgrounds, slides, the
  WordPress media ids in `uploaded.json`). Reuse them before making new ones.
- `drafts/hero-options/`, `drafts/model-test/`: hero image candidates and a
  generator comparison; history only.
- `video-drafts/`: 10 earlier reel drafts; `visuals/_test/`: reel tests.
- `recipe-cards/`: 9 printable recipe card PDFs.
