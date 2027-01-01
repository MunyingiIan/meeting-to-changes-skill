# Meeting to changes

A skill for Claude Code. It turns a product meeting into work people can review:

1. Transcribes the recordings offline, in Kikuyu, Swahili and English.
2. Types out photos of handwritten notes.
3. Writes a feature list with decisions and open questions.
4. Builds a PDF with each page before, planned and after. Every change sits beside a crop of the handwritten line that asked for it.

Nothing is uploaded. Recordings and notes stay on your computer.

## Install

```bash
git clone git@github.com:MunyingiIan/meeting-to-changes-skill.git
ln -s "$PWD/meeting-to-changes-skill/skills/meeting-to-changes" ~/.claude/skills/meeting-to-changes
```

Then ask Claude: "Transcribe our meeting and make the before and after document."

## What it needs

- Python 3.10 or newer with Pillow (`pip install pillow`)
- Chrome, Edge or Chromium, to make the PDF
- For transcripts: `ffmpeg`, about 4 GB for the two speech models, and `scripts/transcribe/setup.sh` run once. Tested on a Mac with Apple silicon.
- For Android photos: `adb`

## Try it

```bash
cd skills/meeting-to-changes
mkdir /tmp/demo && cp example/changes.json /tmp/demo
python3 example/make_images.py /tmp/demo
python3 scripts/build.py /tmp/demo
```

The example is made up. Never commit real recordings, notes or transcripts here.

## Speech models

- [AfriVoices w2v-bert](https://huggingface.co/leophill/w2v-bert-2.0-afrivoices-ea-6l-asr) for Kikuyu and Swahili
- [Whisper large v3 turbo](https://huggingface.co/openai/whisper-large-v3-turbo) for English and Swahili

They download from Hugging Face and have their own licences.
