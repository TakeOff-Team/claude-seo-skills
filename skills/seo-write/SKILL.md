---
name: seo-write
description: "Improves a page or writes a new one that deserves to show up in Google and AI answers. Interviews the owner first for the things only they know (real prices, jobs, mistakes, opinions), then writes in their voice, flags every fact it can't back up, and hands over a draft to approve. Use for 'write this page', 'improve my service page', 'write an SEO article', 'make this page rank', 'refresh this post', 'do number 1 on the plan', or /seo-write."
group: SEO
summary: Interviews you, then improves or writes the page. Real facts only, and you approve it before it goes live
version: 1.1.0
outputs: []
requires: []
---

# SEO write: the page only they could write

Read `.claude/skills/seo-prep/references/system.md` once per session. Read `SITE/profile.md`, `facts.md`, and `plan.md` if there is one.

If the project has a brand voice file or a writing skill for this person, use it. Voice comes from them. The rules below still hold.

Tell them how it goes: "I'll look at what's out there, ask you up to five questions, then write a draft. Nothing goes live until you say so."

## 0. Where are we on the plan?

Open `plan.md` and count the statuses. Tell them where they are, then let them choose:

> "You have 10 pages on your plan. 2 are live, 1 is a draft waiting for you, and 7 are left. Want to:
> 1. **Do the next one:** about 10 minutes with you, and it's ready today
> 2. **Get the rest ready:** I ask you everything in one sitting, then write them all as drafts. You approve them one at a time"

A draft waiting for a yes comes first. No plan? They can still do a single page. Ask which one.

**Getting the rest ready:**

1. Read what's out there for every page first (step 2), so you know what to ask
2. Put all the questions in one list and cut the repeats. A price or a job story often covers three pages. Aim for two or three questions a page. Ask them one at a time, and say how many are left. They can stop anywhere, and you pick it up from there
3. Write the drafts one by one, each through steps 4 and 5. Didn't get what a page needs? Set it to `needs your answers`, and don't pad it out
4. Hand over the best one first. Each page gets its own yes

**A page that has nothing only they could say doesn't get written,** even if it's on the plan. Google counts piles of pages with nothing new in them as spam. Ten good pages are fine. Ten thin ones hurt. Someone wants 50? Explain that once, then do the plan.

Keep `Status` in `plan.md` right as you go: `to do`, `needs your answers`, `draft ready`, `live` with the date.

## 1. Know the job

- Which search, and which page? Take it from `plan.md`, or ask
- Look for a page they already have that does this job. If there is one, improve it. Keep its address
- Who's reading, and what do they need to decide?

## 2. See what's out there

Read three to five of the pages that already do well for this, found with your web search tool. Write down what every one covers (that's the minimum) and what none of them say (that's the opening). Don't copy their words, their order or their claims. If a page won't open, try the next one. Two good ones are enough.

## 3. Interview the owner

This is the part that matters most. Check `facts.md` first, then ask up to five questions, one at a time. "Talk it out, messy is good."

Pick the ones that fill the gap you found:

- "Walk me through the last time you did this. What happened?"
- "What does it really cost, and what makes it go up or down?"
- "What do people get wrong before they call you?"
- "When should someone **not** hire you for this?"
- "What do you do that others skip?"
- "Got a photo, a number or a customer quote we can use?"

Save the answers in `facts.md` with the date. Check that a customer is fine with their name being used, or leave it out.

They can't answer right now? Write it with clear blanks: `[YOUR PRICE RANGE]`. Never fill one in yourself.

A question customers ask that the owner can't answer, like "will insurance pay?", can still go on the page. Answer it from a source worth trusting, link to it, and say who gives the final word.

## 4. Write it

- **Answer first.** The opening lines answer the search, with the real price, time or place if there is one
- **One main heading** that says what the page is. The headings under it are the questions people really have, in their words
- **Each section makes sense alone.** Name things. "Roof repair in Valparaiso costs $400 to $1,200" beats "it depends"
- **Answer the follow-ups on the same page.** `plan.md` lists them under "Should also answer". Work them in where a reader would wonder about it, some as a heading, some as one line. Leave out any that don't help this reader decide
- **Put the proof in.** At least two things on the page that a competitor couldn't write. See the list below
- **Say who it's for and who it isn't for**
- **One clear next step,** and it's their goal in `site.json`: call, book, buy or sign up
- **Link** to two or three related pages, and pick two pages that should link here
- **As long as it needs to be.** Stop when the question is answered. No filler, no word count, no keyword counting
- FAQs are fine when they're real questions the page didn't answer. They don't win AI answers by themselves
- **Town pages:** only for places they really work. Name the roads, neighborhoods, drive time and jobs done there. The test: swap in another town's name. If it still reads fine, it isn't ready
- **Comparing with others:** be fair, use facts you can link to, and say where they're better

**What makes a page worth picking.** Go down this list and use everything that's real and that this reader needs. Ask for what's missing, or leave it out. Never fill a gap with something made up.

| Put in | What good looks like |
|---|---|
| **What they get** | The real steps or features, in plain words |
| **Real prices** | A number or a range, and what moves it up or down |
| **Proof** | A job, a customer quote, a before and after |
| **Their own numbers** | "We did 140 of these last year", if it's true and they can show it |
| **Pictures** | Their own photos or screenshots of the real thing, not stock |
| **The limits** | What it doesn't do, and who should go elsewhere |
| **Their opinion** | What they'd tell a friend, in their own words |

Then the title and description. The title says what it is, for whom or where, and one real reason to click. The description is one or two plain sentences with a detail in it.

Add structured data only if the page is one of the kinds Google shows extras for (product, event, recipe, article, local business and so on), and only for what's on the page. Local business data needs a public address, so leave it out if they don't have one. Never rate your own business in it.

## 5. Check every fact

List every number, name, date, claim and quote in the draft. Next to each: `facts.md`, their site, or a link. No source? Cut it or turn it into a blank. Do the same for the title, the description, image descriptions and structured data.

Then read it once as the customer. Would they learn something they couldn't get from the first three results? If not, go back to step 3.

## 6. Hand it over

Save it as `SITE/drafts/<page>.md`: title, description, address, the page, links to add, blanks to fill, and where each fact came from.

In chat, show the title, the opening and the blanks. For an existing page, show what changed and what stayed. Then ask for a yes.

Look at what they edit. If it says something about how they talk or what's true, save it in `facts.md` so the next page starts there.

## 7. Put it live

Only after a yes to this page. Follow `/seo-fix` steps 2 to 6: save the before, make the change, check the live page with `page_check.py`, and log it in `changes.md`. Add the links from the two other pages in the same go. Then, if they have Search Console, ask Google to look: Search Console > paste the address > **Request indexing**.

Set its status in `plan.md` to `live` with today's date. Close with what's live, how many pages are left, and the date you'll look again, about four weeks out. Then offer the next page on `plan.md`.

## Getting the next page ready on a schedule

Nobody's there, so do everything except the parts that need them:

1. Take the next page with the status `to do`. A draft already waiting for a yes, or a page waiting on their answers? Don't start another. Remind them about that one
2. Do steps 1, 2, 4 and 5 with what's in their files and on their site. Leave clear blanks for the rest
3. Save it in `SITE/drafts/`. Set the status to `draft ready`, or `needs your answers` if there are blanks
4. Send the title, the opening, and up to three questions: "Your roof repair cost page is nearly ready. Answer these three and I'll finish it. Nothing goes live until you say yes"

When they answer, finish it, show it, and wait for the yes.

## Done when

- At least two things on the page came from the owner and nobody else has them
- Every fact has a source, and no blanks went live
- The live page passed `page_check.py`
- Two other pages link to it
- The follow-up questions that matter are answered on the page
- `plan.md` has the right status
