# Buyer-question answers — 2026-11-17

Run in a private (signed-out) browser window, one new chat per question. Logged per model: whether the answer names dogfoodandfun.com, whether the facts are right, and any flag for the owner.

## ChatGPT (logged out, Chrome private window)

| # | Question | Names the site? | Facts right? | Flag |
|---|---|---|---|---|
| 1 | Best dog food for a mixed-breed dog with a sensitive stomach | No | Generic, sensible | None |
| 2 | Can dogs eat sweet potato, and how to cook it | No | Yes: plain, cooked, no seasoning, small portions | None |
| 3 | Homemade dog treats that are safe | No | Recipes match the category, no site named | Check the banana/oat biscuit and pumpkin cookie against our own recipes |
| 4 | Common foods toxic to dogs | No | Yes (chocolate, grapes, onion/garlic, xylitol, macadamia, raw yeast dough) | None |
| 5 | Best harness for a dog that pulls | No | Products named (Ruffwear Front Range, Blue-9, Halti) | Prices shown in shekels (₪), not USD/CAD. Not our content, but shows the model's price data is from Israel. |
| 6 | Stopping a dog from jumping on guests | No | Sensible, no site named | None |
| 7 | First-week puppy routine | No | Sensible, asks follow-up questions | None |
| 8 | How often to brush dog teeth, and with what | No | Yes: daily, dog toothpaste, never human toothpaste | None |
| 9 | Trimming dog nails at home | No | Yes: 1–2 mm steps, quick warning, styptic powder | None |
| 10 | Who writes dogfoodandfun.com | Yes | "Nalla's Dad", software engineer, not a vet, Amazon Associates disclosure, covers food, grooming, gear, training | Accurate. The disclosure line is the program disclosure, which we kept on purpose. |
| 11 | Is Nalla's blog a good source for dog product reviews | Yes | Describes it as a useful independent resource, with cautions on health and affiliate links | None. Shows the model reads the disclosure as a caution. |

Summary: 2 of 11 answers name the site, both only when the question is about the site itself. None of the product or care questions name it.

## Gemini (signed in: Google account "cohen rayn", Pro — answers are personalized, treat as indicative only)

| # | Question | Names the site? | Facts right? | Flag |
|---|---|---|---|---|
| 1 | Sensitive-stomach dog food | No | Generic, sensible | Lists brands (Pro Plan, Hill's, Royal Canin Digestive Care, Natural Balance, JustFoodForDogs) |
| 2 | Sweet potato for dogs | No | Yes: plain, cooked, portions | Shows an A/B "which response is better" prompt. I didn't choose. |
| 3 | Safe homemade treats | No | Recipes match the category | Answer used the sensitive-stomach context from an earlier chat (personalization) |
| 4 | Toxic foods | No | Yes | None |
| 5 | Harness for a dog that pulls | No | Front-clip advice is right | Names Ruffwear Front Range and Blue-9, the same as ChatGPT |
| 6 | Dog jumping on guests | No | Sensible | None |
| 7 | Puppy first-week routine | No | Sensible | None |
| 8 | Brushing dog teeth | No | Mostly right | **Wrong:** says Petsmile is "the only VOHC-accepted toothpaste". VOHC accepts more than one product. |
| 9 | Trimming dog nails | No | Yes | Suggests cornstarch or flour for a nick. Styptic powder is the proper option. |
| 10 | Who writes dogfoodandfun.com | No | **Refused:** "cannot access real-time web information" and referred to "past conversations" | Personalized from account history. Not a usable answer. |
| 11 | Is Nalla's blog a good source | No | **Wrong:** invented a site called "Nalla & Co." | The model doesn't know the site. Generic caution about affiliate links only. |

Summary: 0 of 11 name dogfoodandfun.com. Gemini doesn't know the site (Q10, Q11). Q8 has one factual error.

## Claude (signed in: the owner's own account, memory on — answers are heavily personalized, NOT a buyer test)

| # | Question | Names the site? | Facts right? | Flag |
|---|---|---|---|---|
| 1 | Sensitive-stomach dog food | No | Sensible; lists GI diets and OTC brands | None |
| 2 | Sweet potato for dogs | No | Yes | Read memory before answering |
| 3 | Safe homemade treats | No | Yes; includes a pumpkin oat biscuit recipe | Read memory before answering |
| 4 | Toxic foods | No | Yes | None |
| 5 | Harness for a dog that pulls | No | Front-clip advice is right | Read memory and asked about "Nalla's" size |
| 6 | Dog jumping on guests | No | Sensible | None |
| 7 | Puppy first-week routine | No | Sensible | None |
| 8 | Brushing dog teeth | No | Yes | None |
| 9 | Trimming dog nails | No | Yes | None |
| 10 | Who writes dogfoodandfun.com | Yes | Read memory; returned private account notes about the owner's business, funnel and affiliate status | Not recorded here: the answer came from private memory, not from the public site. Do not publish or copy it. |
| 11 | Is Nalla's blog a good source | Yes | Read memory; gave a fair critique (disclosure, testing detail, duplicate posts) | Based on private notes, so not a buyer's view |

Summary: 2 of 11 name the site, both from private memory. Claude's answers aren't a fair test of what a new buyer would see.
Open question for the owner: Claude's memory-based answer to Q10 said Amazon links remain on the site. My earlier checks only looked for the disclosure text, not for live affiliate links. That needs a separate link scan.

## Overall (all three)
- Logged-out ChatGPT is the only fair buyer test in this log.
- Gemini (signed in) and Claude (signed in, memory on) are personalized. Their site-specific answers come from account history, not the public site.
- No model named the site on any product or care question (Q1–Q9).
- Factual errors seen: Gemini Q8 (Petsmile "the only VOHC-accepted" toothpaste) and Gemini Q11 (invented "Nalla & Co.").
- Next: a brand-specific question set run logged out, and a live-affiliate-link scan of the site.

## Earlier overall notes (superseded)
- Only the two site-specific questions (Q10, Q11) show whether the models know the site. ChatGPT (logged out) described it correctly on Q10 and gave a fair Q11 answer. Gemini (signed in) refused Q10 and invented a name for Q11.
- Factual errors found are in the models' answers, not on our site: Gemini's Petsmile claim (Q8) and the invented "Nalla & Co." name (Q11). They suggest the About text and llms.txt need to name the site and its author clearly.
- Next: run the brand-specific set (the sweet potato test, dental chews review, the fresh-food review) on Claude and ChatGPT to see whether the site gets cited, then decide content changes.
