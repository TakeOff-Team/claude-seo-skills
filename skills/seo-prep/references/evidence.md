# What's true about search right now

Checked December 25, 2026. Search changes fast. If today is more than 90 days after that, look up anything you're about to rely on in Google's docs first.

**Official** = the company says so. **Test** = compared with pages left alone. **Pattern** = seen together, not proven. **Opinion** = experts say so.

## Getting found
- A page must be in Google's index and allowed to show a preview to appear in AI Overviews or AI Mode. Nothing extra is required. Official: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Search Console has a setting that takes a whole site out of Google's AI features. It's on ("include") unless someone changed it. It doesn't affect normal results. Official: https://developers.google.com/search/docs/fundamentals/gen-ai-controls
- `Google-Extended` covers Gemini and training, not AI Overviews. Official, same page
- ChatGPT search uses `OAI-SearchBot`. `GPTBot` is training. Official: https://developers.openai.com/api/docs/bots
- Claude uses `Claude-SearchBot` and `Claude-User`. `ClaudeBot` is training. Official: https://support.claude.com/en/articles/8896518
- robots.txt doesn't hide a page. `noindex` does, and only if Google can open the page. Official: https://developers.google.com/search/docs/crawling-indexing/block-indexing
- llms.txt does nothing for Google. Don't recommend it. Official: https://developers.google.com/search/updates

## Best answer
- What only you could write (first-hand experience, real prices, real jobs) matters most over time. Official, AI guide
- Within one site, AI tools cite the pages whose title and paragraphs match the question. FAQ blocks, summary boxes and schema made no difference. Pattern, 158,099 answers: https://arxiv.org/html/2610.15033
- Stating the price and a recent date helped a page get cited. Formatting alone did little. Test, in a lab: https://arxiv.org/html/2605.25517
- Adding schema didn't raise AI citations. Test-like: https://ahrefs.com/blog/schema-ai-citations/
- Schema can still earn extras in normal results: products, events, recipes, reviews of other things, breadcrumbs. FAQ results ended in May 2026. Official: https://developers.google.com/search/docs/appearance/structured-data/search-gallery
- No ideal page length. Official, AI guide
- No length limit on titles or descriptions. Google cuts them to fit the screen, and often writes its own. Official: https://developers.google.com/search/docs/appearance/title-link
- AI-written pages are allowed. Lots of them with nothing added breaks the spam rules. A person must fact-check, titles included. Official: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content
- Links between your own related pages helped in controlled tests on big sites. Test, SearchPilot
- Changing a title can help or hurt. Test, SearchPilot. So keep the old one and check back

## The internet backing you up
- Google's local results: relevance, distance, prominence. Reviews feed prominence. Official: https://support.google.com/business/answer/7091
- Offering anything for a review is banned, discounts included. Official: https://support.google.com/business/answer/3474122
- Asking only happy customers is also a bad idea: ask everyone
- The main category on the Business Profile is the top map factor. Opinion, 47 experts: https://whitespark.ca/local-search-ranking-factors/
- A steady flow of reviews beats an old pile. Small tests, Sterling Sky
- Brands mentioned more on YouTube and other sites show up in AI answers more. Pattern: https://ahrefs.com/blog/ai-brand-visibility-correlations/
- Near-identical city pages, bought links and swaps break the spam rules. Official: https://developers.google.com/search/docs/essentials/spam-policies

## Money
- Search Console shows clicks from Google's AI features, by page. It doesn't say which searches. Official: https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms
- An AI Overview takes a big share of the clicks from the top result. Estimates run from 15% to 65%. Pattern
- AI answers change every time. Report how often someone came up, never a rank

## When traffic drops
- Check the dates first: https://status.search.google.com/summary. After a core update ends, wait a full week, then compare with the week before it began. Official: https://developers.google.com/search/docs/appearance/core-updates
- Slipped a spot or two? Leave the page alone. Fell a lot across many searches? Look at the whole site

## Speed
- Good = main content in 2.5 seconds, taps answered in 200 milliseconds, layout shift 0.1 or less, for 75% of visits. Official: https://web.dev/articles/vitals
- A perfect score isn't the goal
