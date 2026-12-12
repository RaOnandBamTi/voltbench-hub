#!/usr/bin/env python3
"""Build the long-tail answer pages on the VoltBench hub.

    python3 tools/build_longtail.py          # write the HTML files
    python3 tools/build_longtail.py --check   # fail if a file is out of date

Why a builder instead of three more hand-written pages: the head, the two app
doors, the counter and the privacy line have to be identical on every new
page, and a copy-pasted block drifts the moment one of them changes. The
content below is the only part that differs.

Every page answers one question a person types into a search box, in the
order they ask it, and states the limit of the answer where it has one. The
numbers come from the K-Shelf catalogue (2026-12 shelf prices) and from the
LeakID measurement runs already published on this hub; nothing here is a
new claim.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KS = "https://kscan-app-oy5q.onrender.com"
LK = "https://leakid-zero-knowledge-api.onrender.com"
HUB = "https://raonandbamti.github.io/voltbench-hub"

CSS = """    * { box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 780px; margin: 0 auto; padding: 32px 20px 56px; color: #111; line-height: 1.6; background: #fff; }
    h1 { font-size: 30px; line-height: 1.25; margin: 18px 0 12px; letter-spacing: -0.01em; }
    h2 { font-size: 20px; margin: 36px 0 10px; }
    h3 { font-size: 16px; margin: 22px 0 6px; }
    p, li { font-size: 16px; }
    nav { font-size: 14px; color: #666; border-bottom: 1px solid #e5e5e5; padding-bottom: 14px; }
    nav a { color: #111; text-decoration: none; border-bottom: 1px solid #111; }
    a { color: #111; }
    .lede { font-size: 17px; color: #333; }
    .rule { border-top: 1px solid #111; margin: 8px 0 0; }
    .tablewrap { overflow-x: auto; -webkit-overflow-scrolling: touch; border: 1px solid #e5e5e5; margin: 16px 0; }
    table { width: 100%; min-width: 620px; border-collapse: collapse; }
    th, td { border-bottom: 1px solid #ececec; padding: 9px 12px; text-align: left; font-size: 14.5px; vertical-align: top; }
    th { background: #fafafa; font-weight: 600; white-space: nowrap; }
    .pill { display: inline-block; white-space: nowrap; font-size: 12.5px; font-weight: 600; padding: 2px 8px; border: 1px solid #111; border-radius: 2px; }
    .pill.grn { background: #e3efe6; color: #111; border-color: #6f9a7c; }
    .pill.red { background: #111; color: #fff; border-color: #111; }
    .cta { display: inline-block; background: #111; color: #fff; padding: 13px 20px; border-radius: 2px; text-decoration: none; font-weight: 600; margin: 8px 10px 0 0; }
    .cta.sec { background: #fff; color: #111; border: 1px solid #111; }
    .doors { margin: 22px 0 4px; }
    .box { border: 1px solid #111; padding: 18px 20px; margin: 22px 0; }
    .fine { font-size: 13px; color: #555; line-height: 1.65; }
    code { font-size: 13.5px; background: #f4f4f4; padding: 1px 5px; }
    td a { color: #111; text-decoration: underline; text-decoration-color: #b9b9b9; text-decoration-thickness: 1px; text-underline-offset: 3px; }
    ul, ol { padding-left: 20px; }
    dl { margin: 0; }
    dt { font-weight: 600; margin-top: 14px; }
    dd { margin: 2px 0 0; color: #333; }
    .src { font-size: 13px; color: #444; }
    .src li { margin-bottom: 6px; }
    @media (max-width: 560px) {
      body { padding: 20px 14px 44px; }
      h1 { font-size: 24px; }
      h2 { font-size: 18px; }
      .cta { display: block; text-align: center; margin-right: 0; }
      .tablewrap { border: 0; overflow: visible; }
      table { min-width: 0; display: block; }
      thead { display: none; }
      tbody { display: block; }
      tr { display: block; border: 1px solid #e5e5e5; margin: 10px 0; padding: 6px 0; }
      td { display: block; border: 0; padding: 3px 12px; text-align: left; }
      td:first-child { font-weight: 600; }
      td[data-label]::before { content: attr(data-label) " · "; color: #777; }
    }"""

NAV = ('<nav><a href="./">VoltBench</a> · '
       '<a href="korea-customs-medication-guide-2026.html">Korea medicine rules</a> · '
       '<a href="korea-24-hour-pharmacy-2026.html">Open at 11pm</a> · '
       '<a href="korea-pharmacy-vs-olive-young-price-2026.html">Pharmacy or Olive Young</a> · '
       '<a href="kakaotalk-image-compression-watermark-2026.html">KakaoTalk test</a> · '
       '<a href="leakid-watermark-2026.html">LeakID measured</a></nav>')


def doors(tag: str, ks_label: str, lk_label: str, anchor: str = "") -> str:
    """The two app doors, top and bottom of every answer page.

    `anchor` sends the reader to the K-Shelf Pro section that answers this page
    (multi-check, pdf-summary, taxi-card); with no anchor the door keeps the
    home landing. `tag` is the whole channel name (`vb_lt_*`), used as given.
    """
    ks_href = (KS + "/pro?src=" + tag + "#" + anchor) if anchor else (KS + "/?src=" + tag)
    return (
        '<div class="doors">'
        '<a class="cta" href="' + ks_href + '" target="_blank" rel="noopener">'
        + ks_label + ' &rarr;</a>'
        '<a class="cta sec" href="' + LK + '/?src=' + tag + '" target="_blank" rel="noopener">'
        + lk_label + ' &rarr;</a>'
        '</div>'
    )


FOOTER = """<!-- Contact &amp; privacy: the line a reader (or a regulator) needs in order
     to know what this page counts and whom to ask. The counter is a
     cookieless 1x1 GIF on our own K-Shelf service; nothing else leaves. -->
<div style="padding-top:0">
  <p style="margin:0;padding:20px 0 46px;border-top:1px solid #E5E7EB;font-size:12px;line-height:1.7;color:#6B7280"><strong style="color:#111">Contact &amp; privacy.</strong> One 1&times;1 pixel from our own K-Shelf counter (kscan-app-oy5q.onrender.com) records that this page was opened &mdash; this page's name, the channel that sent you and a date, with no cookie, no identifier, no address stored and no profile built. There is no account, form or newsletter here, we hold no visitor email address, and no visitor data is sold or shared without a lawful request. Questions, a correction or a data request: <a href="mailto:kshelf.official@proton.me" style="color:#111">kshelf.official@proton.me</a>.</p>
</div>"""

BEACON = """<!-- One anonymous page open: a 1x1 GIF from the K-Shelf counter.
     The channel is read from utm_source (or ref), so a visit that came from a
     tagged link is attributed instead of landing in one undivided total. -->
<script>
(function () {
  var q = new URLSearchParams(location.search);
  var src = (q.get("utm_source") || q.get("ref") || "PAGE_TAG").toLowerCase()
    .replace(/[^a-z0-9._-]/g, "").slice(0, 24) || "PAGE_TAG";
  new Image().src = "https://kscan-app-oy5q.onrender.com/api/beacon?page=PAGE_TAG&ref=" + encodeURIComponent(src);
  Array.prototype.forEach.call(document.querySelectorAll('a[href^="https://kscan-app-oy5q.onrender.com/"], a[href^="https://leakid-zero-knowledge-api.onrender.com/"]'), function (a) {
    try {
      var u = new URL(a.href, location.href);
      u.searchParams.set("src", src);
      a.href = u.href;
    } catch (e) { /* a link that cannot be rewritten still works */ }
  });
})();
</script>
<noscript><img src="https://kscan-app-oy5q.onrender.com/api/beacon?page=PAGE_TAG&amp;ref=PAGE_TAG" width="1" height="1" alt="" aria-hidden="true" style="position:absolute;left:-9999px;top:auto;width:1px;height:1px"></noscript>"""


def build(slug, tag, title, desc, keywords, h1, lede, note, body, faq, ks_label, lk_label,
          date="2026-12-12", about=None):
    url = HUB + "/" + slug
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq
        ],
    }
    art_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": h1,
        "description": desc,
        "datePublished": date,
        "dateModified": date,
        "inLanguage": "en",
        "author": {"@type": "Organization", "name": "VoltBench"},
        "publisher": {"@type": "Organization", "name": "VoltBench",
                      "url": HUB + "/"},
        "mainEntityOfPage": url,
        "about": about or [],
    }
    faq_html = ['<h2>Questions this page answers</h2>', '<dl>']
    for q, a in faq:
        faq_html.append("<dt>" + q + "</dt><dd>" + a + "</dd>")
    faq_html.append("</dl>")

    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        "  <meta charset=\"UTF-8\" />\n"
        "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />\n"
        "  <title>" + title + "</title>\n"
        "  <meta name=\"description\" content=\"" + desc + "\" />\n"
        "  <meta name=\"keywords\" content=\"" + keywords + "\" />\n"
        "  <meta name=\"robots\" content=\"index,follow\" />\n"
        "  <link rel=\"canonical\" href=\"" + url + "\" />\n"
        "  <meta property=\"og:type\" content=\"article\" />\n"
        "  <meta property=\"og:title\" content=\"" + h1 + "\" />\n"
        "  <meta property=\"og:description\" content=\"" + desc + "\" />\n"
        "  <meta property=\"og:url\" content=\"" + url + "\" />\n"
        "  <style>\n" + CSS + "\n  </style>\n</head>\n<body>\n  " + NAV + "\n\n"
        "  <h1>" + h1 + "</h1>\n"
        "  <p class=\"lede\">" + lede + "</p>\n"
        "  <p class=\"fine\">" + note + "</p>\n"
        "  <div class=\"rule\"></div>\n"
        + doors(tag, ks_label, lk_label, KS_ANCHOR.get(slug, "")) + "\n"
        + body + "\n"
        + "\n".join(faq_html) + "\n"
        + "\n" + doors(tag, ks_label, lk_label, KS_ANCHOR.get(slug, "")) + "\n"
        "  <p class=\"fine\" style=\"margin-top:26px\">More on this hub: "
        '<a href="korea-customs-medication-guide-2026.html">medicine at Korean customs</a> · '
        '<a href="korea-24-hour-pharmacy-2026.html">what is open at 11pm</a> · '
        '<a href="korea-pharmacy-vs-olive-young-price-2026.html">pharmacy or Olive Young</a> · '
        '<a href="kakaotalk-image-compression-watermark-2026.html">the KakaoTalk test</a> · '
        '<a href="leakid-watermark-2026.html">what a watermark survives</a></p>\n'
        "  <script type=\"application/ld+json\">\n" + json.dumps(art_ld, ensure_ascii=False) + "\n  </script>\n"
        "  <script type=\"application/ld+json\">\n" + json.dumps(faq_ld, ensure_ascii=False) + "\n  </script>\n"
        + FOOTER + "\n" + BEACON.replace("PAGE_TAG", tag) + "\n</body>\n</html>\n"
    )


# ── 1. What is open at 11pm ────────────────────────────────────────────────
PHARMACY_BODY = """
  <h2>Short answer: there is no 24-hour pharmacy chain in Korea</h2>
  <p>Korea does not have the American model of a pharmacy that never closes on every second block. A Korean pharmacy closes when its pharmacist closes it. What Korea has instead is a <strong>public late-night pharmacy</strong> (<em>공공심야약국</em>) that a district designates and pays part of the cost of keeping open, plus a <strong>convenience store</strong> that is allowed to sell 13 fixed household medicines around the clock.</p>
  <p>So at 11pm the question is not "which pharmacy is 24 hours" but "which of the three doors is open near me":</p>
  <div class="tablewrap">
    <table>
      <thead><tr><th>Door at 11pm</th><th>What it can give you</th><th>How to find it</th></tr></thead>
      <tbody>
        <tr><td data-label="Door"><strong>Public late-night pharmacy</strong><br>공공심야약국</td>
            <td data-label="Gives">Anything a pharmacy sells, and a pharmacist to ask. Prescription medicine with a Korean prescription.</td>
            <td data-label="Find">Call <strong>119</strong>, or the pharmacy-association holiday service <strong>pharm114.or.kr</strong>. Ask the hotel desk: they know the one in their district.</td></tr>
        <tr><td data-label="Door"><strong>Convenience store</strong><br>편의점 (registered)</td>
            <td data-label="Gives">Only the 13 fixed items below, one package of each, no advice.</td>
            <td data-label="Find">Only a 24-hour, year-round store registered with the district may sell them. If the shelf says 안전상비의약품, it is registered.</td></tr>
        <tr><td data-label="Door"><strong>Emergency department</strong><br>응급실</td>
            <td data-label="Gives">A doctor. For a fever that will not come down, a spreading rash, a wound that needs closing.</td>
            <td data-label="Find">119, or a university hospital near you. Most interpret through a phone app rather than in English.</td></tr>
      </tbody>
    </table>
  </div>

  <h2>When "late-night pharmacy" legally ends</h2>
  <p>The hours are set by the national rule and then adjusted by each district, which is why two neighbourhoods twenty minutes apart close at different times. The national rule in the Enforcement Rule of the Pharmaceutical Affairs Act puts the designated late-night window at <strong>20:00 to 01:00 the next day</strong>, and lets a city or district set a different window inside that range as long as it is at least three hours.</p>
  <p>Two practical consequences:</p>
  <ul>
    <li><strong>01:00 is a real ceiling, not a suggestion.</strong> Past it, the pharmacy door is closed and the convenience store is the only shelf.</li>
    <li><strong>The name on the door does not tell you the hours.</strong> A pharmacy can be listed as a late-night pharmacy and still have closed at 23:00 on the night you arrive. Call before you walk.</li>
  </ul>
  <p>If your phone cannot call, ask the hotel front desk to call for you — it is a 30-second Korean sentence, and every desk in a tourist district has done it before.</p>

  <h2>The 13 items a convenience store may sell — and the three rules at the till</h2>
  <p>The list is fixed by a Ministry of Health and Welfare notice that names <em>products and package sizes</em>, not ingredients. That is why an ordinary painkiller that is not on the list cannot be bought at a convenience store, while the exact box that is on the list can.</p>
  <div class="tablewrap">
    <table>
      <thead><tr><th>Group</th><th>The 13 items (as written on the notice)</th></tr></thead>
      <tbody>
        <tr><td data-label="Group">Fever and pain</td><td data-label="Items">Tylenol 500mg (8 tablets) · Tylenol 160mg (8) · Children's Tylenol 80mg (10) · Children's Tylenol suspension 100mL · Children's Brufen syrup 80mL</td></tr>
        <tr><td data-label="Group">Cold</td><td data-label="Items">Pancol A oral liquid (30mL × 3) · Panpyrin-T tablets (3)</td></tr>
        <tr><td data-label="Group">Digestion</td><td data-label="Items">Bae-Aze tablets (3) · Dr. Bae-Aze tablets (3) · Festal Gold tablets (6) · Festal Plus tablets (6)</td></tr>
        <tr><td data-label="Group">Patches</td><td data-label="Items">Sinsin Paste Arrex (4 sheets) · Jeil Cool Pap (4 sheets)</td></tr>
      </tbody>
    </table>
  </div>
  <p>Three rules apply at the counter, and staff apply them every time:</p>
  <ol>
    <li><strong>One package per item, per visit.</strong> You cannot buy three boxes of Tylenol at once because you have three days of travel left.</li>
    <li><strong>No sale to a child under 12</strong> — including a primary-school child. An adult has to buy it.</li>
    <li><strong>No opening the pack</strong> to sell loose tablets.</li>
  </ol>
  <p class="fine">The same notice has not changed since 2016, so a guide written in 2019 is still right about the list. What changes is which stores are registered.</p>

  <h2>What a pharmacy can do that the convenience store cannot</h2>
  <p>The gap between the two doors is the reason to call a pharmacist at 11pm rather than buy the box:</p>
  <ul>
    <li><strong>A different medicine.</strong> The convenience store's 13 items are a starter kit. Anything else — a stronger painkiller, an antibiotic ointment, a prescription refill — needs the pharmacy.</li>
    <li><strong>The same ingredient, cheaper or smaller.</strong> A pharmacist will hand you a single bottle instead of a 1+1 pack, and can name the identical-ingredient product behind the counter that costs less.</li>
    <li><strong>A judgement on your child.</strong> Doses for a child are set by weight, and the convenience store cannot advise. This is the case where 119 and a pharmacy beat the store every time.</li>
  </ul>

  <h2>In Myeongdong, Itaewon and Hongdae specifically</h2>
  <p>Tourist districts have one thing in their favour and one thing against them. In favour: Olive Young and the big cosmetics floors stay open late — our own store record for Olive Young Myeongdong Town, for example, is <strong>10:00–22:30 every day</strong>, which covers the evening shopping window. Against: a cosmetics floor is not a pharmacy. It does not sell medicine behind a counter, and at 22:30 it closes too.</p>
  <p>For medicine, the district matters less than the phone call. Late-night pharmacies are designated per district (Jung-gu for Myeongdong, Yongsan-gu for Itaewon, Mapo-gu for Hongdae), and each district's list changes as pharmacies opt in and out. Two checks cover it: 119 for the one on duty tonight, and the hotel desk for the one they send guests to. A taxi driver will also know — "약국" plus "지금" is enough Korean.</p>

  <h2>What it costs, and the one refund rule that still applies at night</h2>
  <p>There is no night surcharge on medicine in Korea. The price on the box is the price, and a late-night pharmacy does not add a percentage for the hour. What does differ is the receipt: an <strong>instant tax refund</strong> needs a single purchase of ₩15,000 or more, taken at the till with your passport in hand. A 23:00 purchase of one cold medicine will not reach it; a 23:00 purchase of a week of skincare will.</p>
"""

PHARMACY_FAQ = [
    ("Is there a 24-hour pharmacy in Seoul?",
     "Not in the American sense. Korea has no chain of pharmacies that stay open around the clock. What exists is a public late-night pharmacy (공공심야약국) designated by each district, whose window the national rule sets at 20:00 to 01:00 with local variation, and a registered 24-hour convenience store that may sell 13 fixed household medicines at any hour."),
    ("How late is a late-night pharmacy open?",
     "The Enforcement Rule of the Pharmaceutical Affairs Act sets the late-night window at 20:00 to 01:00 the next day, and a city or district may set a different window inside that range as long as it lasts at least three hours. Individual pharmacies follow their district's window, so call 119 or check pharm114.or.kr for the night you need."),
    ("Can I buy medicine at a Korean convenience store at 3am?",
     "Only the 13 items on the Ministry of Health and Welfare notice, one package of each per visit, and only at a store registered with the district as a safety-medicine seller — which requires being open 24 hours, year-round. Nothing else on the shelves is medicine."),
    ("Can a child buy medicine at a Korean convenience store?",
     "No. Sale to anyone under 12, including a primary-school child, is prohibited even for the children's products on the list. An adult must buy it, and for a child's dose the pharmacist is the better door."),
    ("Does a late-night pharmacy charge more?",
     "No. Medicine prices in Korea do not carry a night surcharge, and the pharmacy does not add one for the hour. The tax-refund threshold is separate: a single purchase of ₩15,000 or more, passport at the till."),
]

# ── 2. KakaoTalk ───────────────────────────────────────────────────────────
KAKAO_BODY = """
  <h2>Short answer: it can, and on our own test image it did</h2>
  <p>KakaoTalk's <em>normal quality</em> setting does two things to a photo before it is sent: it shrinks the long edge, and it re-encodes the pixels as a low-quality JPEG. An invisible watermark lives in exactly those pixels, so the honest answer is not "it survives messaging apps". The honest answer is that <strong>the mark has a measured edge, and normal-quality KakaoTalk sits near it</strong>.</p>
  <p>In the LeakID measurement runs published on this hub, the copy that broke the mark was the one scaled to 0.60× and encoded at JPEG q60 — the size and quality a messenger produces. It came back <strong>not identified</strong> (r 0.0869, z 1.61), while the same photo at 0.75× and q65, at 0.50× and q65, cropped 3–10%, or rotated 90° still named its recipient.</p>

  <h2>What the numbers looked like</h2>
  <div class="tablewrap">
    <table>
      <thead><tr><th>What was done to the sealed copy</th><th>Identified?</th><th>Note</th></tr></thead>
      <tbody>
        <tr><td data-label="Copy">PNG, untouched</td><td data-label="Result"><span class="pill grn">Named</span></td><td data-label="Note">The reference copy.</td></tr>
        <tr><td data-label="Copy">JPEG q85 / q65 / q35 / q20</td><td data-label="Result"><span class="pill grn">Named</span></td><td data-label="Note">Heavy re-compression alone is not enough to lose it.</td></tr>
        <tr><td data-label="Copy">0.75× downscale + q65</td><td data-label="Result"><span class="pill grn">Named</span></td><td data-label="Note">The usual "send as a smaller photo" case.</td></tr>
        <tr><td data-label="Copy">0.50× downscale + q65</td><td data-label="Result"><span class="pill grn">Named</span></td><td data-label="Note">Half size still carried it.</td></tr>
        <tr><td data-label="Copy">3% / 5% / 10% crop + q65</td><td data-label="Result"><span class="pill grn">Named</span></td><td data-label="Note">Someone trimming the edges does not erase it.</td></tr>
        <tr><td data-label="Copy">90° rotation + q65</td><td data-label="Result"><span class="pill grn">Named</span></td><td data-label="Note">Slow (11 s), but it answered.</td></tr>
        <tr><td data-label="Copy">0.60× downscale + q60 (messenger-sized)</td><td data-label="Result"><span class="pill red">Not identified</span></td><td data-label="Note">This is the row that matters for KakaoTalk normal quality.</td></tr>
        <tr><td data-label="Copy">0.40× downscale + q65</td><td data-label="Result"><span class="pill red">Not identified</span></td><td data-label="Note">Thumbnail territory.</td></tr>
        <tr><td data-label="Copy">Photo of the screen / of the print, taken with a camera</td><td data-label="Result"><span class="pill red">Not identified</span></td><td data-label="Note">The mark is a pixel pattern; a camera rewrites the pixels.</td></tr>
      </tbody>
    </table>
  </div>
  <p class="fine">One image, one recipient per copy, ten decoy files run through the same detector to build the null distribution. "Named" means the copy matched the recipient it was sealed for at a correlation far outside that null. The full method and the earlier B2B run are on <a href="leakid-watermark-2026.html">what a watermark survives</a> and <a href="leakid-b2b-document-tracing-2026.html">the client-file case</a>.</p>

  <h2>So: normal quality or file?</h2>
  <p>If the trace has to hold, do not send the file through a messenger's photo lane at all.</p>
  <ul>
    <li><strong>"Send as file"</strong> (파일 전송) hands over the original bytes, and the original survives by definition.</li>
    <li><strong>Normal quality</strong> may still be traceable — on a large, detailed image the mark often survives a 0.6× resize — but you are relying on the image, not on a guarantee.</li>
    <li><strong>Test your own file first.</strong> Three traces a month are free and need no account: seal the file, send it to yourself through the same app you actually use, then run the received copy. If it names you, the route is safe for that file. If it does not, switch to "file".</li>
  </ul>

  <h2>What this means for a leaked listing photo or floor plan</h2>
  <p>The realistic leak is not a thief posting your original. It is a broker or a client forwarding the copy you sent them, one tap, at whatever quality their phone chose. The useful question is therefore not "will the exact original be found" but "which of the people I sent it to does this copy belong to". A copy that came back at 0.6× and q60 is exactly the case where you should look twice before concluding anything — and the case where a second copy, from a different channel, can settle it.</p>
  <p class="fine">LeakID today takes JPG and PNG up to 12 MB. PDF is not sealed directly — a page can be rasterised to an image first. The result is a technical comparison record, not legal proof of who leaked what, and it is stated that way on purpose.</p>
"""

KAKAO_FAQ = [
    ("Does KakaoTalk normal quality remove an invisible watermark?",
     "It can. Normal quality resizes the photo and re-encodes it as a low-quality JPEG, which is exactly the operation a spatial invisible watermark is weakest against. In our published measurement the 0.60× / JPEG q60 copy — the size a messenger produces — came back not identified, while 0.75×, 0.50×, crops up to 10% and 90° rotation still named their recipient. The outcome depends on the image, so test your own file before relying on it."),
    ("What quality should I send so the trace survives?",
     "Original quality, or send as a file, which passes the original bytes through untouched. A messenger's photo lane re-encodes; the file lane does not."),
    ("Does a screenshot keep the watermark?",
     "A screenshot of the image on screen keeps the pixels, so a mark that was visible in the pixels is still in them. Taking a photograph of the screen or of a printed page with a camera does not: the camera rewrites the pixels and the mark is lost."),
    ("Can a watermark survive cropping?",
     "In the published run, crops of 3%, 5% and 10% plus JPEG q65 all still identified the recipient, because the detector re-searches scale and position. Extreme crops that leave only a corner of the image are a different case."),
    ("Can I test my own file for free?",
     "Yes. Three traces a month need no account, in the browser, and the original is never uploaded: sealing happens on your device and the detector works on a copy you provide."),
]

# ── 3. Pharmacy or Olive Young ─────────────────────────────────────────────
PRICE_BODY = """
  <h2>Short answer: it depends on the item's lane, not on the shop</h2>
  <p>The same bottle is usually listed at the same manufacturer price wherever it is sold in Korea, because the price is printed by the brand, not by the shop. What differs is the <em>lane</em> a product sits in, and each lane has its own discount logic:</p>
  <div class="tablewrap">
    <table>
      <thead><tr><th></th><th>Olive Young and the beauty floors</th><th>The pharmacy counter</th></tr></thead>
      <tbody>
        <tr><td data-label="Pricing"><strong>How the price moves</strong></td>
            <td data-label="OY">Sale cycles, 1+1 and 2+1 bundles, member coupons, app-only prices. The shelf price is the starting point, not the price you pay.</td>
            <td data-label="Pharmacy">One price, one bottle. No coupon culture, no membership discount, and no bundle to make the maths worth it.</td></tr>
        <tr><td data-label="Range"><strong>What is on the shelf</strong></td>
            <td data-label="OY">Mass-market skincare, makeup, hair and body, the brands everyone reviews. Fast stock rotation, testers, English on more of the packaging than a pharmacy box.</td>
            <td data-label="Pharmacy">Everything a pharmacy may sell, including <strong>pharmacy-only products</strong> that never appear on an Olive Young shelf, and medicine behind the counter.</td></tr>
        <tr><td data-label="Advice"><strong>Who answers</strong></td>
            <td data-label="OY">A shop assistant, usually not a pharmacist.</td>
            <td data-label="Pharmacy">A pharmacist, legally responsible for what they hand over.</td></tr>
        <tr><td data-label="Refund"><strong>Tax refund</strong></td>
            <td data-label="OY">Instant at the till over ₩15,000 with your passport, at participating stores.</td>
            <td data-label="Pharmacy">Same threshold, same passport rule, where the shop is a refund participant.</td></tr>
      </tbody>
    </table>
  </div>

  <h2>The concrete cases, with the numbers on our own shelf</h2>
  <p>Two products from our catalogue show the split better than any rule:</p>
  <ul>
    <li><strong>Rejuall Advanced PDRN Cream — ₩38,000, pharmacy counter only.</strong> A recovery cream built around salmon PDRN that Korean clinics hand out after laser work. It is not an Olive Young product, so there is no second price to compare: either you buy it at the counter or you do not buy it.</li>
    <li><strong>Torriden DIVE-IN Low-Molecular Hyaluronic Serum — ₩22,000, Olive Young.</strong> A mass-market serum sold on the beauty floor, which means it is the one that will actually be discounted: the 1+1 weeks and the member coupon matter more than the shelf tag.</li>
  </ul>
  <p class="fine">Both are 2026 shelf prices read from the Korean market; they move with promotions, and a sale week can change the answer for the second one entirely.</p>

  <h2>The 60-second way to answer it for the product in your hand</h2>
  <ol>
    <li><strong>Read the lane off the label.</strong> If the box says 약국 전용 (pharmacy only) or the product is a recovery/ointment type, Olive Young does not have it and the pharmacy is the only price. If the brand is on every Korean beauty ranking, the beauty floor has it and the pharmacy probably does not stock the full range.</li>
    <li><strong>Do the bundle maths before you decide.</strong> A 1+1 at Olive Young halves the unit price; two single bottles at the pharmacy do not. Two of the same product you will not finish is not a saving, which is why the single bottle at the counter is often the better buy for a one-week trip.</li>
    <li><strong>Ask the pharmacist for the identical-ingredient product.</strong> This is the one move the beauty floor cannot match: a pharmacist can name the same active ingredient in a cheaper product behind the counter, and in Korea that answer is free.</li>
  </ol>

  <h2>What the tax refund does to the comparison</h2>
  <p>The refund is part of the price for a visitor, and it applies at both doors under the same rules: a single purchase of <strong>₩15,000 or more</strong>, instant at the till with the physical passport, up to just under <strong>₩1,000,000</strong> per purchase on the instant scheme, and <strong>₩5,000,000</strong> in total per trip. Two consequences people get wrong:</p>
  <ul>
    <li><strong>Receipts cannot be combined later.</strong> ₩8,000 at the pharmacy and ₩9,000 at Olive Young on the same day refunds nothing. ₩17,000 in one till does.</li>
    <li><strong>The goods have to leave Korea within three months</strong>, and the receipts stay with you in case customs asks.</li>
  </ul>
  <p>So the fair comparison is not "pharmacy price vs Olive Young price" but "after the bundle, after the coupon, after the refund" — and for anything pharmacy-only, there is no comparison at all.</p>
"""

PRICE_FAQ = [
    ("Is Korean pharmacy medicine cheaper than Olive Young?",
     "Not as a rule. The manufacturer sets the list price and both lanes start from it. Olive Young moves that price with sale cycles, 1+1 bundles and member coupons; a pharmacy sells a single unit at list price but can offer an identical-ingredient alternative that is cheaper. For pharmacy-only products there is no second price at all."),
    ("Can I buy the same skincare at a Korean pharmacy and at Olive Young?",
     "Partly. Mass-market skincare brands sold on beauty floors are usually not stocked at a pharmacy counter, and pharmacy-only recovery creams, ointments and PDRN products are not sold at Olive Young. The overlap is smaller than visitors expect."),
    ("Do I get a tax refund at a Korean pharmacy?",
     "Yes, where the shop participates: a single purchase of ₩15,000 or more, instant at the till with your physical passport, up to just under ₩1,000,000 per purchase and ₩5,000,000 per trip, with the goods out of Korea within three months. The same threshold applies at Olive Young."),
    ("Is a 1+1 at Olive Young always cheaper?",
     "Only if you would have bought both. The bundle halves the unit price but doubles the quantity; for a one-week trip the single bottle at the pharmacy is often the smaller total spend."),
    ("Can a pharmacist recommend a cheaper equivalent?",
     "Yes, and it is free. Korean pharmacists routinely name the same active ingredient in a cheaper product behind the counter. They cannot substitute a prescription medicine without the prescriber, but for over-the-counter products the swap is theirs to offer."),
]


# Where the K-Shelf door lands: the Pro section that answers the page's own
# question. An empty dict value keeps the home landing (the price page).
KS_ANCHOR = {
    "korea-24-hour-pharmacy-2026.html": "taxi-card",
}

PAGES = [
    ("korea-24-hour-pharmacy-2026.html", "vb_lt_pharmacy",
     "Seoul 24-hour pharmacy: what is really open at 11pm (2026) | VoltBench",
     "Korea has no 24-hour pharmacy chain. A district-designated public late-night pharmacy (공공심야약국) runs to 01:00 by rule, and a registered convenience store sells 13 fixed medicines all night. The three doors at 11pm, the 13-item list, and the rules at the till.",
     "Seoul 24 hour pharmacy, late night pharmacy Seoul, pharmacy open at night Myeongdong, Itaewon pharmacy hours, 공공심야약국, Korea convenience store medicine 13 items, 야간 약국, Korea pharmacy hours 2026, VoltBench, K-Shelf",
     "Is there a 24-hour pharmacy in Seoul?",
     "No — and knowing what exists instead is what gets you the medicine. At 11pm in Seoul there are three doors: a district-designated public late-night pharmacy that by rule runs to 01:00, a registered convenience store that may sell 13 fixed household medicines at any hour, and the emergency department for anything that cannot wait.",
     "Written 12 December 2026 from the Enforcement Rule of the Pharmaceutical Affairs Act (공공심야약국 20:00–01:00, with a local window of at least three hours) and the Ministry of Health and Welfare notice on 안전상비의약품 (13 items, notice 2016-156, unchanged since 2016). This is a reading of those rules, not medical advice: a pharmacist decides what is safe for you, and hours change by district.",
     PHARMACY_BODY, PHARMACY_FAQ,
     "Open K-Shelf: pharmacies and hours near you",
     "Trace a leaked prescription or file",
     ["Korea pharmacy", "공공심야약국", "convenience store medicine", "Seoul"]),

    ("kakaotalk-image-compression-watermark-2026.html", "vb_lt_kakao",
     "Does KakaoTalk normal quality remove an invisible watermark? Measured (2026) | VoltBench",
     "Normal quality resizes and re-encodes a photo as a low-quality JPEG, and that is exactly where an invisible watermark is weakest. In our published run the messenger-sized 0.60x / q60 copy was the one that failed. The full table, what still survives, and how to test your own file free.",
     "KakaoTalk watermark, does KakaoTalk remove watermark, KakaoTalk normal quality compression, invisible watermark messenger, trace leaked photo, 디지털 워터마크, 카톡 사진 워터마크, image watermark test 2026, VoltBench, LeakID",
     "Does KakaoTalk's normal quality remove an invisible watermark?",
     "It can — and on our own test image, the messenger-sized copy is the one that failed. That is a more useful answer than \"it survives everything\", so here is the measured table, the row that broke, and the 60-second way to test the file you are actually about to send.",
     "Measured on the LeakID detector already published on this hub: one sealed image, ten decoy files for the null distribution, copies made at the stated transformations. Results depend on the image's size and detail; a single row is a measurement, not a promise.",
     KAKAO_BODY, KAKAO_FAQ,
     "Seal a file and test it free (3 a month)",
     "See every measured row",
     ["KakaoTalk", "invisible watermark", "JPEG compression", "leak tracing"]),

    ("korea-pharmacy-vs-olive-young-price-2026.html", "vb_lt_price",
     "Pharmacy or Olive Young: where the same Korean product is cheaper (2026) | VoltBench",
     "Both start from the manufacturer's price; Olive Young moves it with 1+1 and coupons, a pharmacy sells one bottle and can name a cheaper identical-ingredient product. Pharmacy-only PDRN creams have no second price at all. The 60-second way to compare, with 2026 shelf prices.",
     "Korea pharmacy price vs Olive Young, Olive Young cheaper, Korean pharmacy price, Olive Young 1+1, pharmacy only skincare Korea, PDRN cream price Korea, 올리브영 약국 가격, Korea tax refund 15000, VoltBench, K-Shelf",
     "Is the pharmacy or Olive Young cheaper for the same Korean product?",
     "Neither, as a rule — the lane decides. Olive Young discounts with bundles and coupons; a pharmacy sells one bottle, answers with a pharmacist, and stocks products that never reach a beauty floor. Here is how to answer it for the product in your hand in about a minute.",
     "Shelf prices read from the Korean market in December 2026 and shown here as they appear in the K-Shelf catalogue (Rejuall ₩38,000 at the pharmacy counter, Torriden ₩22,000 at Olive Young). Promotions move; the tax-refund thresholds are the published Korean rules.",
     PRICE_BODY, PRICE_FAQ,
     "Check a product's price and swap",
     "Seal a listing photo before you send it",
     ["Olive Young", "Korean pharmacy", "tax refund", "K-beauty pricing"]),
]


def render_all() -> dict[str, str]:
    out = {}
    for slug, tag, title, desc, kw, h1, lede, note, body, faq, ks, lk, about in PAGES:
        out[slug] = build(slug, tag, title, desc, kw, h1, lede, note, body, faq, ks, lk, about=about)
    return out


def main() -> int:
    check = "--check" in sys.argv
    files = render_all()
    stale = []
    for slug, html in files.items():
        path = os.path.join(ROOT, slug)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if check:
            if old != html:
                stale.append(slug)
            continue
        if old != html:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(html)
            print("wrote", slug, len(html), "bytes")
        else:
            print("unchanged", slug)
    if check:
        if stale:
            print("out of date:", ", ".join(stale))
            return 1
        print("all long-tail pages match the builder")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
