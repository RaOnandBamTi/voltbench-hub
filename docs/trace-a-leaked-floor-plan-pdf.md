# How to trace a leaked floor plan or contract PDF back to the broker who leaked it

You sent the same floor plan to five brokers and to the seller. Two weeks later the plan is on a listing board, cropped and re-compressed, with no name on it. The useful question is not "was it leaked" but **which of the six copies this is**.

A per-recipient invisible mark turns that question into a comparison: each copy carries a different mark, so the copy that resurfaced points at the person it was sealed for. Nothing in the visible image changes.

## The workable route for a PDF

1. **Start from the image, not the PDF.** A PDF is a container; the marking happens on pixels. Export the plan page to a high-resolution image first (an architecture PDF page is normally vector, so export at 2× or 300 dpi before sealing).
2. **Seal one copy per recipient.** One copy for the broker, one for the seller, one for the developer — never one shared copy for everyone, or the trace can only say "someone in this group".
3. **Keep a list of who got which copy.** The service identifies the mark; the name attached to it lives with you, not on a server (LeakID stores recipient names in your browser, not in its database).
4. **When the copy resurfaces, run it as evidence.** Save the file you found — the actual bytes, not a screenshot — and run the trace on it.

## What survives, and where the trace stops

From the published measurement runs on this hub: JPEG q20, 0.50× downscale, crops of 3–10% and 90° rotation all still identified the recipient. A copy re-compressed to 6% of its bytes still named its recipient at 99.9%, while the control seal scored 0.0%.

It stops at:

- **a photograph of the paper or the screen taken with a camera** — the camera rewrites the pixels;
- **a messenger-sized 0.60× / q60 re-encode** in our own test image;
- **a copy printed and re-scanned**, or heavily edited (large painted areas over the plan).

State that limit to whoever needs the result. A technical comparison record is not legal proof of who leaked what, and a claim that it is will not survive a lawyer on the other side.

## What it costs to try

Three traces a month are free, in the browser, with no account, and the original file is never uploaded — sealing happens on your device. Pro is $9.99/month for the pre-launch seats.

Live pages: [the client-file case, measured](https://raonandbamti.github.io/voltbench-hub/leakid-b2b-document-tracing-2026.html) · [does KakaoTalk normal quality erase the mark](https://raonandbamti.github.io/voltbench-hub/kakaotalk-image-compression-watermark-2026.html) · [LeakID](https://leakid-zero-knowledge-api.onrender.com/?src=gh_docs_floorplan)
