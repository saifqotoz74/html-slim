# html-slim

Shrinks an HTML page to compact text before you send it to an LLM or a parser. It keeps visible text, headings, links (`[text](href)`), buttons, form fields (type, name, placeholder), image alt text, lists and tables as rows. It drops scripts, styles, svg, comments, hidden elements and all other attributes. Python 3 standard library only.

**Problem (Reddit):** [Using LLMs for scraping without overspending on tokens](https://www.reddit.com/r/webscraping/comments/1y58dft/) (r/webscraping): the first tip is not to send raw HTML, since most of it is markup. This does that step. It is a plain reducer, not a main-content extractor: navigation and footers stay, so trim those yourself if you need to.

## Use
```
python3 html_slim.py page.html --stats
curl -s https://example.com | python3 html_slim.py > page.txt
```
`--stats` prints the size reduction to stderr. Pages that build their content with JavaScript need a rendered copy (save from a browser or a headless browser) first.

## Test
`python3 -m unittest -v`
