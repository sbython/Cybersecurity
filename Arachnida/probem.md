Here are the problems in your current code, in the order I’d fix them:

1. ~~**Wrong current-page URL:** `fetch()` passes `self.url` to other methods. Pass `response.url` so logs and relative links use the page actually fetched.~~

2. **Conflicting `visited` checks:** You mark links visited before fetching, then `extract_links()` refuses to process visited pages. Mark URLs when queued, and remove that processing restriction.

3. **Queue never consumed:** You append links but immediately call `fetch()` recursively. Use a `while self.links:` loop with `popleft()` to control crawling.

4. **Incorrect queued depth:** You append `(link, depth)`. Discovered links should have `depth + 1`.

5. **Maximum-depth pages skipped:** `if depth >= self.limit: return` prevents downloading images at the limit. Process those pages, but stop following their links.

6. **URL fragments create duplicates:** `/`, `/#about`, and `/#examples` can fetch the same page. Remove fragments with `urldefrag()` before checking `visited`.

7. **Inconsistent hostname comparison:** You store `.netloc` but compare it with `.hostname`. Use `.hostname` for both.

8. **Separate handling of relative and absolute links:** Resolve every link with `urljoin()` first, then apply the same scheme, hostname, and duplicate checks. This also handles `//example.com/page`.

9. **Pages and images share one set:** Use separate sets for discovered pages and image URLs so they don’t interfere.

10. **Missing or empty image `src`:** Skip these before `urljoin()`. Otherwise, an empty source can become the current page’s URL.

11. **Unsupported files saved as images:** Check the response’s `Content-Type` before saving. Your code currently accepts SVG and could save HTML.

12. **Non-HTML responses parsed as pages:** Check page response content types before passing them to BeautifulSoup.

13. **Redirects aren’t accounted for:** Requests follows redirects automatically. Check the final URL’s hostname and track final URLs to avoid processing the same destination repeatedly.

14. **Output directory may not exist:** Ensure `self.path` exists before writing files.

15. **Fallback extension lacks a dot:** `or "img"` produces names like `image_UUIDimg`. Use a valid extension for supported image types; skip unknown types.

16. **Exceptions are too broad:** `except Exception` can hide programming errors. Handle request failures and file-writing errors separately.

**Start with 1–6: those explain your repeated crawling and depth problems.**