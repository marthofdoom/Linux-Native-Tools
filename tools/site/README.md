# The website of this repository

[build_site.py](../build_site.py) turns every Markdown page into a web page. The menu comes from the root [README.md](../../README.md): a page
that is linked there is on the site under the same name, and nothing has to be kept by hand.

- `page.html`: the frame around every page. `style.css`: the look, light and dark. `site.js`: search and the menu on a phone.
- Try it: `pip install markdown-it-py`, `python3 tools/build_site.py OUT_DIR`, then `python3 -m http.server -d OUT_DIR`.
- The build fails when a link or a section inside the repository does not exist.
- `.github/workflows/pages.yml` publishes it after every change on `main`.
