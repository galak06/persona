# Schema / Structured Data Audit - dogfoodandfun.com (2026-11-17)

**Category score: 52 / 100**

Method: curl + python3 json parsing. Pages sampled (7): /, /recipes/, /dog-bath-anxiety-tips/, /pumpkin-oat-dog-biscuits/, /dog-safe-carrot-cake-recipe/, /homemade-dog-food/, /dog-cooling-vest-review-engineer/, /about-me/. All JSON-LD blocks parse as valid JSON, @context is https://schema.org everywhere. Rendered with raw fetch only (no JS render), so schema is server-side. Microdata present is only theme (WPHeader/WPFooter/SiteNavigationElement/Organization/Person), harmless.

## Detection summary
Three independent generators are emitting schema on every post:
1. SEO-plugin @graph (block 0): WebSite, WebPage, Organization, BreadcrumbList, Article, SearchAction, Person
2. Second plugin/theme: standalone BlogPosting (block 1, also on pages, /recipes/, /about-me/)
3. Third: standalone Article (block 2, posts only)
4. Custom/publisher injected: Recipe (recipes), Product+Review (review), FAQPage (some posts)

| Page | Blocks | Types |
|---|---|---|
| / | 1 | WebSite, WebPage, Organization, SearchAction |
| /dog-bath-anxiety-tips/ | 3 | graph(+Article, Person, Breadcrumb) + BlogPosting + Article |
| /pumpkin-oat-dog-biscuits/ | 4 | same 3 + Recipe |
| /dog-safe-carrot-cake-recipe/ | 4 | same 3 + Recipe (stub) |
| /homemade-dog-food/ | 5 | same 3 + Recipe + FAQPage |
| /dog-cooling-vest-review-engineer/ | 5 | same 3 + FAQPage + Product |
| /recipes/, /about-me/ | 2 | graph + BlogPosting (BlogPosting on a non-post page) |

## Findings

### CRITICAL-1: Three conflicting Article-type entities per post, with two different authors
Evidence (/dog-bath-anxiety-tips/): graph Article `#article` (author -> Person "Nalla's Dad", /author/nallas-dad/); standalone BlogPosting (author "Nalla's Dad"); standalone Article (author **"Gil Cohen"**, url https://dogfoodandfun.com/about/ ). Same pattern on every post tested.
Impact: ambiguous primary entity, inconsistent author (E-E-A-T signal split), duplicated headline/dates.
Fix: keep only the graph Article (or one BlogPosting). Disable the other two generators (identify source: the standalone Article has `"publisher.logo"` -> dff-logo.png and escaped slashes, which looks like a custom mu-plugin/theme snippet; BlogPosting is likely a second SEO/theme plugin). Retain a single author entity.

### CRITICAL-2: Recipe schema is incomplete / not eligible for rich results on most pages
- /pumpkin-oat-dog-biscuits/: Recipe has name, ingredients(6), instructions(8), times, yield. **No `image`** (required by Google), no datePublished, no nutrition, no rating.
- /dog-safe-carrot-cake-recipe/: Recipe is a stub: name, url, image, author, date, category. **No recipeIngredient, no recipeInstructions** (recommended-but-core), no times, no yield. Image is hcti.io (third-party generated, hotlinked; HTTP 200 now, but a dependency you do not control).
- /homemade-dog-food/: has image, ingredients(5), instructions(5), times; `keywords: ""` (empty), `recipeYield: "5"` is unitless, `recipeCuisine: "Dog food"`/`recipeCategory: "Dog treat"` are inconsistent with a food (not treat) recipe.
- Recipe blocks are detached: no `@id`, no `mainEntityOfPage`, not linked to the page's Article/WebPage; author is an inline Person with no url (so a 3rd identity, "Nalla's Dad" with no @id) and one page uses "Gil Cohen".
- Recipe `author` on the carrot cake is "Gil Cohen" while Article graph author is "Nalla's Dad".
Caveat: these are dog recipes; Google's Recipe rich result targets human food and may not show them, so benefit is mostly entity clarity/AI parsing. Still fix, it is cheap.
Fix: generate Recipe from the recipe DB with image (absolute, self-hosted), recipeIngredient, recipeInstructions (HowToStep inside Recipe is fine), prep/cook/total ISO 8601, recipeYield with unit, recipeCategory consistent ("Dog treat"/"Dog food"), author -> {"@id": ".../#person"}, `mainEntityOfPage` -> WebPage @id, and a `isPartOf`. Consider `suitableForDiet` omitted. Add disclaimer content as visible text, not schema.

### HIGH-3: Product+Review on the cooling-vest review is self-serving / policy risk and thin
Evidence: Product "Ruffwear Swamp Cooler Dog Vest" with Review (4/5, author Nalla's Dad, reviewBody) AND `aggregateRating` {4, reviewCount: 1}.
Problems: aggregateRating built from the author's own single review is a Google self-serving/fake-aggregate pattern (spammy structured data risk, manual action potential); no `image`, no `offers`/`url`/`sku` (Product snippets need one of review/aggregateRating/offers, and image strongly recommended); Review has no `datePublished`; Product not linked to the page; Product-in-review-post would be better as Review with `itemReviewed`.
Fix: remove `aggregateRating`. Emit a `Review` (mainEntityOfPage -> the page) with `itemReviewed` Product (name, brand, image, optionally url) and `reviewRating`, `author` -> Person @id, `datePublished`. Only add `offers` if a real price is shown.

### HIGH-4: Organization / Person are weak and inconsistent (E-E-A-T and entity graph)
Evidence (homepage graph):
- Organization: `"url": "https://dogfoodandfun.com/ "` has a **trailing space** (invalid URL token), `logo` is a bare string (should be ImageObject, min 112x112; current favicon-paw.png is a favicon, likely too small/not a real logo), **no `sameAs`** (zero social profiles on any page; the brand has FB, IG, Pinterest, TikTok per project), no contactPoint, name is HTML-encoded "Dog Food &amp; Fun" (double-escaped in JSON string).
- Organization `founder` is an inline Person with no @id, separate from `#person`.
- Homepage references `https://dogfoodandfun.com/#person` as WebSite/WebPage author, but **no Person node with that @id exists on the homepage** (dangling reference). On posts a Person exists only at a per-URL id (`/dog-bath-anxiety-tips/#person`), so the author gets a new @id on every page; no global author entity.
- Person has only name, url, gravatar image: no `sameAs`, `jobTitle`, `description`, `knowsAbout`. Author name "Nalla's Dad" is a pseudonym while the standalone Article says "Gil Cohen"; /about/ URL used there is a redirect/alias of /about-me/ (200 after redirect; use canonical /about-me/).
- Publisher logo in the standalone Article points to `/wp-content/uploads/2024/11/dff-logo.png` which is **HTTP 404**.
Fix: one Organization node with trimmed url, ImageObject logo (>=112px, real logo file), `sameAs` [facebook, instagram, pinterest, tiktok URLs], `founder` {"@id": ".../#person"}. One site-wide Person @id (`https://dogfoodandfun.com/#person` or /author/nallas-dad/#person) defined once and referenced everywhere, with sameAs and `worksFor`. Pick a single author name (recommend "Nalla's Dad" per About page, or the real name consistently) and align the About page byline.

### MEDIUM-5: WebPage/WebSite graph hygiene
- WebSite `author` and `copyrightHolder` set to a Person on every page (author is meaningful on Article, not WebSite); WebSite.name has `&amp;`.
- `SearchAction` is a standalone graph node with `potentialAction` @id-reference from WebSite; works but non-standard. Standard pattern: WebSite.potentialAction = inline SearchAction with target EntryPoint urlTemplate. Google no longer shows the sitelinks searchbox, so low value; harmless.
- Homepage WebPage lacks `isPartOf` (WebSite), `primaryImageOfPage`, `breadcrumb` (no BreadcrumbList on home, acceptable).
- BlogPosting is emitted on /recipes/ (a listing page) and /about-me/ (a page): wrong type. /about-me/ should be `AboutPage`/ProfilePage with the Person as mainEntity.
- Article.image is an array of plain URLs in the graph and ImageObject in BlogPosting; fine, but images on recipe pages are hcti.io hosted.
- Entity encoding: headlines contain `&#038;` / `&#8217;` raw HTML entities inside JSON strings (Pumpkin &#038; Oat, Engineer&#8217;s). Decode before output.
- dateModified is 2026-11-16 on all sampled posts (bulk republish run); looks like mass-touching, not real edits. Keep dateModified honest.

### MEDIUM-6: Existing FAQPage (Info per policy)
FAQPage present on /homemade-dog-food/ (>=4 Q) and the cooling-vest review (3 Q). Google retired FAQ rich results May 2026: no SERP benefit; AI/GEO benefit unconfirmed. Do not spend effort; may leave or remove to reduce markup noise. Do not add new FAQPage. Visible Q&A must still match the content if retained.

### LOW-7: BreadcrumbList present on posts/pages
Present in graph on posts, /recipes/, /about-me/. I did not dump items for every page; spot-check showed it as a graph node with `name: BreadcrumbList` (odd `name` property). Verify itemListElement positions/URLs resolve and last item has the page name. Homepage has none (fine).

## Passing checks
- All JSON-LD parses; @context https:// everywhere; canonical homepage tag correct.
- ISO 8601 dates with offsets on graph/Article/BlogPosting; Recipe times use PT format.
- Absolute URLs in all schema except the trailing-space Organization url.
- No HowTo type used as standalone (HowToStep inside Recipe instructions is valid and fine), no SpecialAnnouncement.
- Review page has Review markup with rating scale and author.

## Missing opportunities (priority order)
1. `sameAs` on Organization and Person (social profiles): biggest entity win.
2. Single clean Person/author entity with `knowsAbout` (dog nutrition, DIY dog treats) and an `AboutPage`/ProfilePage on /about-me/.
3. Complete Recipe schema (image, full ingredients/instructions, aggregateRating only from genuine on-page user ratings; none exist, so omit).
4. `ItemList` (CollectionPage) on /recipes/ and /blog/ listing the recipe URLs (40 recipes linked on /recipes/).
5. Review schema done correctly on other review posts (Review + itemReviewed, no self aggregate).
6. `ImageObject` with `primaryImageOfPage` on WebPage; `speakable` not needed.
7. VideoObject if reels/videos are embedded on posts (not checked; no video found in sampled HTML).
Do NOT add: HowTo, new FAQPage, SpecialAnnouncement, LearningVideo.

## Recommended JSON-LD (replace placeholders with the real profile URLs; none were found on the site, so they are NOT filled in)
Organization + Person (once, sitewide @graph):
```json
{
  "@context": "https://schema.org",
  "@graph": [
    {"@type": "Organization", "@id": "https://dogfoodandfun.com/#organization",
     "name": "Dog Food & Fun", "url": "https://dogfoodandfun.com/",
     "logo": {"@type": "ImageObject", "url": "https://dogfoodandfun.com/wp-content/uploads/<real-logo-min-112px>.png"},
     "founder": {"@id": "https://dogfoodandfun.com/#person"},
     "sameAs": ["<facebook page url>", "<instagram url>", "https://www.pinterest.com/dogfoodandfun/", "<tiktok url>"]},
    {"@type": "Person", "@id": "https://dogfoodandfun.com/#person",
     "name": "Nalla's Dad", "url": "https://dogfoodandfun.com/about-me/",
     "worksFor": {"@id": "https://dogfoodandfun.com/#organization"},
     "knowsAbout": ["homemade dog treats", "dog nutrition", "dog gear reviews"]}
  ]
}
```
Review (cooling vest, replaces Product+aggregateRating):
```json
{"@context": "https://schema.org", "@type": "Review",
 "mainEntityOfPage": {"@id": "https://dogfoodandfun.com/dog-cooling-vest-review-engineer/#webpage"},
 "itemReviewed": {"@type": "Product", "name": "Ruffwear Swamp Cooler Dog Vest",
   "brand": {"@type": "Brand", "name": "Ruffwear"}, "image": "<absolute product image url>"},
 "reviewRating": {"@type": "Rating", "ratingValue": 4, "bestRating": 5},
 "author": {"@id": "https://dogfoodandfun.com/#person"},
 "datePublished": "2026-02-28",
 "reviewBody": "Effective for 30-35 minutes before re-wetting is needed. Build quality is excellent."}
```
Recipe skeleton (per recipe, from DB):
```json
{"@context": "https://schema.org", "@type": "Recipe",
 "@id": "https://dogfoodandfun.com/pumpkin-oat-dog-biscuits/#recipe",
 "mainEntityOfPage": {"@id": "https://dogfoodandfun.com/pumpkin-oat-dog-biscuits/#webpage"},
 "name": "Pumpkin & Oat Dog Biscuits",
 "image": ["https://dogfoodandfun.com/wp-content/uploads/2026/04/pumpkin-oat-dog-biscuits.png"],
 "author": {"@id": "https://dogfoodandfun.com/#person"},
 "datePublished": "2026-04-19", "recipeCategory": "Dog treat",
 "prepTime": "PT10M", "cookTime": "PT30M", "totalTime": "PT40M",
 "recipeYield": "24 biscuits", "recipeIngredient": ["..."],
 "recipeInstructions": [{"@type": "HowToStep", "text": "..."}]}
```

## Action order
1. Kill duplicate Article/BlogPosting emitters; unify author (CRITICAL-1).
2. Fix Org/Person: sameAs, logo, trailing space, global Person @id, 404 logo (HIGH-4).
3. Remove self aggregateRating, convert to Review (HIGH-3).
4. Complete Recipe schema from DB incl. image/ingredients on stubs (CRITICAL-2); self-host hcti.io images.
5. Decode HTML entities; /about-me/ to AboutPage; stop BlogPosting on pages.
Source of emitters not identified (plugin names not detectable from HTML); check active SEO plugin, theme, and the publisher's mu-plugin/post_content inline scripts.
