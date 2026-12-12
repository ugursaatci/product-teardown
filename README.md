# product-teardown

A [Claude Code](https://claude.com/claude-code) skill that reads your app's code and reviews the **product**, not the code. It answers the questions a founder has before launch: what is missing, will people come back, will they pay, why might this fail, and what should I do next?

## What you get

- A 1-10 score for each area, with the reason and what would raise it
- A comparison with rivals, and the one position your app could credibly own
- What rivals' users complain about, taken from their store reviews
- A walk through the first run: steps, time to first value, where people will quit
- A pricing proposal: what is free, what is paid, and at what price
- The monthly running cost of the suggested improvements at 1,000, 10,000 and 100,000 users, covering the services you use (Firebase, AI models and so on)
- Security and store-rule problems that could block your release
- A roadmap ranked by impact and effort

The skill tells Claude to work read-only, so your project's files stay as they are. The report is written in the language you use with Claude.

## Install

```bash
git clone https://github.com/ugursaatci/product-teardown.git ~/.claude/skills/product-teardown
```

To update, run `git pull` in that folder.

## Use

Open Claude Code in the project you want reviewed:

```
/product-teardown
/product-teardown pricing and costs only
```

You can also just ask, for example "What is my app missing from a user's point of view?"

## Scripts

The skill runs these two scripts itself, but they also work on their own. They need Python 3 and no API key.

```bash
# Rival reviews
python3 scripts/store_reviews.py find "memrise"
python3 scripts/store_reviews.py ios 635966718 --countries us,tr --pages 3 --max-stars 3
python3 scripts/store_reviews.py play com.duolingo --countries US --lang en

# Cost table (see --help for the input format)
python3 scripts/cost_model.py model.json
```

## Limits

- **Google Play:** there is no public review feed, so the script reads only the few reviews shown on the store page. It may return none if Google changes that page.
- **App Store:** the feed returns at most the 500 most recent reviews per country.
- **Estimates:** without real user data, session length, retention and cost figures are estimates, and the skill asks Claude to label them that way.
- **Prices:** the cost script contains none. Claude looks up current prices for each review.

## License

[MIT](LICENSE)
