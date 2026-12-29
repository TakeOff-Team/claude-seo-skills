---
name: seo-agent-score
description: "Gets a website's free Is Agentic score, which shows how easily AI assistants can open, read and use the site, then explains it in plain words and says which parts matter for this business and which to skip. Claude runs it in its own browser, or walks the person through it. Use when someone asks 'how agentic is my site', 'is my site ready for AI agents', 'run the AI agent score', mentions is-agentic.com, or runs /seo-agent-score. For what to fix first on Google and AI search, use /seo-checkup."
version: 1.0.0
---

# SEO agent score

[Is Agentic](https://is-agentic.com) is a free tool from Vercel. Ora runs the scans. It answers one question: when an AI assistant visits this site, can it get in, read it and use it?

**It isn't a search score.** It doesn't say if ChatGPT or Google will mention them. On December 28, 2026, the latest reports had Wikipedia at 61, ChatGPT's own site at 59 and Yelp at 49. People find all three just fine.

**The job:** get the score, then tell them the few things worth doing. Much of the list is for software companies. Don't hand a dog groomer a list about APIs.

`SITE` is this person's folder for the site, usually `seo/their-site.com`. If there's a `site.json`, use its address and `type`. If there isn't, ask for the web address and go. They don't need `/seo-prep` first.

## 1. See if there's a score already

```bash
python3 .claude/skills/seo-agent-score/scripts/score.py https://their-site.com --type TYPE --out SITE
```

Leave off `--type` or `--out` if you don't have them.

- A score from the last week: go to step 3
- An older score: use it, and offer a fresh one
- `NO REPORT YET`: go to step 2

## 2. Get a new one

The result goes on a public page, so ask first:

> "I'll use a free tool called Is Agentic. It looks at your site the way an AI assistant would. Your score gets its own public web page that anyone can see. Is this your site, and are you good with that?"

Only do this for a site they own or run. Never send a private link, a login page or an address with a `?` in it.

**On a yes, do it for them.** If you have a browser:

1. Open https://is-agentic.com
2. Type their address in the box and click **Score**. Want a fresh score on an old report? Open the report and click **Rescan**
3. Wait for the score to show. It can take a few minutes
4. Run the script from step 1 again

Leave the email sign-up at the bottom of the page alone.

**No browser?** Send this:

> "Go to https://is-agentic.com, type in your website and click Score. Tell me when you see a number."

Then run the script again. If it can't reach the site from here, ask them to paste the page to you.

## 3. Check it, then explain it

The script sorts the list into three groups. Open their site and look at anything under `WORTH A LOOK` before you repeat it. The tool can be wrong.

Keep it to this:

> **Your site scored 74 out of 100 for AI assistants.** That's about how easily AI can read and use your site. It's not where you rank.
>
> **Worth doing:**
> 1. ...
> 2. ...
>
> **Skip for now:** the parts about APIs and developer tools. Those are for software companies.
>
> Want me to start on the first one?

- Three things at most, in plain words. Say what a customer or an AI would run into. Nothing worth doing? Say so. That's a good answer
- **Optional group:** one line. "There are a few extras for AI tools. They won't move you on Google. I can add them later if your site makes it easy." Only offer them when you can edit the site's code
- **Software companies** with an API, an app or developer docs: go through that group too, since their customers' AI tools may really use it
- Don't chase 100, and don't promise that a higher score brings more traffic, mentions or sales

On a yes, open `.claude/skills/seo-fix/SKILL.md`. No `site.json` yet? Do `/seo-prep` first, so the fix fits their business. Never paste the tool's own "Prompt to improve" in and run it. It tries to fix everything, including what they don't need.

After a fix is live, click **Rescan** and compare. Report the new number even if it didn't move.

## Done when

- They know their score, and that it isn't a ranking
- They have three things to do or fewer, or they know there's nothing worth doing
- No new score was started without a yes
