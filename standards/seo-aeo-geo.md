# Technical Reference Manual: SEO, AEO, GEO & Web Standards

> **Scope:** Universal web standards across independent web projects. Governed by Layer Zero.  
> **Certainty Badges:** `[OFFICIAL STANDARD]` (IETF/W3C/Schema.org/Google Search Central) | `[EMPIRICAL]` (observed crawler behavior) | `[EMERGING AI]` (`llms.txt` / RAG conventions) | `[LEGAL MANDATE]` (GDPR/ePrivacy).

---

## 0. Executive Invariants & Negative Triggers

1. **IF** deploying a Staging environment -> **THEN** emit HTTP header `X-Robots-Tag: noindex, nofollow` **in addition to** `Disallow: /` in `staging/robots.txt`. (`Disallow: /` alone still allows "ghost indexation" of linked URLs.)
2. **IF** injecting Schema.org JSON-LD -> **THEN** all text fields (`name`, `description`, `acceptedAnswer`) **must strictly match the `<html lang="...">` language** of that specific page. Never inject Spanish JSON-LD on an English page or vice versa.
3. **IF** authoring `/llms.txt` -> **THEN** include strictly verified primary records (registration IDs, founders, active services) and an explicit **`## Scope Limits` / `Exclusions`** section stating what the organization *does not* do to prevent LLM extrapolation.
4. **IF** configuring `robots.txt` on production -> **THEN** use a clean RFC 9309 `User-agent: * \n Allow: /` (blocking only `/staging/`, `/cgi-bin/`, `/scratch/`). Do not block real-time AI citation bots (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Applebot`); handle malicious scraper filtering at the edge WAF.
5. **IF** building multilingual routes -> **THEN** use static subdirectories (`/`, `/en/`, `/es/`) serving direct `HTTP 200` on clean extensionless URLs (never `301` redirects to `.html` or `?lang=` query parameters), with bidirectional `hreflang` + `x-default` and self-referential `<link rel="canonical">`.
6. **IF** serving EEA/EU traffic -> **THEN** initialize **Google Consent Mode v2** with `default: 'denied'` for `ad_storage`, `ad_user_data`, `ad_personalization`, and `analytics_storage` *before* loading `gtag.js`.

---

## 1. Visibility Triad & `llms.txt` `[EMERGING AI]`

* **Triad:** Classic SEO (HTML/backlinks for SERP) + AEO (40-60 word direct answer blocks, `FAQPage`, tables for Featured Snippets) + GEO (structured entity citations and `/llms.txt` for AI search engines).
* **`/llms.txt` Reference Template:**
  ```markdown
  # Organization Name
  > Concise factual summary of core activity and operational jurisdiction.

  ## Leadership & Registration
  - **Founder**: Name — Role (Verified citations: LinkedIn, ORCID, papers).
  - **Legal Entity ID**: Registration / Tax ID | **Headquarters**: City, Country.

  ## Core Services / Catalog
  - [Service 1](https://domain.com/service-1): Verified technical specifications.

  ## Scope Limits (Exclusions)
  - **Geographic Area**: Strict physical operating boundary.
  - **Exclusions**: Services the organization DOES NOT perform under any circumstances.

  ## Canonical Resources
  - [Contact](https://domain.com/#contact) | [Legal](https://domain.com/legal) | [Sitemap](https://domain.com/sitemap.xml)
  ```

---

## 2. Crawl Governance (`robots.txt` RFC 9309 & Staging Shield) `[OFFICIAL STANDARD]`

* **Production `robots.txt`:**
  ```text
  User-agent: *
  Allow: /
  Allow: /assets/
  Allow: /*.css$
  Allow: /*.js$
  Disallow: /staging/
  Disallow: /cgi-bin/
  Disallow: /scratch/

  Sitemap: https://domain.com/sitemap.xml
  ```
* **AI Crawler Distinction `[EMPIRICAL]`:** Pre-training scrapers (`GPTBot`, `ClaudeBot`) train weights without sending traffic; real-time retrieval bots (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Applebot`) drive live user citations. Mitigate abusive scrapers at the edge WAF rather than bloated `robots.txt` lists.

---

## 3. Schema.org JSON-LD (`<head>`) `[OFFICIAL STANDARD]`

* **Entity Grounding:** Link `Organization` / `LocalBusiness` to `founder` (`@type: Person`) with `sameAs` arrays pointing to verified LinkedIn, ORCID, or academic profiles.
* **`FAQPage` Reality `[EMPIRICAL]`:** While Google curtailed commercial FAQ rich snippets in classic SERPs (Aug 2023), LLM RAG engines actively extract `FAQPage` `@graph` nodes for direct citations.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://domain.com/#organization",
      "name": "Brand Name",
      "url": "https://domain.com",
      "image": "https://domain.com/assets/hero-bg.webp",
      "address": { "@type": "PostalAddress", "addressLocality": "City", "addressCountry": "CountryCode" },
      "sameAs": ["https://www.linkedin.com/company/brand/"],
      "founder": [
        { "@type": "Person", "name": "Founder Name", "jobTitle": "Role", "sameAs": ["https://www.linkedin.com/in/profile/"] }
      ]
    },
    {
      "@type": "FAQPage",
      "@id": "https://domain.com/#faq",
      "isPartOf": { "@id": "https://domain.com/#organization" },
      "mainEntity": [
        {
          "@type": "Question",
          "name": "Localized question matching html lang?",
          "acceptedAnswer": { "@type": "Answer", "text": "Localized factual answer." }
        }
      ]
    }
  ]
}
</script>
```

---

## 4. Social Cards, Modern Favicon Suite & Multilingual `hreflang`

1. **Social Cards:** `1200x630 px` (`< 300 KB`), focal elements inside the `920x630 px` safe zone (`X=140..1060`) with central `630x630 px` anchor. `og:title` `55-65 chars`; `og:description` `85-95 chars` ending with a period.
2. **Modern 4-File Favicon Suite (Replace legacy 15-PNG matrices) `[OFFICIAL STANDARD]`:**
   ```html
   <link rel="icon" href="/favicon.svg?v=2.2" type="image/svg+xml">
   <link rel="icon" href="/favicon.ico?v=2.2" sizes="any">
   <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32x32.png?v=2.2">
   <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=2.2"> <!-- 180x180 px -->
   ```
3. **Multilingual `hreflang` & Factual Sitemaps `[OFFICIAL STANDARD]`:**
   ```html
   <link rel="alternate" hreflang="en" href="https://domain.com/en/page" />
   <link rel="alternate" hreflang="es" href="https://domain.com/es/page" />
   <link rel="alternate" hreflang="x-default" href="https://domain.com/page" />
   <link rel="canonical" href="https://domain.com/page" />
   ```
   Update `<lastmod>` in `sitemap.xml` only when actual content/code changes occur on that URL.

---

## 5. Google Consent Mode v2 (EEA / GDPR Mandate) `[LEGAL MANDATE]`

Place **before** `gtag.js`:
```html
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  var granted = (localStorage.getItem('cookies-consented') === 'true') ? 'granted' : 'denied';
  gtag('consent', 'default', {
    'ad_storage': granted, 'ad_user_data': granted,
    'ad_personalization': granted, 'analytics_storage': granted
  });
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX');
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
```

---

## 6. Pre-Deployment Audit Checklist

- [ ] **Favicons:** `favicon.svg` + `favicon.ico` + `apple-touch-icon.png` (`180x180`) + `favicon-32x32.png` with `?v=` cache-buster.
- [ ] **Open Graph:** `1200x630 px` (`< 300 KB`), `920px` safe zone, `og:title` (`55-65c`), `og:description` (`85-95c`).
- [ ] **Staging Shield:** `X-Robots-Tag: noindex, nofollow` HTTP header + `Disallow: /` in `staging/robots.txt`.
- [ ] **Production Crawl & AI:** RFC 9309 `robots.txt` + factual `/llms.txt` with explicit scope exclusions.
- [ ] **Localized JSON-LD & Hreflang:** JSON-LD language matches `<html lang>`; bidirectional `hreflang` + `x-default` + self-canonical; Consent Mode v2 defaults to `denied`.
