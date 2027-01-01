---
name: meeting-to-changes
description: Turns a product meeting into work people can review. Transcribes the recordings offline (Kikuyu, Swahili and English), reads photos of handwritten notes, checks each request against the live app or website, writes a feature list with decisions and open questions, and builds a before and after PDF where every change sits beside a crop of the handwritten line that asked for it. Use it when someone has meeting audio, photographed or handwritten notes, or a list of agreed changes and wants a transcript, a feature list, a before/planned/after document, or page screenshots matched to notes, even if they only say "transcribe our meeting", "what did we agree to change" or "show how the pages look now and after". Also use it to add "after" photos once a change is built.
---

# Meeting to changes

The result is four things, in this order. Do only the ones the user needs.

1. A transcript of each recording.
2. The handwritten notes, typed out.
3. `FEATURES.md`: what to change, what was decided, what is still open.
4. `before-after.html` and `before-after.pdf`: each page before, planned and after, with the note that asked for it.

Keep everything in the meeting's own folder:

```
2027-01-05-meeting/
  audio/  notes/  transcripts/  FEATURES.md
  before-after/  changes.json  crops.json  images/
```

## Rules that matter most

- **Stay local.** Recordings, notes, transcripts and the document stay on this computer. Do not publish or upload any of them unless the user asks for that.
- **Split private matters out.** Salaries, staff issues and contracts go in a separate file, never in the feature list or the PDF.
- **Never print a whole transcript in the chat.** Read it from the file.
- **Every claim about "today" comes from looking at the live product.** People describe their product from memory, and so do notes.
- **Say what is a drawing.** Planned pictures are drawings with example numbers. Only a photo of a real page goes under After.

## 1. Transcribe

```bash
scripts/transcribe/setup.sh                                # once, about 4 GB
scripts/transcribe/run.sh "audio/Meeting 1.m4a" transcripts
```

Run long recordings in the background. If it stops, the same command continues. Run one recording at a time: two at once can fill the memory.

Each time block has two lines: `KS` (a Kikuyu and Swahili model) and `EN` (Whisper, for English and Swahili). Read the line that makes sense for that moment. `(?)` means the model was unsure. For other languages, use only the `EN` model and say so.

Machine transcripts get numbers and names wrong. Before you write down a price, a date or a name, compare both lines and the notes. If they disagree, ask.

## 2. Read the notes

- Turn HEIC photos into JPG, upright, before reading them.
- Type the notes out in their own words, with the photo name beside each part. Mark unclear words with `(?)`.
- Arrows and words squeezed between lines usually belong to the line they point at.

## 3. Write the feature list

For each request: what was asked, where (note photo, or recording and time), what the product does today, and the change needed in each product (server, website, app).

Then look for what was already decided before you ask anything. Search the transcripts for the topic first. Asking again about a decision the meeting already made wastes the user's time. Ask only what is left, a few questions at a time, and write the answers in a Decided table at the top.

Ask which product comes first. If the changes are about the app, the photos must be from the app, not the website.

## 4. Photograph the pages today

Read `references/photos.md` first. It covers Android phones, emulators, iPhones and websites, and the mistakes that give wrong photos.

Save up to three photos for each page as `images/before_<page>_1.jpg`, `_2`, `_3`, about 560 pixels wide.

## 5. Crop the notes

Write `crops.json` with one box for each line, then:

```bash
python3 scripts/crop_notes.py crops.json notes before-after/images
```

Open `crops-check.jpg` and read every crop. Each one must show the whole line, and it must be the line that asked for that change. A crop can contain private text from the next line, so cut close.

## 6. Draw the plan

Make one small HTML page for each planned screen, in the product's own colours, font and top bar, 412 pixels wide. Photograph it with headless Chrome and save it as `images/planned_<page>.jpg`. Use real photos from the live page where you can. Use plain example names where you can't.

## 7. Build the document

Copy `example/changes.json` and change it. One entry for each page, one change for each note crop. Then:

```bash
python3 scripts/build.py before-after
```

Fix every `CHECK:` line it prints. Then turn the PDF into pictures (`pdftoppm -r 60 -png`) and look at all the pages. Write short, plain sentences: "No call button", not a paragraph.

`example/make_images.py` draws stand-in pictures, so you can try the builder first.

## 8. After a change is built

1. Photograph the real page and save it as `images/after_<page>.jpg`.
2. Set `"built": true` on the changes that the photo really shows. Leave the others.
3. Run `build.py` again.

## Hand it over

Say where the files are, the three or four most useful things you found, what is missing (for example a page that needs a sign-in), and the one decision you need next. Do not start building the changes until the user says so.
