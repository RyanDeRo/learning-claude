# BJJ For The Planet — Journal

## 2026-07-25 — Website rebuild (off WordPress)

**What was built:** A complete replacement for bjjfortheplanet.com, built as a single self-contained `website/index.html` (no framework, no build step — matches the static-site pattern used across the other Local Website Build client sites so Ryan can maintain it himself). One scrolling homepage with anchor nav: Mission, Retreats, CharitySpar, Partners, About, Donate, Get Involved.

**Research done before building:**
- Pulled the full text/structure of the live WordPress site (all pages: home, retreats, about, partners & donors, donate, contact, registration, gallery) via WebFetch, plus the raw HTML to find actual image/PayPal/Instagram links.
- Verified the real partner orgs: Guardian (guardiangym.org — 501(c)(3), free BJJ scholarships, Peru academy in Máncora that hosted the inaugural retreat), CharitySpar (sister app), and Elite Sports (elitesports.com — confirmed with Ryan this is the actual gi donor, not the separate/unrelated elitegi.com which is currently a suspended hosting account).
- Discovered the live site's photography is entirely generic Unsplash/Pixabay stock (traced via filenames) and the 3 "testimonials" use stock headshots — none of it real. Flagged this to Ryan rather than silently carrying it over.

**Key decisions (made with Ryan):**
- **Imagery:** Cut the stock photos entirely (leftover from a prior WordPress consultant, not intentional). Ryan confirmed the AI-generated panda/monkey-in-gis illustration *is* the visual direction he wants, and he'll supply more in that style later. Built the hero around that illustration; left the About section with a clearly-labeled "Founder photo coming soon" placeholder rather than inventing a fake one.
- **Testimonials:** Cut — confirmed not real.
- **Site structure:** One scrolling page instead of the old 9-page WordPress structure, per Ryan's call (simpler to maintain).
- **Elite Gi identity:** Confirmed as Elite Sports (elitesports.com), the same brand already linked on the old Partners & Donors page.

**Content carried over (verified real, not invented):** mission statement, founder story (Ryan DeRobertis, trains at NorthStarMMA under Jackson Galka), the Máncora Peru retreat details (March 2026, partnered with Guardian), the CharitySpar concept ("loser pays the winner's charity"), real contact info (email, phone, Instagram, Roxborough PA address), and the live PayPal donation link.

**Technical notes:**
- Registration/contact combined into one Netlify Forms submission (`data-netlify="true"`) instead of the old site's two separate forms — no backend needed, deploys the same way as the other agency client sites.
- Used `NGO` schema.org JSON-LD type (validated) instead of a local-business type.
- Caught and fixed a real bug during QA: setting `width`/`height` HTML attributes on the hero `<img>` without a matching CSS `height` rule caused the browser to apply the raw `height="1536"` as literal pixels, blowing up the hero section. Fixed by adding `height: auto` in CSS. Also caught an inline `style="display:flex"` on the mobile nav that silently defeated the mobile media query — moved that rule into the stylesheet instead of inline.
- QA'd both desktop and mobile (390px) layouts via Chrome automation, including partner cards, the form, and the sticky mobile donate bar.

**Still missing / follow-up:**
- Real photos: Peru retreat, gi donation moment, Ryan's own training, more panda/monkey-style illustrations for other sections.
- A founder headshot or illustrated portrait for the About section.
- Decision on hosting/deploy target for this specific site (Netlify, same as the agency's client sites?) and DNS cutover plan for bjjfortheplanet.com — not yet done, this session only produced the local file.
- CharitySpar migration off Replit (separate workstream, tracked in `Charity Spar/`) is still open.

## 2026-07-26 — Shift focus off donations, add sweep-in hero effect

**Why:** Ryan felt the site over-indexed on asking for money. He wants the primary ask to be following Instagram or getting in touch, with donating still available but no longer the loudest thing on the page. He also asked for more dramatic effects/imagery, pointing at the pinned scroll-sweep hero on the Jazzmine Cox biophilic-design site (`Local Website Build/biophillicdesign-jazzmine-cox-consulting/`) as the reference, and said to use the BJJFTP logo as the swept-in image for now (real retreat photos aren't ready yet).

**Donation de-emphasis:**
- Header CTA, hero primary CTA, and the mobile sticky bar all changed from "Donate" to "Follow @bjjfortheplanet" (Instagram).
- The old `.donate-panel` (moss background, big PayPal button, its own section) is gone. Donating is now a single quiet line — `.support-line` — folded into the bottom of Get Involved, still linking the same PayPal URL, `id="donate"` preserved so the footer's existing Donate link still resolves.
- Get Involved got promoted instead: a new `.follow-card` (same "info card, ember spine" visual language as `.retreat-card`) puts the Instagram handle front and center, above the existing email/phone contact list and form.

**Dramatic sweep-in hero:**
- Replaced the old two-column hero (headline+CTAs beside a static patch-framed illustration) with a pinned, scroll-driven intro: the BJJFTP badge logo starts small and grows to full size while the headline's letter-spacing tightens, using GSAP + ScrollTrigger — same technique as the Jazzmine Cox site. Copied `gsap.min.js`/`ScrollTrigger.min.js` into `website/js/vendor/` (no CDN dependency, matches how the reference project ships them).
- The logo file has a plain light-gray square backdrop around the circular badge (not transparent), so it's masked to a circle via CSS (`.badge-mask { border-radius: 50%; overflow: hidden; }`) rather than floating as an awkward square on the dark hero — no image edit needed.
- Base CSS is the finished look (scale 1, letter-spacing .02em); GSAP only pulls away from that as a scroll-start point, so if the animation is ever blocked or `prefers-reduced-motion` is set, the hero just renders still instead of stuck mid-effect.
- The panda/monkey illustration that used to live in the hero moved to the Retreats section (which previously had zero imagery), labeled "Illustration" to keep the site's existing honesty pattern about what's a real photo vs. not.

**QA:** Verified in Chrome — pin/scale/letter-spacing animation triggers correctly on scroll, no console errors, Get Involved/support-line render as intended, footer/header anchors still resolve. Wasn't able to get a live mobile-viewport screenshot this session (the browser automation's resize tool didn't actually change the tab's viewport, confirmed via `window.innerWidth`), but the responsive rules reuse the site's existing tested breakpoints (860px, 640px) with no structural changes to how they apply — worth a manual mobile check next time the site's opened on a phone.

**Still open:** same follow-up list as above, plus mobile visual QA on this hero change specifically, and eventually swapping the logo sweep for a real retreat photo once one exists.

## 2026-10-28 — DNS cutover: bjjfortheplanet.com → Netlify

**What was done:** Pointed the live domain at the Netlify-hosted static site (`bjjfortheplanet.netlify.app`) by switching nameservers to Netlify DNS (`dns1–4.p05.nsone.net`) in the Whostpress client area. Confirmed via whois/dig the same night: registry shows Netlify nameservers, A records resolve to Netlify, and Netlify serves the new site for the domain.

**Findings before the switch:**
- Old setup: WordPress on Whostpress shared hosting ($72/yr, renews 2026-12-26), DNS on the host's `supercp.com` nameservers, domain registered through Whostpress (eNom reseller).
- Domain email: only cPanel's default `bjjforth@` account (3 KB, 0 sends) — unused, so no MX records were carried over. Site uses the Gmail address.
- Took a full hosting backup before the switch (Ryan downloaded it).

**Decisions:**
- Netlify DNS (nameserver change) over just repointing A records at the old host — so DNS doesn't depend on the hosting account being cancelled. Tradeoff: any records still needed must be recreated in Netlify (none were).
- No redirects for old WordPress URLs (/about-us, /donate, old blog posts) — Ryan confirmed nobody uses them; old blog posts dropped.

**Next steps:**
- Transfer domain registration (can start now — no need to wait for mid-Nov) from Whostpress to Porkbun (~$11/yr). Domain renews at Whostpress for $15 on 2026-12-11 — transfer before then.
- ~~Before 2026-12-26: cancel Whostpress "Shared Hosting – Starter"~~ — 2026-10-28: no self-serve cancel button, so Ryan opened a support ticket requesting cancellation at end of billing period (domain explicitly excluded). Follow up: confirm Whostpress replied and the service shows as cancelling.
- Netlify HTTPS: Let's Encrypt cert for bjjfortheplanet.com confirmed issued same night (valid to 2027-01-27, auto-renews). Net cost goes from ~$87/yr ($72 hosting + $15 domain) to ~$11/yr.

## 2026-11-02 — Status check: stopping WordPress/Whostpress payments

**Findings:**
- Site is live on Netlify (HTTPS 200, served by Netlify Edge); nameservers are still Netlify's. DNS cutover is done.
- Whostpress cancellation ticket YCS-280179 (opened 2026-10-28) has only the automatic "ticket opened" email. No person has replied in 5 days, so nothing is confirmed cancelled yet.
- Domain is still at eNom/Whostpress, locked (`clientTransferProhibited`). The Porkbun transfer hasn't started. Registry expiry is 2026-12-26 (earlier note said 12-11; that may be when Whostpress sends the renewal invoice).
- Searched Gmail for other recurring charges tied to the site: only Whostpress (hosting + domain renewal). No paid WordPress plugins or themes to cancel.

**Plan (order matters):** transfer the domain first, while the Whostpress login still works (you need it to get the unlock/auth code). Then confirm the hosting is cancelled, turn off auto-renew, and remove the saved card.

**Later 2026-11-02, domain transfer started:**
- Registrar lock disabled at Whostpress. Requested the EPP code (it's emailed to the registrant address). Ryan paid Porkbun for the transfer. Registry shows `pendingTransfer`. Nameservers are still Netlify's and the site returns 200.
- Found two **add-ons** we didn't know about, both renewing 2026-12-26 along with the hosting: RapidSSL certificate ($17.95/yr) and CodeGuard 1GB Lite backups ($7.50/yr). Neither is needed: Netlify provides free SSL, and CodeGuard backs up the old WordPress site, which we already have a full backup of. The real Whostpress total was about $112/yr ($72 + $17.95 + $7.50 + $15 domain), not $87.
- Hosting still shows ACTIVE (not "cancelling"). Ticket YCS-280179 hasn't had a human reply. The cancellation request needs to name the add-ons too.
- Follow-up posted on ticket YCS-280179 (2026-11-02) asking to cancel hosting + RapidSSL + CodeGuard at end of term and to leave the domain transfer alone.
- Next: (1) watch for Whostpress confirmation; (2) after Porkbun shows the transfer complete, check NS/site, then remove the saved card from Whostpress.

**Later 2026-11-02, domain transfer COMPLETE:**
- Ryan approved the transfer email, and it finished the same night. Registry now shows registrar **Porkbun LLC**, with lock + delete-protection on. Expiry moved to **2026-12-26 → 2027-12-26** (the $11.81 transfer added a year). Nameservers are still Netlify's, and the site returns 200.
- Remaining: (1) Whostpress confirms the hosting + RapidSSL + CodeGuard cancellation (ticket YCS-280179); (2) check that the Whostpress domain listing no longer shows the $15 Dec 11 renewal; (3) remove the saved card from Whostpress. If there's still no reply by ~Dec 1, remove the card anyway.
- Porkbun account: check that auto-renew is on so the domain doesn't lapse in Dec 2027.

**Later 2026-11-02, Whostpress card removed:**
- Ryan deleted the saved card. Checked: Payment Methods shows none, 0 unpaid invoices, and the account doesn't allow stored credit, so Whostpress has nothing it can charge.
- Their dashboard still lists hosting/RapidSSL/CodeGuard as renewing 12-26 and the domain as Active/auto-renew 12-11. That listing is out of date (the domain is at Porkbun now), and their staff still haven't replied on the ticket (status "Customer-Reply"). Without a card, any renewal invoice just sits unpaid and the service lapses, which is what we want.
- Expect: an unpaid-invoice email around 11-27 (domain) and 12-12 (hosting), then overdue/suspension notices. Ignore them, or reply on the ticket pointing to the cancellation request. Workstream #1 is effectively closed.
- Porkbun auto-renew confirmed ON (Ryan, 2026-11-02). Nothing left to do for the WordPress migration.

## 2026-11-04 — Point Break BJJ x MDNC flyer (first render, awaiting review)

**What:** A4 CharitySpar flyer for Point Break BJJ (Mullumbimby, NSW) featuring its chosen charity, the Mullumbimby & District Neighbourhood Centre (MDNC). Files: `Flyers/Point Break BJJ/pointbreak-mdnc-flyer.html` and `.pdf`.

**Decisions:**
- Community Noticeboard layout, headline "Roll to support the neighbourhood" (Australian spelling, matching MDNC's name).
- No combat language, choking art or jokes, including the existing dragon and alien art. MDNC supports people affected by domestic and family violence, and Point Break describes its coaching as trauma-informed.
- Both partners choose MDNC, so "whoever wins, the neighbourhood wins" stays true to the loser-pays mechanic.
- One QR code (charityspar.com). Instagram and website are text in a promo strip, so nothing competes with the main action.
- A4 rather than US Letter for Australian printing. White page so it prints on an office printer.
- Tried a small 1800RESPECT support line; Ryan removed it.

**QR problem found:** `qr-code-charityspar.png` encodes `https://www.charityspar.com`, and the `www` address doesn't resolve (only `charityspar.com` does). This flyer uses a new code, `Flyers/Point Break BJJ/qr-charityspar-pointbreak.png`, pointing to `https://charityspar.com`. The shared PNG is untouched. The alien, dragon and combo flyer PDFs all decode to the same dead `www` address. Ryan recalls an earlier fix using a generated QR code. No other CharitySpar QR turned up in this repo, so printed copies may differ from these files: scan one to confirm.

**Checked:** one A4 page; new QR decodes to `https://charityspar.com` from a 300 dpi greyscale render of the PDF and that URL returns 200.

**Not yet checked:** the in-app flow for choosing MDNC and paying (Ryan confirmed it works; the public page didn't expose it). No phone scan from a printed copy yet.

**Later 2026-11-04:** Ryan approved the overall design and supplied MDNC's logo (`mdnc-logo-h90.png`), which replaced the text wordmark. It's only 367x90 px, about 134 ppi at print size, so it's slightly soft up close; ask MDNC for a higher-resolution file.

Subhead rewritten from MDNC's own service description, supplied by Ryan. `pointbreak-mdnc-flyer.html` is the master copy; the PDF is exported from it with headless Chrome.

**Next:** confirm whether the earlier flyers' `www` QR is a real problem (scan a printed copy); print a test copy and scan it; send the final proof to Point Break and MDNC before printing.
- 2026-12-12: Video content for BJJFTP is now made in `Video Studio/` (its own private repo). Brand kit: `Video Studio/brands/bjj-for-the-planet/brand-kit.md`. See `Video Studio/journal.md`.
