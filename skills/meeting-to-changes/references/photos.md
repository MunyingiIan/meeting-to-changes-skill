# Photographing the pages

Photograph the product people really use, in the version that is live. Write the version in the caption.

## Android (best: you can tap and scroll)

`scripts/android.sh` opens links, taps, scrolls and takes photos through adb.

```bash
export APP=com.example.app OUT=shots
scripts/android.sh clean link https://example.com/shop/5 wait 6 shot shop1 up wait 2 shot shop2 ui
```

- An emulator is the best start for signed-out pages. It leaves everyone's phone alone.
- `ui` prints the words on the screen with their positions. Read it before each tap. A tap on a guessed place can open, buy or delete something.
- `clean` hides notification icons and sets the clock to 9:00. Run `unclean` at the end. Do not use `clean` on a person's own phone: crop the top bar off instead.
- If the app closes at once on an emulator, read `adb logcat -d -b crash`. Old Google services on the system image are a common cause.

## Pages that need a sign-in

Never ask for a password in the chat. Ask the user to connect a phone that is already signed in, or to sign in themselves in the emulator window.

On someone's own phone:

- Look at the screen before you touch anything. They may be in the middle of something.
- Check whose account it is, and tell the user.
- Only open pages, scroll and photograph. Open a menu to see it, then go back. Never edit, delete, post, send or pay.
- Leave the phone on the app's start page.
- Crop off the top bar, and keep private chats, phone numbers and names out of the photos.

## iPhone

`xcrun devicectl device capture screenshot --device <id> --destination x.png` takes a photo, but it can't tap. Ask the user to open each page, or use Android.

## Websites

Headless Chrome at phone size:

```bash
chrome --headless --hide-scrollbars --force-device-scale-factor=2 --window-size=412,2600 \
  --virtual-time-budget=9000 --screenshot=page.png https://example.com/page
```

## Mistakes that give a wrong "before"

- **Old text in a search box.** Close the app between searches, and photograph the typed words too.
- **The app opens on the last page used.** Go to the start page first.
- **A search that only looks right.** To test "cleaners in Kilimani", also search "cleaners in Mombasa". If both lists are the same, the place is ignored.
- **The website and the app differ.** Test both before writing that something is missing.
- **A button hidden under three dots.** Open the menu, and check the code if you have it, before you write "no share button".
- **Old version.** Check the version on the phone. Label the photo with it.
