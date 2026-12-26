# Daily Shorts: Northlight Brief + Kiddie-Nursery Rhymes

Every day at **7am, 1pm and 7pm (Mauritius time)** GitHub Actions makes one Short for each channel.

## Northlight Brief (news)

Each run:

1. reads the top US trending searches (Google Trends RSS),
2. skips stories already covered in the last 10 days,
3. downloads at least **2 articles from different outlets** and refuses stories that are rumour, involve minors, sexual violence or suicide, or where the sources disagree,
4. has an LLM (Gemini free tier, or Claude) write a neutral, attributed 40–55 s script as JSON,
5. voices it with Kokoro TTS and renders a 1080x1920 Short in the Northlight aurora style (hook with banner, captions, scene cards, subscribe end card; police lights and a siren for breaking stories, snow in December),
6. delivers it for a quick human check:
   - **phone mode (default):** sends the MP4 and ready-to-paste title, description, hashtags and source links to your phone (ntfy app). You post it in the YouTube app in about a minute.
   - **api mode:** uploads straight to the channel as **Private** and pings you with the Studio link. You set it to Public.

```
trends.py → script.py (LLM) → tts.py (Kokoro) → render.py (Pillow + ffmpeg) → notify.py / upload.py
                       state/posted.json (committed back by the workflow to avoid repeats)
```

## Kiddie-Nursery Rhymes (toddlers)

No AI writing and no news: each run makes a fixed-format toddler Short from the cartoon sprite library, rotating through the day:

| Time (MUT) | Format | Example |
|---|---|---|
| 7am | Guess the Animal | shadow, 3-2-1, reveal + animal sound |
| 1pm | Let's Count | count 3–8 apples / stars / ducks... |
| 7pm | What Color? | 4 coloured balloons or hearts |

Item sets are not repeated within 14 days (`state/kids_posted.json`). Test locally with
`python -m kids.run --format count --no-upload`.

Kids delivery uses the same phone/api modes. For api mode add secret `KIDS_YT_REFRESH_TOKEN` (run `scripts/get_refresh_token.py` again and pick the Kiddie channel) and variable `KIDS_PUBLISH_MODE=api`. Optionally set a separate secret `KIDS_NTFY_TOPIC` so kids alerts go to their own topic. Kids videos are uploaded as **made for kids**.

## Setup (about 15 minutes)

1. **Create the repo**: push this folder to a new GitHub repo (private is fine; Actions minutes are free for public repos and 2,000 min/month for private. Each run takes about 4–6 min, roughly 450 min/month).
2. **LLM key**: get a free Gemini key at https://aistudio.google.com/apikey and add it as a repository secret `GEMINI_API_KEY`. (Or add `ANTHROPIC_API_KEY` instead; it is used first if present.)
3. **Phone alerts**: install the **ntfy** app (Android/iOS), subscribe to a long random topic name such as `northlight-7q2x9v4k`, and add that name as secret `NTFY_TOPIC`. Anyone who knows the name can read it, so keep it random.
4. **Test it**: Actions tab → *Northlight Brief Shorts* → *Run workflow*. The video arrives on your phone in a few minutes (it is also saved as a run artifact for 3 days).

### Optional: upload straight to YouTube (api mode)

YouTube locks every video uploaded through the API to **Private** until your Google Cloud project passes YouTube's API audit (https://support.google.com/youtube/contact/yt_api_form). Until then, use phone mode.

1. Follow the steps at the top of `scripts/get_refresh_token.py`, then run it on your computer and pick the **Northlight Brief** channel.
2. Add secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
3. Settings → Secrets and variables → Actions → **Variables** → add `PUBLISH_MODE` = `api`.

## Local test

```bash
pip install -r requirements.txt   # plus ffmpeg
mkdir models && curl -L -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx \
  && curl -L -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python -m nls.pipeline --sample samples/tennessee_chase.json --no-upload   # renders out/short_*.mp4
```

## Settings

| Name | Where | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` / `ANTHROPIC_API_KEY` | secret | – | script writing |
| `GEMINI_MODEL` / `ANTHROPIC_MODEL` | env | gemini-2.5-flash / claude-sonnet-5-5 | model choice |
| `NTFY_TOPIC` | secret | – | phone notifications |
| `PUBLISH_MODE` | variable | `phone` | `phone` or `api` |
| `TRENDS_GEO` | variable | `US` | Google Trends country |
| `TTS_VOICE`, `TTS_SPEED` | env | `af_heart`, `1.05` | narration voice |

## Keep the channel safe

- Always read the script against the source links before publishing. The LLM is told to use only source facts, but it can still make mistakes, and a wrong name in a crime story is a legal risk.
- YouTube can refuse to monetise channels that post only repetitive, fully automated videos ("inauthentic content"). Review every Short, add your own angle sometimes, and vary the formats.
- GitHub pauses scheduled workflows after 60 days without repo activity. The state commit after each run keeps it active.
