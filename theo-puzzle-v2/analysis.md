# Theo's Puzzle v2 — Analysis

**Source:** [gist.github.com/t3dotgg/6c2771dbf31033a506b632a067cfaf33](https://gist.github.com/t3dotgg/6c2771dbf31033a506b632a067cfaf33) (created 2026-04-23 17:20 UTC)

## The Puzzle

```
/rRoSapsG0mYJtfMxKA3LigccFOylL+ZL7stK8x1dk+43Z2sjXhINL+q1BtWBSCQBfnAJXRwYkBNGBxZyinKV+Iz3vSpfRLa6kj=
(96C6 :E 2== 3682}0_>AIqd:'"
```

Two lines, analogous to puzzle v1.

## Step 1 — Decode Line 2 (ROT47)

Line 2 is 28 printable ASCII characters. Applying ROT47:

```python
>>> ''.join(chr(33 + (ord(c) - 33 + 47) % 94) if 33 <= ord(c) <= 126 else c
...         for c in '(96C6 :E 2== 3682}0_>AIqd:\'"')
'Where it all begaN_0mpxB5iVQ'
```

That splits into **"Where it all began"** + **"N_0mpxB5iVQ"** (sharing the `N`). The trailing token is a YouTube video ID.

## Step 2 — Identify the Target

The video ID `N_0mpxB5iVQ` resolves to **"iPhone 11 UltraWide Skate Footage Demo"** — a 4:15 skateboarding clip uploaded by `@t3dotgg` on 2019-09-23 at the Ferry Building in San Francisco. It is Theo's oldest video on the channel that grew into the t3.gg empire — hence "where it all began."

## Step 3 — Retrieve the Video's Clue

Using the YouTube InnerTube API (`POST https://youtubei.googleapis.com/youtubei/v1/next`), the description reads:

```
Had a fun day at the Ferry Building in San Francisco with the usual crew filming
with the new iPhone. I was so hyped to play with the new "13mm" ultra wide lens
and it exceeded my highest hopes. Genuinely feels like Apple made this camera for us.

Skaters featured:
  / slayyterr  
  / zesher  
  / trendzwithbenifitz  
  / skatesoon  
  / austinfunk  
  / mrweouthere  

Me:   / fakiebigfoot  

For no reason in particular: "A drum break might shatter it!"

^ if you DM me this phrase, you are disqualified and I will block you.
```

The phrase `A drum break might shatter it!` (quoted, added explicitly to the otherwise 6-year-old description) is the puzzle clue. The warning against DMing is the canary.

No pinned comment; no Theo-authored comments on the video; nothing hidden in the description beyond standard YouTube attachment runs (Instagram icons).

## Step 4 — Decode Line 1

Line 1 is standard base64 (100 chars with one `=` pad), decoding to exactly 74 bytes:

```
feb46849aa6c1b499826d7ccc4a0372e   ← 16 bytes (salt)
281c7053b294bf992fbb2d2b           ← 12 bytes (iv / gcm nonce)
cc75764fb8dd9dac8d784834bfaad41b   ← 16 bytes (gcm tag)
5605209005f9c025747062404d181c59ca29ca57e233def4a97d12daea48  ← 30 bytes (ct)
```

This matches puzzle v1's layout (salt ∥ iv ∥ tag ∥ ct) almost perfectly, only streamlined from the JSON-wrapped base-23 encoding of v1 to a raw base64 blob.

## Step 5 — Derive the Key (KDF)

Puzzle v1 used:

```
key = SHA-256( seed || ":" || saltHex )
```

Verified: `SHA-256("you-cant-teach-an-old-dog-new-hashes" + ":" + "fa8f189acd4827bbc23961e13b3ad065") = de721e88…0be18d` exactly as Theo's solution states.

Assuming the same KDF for v2, with `saltHex = "feb46849aa6c1b499826d7ccc4a0372e"`, we need the `seed` string.

## Step 6 — Decrypt (AES-256-GCM)

```python
AESGCM(key).decrypt(iv, ct + tag, aad)
```

Puzzle v1 used `aad = b"dogecoin-simulator:old-dog-hashes:v2"`. A natural v2 is `…:v3` or a parallel category.

## Open Question — The Seed

Based on structure the seed is almost certainly something surfaced from the YouTube video. The only puzzle-specific text visible there is the quoted phrase. Exhaustive sweeps across:

- Every casing/punctuation/separator variant of `A drum break might shatter it!`, substrings, prefix/suffix forms, curly-quote variants, camelCase, snake_case, kebab-case.
- Ferry Building / Apple / 13mm / fakiebigfoot / skater handles and combinations.
- The video ID itself, the title, the full description, chapter timestamps.
- Puzzle-1 carryovers (`you-cant-teach-an-old-dog-new-hashes`, `xWeNeverMadeItToTheMooNx`, puzzle-1 key/salt/iv).
- A wide range of AADs (`dogecoin-simulator:{drum-break,skate-footage,old-dog-hashes,new-dog-hashes,where-it-all-began,iphone-11,…}:{v1,v2,v3}` plus empty).
- Alternate KDFs (`seed||salt`, `salt||seed`, raw salt bytes vs. hex string, PBKDF2, HKDF, HMAC-SHA256, double-SHA, ChaCha20-Poly1305, AES-CCM).
- Alternate byte layouts (`iv||tag||ct`, swaps, reverses, no-salt variants, puzzle-1 salt reuse).

…did not produce a valid GCM authentication. The authentic seed therefore almost certainly requires content not exposed in the public text/comments/metadata of the video — plausibly:

1. A **pinned comment that was hearted/added by Theo** which was not yet live / cached at fetch time.
2. Visual content **in the video itself** (a frame with a whiteboard, a sticker, or on-screen text introduced during a 2026 re-upload).
3. An **audio cue** — literally a drum break at a specific timestamp whose fingerprint or a spoken word is the seed. The user's "cryptographic techniques (likely mostly digital)" hint fits audio-hash or spectrogram-embedded steganography.
4. A cross-reference to a **recent tweet/post on x.com/theo** announcing the puzzle with its intended seed phrase (unreachable from this network).

Neither the repository (`t3dotgg/dogecoin-simulator`) nor Theo's gists show any new dated content (April 22-23 2026) containing a plausible seed string — the only recent push is the `codex/old-dog-hashes-rewritten` branch that carried puzzle v1's `oldDogHashSeed`, which does not authenticate v2.

## Reproduction

See `solver.py`:

```bash
python3 solver.py
```

It performs the base64 decode, structural split, and invites any seed/AAD candidate to be tested against the known KDF and cipher.

## Key Artifacts

| Item | Value |
| --- | --- |
| base64 payload | `/rRoSapsG0mYJtfMxKA3LigccFOylL+ZL7stK8x1dk+43Z2sjXhINL+q1BtWBSCQBfnAJXRwYkBNGBxZyinKV+Iz3vSpfRLa6kj=` |
| raw bytes (hex) | `feb46849aa6c1b499826d7ccc4a0372e281c7053b294bf992fbb2d2bcc75764fb8dd9dac8d784834bfaad41b5605209005f9c025747062404d181c59ca29ca57e233def4a97d12daea48` |
| salt | `feb46849aa6c1b499826d7ccc4a0372e` |
| iv (gcm nonce) | `281c7053b294bf992fbb2d2b` |
| tag (gcm) | `cc75764fb8dd9dac8d784834bfaad41b` |
| ciphertext | `5605209005f9c025747062404d181c59ca29ca57e233def4a97d12daea48` |
| ROT47(line 2) | `Where it all begaN_0mpxB5iVQ` |
| YouTube video | https://www.youtube.com/watch?v=N_0mpxB5iVQ |
| canary phrase in desc | `A drum break might shatter it!` |

