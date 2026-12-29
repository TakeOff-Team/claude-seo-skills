---
name: seo-prep
description: "Gets a website ready for the SEO skills with a short guided questionnaire. Run it first, once per site: it searches what the project already knows about the business, looks at the live site, shows the person what it found, then asks what kind of business it is, what they want search to bring them (new clients, sales, sign-ups, readers or being known), and anything still missing. Always checks in before saving, even when it already has every answer. Use when someone says 'set up my SEO', 'onboard my site', 'get my website ready for SEO', 'help me with my SEO', gives a website and wants help with Google or AI search for the first time, or runs /seo-prep. Also use when the business changes: a new service, town, goal or price."
group: SEO
summary: A short guided questionnaire. Learns your business, your goal and your site once, so the other SEO skills never start from zero. Run this first
version: 1.5.0
outputs: []
requires: []
---

# SEO prep: learn the business, the goal and the site

Read `references/system.md` first, then `references/goals.md`. They hold the rules, the shape of every file, and what matters for each kind of business.

`SITE` is this person's folder for the site, usually `seo/their-site.com`. Swap in the real path every time you see it.

**The job:** look first, show them what you found, then ask. Never ask a blank question when the project or the website already has the answer. Never skip the check-in because you think you know. They always get to say "yes, that's right" before anything is saved.

## 0. Say what's about to happen

**Look for a `site.json` first.** If there is one, they've done this before:

- They only asked for help with SEO: use "Which skill, and what comes next" in `system.md` and offer that step instead
- They came to change something, or typed `/seo-prep`: skip the intro and go to "Been here before" at the bottom

No `site.json`? Open with this, in your own words:

> "I'm going to get your site ready for SEO. Here's how it goes:
> 1. I look through what you've already got here, and your website
> 2. I show you what I found, and you tell me what's right
> 3. I ask a few quick questions about your business and what you want from Google
>
> It takes about 10 minutes. I'm only looking today, so nothing on your site changes. You can answer by talking."

If you don't have the website address and it isn't in the project, ask for that now, and only that.

**In a Claude Project?** Read "In a Claude Project" in `system.md` before you go on. It says where to save and how to check that their GitHub repo is private.

## 1. Look through what they already have

Say: "First I'm checking what you've already told me."

Read `CLAUDE.md` and whatever it points to, `USER.md`, `MEMORY.md` and `README.md`. Then look in any folder that sounds like business context: context, brand, business, about, offer, products, customers, audience, clients, marketing, docs, knowledge, notes, transcripts. Search for the business name and the domain. If they keep notes in a connected app such as Notion or Google Drive, ask before you search it. Stop after a few dozen hits.

**Point to what's already written. That's the default.** Many people have an AI OS or a context folder that already covers the business, the offer, the customers and the voice. That stays the one true version. Write down where each piece lives and let the SEO skills read it there, so when they update their prices or their offer, SEO is up to date too.

**Make a copy only when you have to.** That's when a skill, or the tool that runs their Monday check, can't open the original: it's in Notion or Google Drive, in another folder on their computer, or left out of the GitHub project. "Copies, when you need one" in `system.md` says how. Tell them in one line: "Your offer lives in Notion, so I saved a copy here for the weekly check. Notion is still the real one."


| Piece | Often called |
|---|---|
| `business` | about, business, company, CLAUDE.md |
| `offer` | offer, services, products, pricing |
| `customers` | customers, audience, ICP, avatars |
| `voice` | voice, brand voice, tone, brand guide |
| `proof` | testimonials, results, case studies, reviews |

You're looking for: what they sell, who buys, where they work, prices, what makes them different, how customers find them, goals, busy seasons, real stories and results, and how the website is built.

## 2. Look at the site

Say: "Now I'm reading your website. This takes a minute or two."

```bash
python3 .claude/skills/seo-checkup/scripts/checkup.py https://their-site.com --out SITE --look
```

This saves `SITE/first-look.json`: every page and its title, the platform it spotted, phone numbers, profiles it links to, and pages hidden from Google. It gives no score. Open the home page, the about page and two or three money pages, and read them like a customer would.

If it stops with `NOT ALLOWED YET`, see "If the cloud can't open the site" in the `/seo-checkup` skill. If it stops with `BLOCKED`, see "If the site won't let the checker in" in the `/seo-checkup` skill.

Work out quietly how changes get made, so you don't have to ask:

- `code`: this site's code is in the project and matches the live site. Note the build command, where titles live, and how it goes live
- `code-elsewhere`: the code lives in another folder or project. Write down where. In a Claude Project and it's on GitHub? Offer to add that repo to this project, so you can make the fixes from here
- `connector` or `by-hand`: find the platform in `references/platforms.md`. By hand works fine. A friend or a web person makes the changes? That's `by-hand` too: you write it, they pass it on

Can't tell what it's built on? Put your best guess on that line of the card, like "I couldn't tell, so I'll guess you change it by hand".

Don't list problems yet. That's `/seo-checkup`'s job. The one exception is a page hidden from Google, which goes on the card.

`phones` in the file are numbers people can tap. `phones_in_text` are numbers that are only written on the page. Don't say a number is missing if it's in either one.

## 3. Show them what you found

One short card. Your best guess goes on every line, with where it came from. Lines you couldn't fill say "I'll ask you".

> **Here's what I know so far**
> - **Business:** Acme Roofing. You fix and replace roofs (your website)
> - **Kind of business:** you work in people's homes around town
> - **Best customers:** homeowners with a leak or storm damage (your notes)
> - **Where:** Valparaiso, Chesterton and Portage (your website)
> - **What you want from Google:** more calls for roof repair (your notes)
> - **What makes you the most money:** I'll ask you
> - **Your website runs on:** WordPress
>
> What's wrong or out of date? And is that still the goal?

No goal on file yet? Put "I'll ask you" on that line and leave off the last question.

Wait for the answer. This is the check-in on everything you already know, so don't ask any of it again as its own question. If their notes and their website disagree, show both and ask which is right. When something in their notes is out of date, offer to fix the note too.

## 4. The questions

**Five at the most, plus the Search Console one at the end. Fewer is better.** Say how many are left: "Thanks. Three quick ones." One at a time, one thing per question. Offer your best guess so they can just say yes.

Go down this list, skip what the card settled, and stop at five.

1. **"What kind of business is this?"** Only if you couldn't tell. Use clickable choices if the app has them
   - Local service: you serve people in an area
   - Service anywhere: consulting, agency, freelance, coaching
   - Selling to bigger companies: long sales, several people decide
   - Software or an app
   - Online store
   - Blog, newsletter or creator

2. **"If Google and AI sent you more of the right people, what should they do?"** Always, unless they just confirmed the goal on the card. Clickable choices here too
   - Call, book or ask for a quote
   - Buy something
   - Start a trial or book a demo
   - Join your email list or read more
   - Get to know your name

   They pick several? Ask which one matters most in the next 90 days. That's the goal. The rest go in `profile.md`.
3. "Which service, product or page makes you the most money?" For a blog, newsletter or creator: "Which page or guide do you most want people to find?"
4. "Who would you love ten more of?" Skip it if the card had a real best customer from their notes and they agreed. If your guess only came from the website, leave that line as "I'll ask you" and ask here
5. "Why do people pick you over someone else? A real example is perfect"
6. "About how many good leads or sales come from your website in a normal month?" Use sign-ups or readers if that's the goal. A rough number is fine. It's the "before" number. "I don't know" is fine too: write that down
7. The one for their kind of business, from `references/goals.md`

Anything you didn't get to goes under "Still need" in `facts.md`. `/seo-write` asks for those when a page needs them, like what people ask before they buy.

**Keep the card light.** Only two things ever get asked on it: what's wrong, and is that still the goal. Anything else you're unsure of goes on its line as a guess they can correct. They skip one? Go with your guess, and put it under "Still need". Don't ask again.

**These go on the card as lines too:** pages hidden from Google, with your guess at whether it was on purpose ("Hidden from Google: your thank-you page, which looks right" or "your roof repair page, which looks like a mistake"), and a missing phone number or email. Anything on the site that turned out to be wrong goes under "To fix" in `profile.md`: a page that shouldn't be hidden, a town they stopped serving, an old price. `/seo-checkup` and `/seo-fix` read that list.

## 5. Connect Search Console

This is part of setup, because it's how you see what Google sees: which searches show the site, clicks, and whether a page is in Google at all. The weekly check leans on it too.

Look for it first, in this session and in Composio. Already there and it lists this site? Say so in one line and move on.

Not there? "Last thing. Google has a free tool called Search Console. It shows what people search to find you, and I need it to check your pages are really on Google. Let's connect it now. It takes about 5 minutes." Follow `references/search-console.md`.

They can't right now, because someone else has the login or the site isn't proven to be theirs yet? Don't hold them up. Put "Connect Search Console" first under "Still need" in `profile.md`, and offer it again at the start of the next skill.

## 6. Check in, then save

Read it back in three or four short sentences: who they want more of, the goal in their words, the page that matters most, and what you'll focus on because of it (from `references/goals.md`). Lead with what's new since the card. Then ask: **"Did I get that right? I'll save it once you say yes."**

This happens every time, even when they already had it all written down. Wait for the yes. Then write:

- `SITE/site.json`: the shape is in `system.md`. Fill in `sources` with the path to every file you found in step 1, or to the copy if you had to make one. Pick `key_pages` from their answers, not only from the menu. Add hidden pages they meant to hide to `on_purpose` as `hidden:/the-page`
- `SITE/profile.md`: one page. Start with "Where the business info lives" and link each source. Anything a source already covers gets one line and the link. Had to make a copy? Link both and say which one is the real one. No files like that? Then write it here: what they sell, who buys, where. Always here, because it's only about SEO: the goal in their words, the "before" number with today's date, busy season, why people choose them, how the site is built, how a change goes live, what's connected, and what's still unknown
- `SITE/facts.md`: only new things, from what they said today or what's published on their site, each with where it came from. Already in one of their own files? Link to it instead. Leave a "Still need" list at the bottom

## 7. Close

Say what's ready in a line. Then hand them the next step:

> "You're set up, and you won't have to do this again. Next is your checkup: I read your whole site and tell you the three things to do first. It takes a few minutes and changes nothing. Want me to start?"

In a Claude Project, save your work first. On a yes, open `.claude/skills/seo-checkup/SKILL.md` and go. They don't need to type anything.

## Been here before

1. Read the `sources` again, since those may have changed. Refresh any copies from the original. Then show the card from step 3 with what's there now. Ask: "What's changed? And is that still the goal?"
2. Something new, like a service, a product or a town? Ask up to three questions about it: what it costs, who it's for, and one real job or example. Nothing yet is a fine answer
3. Read back only what's changing. Save it after a yes, in `site.json`, `profile.md` and `facts.md`
4. Offer what comes next from "Which skill, and what comes next" in `system.md`. No checkup yet? That comes first. Otherwise a new service or town goes to `/seo-keywords`

## Done when

- They said yes to the read-back
- `site.json` loads, has a `type` and a `goal`, and its key pages open
- Every source points to their own file. Any copy was needed, says where it came from, and they know about it
- Search Console is connected, or it's first under "Still need"
- Everything in `facts.md` traces to the owner or their own site
- They answered five questions at most, and none you could have filled in
