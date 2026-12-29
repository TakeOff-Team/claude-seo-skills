---
name: seo-checkup
description: "Shows someone where their website stands in Google and in AI answers (ChatGPT, Claude, Gemini, Perplexity), in plain English, with a score and the three things to do first. Reads the live site, uses Search Console when it's there, asks real buyer questions to see if AI brings the business up, and compares with last time. Read-only. Use for 'check my SEO', 'SEO audit', 'why am I not on Google', 'do I show up in ChatGPT', 'my traffic dropped', 'what's my SEO score', a weekly SEO check, or /seo-checkup."
group: SEO
summary: Shows where you stand on Google and AI, with a score and the three things to do first. Run it weekly and it tells you what changed
version: 1.2.0
outputs: []
requires: []
optional: [search-console]
---

# SEO checkup: where do you stand?

Read `.claude/skills/seo-prep/references/system.md` once per session, and `evidence.md` next to it before explaining why anything matters.

This skill looks and never touches. Changes happen in `/seo-fix`.

No `site.json` yet? If they're in a hurry, run on the address they gave, then suggest `/seo-prep`. Otherwise do `/seo-prep` first.

Read `goals.md` too. It says what matters for this kind of business.

Start by checking in, unless they confirmed all this earlier in the same session. If they just said yes to a checkup, tell them instead of asking: "Going with more calls for roof repair as the goal. Stop me if that changed." Otherwise: "Last I knew, you run Acme Roofing and you want more calls for roof repair. Still right? If so, I'll read your site now. It takes a few minutes and nothing gets changed." Something's different? Update `site.json` and `profile.md` first. On a scheduled run, skip the question and use what's saved.

## 1. Read the site

```bash
python3 .claude/skills/seo-checkup/scripts/checkup.py https://their-site.com --out SITE
```

Usually takes under two minutes. It reads up to 600 pages and saves `findings.json` and `pages.csv` in `SITE/runs/<date>/`. On later runs it works out what's fixed, new, still open and not looked at.

**Speed** comes from Google's free test. When Google's shared limit is used up, the script gives a link. Offer it once: they open it and tell you what it says. A free key in `PSI_API_KEY` fixes it for good.

### If the site won't let the checker in

The script stops with `BLOCKED`. The site's security is turning away automated visits. Don't try to sneak past it. Read the main pages another way (the built-in browser, or a web page tool like Firecrawl if it's connected), say the score is on hold, and suggest they allow the checker in their security settings if it's their site.

### If the cloud can't open the site

The script stops with `NOT ALLOWED YET`. In a Claude Project, the cloud space only opens websites on its list, and theirs isn't on it yet. Nothing is wrong with their site. Say: "I need your okay to open your website from here. I'm putting up a card, and you just accept it."

Then update this environment yourself: keep network access on **Limited**, keep **Allow package managers** on, and add two lines to **Allowed domains**: `their-site.com` and `*.their-site.com`. They accept the card. Wait a minute and run it again. Still stuck? Start a new thread and carry on there.

No card? They can do it by hand: **Project settings > Environment**, edit the cloud environment, **Network access**, and add the same two lines.

Only add their own site. Don't open it up to everything.

### Is anything slipping?

From the second run on, the script compares today with the best earlier run, not only last week, so a slow slide shows up too. It prints a `WATCH` line when:

- The score is 5 or more below the best one
- A page that used to show in Google is gone, moved or hidden
- A key page lost a big part of its words
- A key page got a lot heavier, or takes much longer to answer
- Google's speed numbers got clearly worse

**A `WATCH` line goes to the top of what you tell them.** Then find the cause before you suggest anything:

1. Check it's real. Slow once can be a bad minute, so run it again. For the score, see which checks changed
2. Open `changes.md`. Did one of our changes do it? Look at what went live since that better run
3. Ours? Get the old version ready from `SITE/before/` and ask: "The home page got twice as heavy after we added the photos on January 5. Want me to put the old one back?"
4. Not ours? It's often a new plugin, a theme update or someone else's edit. Say what changed and when, and have the fix ready

A page they took down or moved on purpose? Add `gone:/the-page` to `on_purpose` in `site.json` so it stays quiet.

There's no single "Search Console score". What Search Console has is a Core Web Vitals report (good, needs improvement or poor), the pages Google has or hasn't added, and clicks. Our score covers the technical side.

## 2. Check before you believe it

Open the page behind every finding whose `level` is `first`, everything marked `check by eye`, and one example from each other group. If the script is wrong, or it's fine for this business, put it in `leave_out` in `review.json` with a plain reason. The report moves it to "Looked at, and fine". Add it to `on_purpose` in `site.json` too, so it stays quiet next week. Then run the same command once more with `--again` on the end. It redoes today's score without the false alarms. Skip this and next week's score goes up when nothing got fixed. One made-up problem costs more trust than ten missed ones.

When the same finding shows up many times, find the one cause. 160 shared titles is one job.

If the standard advice doesn't fit this business, rewrite it with `explain` in `review.json`. Say what they should do, in their words. You can change `title`, `what`, `why` and `fix`.

List the IDs you opened and found to be right in `opened`, so the report doesn't tell them to go look.

## 3. Search Console, if they have it

Follow `.claude/skills/seo-prep/references/search-console.md`. Get:

- Clicks and times seen, last 28 days against the 28 before. Seasonal business? Use the same weeks last year, or a slow month looks like a problem
- Clicks from Google's AI features
- The "almost there" list:

```bash
python3 .claude/skills/seo-keywords/scripts/searches.py <files> --brand "Name, Nickname" --out SITE/searches.json
```

  Look for their name in the lists. People spell it a few ways. Add those to `nicknames` in `site.json` and run it again

- Whether Google has their money page, then the home page and other key pages. See "Is the money page on Google?" in that file. Not connected? Ask them to paste the address in and read you the answer

If clicks fell, check Google's update dates before blaming the site. See "When traffic drops" in `evidence.md`.

## 4. Does AI bring them up?

First time only, write `SITE/questions.txt`: 10 questions a buyer would ask before they know this business exists. Use the customer's words from `facts.md`. Include the town if they're local. Never put the business name in a question. Show them the list and change what they want. Then keep it the same every time, or you can't compare.

**Ask Claude in a clean session.** Don't answer these yourself. You already know the business, so the test would be rigged.

```bash
python3 .claude/skills/seo-checkup/scripts/ask_claude.py SITE/questions.txt --name "Name, Nickname" --site their-site.com --out SITE/runs/<date>/ai-claude.json
```

This uses a little of their Claude plan. Say so when you show them the questions, so their yes covers it. It takes a few minutes, so run it in the background while you do step 5. If it says `NO CLEAN CLAUDE HERE`, use the paste-in way.

**Ask ChatGPT, Gemini or Perplexity: the paste-in way.** Give them one block to paste into a temporary or logged-out chat:

> Search the web and answer each question below like I'm a customer. Name specific businesses. Start each answer with "Q:" and the question on its own line. List the pages you used after each one.

Save what they paste back as a text file, then:

```bash
python3 .claude/skills/seo-checkup/scripts/ask_claude.py --count answers.txt --tool ChatGPT --name "Name, Nickname" --site their-site.com --out SITE/runs/<date>/ai-chatgpt.json
```

Read the answers, not only the count. Who gets named instead? Which websites do the answers lean on? Is anything said about them wrong? Check that a match is really this business and not one with the same name.

Say "you came up in 3 of 10 answers". Never "you rank third". Ten questions asked once is a rough read, so say that too. Monthly is plenty.

## 5. Answer the four questions yourself

The score covers the technical side only. You judge the rest from reading the pages.

- **Can they find you?** The findings, plus Google's AI setting if they have Search Console (ask them to look)
- **Do you have the best answer?** Take their biggest money page. Would a buyer learn the price or a range, how it works, how long it takes, who does it, and see proof? What does it say that a competitor's page couldn't? Look at two competitors that AI or the owner named. Nobody named any? Search for what they sell, and open the two closest matches
- **Does the internet back you up?** Search the web for the business name. Is there another business or product with the same name that AI could mix up with theirs? Do the name, phone and address match everywhere? Are reviews recent? Does anyone else mention them? Local: is the Business Profile's main category the closest true one, are hours right, are reviews answered?
- **Is it making money?** This means their goal in `site.json`: leads, sales, sign-ups, readers or being known. Put the latest number next to the "before" number in `profile.md`. Ask for a new one only if the last is over a month old. Is there an easy way to call, book or buy on every key page? Look at where the form goes, but never send one, since it lands in their inbox. Ask the owner to send themselves a test. Do they ask new customers how they found them?

**`content` sites:** for a newsletter, creator or media site, ask the same four questions this way:

- **Best answer:** does the page give the thing it promised, right away, with something they tried themselves? Is it up to date?
- **Backed up:** do other sites, newsletters or videos mention them? Do their social profiles link to the site, and the site back to them?
- **Money:** can a reader sign up without leaving the page they landed on? Can a sponsor see the audience size and past work? This is about visits from search, not about how the business is doing

Verdicts: `yes`, `mostly`, `not_yet`, or `unknown` when you couldn't look.

## 6. Pick three things

Read "To fix" in `profile.md` first. A wrong town, price or service on the live site counts as a finding, even though the script can't see it. Put it in the top three if it's costing them, or in your message if not.

Pick three, and each one has to help the goal. Order them like this:

1. Anything that stops the site being found, or stops people taking the next step, like a form or button that doesn't work
2. The money page closest to winning: already showing at spots 4 to 20, or their best seller with a thin answer
3. The biggest gap in the four questions

No more than one of the three should be a brand new page. The rest of those belong in `/seo-keywords`. Each one gets a title, why it matters to their business, how it gets done, and who does it (you, or them). "Improve your content" isn't a thing to do. "Add your real price range to the roof repair page" is.

## 7. Make the report

Write `SITE/runs/<date>/review.json`. Leave out any part you didn't do:

```json
{
  "business": "Acme Roofing",
  "goal": "More calls for roof repair",
  "headline": "Google can find you. Your repair page needs a real answer",
  "answers": {
    "found": {"verdict": "yes", "say": "..."},
    "answer": {"verdict": "not_yet", "say": "..."},
    "backed": {"verdict": "mostly", "say": "..."},
    "money": {"verdict": "unknown", "say": "..."}
  },
  "top3": [{"title": "...", "why": "...", "how": "...", "ids": ["title-vague:/pricing"]}],
  "google": {
    "numbers": [{"label": "clicks, last 28 days", "value": "372"}, {"label": "clicks from Google's AI", "value": "40"}],
    "say": "...",
    "close": [{"search": "roof repair valparaiso", "pos": 8.2, "imp": 400}]
  },
  "ai": {"tools": [{"tool": "Claude", "came_up": 3, "asked": 10}], "say": "...", "sources": ["yelp.com"]},
  "leave_out": [{"id": "heading-missing", "why": "The quiz shows its heading once the page loads"}],
  "explain": {"twin-pages": {"why": "...", "fix": "..."}},
  "opened": ["title-vague:/pricing"],
  "not_checked": ["..."]
}
```

```bash
python3 .claude/skills/seo-checkup/scripts/report.py SITE/runs/<date>
```

Open `report.html` for them. In a Claude Project, hand it over as a file so it lands in the project's **Context** tab, then save your work (see "In a Claude Project" in `system.md`).

## 8. Tell them

Keep it to this:

> **[The headline, in one line]**
>
> Google can read your site fine. The behind-the-scenes part scores 78 out of 100, which is decent. That's not where you rank. What's holding you back is [the biggest gap in the four questions].
>
> Do these first:
> 1. ...
> 2. ...
> 3. ...
>
> Want me to start on the first one?

On a repeat run, open with what changed: what got fixed, what's new, and whether clicks moved. A quiet week is good news. Say "nothing new broke" and stop there.

On a yes, open `.claude/skills/seo-fix/SKILL.md`, or `seo-write` if the first one is a page that needs writing.

## Every week

Once the first fixes are live, or as soon as they ask, offer: "Want this to run every Monday? It tells you what changed and gets the next thing ready, so all you do is say yes." Follow `.claude/skills/seo-prep/references/schedule.md`. It covers their computer, the Claude cloud, Claude Duet and a Grok Bot.

On a weekly run:

1. Read the site (step 1), open anything new, and get clicks from Search Console. Check that the money page is still on Google
2. `WATCH` lines? Find the cause, as in "Is anything slipping?"
3. Pick the one thing to do this week and **get it ready**: the exact old and new text, or the exact change. Follow `/seo-fix` steps 1 to 3 and stop before step 4
4. See what else is due, and do one at most:
   - `plan.md` was made or updated 90 days ago or more, and there's no `plan-next.md`: do "Every three months" in `/seo-keywords`
   - Otherwise, no page has gone live in the last 14 days, and `plan.md` has one left: do "Getting the next page ready on a schedule" in `/seo-write`
   - A page in `changes.md` has reached its "Look again" date: say how it did, then and now
5. Write `weekly.md` in the run folder: what you found, what's ready, and the exact change waiting for a yes. No `review.json`, no edits to `site.json`
6. Send this, and leave out any line with nothing in it:

> **Your site this week**
> Slipping: ...
> Fixed: ...
> New: ...
> Clicks: 372, up from 340
>
> **Ready for your yes**
> 1. Fix: the title on your roof repair page. Now "Services". New "Roof Repair in Valparaiso, From $400"
> 2. Page: your roof repair cost page. Three quick questions first
>
> Say "do 1" and I'll make the change and check it's live.

Quiet week and nothing due? One line: "Nothing new broke this week."

**A scheduled run never changes the website.** It gets things ready and asks. When they answer yes in that same chat, open `/seo-fix` or `/seo-write` and do that one thing, start to finish, with the live check at the end. Silence isn't a yes. Neither is a yes to something else.

## Done when

- Every finding whose `level` is `first` was opened and confirmed
- Every number in the report came from a file in the run folder or from Search Console
- There are three things to do, and each one could start today
- Anything not looked at is listed
