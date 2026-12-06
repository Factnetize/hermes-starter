# Hermes web search: choose your provider, stop the silent rotation

On a fresh install without a search provider, Hermes rotates each web call over the free tiers of Exa, Parallel, Firecrawl and Keenable. Your queries go to whichever service is next. This folder shows how to see that and switch it off.

Guide: [Where Hermes web search sends your queries](https://factnetize.com/2026/11/18/hermes-web-search-privacy/).
Tested on: Hermes Agent v0.23.x.

## The two settings (both on by default)
See `config.example.yaml`. `keyless_rescue` switches itself off when `keyless_fallback` is false, so one setting stops both.

## Steps
1. Check what your Hermes uses:
   ```
   hermes config get web.backend
   hermes config get web.search_backend
   hermes config get web.keyless_fallback
   ```
   Both backends empty and `true` means you are on the free rotation.
2. Pick one provider in Hermes Desktop: Capabilities → Tools → Web Search.
3. Wait for the message that the provider "is now active".
4. Switch the rotation off:
   ```
   hermes config set web.keyless_fallback false
   ```
5. Check the setting again with the command from step 1.

## Providers by where your queries end up
| Provider | Searches go to | Good to know |
|---|---|---|
| SearXNG | Your own server | Free; search only |
| DuckDuckGo | DuckDuckGo | No key; search only |
| Brave | Brave | 2,000 free a month; search only |
| Firecrawl, Exa, Tavily | That company | Free tiers; search and reading |
| Nous Gateway | Nous Research | Nous Portal subscription |

Search-only providers cannot read pages. Pair one with a second provider for `web_extract`.
