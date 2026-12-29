# Making changes on each platform

Pick the first route that works. Every route ends the same way: show the change, get a yes, make it, check the live page.

Connectors: look in this session and in Composio first. If one isn't there, tell the person: "In Claude, open **Settings > Connectors**, search for the name, and click **Connect**." These tools change often, so look at what a connector can really do before promising anything.

| Platform | Route | Notes |
|---|---|---|
| **Code** (Astro, Next.js, Lovable export) | Edit the files here | New branch. Build must pass. Show a preview. They approve before it goes live |
| **WordPress.com** | Official WordPress connector | On free and paid plans. Save as draft first |
| **WordPress, own hosting** | A connector if they have one, otherwise by hand | Title and description live in the SEO plugin (Yoast, Rank Math and so on), so changing the page title alone won't do it. Find out which plugin first |
| **Webflow** | Official Webflow connector | Titles, descriptions, schema, sitemap, alt text. Publishing is a separate step |
| **Shopify** | By hand is simplest. Official AI Toolkit for people who use Claude Code | Page > **Search engine listing** > **Edit**. Home page: **Online Store > Preferences** |
| **Wix** | Official Wix connector | Check which SEO fields it can reach. If it can't, by hand in the page's **SEO basics** |
| **Framer** | Official Framer connector | Page titles may need a click in the page's settings |
| **GoHighLevel** | Official connector for blog posts and redirects | It can read funnel and website pages, not change them. Those are by hand in the page's SEO settings |
| **Squarespace** | By hand | Page settings > **SEO** tab |
| **Anything else** | By hand | Look up "<platform> edit SEO title" in their help center first |

## By hand

Give one change at a time:

1. Where to go, in clicks
2. What's there now
3. What to paste, in its own code block
4. "Tell me when it's saved and I'll check it's live"

If their screen doesn't match, ask for a screenshot and work from that. Never argue with their screen.

## Never by accident

These can take a page out of Google. Read them back after every change with `page_check.py`:

- `noindex`, or "hide from search engines"
- The canonical (main version) address
- robots.txt
- A page's web address. If it has to change, forward the old one to the new one
