# Search Console

Free, from Google. It's the only place to see the real searches a site shows up for.

## Do they have it?

Ask: "Have you ever set up Google Search Console? It's free, and it shows what people typed before they saw your site. Not sure is fine."

**No, or not sure.** Walk them through it, one step per message:

1. Go to https://search.google.com/search-console and sign in with the Google account you use for the business
2. Choose **URL prefix** and paste your home page address
3. Pick the easiest way to prove it's yours. Already have Google Analytics on the site? Google can often use that. Otherwise choose **HTML tag** and copy the code
4. The code goes in the website's settings. Most builders have a box for it. Look up the current spot for their platform before you tell them where to click
5. Go back and click **Verify**

If they're comfortable in their domain settings, the **Domain** option covers every version of the site.

Numbers take a few days to appear. Say so, and keep going without them.

## Connect it to Claude

Do this once. Then you can pull the numbers yourself, every week, without asking them for anything.

**What matters:** every tool that works on their SEO can see Search Console. That's Claude, plus whatever runs the weekly check. How they connect it is up to them:

- **Once, through Composio:** set it up one time, then add Composio to each tool. Easiest if they use more than one
- **Separately in each tool:** fine too, if the tool has a Search Console connection that works

Already connected some other way? Keep it. Only check that the other tool has it too.

**Setting up Composio,** one step per message:

1. In Claude, open **Settings > Connectors** and add a custom connector
2. Name it Composio, paste `https://connect.composio.dev/mcp`, and sign in
3. Ask Claude: "Connect my Google Search Console with Composio." It gives a link
4. Open the link and pick the Google account that has Search Console. Click allow
5. List the sites it can see, and check theirs is one of them. Not there? It's usually the wrong Google account

Test it in each tool: "Which sites can you see in my Search Console?" Claude Duet picks up the connectors on their Claude account. Grok Bot needs its own.

**Someone else set up their Search Console,** like an agency? They ask to be added as an owner: Search Console > **Settings** > **Users and permissions** > **Add user**. It's their business, so they should have owner access.

## Getting the numbers

Use the first of these that works. Don't list the others to the person.

1. **Already connected.** Look for Search Console tools in this session, then in Composio (search it for "google search console"). List the sites it can see, and match the domain
2. **A file.** Works for everyone:
   - Search Console > **Performance** > **Search results** > set dates to the last 3 months > **Export** > **Download CSV**
   - Drop the zip into the project. `searches.py` reads it as it is
3. **A screenshot** of the Performance page. Fine for the big numbers

**Google's own Search Console connector:** one appeared in December 2026, and Google said it's being taken down. Don't set it up. If it's months later, check whether an official one has launched.

Never ask for their Google password.

## What to pull

Use complete days only. The last 2 or 3 days are still filling in.

| Pull | How |
|---|---|
| Totals, last 28 days and the 28 before | no grouping |
| Searches with their pages, last 90 days | group by `query` and `page`, `row_limit` 25000. Save as `sc-now.json` |
| The same for the 90 days before that | only if you want to see what dropped. Save as `sc-before.json` |
| Top pages, last 28 days | group by `page` |
| Clicks from Google's AI features | add `"scope": "generativeAi"` and group by `page`. If the tool has no field for it, use a raw request to `https://www.googleapis.com/webmasters/v3/sites/<site>/searchAnalytics/query` if the tool offers one. In the website it's the **Generative AI** view, if they have it |
| Is this page listed? | URL Inspection, on the home page and key pages |

### Is the money page on Google?

Check the page that makes them the most money first, then the home page.

- **Connected:** run URL Inspection. "Submitted and indexed" or "Indexed" means yes. "Alternate page with proper canonical tag" means Google keeps a different address for the same page, often with or without the slash at the end. Check the address in `googleCanonical` before you say anything's missing
- **Have Search Console, not connected:** ask them to paste the page's address in the bar at the top and tell you what it says. **URL is on Google** means yes. **URL is not on Google** means open **Page indexing** and read you the reason
- **No Search Console:** say you can check that nothing is blocking the page, but only Search Console shows whether Google has it

Not on Google? Fix the reason first. Then they click **Request indexing** themselves, because no tool can click it for them. It can take days or weeks, and Google doesn't promise to add it.

Save them in the newest `SITE/runs/<date>/`. `searches.py` reads the rows as they come (`{"rows": [...]}`), or this short form:

```json
[["roof repair valparaiso", "/roof-repair/", 4, 400, 8.2]]
```

That's search, page, clicks, times seen, spot.

**Get all the rows before you cut any.** The feed sorts by clicks, so the first 100 rows leave out the searches seen a lot with no clicks, and those are the ones worth finding.

**Big list?** Some tools, like Composio, keep a long answer on their own machine. Run the pull there with their code tool, keep rows seen 8 or more times (plus any with a click), print them in the short form, and save that here. If a list is cut short, say so: "This covers searches seen 8 or more times."

## Google's AI setting

Search Console > **Settings** > the generative AI control. It should be set to include the site. Ask them to look and tell you what it says. No tool reads it.

## Reading it right

- Google leaves out rare searches, so the list adds up to less than the total
- "Position" is an average across everyone who saw it
- Clicks can fall while times seen stay flat, because AI answers sit on top
- Someone searching the business by name already knew it. Count those apart
