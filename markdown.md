# meelTe: Ad Data Fixes for Google Search

### Six data gaps in our public ad pages that hold back local search visibility

> **Ask:** Backend and app team approval to fix the data gaps below, starting with the critical location fields.

---

## The Idea

Our public ad pages (`meelte.com/ads/[id]`) are built to rank on Google for local searches such as "Pani Puri near me", "Chai in Bellandur" and "two wheeler repair in Bengaluru". For that, Google needs clear details about where each ad is, what it sells and when it was last updated.

We checked live production data (6 sample ads). Ad identity, coordinates and dates work well. But **city, state and country are empty in every ad**, catalogue ads show no products, and ads have no "last updated" date. These gaps weaken local search relevance and delay Google from noticing changes.

---

## What meelTe Gains From Fixing This

| Benefit | What it means |
|---|---|
| **Stronger local relevance** | Google can match ads to city and neighborhood searches |
| **Richer search results** | Complete address and price details support enhanced listings on Google |
| **Menus and catalogues become visible** | Every product in a catalogue ad can be found on Google and seen by web visitors |
| **Faster updates in search** | Price and offer changes reach Google sooner |
| **Better quality pages** | Fewer thin pages, so Google trusts the whole site more |

---

## The Six Issues

| # | Issue | Priority | Impact on search | Owner |
|---|---|---|---|---|
| **1** | City, state and country are empty in all 6 sample ads | **Critical** | Address data cannot be completed for Google; city-wide local searches suffer | Backend and app |
| **2** | Location text contains Google Plus Codes (such as `WMFG+4FG`) or only a plot or floor number, with no neighborhood field | **High** | Unreadable page titles; ads cannot rank for searches such as "in Bellandur" | Backend and app |
| **3** | Catalogue ads return no product list | **High** | Menus and multi-item offers are invisible to Google and to web visitors | Backend |
| **4** | No "last updated" date on ads | **Medium** | Google cannot tell when prices or offers change, so it re-checks pages less often | Backend |
| **5** | No PIN code | **Medium** | Weaker matching in Google's local map results | App |
| **6** | Ads published with no price, no discount and a very short description (for example, "come and enjoy") | **Medium** | Google may treat these as thin, low-value pages | App |

---

## The Fixes

| # | What to change | Example |
|---|---|---|
| **1** | When a merchant pins a location, look up the address from the coordinates and save city, state and country | Bengaluru, Karnataka, India |
| **2** | Add a separate neighborhood field, and make the location text start with a readable street, landmark or building name | Bellandur; "Opposite Central Mall, Bellandur, Bengaluru" |
| **3** | Include the product list (name, price, photo) with each catalogue ad | Classic Vada Pav, ₹50 |
| **4** | Return an "updated at" date, refreshed whenever the merchant edits the ad | 20 Nov 2026 |
| **5** | Capture and return the PIN code | 560103 |
| **6** | In the ad creation form, require either a price or a stated discount | Flat 10% off, or ₹50 |

---

## What an Ad Looks Like After the Fixes

Once the data is complete, every ad page can publish a full structured-data block (JSON-LD) that tells Google exactly what the ad is, who is offering it and where. This is the target output for a normal ad:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Offer",
      "@id": "https://meelte.com/ads/92dba26d-638c-47f0-b596-ad2b1ae8e7b2#offer",
      "url": "https://meelte.com/ads/92dba26d-638c-47f0-b596-ad2b1ae8e7b2",
      "name": "All Vegetables and Fruits Available",
      "description": "Vegetables, fruits and cold drinks at Shri Paradise, Bengaluru.",
      "image": "https://meelte.com/REPLACE-WITH-AD-IMAGE.jpg",
      "price": "10",
      "priceCurrency": "INR",
      "validThrough": "2027-09-30",
      "offeredBy": {
        "@type": "GroceryStore",
        "name": "Sri Madhurama Prasanna Sri Sai Vegetables",
        "image": "https://meelte.com/REPLACE-WITH-AD-IMAGE.jpg",
        "address": {
          "@type": "PostalAddress",
          "streetAddress": "Shri Paradise",
          "addressLocality": "Bengaluru",
          "addressRegion": "Karnataka",
          "addressCountry": "IN"
        },
        "geo": {
          "@type": "GeoCoordinates",
          "latitude": 12.9356346,
          "longitude": 77.7038372
        }
      }
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://meelte.com/"},
        {"@type": "ListItem", "position": 2, "name": "All Vegetables and Fruits Available"}
      ]
    }
  ]
}
</script>
```

`REPLACE-WITH-AD-IMAGE.jpg` stands for the real ad image on each page.

### Where each field comes from

| Field in the block | Data it needs | Fix |
|---|---|---|
| `addressLocality`, `addressRegion`, `addressCountry` | City, state and country saved on the ad | **#1** |
| `streetAddress` | Readable street, landmark or building name (and neighborhood) instead of a Plus Code | **#2** |
| `geo` | Coordinates (already working today) | none needed |
| `price`, `priceCurrency` | A price or stated discount on every ad | **#6** |
| `postalCode` (added to the address once available) | PIN code, for example `560103` | **#5** |
| `name`, `description`, `image`, `url`, `validThrough` | Ad title, description, photo, link and end date (already working today) | none needed |

The "last updated" date (fix #4) is used in the sitemap `lastmod` value, so Google knows when to re-check the page.

### Catalogue ads (fix #3)

Once the backend returns the product list, catalogue ads add the items under the business, so each product can be read by Google:

```json
"hasOfferCatalog": {
  "@type": "OfferCatalog",
  "name": "Menu",
  "itemListElement": [
    {
      "@type": "Offer",
      "price": "50",
      "priceCurrency": "INR",
      "itemOffered": {
        "@type": "Product",
        "name": "Classic Vada Pav",
        "image": "https://meelte.com/REPLACE-WITH-PRODUCT-IMAGE.jpg"
      }
    }
  ]
}
```

### Before and after

| | Today | After the fixes |
|---|---|---|
| City, state, country | Empty | Bengaluru, Karnataka, IN |
| Street / area | Plus Code such as `WMFG+4FG` or a plot number | Readable street, landmark or building, with neighborhood |
| PIN code | Missing | 560103 |
| Catalogue products | Not returned | Name, price and photo for every item |
| Last updated | Missing | Refreshed on every merchant edit |
| Price / discount | Sometimes blank | Always present |
| Structured data on the page | Incomplete address, partial details | Complete, as shown above |

---

## What We Get After These Changes

| Benefit | Why it happens |
|---|---|
| **Ads can match searches by city and neighborhood** | Locality, region and street are filled in, so "Chai in Bellandur" has real address data to match |
| **Complete, valid structured data on every ad** | No empty fields, so Google can read the offer, the business and the location without guessing |
| **Better page titles and snippets** | Readable locations replace Plus Codes in titles and descriptions |
| **Menus and catalogues become searchable** | Each product appears as its own item with name, price and photo |
| **Faster pickup of price and offer changes** | The updated date tells Google when to re-crawl |
| **Fewer thin pages** | Required price or discount and better descriptions keep low-value ads out of the "thin content" bucket |
| **Stronger map and "near me" signals** | PIN code plus coordinates plus a full address agree with each other |
| **Cleaner reporting in Search Console** | Fewer structured-data warnings, so real problems are easier to spot |
| **One data format for web, app and search** | The same complete fields serve the website, the app and Google |

Structured data helps Google understand a page and can make it eligible for richer listings, but it does not guarantee rankings or a particular display. We will measure results in Search Console and report only what we see.

---

## What We Already Do on the Website

Until the data is fixed, the website covers part of the gap:

- **Readable locations:** it removes Plus Codes and pulls out the first readable part of the address.
- **Quality filter:** ads with no price, no discount, no location and almost no description are kept out of Google and the sitemap.
- **Sitemap dates:** it uses the update date when available, and falls back to the creation date.
- **Ready for products:** the ad page already shows a product list as soon as the backend sends one.

These are stopgaps. They cannot create a missing city or restore a missing product list, so the data fixes are still needed.

---

## Fix Plan

| Priority | Fixes | Reason |
|---|---|---|
| **First** | #1 City, state and country; #2 Neighborhood field | Biggest effect on local search, so they unlock everything else |
| **Second** | #3 Catalogue products; #4 Updated date | Make content visible and keep Google up to date |
| **Third** | #5 PIN code; #6 Required price or discount | Strengthen location signals and raise page quality |

---

## How We Will Measure Success

| What we track | What it tells us |
|---|---|
| Share of ads with city, state, country and neighborhood filled | Whether the data gap is closed |
| Ads indexed by Google, and any drop in "thin content" exclusions | Whether page quality is improving |
| Impressions and clicks for city and neighborhood searches | Whether local visibility is growing |
| Catalogue ads showing product lists on the web | Whether menus are now visible |
| Time for an ad edit to appear in Google | Whether the updated date is working |

We will report only what we can see in Search Console and our own data, and will not promise ranking results.

---

## Recommendation and Next Step

**Start with fixes #1 and #2 (location data), because they affect every ad, then follow with the rest in the order above.**

**Requested approval:** Go-ahead for the backend and app teams to begin with the location fixes. The updated data format, with a target example for every field, is ready to share with them.

> **The goal: every meelTe ad carries complete, readable information, so Google can match it to the person searching nearby.**

---

*meelTe · [meelte.com](https://meelte.com/)*
