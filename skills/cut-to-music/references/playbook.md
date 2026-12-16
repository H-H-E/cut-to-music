# Cutting a movie to a song

**A repeatable workflow for an editor coordinating video review, music analysis, picture editing, effects, and sound.** The historical example is *Bloodline / Aftermath*, a 2:51 cut of Dune footage to POWER.

Jump to [1](#1-decide-what-the-song-gets-wrong) · [2](#2-give-each-pass-a-handoff) · [3](#3-read-the-recording) · [4](#4-make-metaphor-concrete) · [5](#5-keep-one-clock-for-picture-sound-and-captions) · [6](#6-prevent-the-fast-walk-problem) · [7](#7-give-the-film-the-floor) · [8](#8-add-effects-after-the-basic-cut-works) · [9](#9-review-the-delivery-file)

## 1. Decide what the song gets wrong

Watch the previous cut with its audio on. Write down three moments you would fight to keep, the first moment your attention drifts, and one thing that looks accidentally funny. Give each a timecode. Review the original footage around those moments.

Give the singer and the film different jobs. In *Aftermath*, the singer asks who can give up power. The film asks what Paul has already given up to get it. That gives Chani a reason to interrupt the track. Decide whose face gets the last shot before you fill the middle.

## 2. Give each pass a handoff

One editor owns the clock. The film and song passes can start together. They hand their results to the editor before anyone times a transition. Pass file paths, units and exact time ranges with every handoff.

| Pass | What to do | What to hand over |
|---|---|---|
| Source inventory | Probe every supplied file, including old uploads. Check actual dimensions, duration, frame timestamps, bars, captions, audio tracks and duplicate scenes. | A source ID for each file, its real properties, the best copy of each scene and reasons for exclusions. |
| Video review | Watch at speed with sound. Index shot changes. For shortlisted shots, inspect the first, middle, last and strongest action frames. | A table of source in/out, safe trim limits, action frame, eyeline, direction, motion type, emotional beat, visible speech, live sound and quality notes. |
| Music | Separate the song, align the lead voice, inspect the spectrogram, listen to drum and bass attacks and mark downbeats. | Stems from the same zero point, word intervals, a beat table with measured transients, a section map and a spectrogram. |
| Movie sound | Find whole phrases, isolated impacts, breaths, room tone and tails. Verify the speaker and wording by ear. | File, source start, source end, spoken word times, usable pre-roll, clean tail and any score bleed. |
| Edit | Choose story turns and lyric replies. Lock the music map. Place source actions. Reserve silence. | A numbered picture list, music sections, dialogue cues, effect accents and the reason for each major transition. |
| Finishing | Conform from the best uploads, apply the motion check to each layer, then mix, composite and encode. | A new master, frame and sample counts, render settings, and a list of exceptions. |
| Review | Compare the exports, watch the delivery file, listen without the image and inspect the encoded frames. | Timecoded fixes ranked by how much they affect the story, rhythm or viewer comfort. Rerender and check the affected joins again. |

A source omission should be visible in the inventory. The older Bloodline used four newer uploads and missed every shot from a trailer labeled 4K. The file decoded at 1280 × 720. Reviewing its shots individually recovered 52 usable windows, including a reaction and a smile that change the ending. Upscaling cannot restore missing detail. Check large areas of smoke, faces and gradients at delivery size. Reject obvious blockiness, clipped subtitles and compressed motion. Keep the cleaner copy when two files contain the same image.

## 3. Read the recording

1. Decode to stereo PCM at a single sample rate. Keep the original mix for comparison. With a local Demucs installation, a starting command is `python -m demucs -n htdemucs "song.wav"`. For a two-stem Spleeter session, use its vocal and accompaniment outputs and detect drums in the accompaniment.
2. Check the stems against a clap near the head and another near the end. Preserve stereo, offsets and relative gain. Derive the instrumental from bass, drums and other. Adding those tracks to the instrumental again doubles them.
3. Align a verified transcript to the isolated voice using a word aligner such as Wav2Vec2 CTC. Correct sung pickups, elongated vowels and repeated phrases by ear. Keep a field for approximate or beat-estimated cues. The emission score is a diagnostic. Listen to verify the lyric.
4. Generate a time-aligned log spectrogram for vocals and percussion. A useful start at 44.1 kHz is a 2,048-sample window with a 441-sample hop. Check bass attacks in a low band, claps in the upper bands and consonants on the voice lane. Mark the audible attack as well as the energy peak. A cymbal tail can have the largest value in the wrong place.
5. Tap the downbeat at three points and check for drift. For this recording the guide was 77 BPM, about 0.779 seconds per beat, from 0.192 seconds in the song. Use the actual transient when it departs from the grid. Recalculate for a different track.
6. Decide how each important beat will register. A cut, foot plant, glance, entrance into light, impact, focus shift or missing sound all count. Let the image hold when the actor is already playing the rhythm. Save a run of short cuts for a phrase that earns it.

## 4. Make metaphor concrete

For each big lyric, write a literal picture, a picture that contradicts it and a detail that acquires a second meaning later. Choose the pair that also matches on shape, movement or gaze. Use a test cut with the sound muted. If the connection requires an explanation, give the viewer a clearer setup.

| Output time | Setup and reply | What to copy in another project |
|---|---|---|
| 00:25.75 | A private signet cuts to a hand raised above the crowd. | Give a small object a public consequence. |
| 00:29.63 | Chani stops the first chorus over a broken promise. The chorus comes back on the emperor. | Make the track answer an accusation. |
| 00:35.25 | The arena and the worm share the shape of a mouth. | Use the same shape at a different scale, then return along its edge. |
| 00:42.58 and 01:35.71 | Paul and Feyd share a face. On the second pass the seam opens onto blue eyes. | Teach the viewer an image, then change the outcome of its repetition. |
| 01:06.62 | The rapper finishes the phrase about being entrusted with responsibility. The wedding interrupts and Chani replies with the same root word in an accusation. | Use a repeated root word to change who owes what to whom. |
| 01:36.71 | Paul asks how his father did it. The reply lands against a battlefield. | Cut away on the noun that changes the meaning of the question. |
| 02:14.21 | Four windows from one fight land on separate contacts. | Remove the time between actions, keeping the speed inside each action. |
| 02:28.19 | The last death refrain opens into a conversation about a child. The family ring returns on Leto. | Answer death with birth, then show who will inherit the problem. |
| 02:44.84 | An old question returns over an angry face. Young Paul answers, and Chani smiles. | Let an earlier scene reinterpret the final image. |

These are associations created by the edit. Keep a record of which moments came from a compilation. A juxtaposition does not establish that those events happen together in the film.

## 5. Keep one clock for picture, sound and captions

Store music sections as `output_start_s, song_start_s, duration_s, pause_after_s`. Store picture boundaries as integer frame numbers, with the out frame excluded. Place audio on integer samples. Use source presentation timestamps for variable-rate material. Recalculate every dependent cue on each revision.

```text
output_time = section.output_start + event.song_time - section.song_start
output_frame = round(output_time * timeline_fps)
output_sample = round(output_time * sample_rate)
next_section.output_start = section.output_start + duration + pause_after
```

Map each event inside its own section. This matters when a chorus repeats. A pause cuts through the music clock only. Wind, dialogue, a room tail and the image can continue. Round absolute times once. Summing individually rounded shot lengths creates drift.

## 6. Prevent the fast-walk problem

**Protect human movement by default.** A person taking two steps, shifting their weight, speaking, turning their head, blinking, reaching or fighting sets a visible tempo. Watch the background too. Uncertain shots stay protected. For automated triage, flag alternating foot plants, repeated shoulder bob, lip motion, and any foreground person entering or leaving. A missing detection never grants permission to accelerate.

1. Choose the source frame of the physical contact or change of expression.
2. On a shared frame-rate timeline, set `source_in = contact_frame - (target_frame - output_in)`. The source out is the new in plus the output frame count.
3. If either handle runs out, move the boundary, cut to the witness or use an insert. Let the original sound bridge the edit. Reject a forced fit.
4. Check the mapping before conversion to integer source frames. For every pair of consecutive output frames, compute `rate = (next_source_seconds - source_seconds) × output_fps`. Require 1× forward for protected motion. Check every layer and every local slope. If only a mean is available, request the full time map.
5. Only grant a named exception after viewing the shot. Dust, a flame overlay or a vortex can carry the acceleration. Watch the result once silently and once with the music. A funny walk is easiest to spot in silence.

The old entrance at 00:07.08 placed 64 source frames into 18 output frames. Its average was 3.56× and the steepest interpolated step reached 8.84×. The revision uses 18 source frames. Its last frame still lands at the same point in the music. Of the 201 primary windows, 198 run forward at 1×. Only the three worm-vortex windows change speed. Two extra fire overlays run slower. The check measures the time map. Any speed treatment already baked into the upload remains.

**Separate cadence defects from retiming.** A 60 fps file may contain 24 distinct film frames per second, with a frame repeated twice and the next three times. Examine the sequence of differences on moving details. For a confirmed 24-in-60 transfer, try adjacent sampling phases within each shot and retain the one that avoids repeated moving frames and foreign frames at the boundaries. Preserve elapsed time. Do not globally discard identical images, especially in held expressions. Check mixed-rate compilations shot by shot.

## 7. Give the film the floor

- A J-cut lets the next voice enter before the face appears. An L-cut lets the last word play over the reaction. Put visible speech at source speed, compare lip closure with consonants, and use a listening face for borrowed lines.
- Try three mixes for each interruption. First leave the instrumental and lower the lead vocal. Then strip the drums and bass. Finally stop the song. Use the lightest version that lets the line change what the listener hears next.
- In this edit the music leaves for 3.25 seconds at 00:29.63, 1.58 seconds at 01:06.62 and 4.25 seconds at 02:28.19. The father exchange rides under the strings. The training scene keeps the pulse. Repeating the same kind of interruption makes it predictable.
- Cut in a breath early. Use short fades against clicks and a compatible ambience under separated voices. Listen for stray words in “clean” effects. For dialogue over lyrics, try lowering just the singer 6–12 dB, then adjust in context. Let the last syllable clear the returning bass.
- Place an impact by its audible transient, even if the recording starts earlier. When contact is constrained by handles, adjust the sound a frame or two and listen again. Log both intended and placed picture times.

### Revision after the first mix review

Separate lyrical interruption from musical silence. When a character speaks, keep a quiet part of the original accompaniment underneath the line unless there is a specific reason for the entire track to disappear. Check the 0.5–1 second before and after a dialogue window as carefully as the window itself.

- Render music, dialogue and effects onto independent buses. Keep the lead vocal, drums, bass and remaining instrumentation independently adjustable.
- Preserve the original lyric and picture clock. To fill an inserted dialogue break, use an instrumental pre-roll that ends on the next song section's source time. Check the phase of the percussion against the target downbeat.
- Lower the competing vocal and gently reduce the musical midrange where dialogue is strong. Use a short attack, a phrase-length hold and a gradual release. Keep the harmony audible in gaps between spoken words.
- Bring the accompaniment back in stages. Start the rise before the return, retain the attack of the intended downbeat and avoid doubling percussion in overlapping stems.
- Listen to the entry, middle and return as one continuous passage. Compare a short-window RMS plot against the old version. An improvement in the chart supports the listening test but cannot guarantee a better subjective mix.
- Reserve full silence for moments that need it. For the Aftermath remix, preserve the lyrical pauses and carry an instrumental bed throughout each of the three main dialogue breaks. Extend the quiet accompaniment underneath the closing exchange.

## 8. Add effects after the basic cut works

For the requested effects pack, the project setup command is `npx skills add vargHQ/skills --skill footage-effects`. Use the installed preset graphs as a starting point. Read the input size, time base and output pixel format. Recalculate the peak frame in the local shot. Render with handles and compare against a clean cut at normal speed.

- For a split portrait, track eye midpoint, interocular distance and tilt. Align both faces before feathering the seam. Look at the first, middle and last frames for slipping eyes.
- For a shape transition, choose a ridge, outline, light source or occluder present in both plates. Let that edge reveal the next image. For a punch, center a short radial blur on the actual impact. Use bloom selectively on light already in the plate.
- Keep the camera treatment separate from the source clock. A tiny crop into the center of action can underline a beat without altering the stride. Drop effects that make a face soft, brighten a dark cut into a flash or compete with the next line.

## 9. Review the delivery file

1. Watch with sound at normal speed. Make one note per distraction. On the silent pass, inspect feet, hands, mouth motion, repeated frames, clipped heads and any unintended shot hiding inside a source window. Listen once without picture for clipped syllables and accidental dialogue.
2. Compare hard passages against the previous version on the same beat. Check every marked action at least a few frames before and after contact. Inspect the source if the problem survives at 1×.
3. Scan luminance and color for rapid alternation, especially within source explosions. Review triggers visually. Replace the shot or reduce the local variation while preserving motion. A brightness screen alone cannot establish photosensitivity safety.
4. Decode the entire encoded file, verify frame count, timestamps, channel layout, audio duration, true peak and loudness. Compare source-to-output sync near the start, after every pause and near the end. Test the package from a fresh folder.
5. Keep the old master intact. Ship the revision, timecoded change notes, source references, music map, word and dialogue cues, exceptions and any source-quality limits.

## Copyable brief for the next edit

> Watch the supplied reference cut and every candidate source with sound. Keep a timecoded list of what works and what breaks the illusion. Inventory the actual resolution and cadence of each file. Review unique shots individually. Have the song pass deliver stems, a spectrogram, measured downbeats and word intervals while the film pass delivers shot windows, gestures, eyelines, dialogue and clean effects. Choose a thesis about how the film answers the song. Give each refrain a different consequence. Lock one section map, then pin gestures to audible events and preserve human movement at 1×. Use a cutaway when handles run out. Audition J-cuts, L-cuts and complete music stops. Finish selected transitions only after the dry cut plays. Compare two versions of the hardest passage. Check the encoded master for awkward motion, lip sync, stray frames, brightness swings, dialogue clarity and drift. Return the master, the timed handoffs and the decisions worth reusing.
