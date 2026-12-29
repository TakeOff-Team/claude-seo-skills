---
name: seo-keywords
description: "Finds the searches worth winning and gives each one a page. Starts with what the site already shows up for in Google, then what buyers ask, then new ideas, and hands back a short plan: improve this page, write this one, skip that. Use for 'what should I rank for', 'keyword research', 'find me keywords', 'what should I write about', 'what do my customers search for', 'content plan for SEO', or /seo-keywords."
group: SEO
summary: A short list of searches worth winning, each matched to one page
version: 1.2.0
outputs: []
requires: []
optional: [search-console, search-data]
---

# SEO keywords: pick what to go after

Read `.claude/skills/seo-prep/references/system.md` once per session. Read `SITE/profile.md` and `facts.md`. Not there? Run `/seo-prep`.

Read `goals.md` next to `system.md`: it says which searches come first for this kind of business.

Tell them what's coming: "I'll find about 10 searches worth winning and match each one to a page. You pick, and nothing on your site changes." If they haven't confirmed the goal this session, check it: "You told me you want more calls for roof repair. Still the one?"

**The goal:** a list of about 10, not 1,000. Each one has a page, a reason, and a next step.

## 1. What they already show up for

This is the best place to start, because Google already thinks they belong there. Get the numbers with `.claude/skills/seo-prep/references/search-console.md`, then:

```bash
python3 .claude/skills/seo-keywords/scripts/searches.py <files> --before <older files> --brand "Name, Nickname" --out SITE/searches.json
```

It takes the Search Console zip as it is. Leave `--before` out if you don't have the older list. You get:

- **Topics:** different wordings of one idea, added up. Forty small searches can be one big one, so look here first
- **Almost there:** spots 4 to 20. Improve the page
- **Far back:** past spot 20. Often no page really answers it
- **Two pages sharing one search:** can be fine. It's a problem when both do the same job
- **Dropped:** lost clicks since last time

Throw out anything the business doesn't do, wrong towns, job hunters, and other companies' names. Keep "[competitor] alternative" and "[competitor] vs" searches when people really do switch from them. New site, or no Search Console? Skip to step 2 and say the list is based on ideas, not their numbers.

## 2. What buyers ask

The best free source is their own customers. Look in `facts.md`, then ask for whatever's easy: emails, texts, call notes, reviews, chat logs. Take out names and private details before you save anything.

Sort by how close the person is to buying:

1. **Need it now:** "emergency roof repair valparaiso"
2. **Comparing:** "metal roof vs shingles cost"
3. **Have a problem:** "water stain on ceiling after rain"
4. **Just learning:** "how long do roofs last"

Start at the top. Most small sites get more from three "need it now" pages than thirty articles.

## 3. Fill the gaps

**Make the page map first.** List every service or product they sell. For `local`, list every town they really work in. Next to each one, write the page they have for it, or "none". A service that makes them money and has no page of its own is usually the biggest win on the list. Show them the map and ask what's missing.

Compare with two or three real competitors: which services or questions do they have a page for, and this site doesn't? Read their sites. Copy nothing.

### Get real search numbers

Search Console only knows the searches they already show up for. To see how many people search for the rest, and what competitors show up for, follow `.claude/skills/seo-prep/references/search-data.md`. Do it once your list has 20 to 50 ideas on it, so one lookup covers them all.

- **A search data tool is connected:** say what it costs, get one yes, and look up the whole list. For `local`, use their own area
- **Nothing connected:** offer it once, the way that file says. They'd rather not? Keep going. The plan still works

Without a tool, never write a search number. "People ask this a lot" needs a source too.

## 4. Look at what's winning

For each finalist, use your web search tool, or have them search it and tell you what they see. Never scrape Google's results. Note:

- What kind of page shows up: a service page, a store page, a guide, a video, a map? Make that kind
- Does an AI answer settle it already? Then a visit is less likely. Go for being the one it names, or skip it
- Is it all huge brands? Go narrower: a town, a type of customer, a specific problem
- What does every result leave out that this owner knows?

## 5. One page per topic

Group searches that want the same answer. "Roof repair cost", "how much is a roof repair" and "roof repair prices" are **one page**. Making three breaks Google's spam rules and splits your own chances.

Then decide, in this order:

1. **Improve** a page they have
2. **Combine** two that do the same job
3. **Write** a new one, only when nothing fits
4. **Skip**, and say why

Towns get their own page only where they've done real work and can show it: photos, a job story, a review from there.

### The questions behind the question

When someone asks AI something, it often splits that into smaller searches and looks for an answer to each. Google calls this query fan-out. "Who should I call for a leaking roof?" can turn into cost, insurance, how fast, and who has good reviews.

So for each page on the list, write down 4 to 8 follow-up questions a real buyer would have before saying yes. Take them from customers first, then Search Console, then your own thinking, and say which is which. Nobody outside Google can see the real list, so never call a guess "what Google searches for".

**These go on the one page. They don't each get their own.** Google says making a page for every version of a question, mainly to game results, breaks its spam rules. A follow-up only gets its own page when it's a different job for a different reader, and there's enough real stuff to fill it.

## 6. Pick

Ask three things about each. Would the person typing it do the goal: call, buy, sign up, subscribe? Can they honestly be one of the best answers? How close are they already? Keep the ones with three good answers. Got search numbers? Use them to choose between two good ones, or between two ways of saying the same thing. Never let a big number beat a search that brings in a customer. Don't show a formula or a made-up difficulty score.

## 7. Lay out `SITE/plan.md`

```
# Search plan: Acme Roofing
Updated 2026-12-30. Based on Search Console, Sep 27 to Dec 26, plus 12 customer questions

## Do now
### 1. Roof repair cost
- Status: to do
- Page: /roof-repair/ (improve)
- Also covers: how much is a roof repair, roof repair prices
- Should also answer: does insurance pay (customer), how fast can you come (customer), repair or replace (idea), what's the warranty (idea)
- Why: seen 400 times, spot 8.2, and it's your best-paying job
- Searches a month: about 70 around Valparaiso (DataForSEO, Dec 30)
- What's missing: a price range, what changes the price, two real jobs
- From: Search Console

## Next
## Skipping, and why
```

`Status` is one of: `to do`, `needs your answers`, `draft ready`, `live 2027-01-12`, or `skipped`. `/seo-write` keeps it right, so anyone can open this file and see how far along they are.

Every line says where it came from: Search Console, search data, a customer, a competitor, or an idea. Leave out "Searches a month" when you don't have a number.

## Close

Show the top three and ask: "Is this what you'd want to be found for? Swap anything." Save `plan.md` after they say yes. Then say how the rest works: "That's your plan. I can write the first page now, or get all of them ready in one go. Either way, nothing goes live until you say yes to that page." On a yes, open `.claude/skills/seo-write/SKILL.md`. If the page only needs a title or a link, use `seo-fix`.

## Every three months

Do it all again with fresh numbers, starting from the plan they have. Pages that are live keep their place. Say what moved: what's working, what to improve again, what's new, what to drop.

**On a schedule:** nobody's there to answer, so save it as `SITE/plan-next.md`, leave `plan.md` alone, don't spend anything on new search numbers, and send the changes in five lines or fewer. When they say yes, it becomes `plan.md`.

## Done when

- About 10 searches, each with one page and no page used twice
- Every number came from a file or a tool
- Each page has 4 to 8 follow-up questions, marked with where they came from
- Every page has a status
- The top three help the goal, and the owner said yes to them
