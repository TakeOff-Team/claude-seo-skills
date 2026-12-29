---
name: seo-fix
description: "Makes the SEO fixes a checkup found, one at a time, after a yes. Shows the old and the new, changes it (in the site's code, through the website builder's connector, or by giving exact text and clicks), then opens the live page to prove it worked and nothing else broke. Use for 'fix my SEO', 'fix the first one', 'do the top three', 'fix my titles', 'fix these broken links', or /seo-fix. Run /seo-checkup first."
group: SEO
summary: Makes the fixes after you say yes, then checks the live page to prove they worked
version: 1.1.0
outputs: []
requires: []
---

# SEO fix: change it, then prove it

Read `.claude/skills/seo-prep/references/system.md` once per session, and `platforms.md` next to it.

The top three are in the newest run that has a `review.json`. The findings are in the newest run of all. Check "To fix" in `profile.md` too. No runs? Do `/seo-checkup` first.

Tell them how it works before the first one: "I'll show you each change before I make it. You say yes or no. I keep a copy of the old version, so anything can go right back."

## Order

Do what they asked for. If they said "fix my SEO", work down the top three from `review.json`, then the rest of `findings.json`: `first`, then `worth`. Leave `nice` for last, and say it's optional.

Is one of the top three a page that needs writing? Do the others here, then send them to `/seo-write` for that one.

Findings that share a cause are one fix. 160 pages with the same title usually come from one template.

## For each fix

### 1. Understand it

Open the live page. Is it still a problem? Is it on purpose? If they say it's meant to be that way, add the ID to `on_purpose` in `site.json` and move on. A page they want hidden also has to be hidden for real: a `noindex` tag on it, and out of the sitemap.

### 2. Save the before

```bash
python3 .claude/skills/seo-checkup/scripts/page_check.py https://their-site.com/page --save SITE/before/page.json
```

For a change to a template, save three pages that use it. Also keep the old version itself, so it can go straight back: a copy of the file, or the old text, in `SITE/before/`. With git, the branch does that for you.

### 3. Show the change and ask

> **Roof repair page: title**
> Now: Services
> New: Roof Repair in Valparaiso, From $400
> Why: people can tell what the page is before they click
>
> Good to go?

A batch of the same kind can go in one ask, if they can see every line. Wait for the yes.

Every fact in the new text has to be in `facts.md` or already on their site. Need one you don't have? Ask for it.

### 4. Make it

- **Code:** new branch, smallest change that does the job. Run the build. Check the built page or the preview with `page_check.py`. Then ask before it goes live. Never push straight to the live branch
- **Code with no git or preview** (saving a file changes the live site): copy the file to `SITE/before/` first, change one file, check it right away. The yes you got in step 3 is the yes to go live, so say that when you ask
- **Code somewhere else:** in a Claude Project and it's on GitHub? Add that repo to the project and make the change there. Otherwise ask them to open that project, or write the exact change so they can paste it to Claude there
- **Connector:** save as a draft if you can. Publishing is a separate yes
- **By hand:** one change at a time, as laid out in `platforms.md`. Someone else updates the site? Write one message they can forward: the page, the old text, the new text. Check it once they say it's live

### 5. Prove it

Check the live page, not the preview:

```bash
python3 .claude/skills/seo-checkup/scripts/page_check.py https://their-site.com/page --compare SITE/before/page.json --title "The new title"
```

It also takes `--description`, `--heading`, `--has "words"`, `--links-to /page` `--lacks "words"`, `--dropped /page` for a link you took out, `--hidden` for a page that should be hidden, and `--goes-to https://...` for a forwarded address. For the sitemap or robots.txt, use `--has` and `--lacks`. It exits with 1 if something needs a look.

It always checks that the page is still allowed in Google, still names itself as the main version, and didn't lose words, links or structured data nobody asked to change. If any of that happened, put the old version back first, then work out why.

Old text still showing? It may be cached. Wait a minute and check again. Still old? It isn't live. Don't call it done.

### 6. Write it down

Add to `SITE/changes.md`:

```
## 2026-12-30: /roof-repair/ title
- Fixes: title-vague:/roof-repair (number 2 of the top three from 2026-12-30)
- Before: Services
- After: Roof Repair in Valparaiso, From $400
- Live: checked 2026-12-30
- Look again: 2027-01-27
- Spot and clicks before: 8.2, 4 clicks in 28 days
```

### 7. Check the whole site didn't slip

After the last fix of the day, a new page, or any change to a template, theme or plugin, run the checkup once more:

```bash
python3 .claude/skills/seo-checkup/scripts/checkup.py https://their-site.com --out SITE
```

A `WATCH` line means something got worse. If one of today's changes did it, show them, and put the old version back once they say yes. Then try it another way. Never leave a site worse than you found it to finish a list.

### Putting something back

They can say "undo the last one" any time. Find it in `changes.md`, take the old version from `SITE/before/` or the old branch, show what will change, and make it live after a yes. Check it with `page_check.py`, then write the undo in `changes.md` too.

## How to handle the common ones

| Finding | Do this |
|---|---|
| `hidden`, `google-blocked`, `blocked-pages` | Find what added it: a page setting, the theme, an SEO plugin, a header, robots.txt. Remove only that |
| `main-version` | Point it at the page itself. If two pages are the same on purpose, keep the best one as main |
| `broken-link` | Best: change the link. Next: forward the old address to the closest match. Never forward everything to the home page |
| `title-same` | First ask if both pages should exist. Same job? Combine them and forward the weaker one. Different jobs? Give each its own title. A sign-up page and the free thing behind it can be told apart by saying which is which, or by hiding the sign-up page |
| `no-links-in`, `few-links-in` | Add 2 or 3 links from related pages, inside sentences, using words that say where they go. If a page isn't meant to be found, take it out of the sitemap |
| `ai-search-blocked` | Allow the search readers. Leave the training ones as the owner wants them |
| `ai-firewall` | Their security settings, usually Cloudflare. They do this one with your directions |
| `no-text` | In code, render the words on the server or at build time. In a builder, look for a setting or ask their support |
| `slow` | Biggest images first: right size, modern format, no lazy loading on the top one |
| `twin-pages` | One job, not hundreds. Work out what each half of the pair is for. Usually one is the sign-up page for the other: keep the useful one in Google, and give the other its own title or a `noindex`. Check Search Console first. If the sign-up pages already get clicks, show them the numbers and let them choose |
| `slash-mismatch` | Pick the style the pages name as their main version. Forward the other to it. In code it's usually one setting |
| `near-copy` | Read both. Combine them and forward the weaker one, or give each its own real content with `/seo-write` |
| `no-contact`, `phone-not-tappable` | Add a tap-to-call number (`tel:`), a form or a booking link to the header, so every page gets it |
| `label-code-broken` | Fix the typo or remove the block. The code must match what's on the page |
| `image-text` | Say what's in the picture. Look at it first |
| `description-missing` | Home page and money pages only |

**Page titles:** say what the page is, for whom or where, and one real reason to pick it. Put the important words first, since long ones get cut off. No keyword lists.

**Deleting or combining pages:** check Search Console for clicks and other sites linking to it. Say what it gets today. Get a clear yes. Always forward the old address.

## Close

Say what's live and proven, and what's waiting on them. Then one next step, from "Which skill, and what comes next" in `system.md`. All three done? Offer the plan: "Next I can find the searches worth going after." Don't promise a result: "Google usually needs a few days to a few weeks to notice. I'll look again on January 27."

After a money page changes, they can ask Google to look sooner: Search Console > paste the address at the top > **Request indexing**.

## Done when

- `page_check.py` passed on the live page for every change you call done
- `changes.md` has the old version of everything, so it can be put back
- The last checkup has no `WATCH` line that came from today's work
- Nothing changed that they didn't say yes to
