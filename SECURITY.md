# Security and deployment configuration

## Authentication

The API fails closed when authentication is not configured. Before deploying this version, set `USER_TOKENS_JSON` to a non-empty JSON object mapping bearer tokens to stable, unique owner IDs:

```json
{"replace-with-a-long-random-token":"owner-001"}
```

Use a different high-entropy token for each user or tenant. Do not commit real tokens to Git, place them in frontend source code, or share one token across unrelated users. Configure tokens only in the hosting provider's secret environment-variable settings.

`ALLOW_LOCAL_AUTH` defaults to `false`. Set it to `true` only for a trusted, isolated, single-user local development environment. Do not enable it on a public deployment. Local mode maps all requests to the same `local` owner and is not multi-user authentication.

If the service currently has no valid token map, API requests will return a configuration error until `USER_TOKENS_JSON` is set. The web interface can still load.

## OCR

Setting `OCR_ENABLED=true` also requires the Tesseract system executable to be installed in the runtime image. `pytesseract` alone is only a Python wrapper. Set `TESSERACT_CMD` only when the executable is installed at a non-standard path.

## Document locators

PDF citations use physical PDF page numbers. DOCX does not have stable pagination in this extraction pipeline; its current page value is a document-level placeholder and must not be presented as a physical page number. The extracted metadata includes a locator note explaining this limitation.

## Legal-use limitation

Clause detection, attention prompts, summaries, retrieval, and text comparison are automated aids. They can miss relevant terms or flag benign language. They do not determine legal enforceability, legal risk, or the legal effect of a change. A qualified legal professional should review decisions.
