# Script template

Copy this into the project and fill it in. One table per cut.

## Structure

- About **25%** problem and concept, **65%** product, **10%** close.
- Open with the problem in one or two sentences, then what the product does, then show it.
- In the product part: say what's about to happen, do it, name the result.
- Slides have at most four bullets.
- End card: the name, one differentiator, where to find it.
- About 140 spoken words a minute.

## Full demo (target 2:45, about 400 words)

| Scene ID | Time | On screen | Said | Real or simulated? |
|---|---|---|---|---|
| `reveal` | 0:00–0:10 | Logo and one-line description | "<Product> helps <who> do <what>." | n/a |
| `problem` | 0:10–0:35 | B-roll or a simple diagram | "Today, <who> have to <pain>. It costs them <consequence>." | Source: |
| `concept` | 0:35–0:45 | How it works, three or four steps | "<Product> does it differently: …" | n/a |
| `product` | 0:45–1:30 | The app: the main task, step by step | "Here I'm going to <action>. … And there's <result>." | Real / simulated: |
| `proof` | 1:30–2:05 | Real output, logs or records | "This is from a real run: …" | Evidence link: |
| `finish` | 2:05–2:30 | The end state the user cares about | "So <who> now <outcome>." | Real / simulated: |
| `end` | 2:30–2:45 | End card | "<Product>. <Differentiator>." | n/a |

The last column is for you, not the video. A scene with an empty cell isn't ready.

## Teaser (target 35 s, about 75 words)

Don't write it separately. Pick scenes from the full cut, for example `reveal`, `problem`, `product`, `end`, and check that their narration still makes sense back to back. Long scenes don't fit: split `product` into several short scenes if the teaser needs only part of it.

## Narration file (generated route)

The same script as JSON, for `narrate.py`:

```json
{
  "voice": "af_heart",
  "pronounce": { "Acme.io": "Acme dot I O" },
  "scenes": [
    { "id": "reveal", "say": "Acme helps small teams ship their invoices on time." },
    { "id": "problem", "say": "Today, most of them chase payments by hand.", "pad": 0.8 }
  ]
}
```

`pronounce` changes only what the voice says, never what's on screen.

## Honesty checklist

- [ ] Anything simulated, mocked, sandboxed or test-network-only is **said aloud**, not only shown in small print.
- [ ] Illustrative numbers are labelled on screen ("Illustrative", "Demo").
- [ ] Every figure presented as real comes from a real run, and the viewer has a way to check it.
- [ ] No claim you can't back up. Look hard at "instant", "open source", "secure", "production-ready", "used by".
- [ ] No feature shown or described that doesn't exist yet, unless it's called out as planned.
- [ ] Terminal output and app screens are real.
- [ ] No real user data, keys, tokens or private addresses visible on any frame.
- [ ] You have the right to use every clip, track, logo and font.
