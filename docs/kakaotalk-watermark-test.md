# Does KakaoTalk "normal quality" remove an invisible watermark?

**It can.** Normal quality does two things to a photo before it is sent: it shrinks the long edge and re-encodes the pixels as a low-quality JPEG. An invisible watermark lives in exactly those pixels, so the honest answer is that the mark has a measured edge — and KakaoTalk's normal setting sits near it.

## The measured result, row by row

One sealed image, one recipient per copy, ten decoy files run through the same detector to build the null distribution. "Named" means the copy matched the recipient it was sealed for, far outside that null.

| What was done to the sealed copy | Identified? |
|---|---|
| PNG, untouched | ✅ Named |
| JPEG q85 / q65 / q35 / q20 | ✅ Named |
| 0.75× downscale + JPEG q65 | ✅ Named |
| 0.50× downscale + JPEG q65 | ✅ Named |
| 3% / 5% / 10% crop + JPEG q65 | ✅ Named |
| 90° rotation + JPEG q65 | ✅ Named (11 s) |
| **0.60× downscale + JPEG q60 — messenger-sized** | ❌ **Not identified** (r 0.0869, z 1.61) |
| 0.40× downscale + JPEG q65 | ❌ Not identified |
| Photo of the screen or of a print, taken with a camera | ❌ Not identified |

The row that matters for KakaoTalk is the sixth: at the size and quality a messenger produces, our own test image lost the mark. At 0.75× and 0.50× it survived. **The outcome depends on the image** — its size, its detail — which is why the answer is "test your file", not "trust the feature".

## What to do instead

- **Send as a file** (파일 전송) rather than through the photo lane: the original bytes pass through untouched and the original survives by definition.
- **Test the file you are actually about to send.** Seal it, send it to yourself through the same app, then run the received copy. Three traces a month are free and need no account; the original is never uploaded, because sealing happens in the browser.
- **Remember what a camera does.** A screenshot keeps the pixels; a photograph of the screen with another phone rewrites them and breaks the mark.

## Why this matters for a leaked listing photo or floor plan

The realistic leak is not a thief republishing your original. It is a broker or client forwarding the copy you sent them, one tap, at whatever quality their phone chose. The useful question is therefore "which of the people I sent it to does this copy belong to" — and a copy that arrived at 0.6× and q60 is exactly the case where you should look twice before concluding anything.

Live pages: [the measured table with the failing row](https://raonandbamti.github.io/voltbench-hub/kakaotalk-image-compression-watermark-2026.html) · [what an invisible watermark survives](https://raonandbamti.github.io/voltbench-hub/leakid-watermark-2026.html) · [LeakID, 3 free traces a month](https://leakid-zero-knowledge-api.onrender.com/?src=gh_docs_kakao)
