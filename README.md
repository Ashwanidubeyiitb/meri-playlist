# Meri Playlist

A Spotify-style player for your own songs, poems and videos. It is one `index.html` page with no build step, so GitHub Pages can host it for free.

## What's in the folder

```
index.html        the player (don't need to edit)
sw.js             makes it work offline (don't need to edit)
manifest.webmanifest, icons/   the Home-screen app icon and name
tracks.json       your playlist: titles, files, lyrics, meanings
media/            your audio files
video/            your videos
lyrics/           .lrc lyric files (timed) or .txt (untimed)
covers/           optional cover pictures (jpg/png/webp)
```

## Make it hers

At the top of `tracks.json`, fill in `dedication`. Her name shows as "For <name> ♥" on a pink card, with your note under it.

```json
"dedication": { "to": "Her name", "note": "A line from you." },
```

## On her phone, like an app

Open the GitHub Pages link on her phone once.

- **Android (Chrome):** tap **Add to Home screen** on the pink card, then **Install**. A heart icon appears on the Home screen and opens the player full screen, with no browser bar.
- **iPhone (Safari):** tap **Add to Home screen** on the card to see the steps: Share button → *Add to Home Screen* → *Add*.
- Tap **Save songs offline** once on Wi-Fi. After that every song, its lyrics and the player itself work with no internet. Do it again after you add new songs.
- While a song plays, the play/pause/skip controls also sit in the notification shade and on the lock screen, so she doesn't have to open the app to skip or pause.

## Adding a song

Add one block to `"tracks"` in `tracks.json`. Every block except the last one needs a comma after its closing `}`.

```json
{
  "id": "tum-hi-ho",
  "title": "Tum Hi Ho",
  "artist": "Arijit Singh",
  "src": "media/tum-hi-ho.mp3",
  "cover": "covers/tum-hi-ho.jpg",
  "lyrics": "lyrics/tum-hi-ho.lrc",
  "meaning": "A short note about what the song means.\n\nA blank line starts a new paragraph."
}
```

| Field | Needed? | What it does |
| --- | --- | --- |
| `src` | yes | Path to the audio or video file |
| `title`, `artist` | recommended | Shown in the list and on the lock screen |
| `id` | optional | Used in links like `…/#tum-hi-ho`. Made from the title if you leave it out |
| `cover` | optional | Picture. Without one, a coloured square with the first letter is shown |
| `lyrics` | optional | Path to a `.lrc` or `.txt` file |
| `lyricsText` | optional | Lyrics written straight into tracks.json instead of a file |
| `meaning` | optional | Shown in the **Meaning** tab |
| `video` | optional | Path to the video, e.g. `video/tum-hi-ho.mp4`. Adds a **Watch video** button. Timed lyrics show on it as subtitles, which can be turned off |

## Lyrics with meanings (.lrc)

Each line starts with the time it is sung, `[minutes:seconds.hundredths]`. Put ` || ` after the words to add that line's meaning. It appears when someone taps the line, or for every line with **Show all meanings**.

```
[00:07.95]Jise hum aankhon mein sajaate hain || Jise hum har waqt dekhna chahte hain.
[00:10.50]Jinke liye aansu bahaate hain
```

- If the lyrics run early or late, add `[offset:+500]` at the top to show them 0.5 s earlier (`-500` for later).
- A file with no times is shown as plain text that does not scroll with the song.
- To find the times, play the song in any player and note when each line starts.

## Video files

`.mp4`, `.webm` and `.mov` files play as audio in the playlist, so they keep playing with the screen locked. A **Watch video** button opens the video from the same moment, and closing it carries on from where the video stopped.

## How it behaves

- **Shuffle** never plays the same song twice in a row, and when the playlist loops it shuffles again.
- **Repeat** cycles off → whole playlist → one song.
- **Previous** restarts the song if more than 3 seconds have played, otherwise goes back one song.
- The next song is loaded in the background, so there's almost no gap between songs. **Crossfade** (3 s or 6 s) blends them.
- A missing or broken file is crossed out and skipped. If none of the songs can play, it stops and says so instead of looping.
- It remembers the last song, the position, volume, shuffle and repeat on that device, and picks up from there next time.
- Lock screen, headphone buttons, car stereos and smartwatches can play, pause, skip and seek.
- **Sleep timer** pauses after 15, 30 or 60 minutes, or at the end of the current song.
- **Add from device** plays files from the phone or computer without uploading them. They're gone when the page is closed. Name a lyric file like the song (`song.mp3` + `song.lrc`) and it is picked up automatically.
- Keyboard: Space or K play/pause · ← → seek 5 s · Shift + ← → previous/next · ↑ ↓ volume · M mute · S shuffle · R repeat · L lyrics.

## Things to know

- **File size:** GitHub refuses single files over 100 MB, and the website upload stops at 25 MB per file. Use MP3 (about 1 MB per minute at 128–192 kbps) or compress videos. A whole site should stay under 1 GB.
- **Don't use Git LFS** for the media. GitHub Pages does not serve LFS files, so those songs would fail.
- **iPhone/iPad:** Safari doesn't let web pages set the volume, so the volume slider and crossfade are hidden there. Use the phone's own volume buttons.
- **Opening `index.html` by double-clicking** can't read `tracks.json` (browsers block that for local files). Use GitHub Pages, or run `python3 -m http.server` in the folder and open `http://localhost:8000`.
- **Formats:** MP3 and MP4 play everywhere. M4A/AAC play almost everywhere. FLAC, OGG and Opus don't play on older iPhones.
- **Copyright:** a public GitHub Pages site can be opened by anyone with the link, so only put up music and lyrics you have the right to share.
