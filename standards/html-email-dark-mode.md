# Canonical Technical Manual: Cross-Client HTML Email Rendering & Dark Mode Resilience

> **Scope:** Custom HTML emails and newsletters (Gmail, Apple Mail, Readdle Spark, Outlook). Governed by Layer Zero.

---

## 0. Executive Invariants & Negative Triggers

1. **IF** building a "plain 1-to-1 personal letter" email -> **THEN** wrap the body in an **invisible single-column `<table role="presentation" style="max-width:580px">`**. Using raw `<div>`/`<p>` without a table causes WebKit (Spark/Apple Mail) to treat the email as unformatted plain text and strip button backgrounds into blue links (`#4A90E2`).
2. **IF** rendering a CTA button -> **THEN** use the **3-Tier Table-Cell Bulletproof Button**: (1) `bgcolor` + `background-color` + `border-radius` on `<td class="btn-cell">`, (2) MSO `<v:roundrect>` fallback for Outlook Windows, and (3) `<a class="btn-link">` wrapping `<span style="color:#fffffe !important; text-decoration:none !important;">`. Never style a standalone `<a>` without a `<td>` wrapper.
3. **IF** choosing hex colors for Dark Mode survival -> **THEN** **never use pure `#FFFFFF` or `#000000`** (which trigger aggressive full/partial auto-inversion in Gmail and Outlook). Use off-white `#FFFFFE` / `#FAF8F5` for light surfaces/button text, deep charcoal `#191816` for dark text/surfaces, and mid-tone accents (`#C06C4C` copper, `#5F6C44` olive, `#006039` emerald) for buttons.
4. **IF** including physical addresses, dates, or phone numbers in footers -> **THEN** include the `a[x-apple-data-detectors]` CSS reset AND break address tokens with `&nbsp;` and `&#8209;` to prevent iOS/macOS from turning footers into bright blue underlined map/calendar links.
5. **IF** importing HTML into ESPs (EmailOctopus, Brevo, Mailchimp) -> **THEN** always select **"Code your own / Paste HTML"** (never paste into a Drag-and-Drop "HTML block", which strips `<head>` and `<meta name="color-scheme">`).
6. **IF** writing Spanish email copy, headings, or CTA buttons -> **THEN** enforce strict **Spanish sentence case** (*"Continuar mi compra"*, *"Revisar mi pedido"*).

---

## 1. Dark Mode Meta Tags, Palette & CSS Overrides (`<head>`)

```html
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<style>
  :root { color-scheme: light dark; supported-color-schemes: light dark; }
  a[x-apple-data-detectors], .appleLinks a, .appleLinks {
    color: inherit !important; text-decoration: none !important;
    font-size: inherit !important; font-family: inherit !important;
    font-weight: inherit !important; line-height: inherit !important;
  }
  @media (prefers-color-scheme: dark) {
    body, .email-bg { background-color: #191816 !important; color: #EDEDEC !important; }
    .email-text { color: #EDEDEC !important; }
    .email-bold { color: #FFFFFE !important; }
    .btn-cell { background-color: #C06C4C !important; }
    .btn-link, .btn-link span { color: #fffffe !important; text-decoration: none !important; }
    .footer-text { color: #A39E97 !important; }
  }
  [data-ogsc] .email-bg { background-color: #191816 !important; }
  [data-ogsc] .email-text { color: #EDEDEC !important; }
  [data-ogsc] .btn-cell { background-color: #C06C4C !important; }
  [data-ogsc] .btn-link span { color: #fffffe !important; }
</style>
```

---

## 2. Canonical 3-Tier Table-Cell Bulletproof Button

```html
<table border="0" cellpadding="0" cellspacing="0" role="presentation" align="center" style="margin: 32px auto 36px auto;">
  <tr>
    <td align="center" bgcolor="#C06C4C" class="btn-cell" style="border-radius: 50px; background-color: #C06C4C; padding: 0;">
      <!--[if mso]>
      <v:roundrect xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word" href="https://yourdomain.org/" style="height:48px;v-text-anchor:middle;width:280px;" arcsize="50%" stroke="f" fillcolor="#C06C4C">
        <w:anchorlock/>
        <center style="color:#ffffff;font-family:sans-serif;font-size:15px;font-weight:600;">Get started &rarr;</center>
      </v:roundrect>
      <![endif]-->
      <!--[if !mso]><!-->
      <a href="https://yourdomain.org/" target="_blank" class="btn-link" style="display: inline-block; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; font-size: 15px; font-weight: 600; color: #fffffe !important; text-decoration: none !important; padding: 14px 34px; border-radius: 50px; background-color: #C06C4C; border: 1px solid #C06C4C;">
        <span style="color: #fffffe !important; text-decoration: none !important;">Get started &rarr;</span>
      </a>
      <!--<![endif]-->
    </td>
  </tr>
</table>
```

---

## 3. Typography, Table Geometry & Footer Protection

* **System Font Stack (Zero `@import` webfont shift in Gmail):** `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif`.
* **Container & Type Sizing:** Outer wrapper `table-layout: fixed; width: 100%;` with `role="presentation" border="0" cellpadding="0" cellspacing="0"`. Inner reading container `max-width: 580px`, body `16px` (`line-height: 1.65-1.75`, never `< 14px` on mobile).
* **Apple Data Detector Entity Disruption in Footers:**
  ```html
  <p style="font-size: 10.5px; color: #9C9893;" class="appleLinks">
    <span>Company Name &middot; 123&nbsp;Main&nbsp;St,&nbsp;Suite&nbsp;100,&nbsp;City,&nbsp;12345</span>
  </p>
  ```
* **ESP & Pre-Flight Checklist:**
  - [ ] Merge tags include safe fallbacks (`{{FirstName|default("there")}}`) and provider `{{UnsubscribeURL}}`.
  - [ ] Tested via real SMTP injection (`smtplib` port 465 SSL) on live Gmail and iOS/Spark in both Light and Dark Mode.
