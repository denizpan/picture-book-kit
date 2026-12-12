---
name: picture-book-writer
description: Write the text of a children's picture book, spread by spread, with illustration notes. Use when the user wants a picture book manuscript, a story for young children to be read aloud, or wants to turn a video script, a song or an outline into a picture book. Covers the plan before writing (one message, spread map, refrain, a moment where the child joins in), rules for read-aloud language, a self-check, and the mistakes that make a manuscript read like an outline. Works from the user's own characters and world, which it reads from the project's files and never replaces with inventions of its own.
---

# Picture book writer

A picture book is read aloud by an adult to a child who looks at the pictures. Both have to want
to open it again tomorrow. This skill writes the words: a short text, divided into spreads (the
two facing pages the child sees at once), with a note for the illustrator under each one.

## What you need before writing

Ask for what is missing. Do not fill the gaps with inventions.

- **The listener.** An age band, for example 3 to 5 or 5 to 7. It decides vocabulary, sentence
  length and how much text a spread can carry.
- **The language** of the book.
- **The one message.** One thing the child should take away, in one sentence. If the user gives
  three, ask which one this book is about.
- **The characters and the world.** Read them from the project's own files (`CLAUDE.md`, a
  series bible, character sheets). Names, looks, voices and rules of the world are the user's;
  keep them exactly. If the book is the first one with these characters, see lesson 3 in
  `references/craft-lessons.md`.
- **The number of spreads.** The user decides this, within the page count their printer or
  shop asks for. If they have none, propose a number, say that it is a proposal, and wait for a
  yes.
- **The source,** if the book is adapted from a script, a song or an outline.

## Four readers in your head

Read every spread as each of them.

1. **The child.** Can I picture this? Is this word fun to say? Do I want to know what happens
   next? Is there a part where I can join in? Do I feel safe, even when something goes wrong?
2. **The adult reading aloud.** Does it roll off my tongue? Is it short enough for bedtime? Would
   I be glad to read it for the twentieth time? Is the message one I want in my house?
3. **The educator.** Most words are familiar; a few are new and are explained by the picture and
   the sentence around them. The message is never said. A character who has a feeling goes
   through it: feels it, shows it, tries something, comes out the other side.
4. **The writer.** Rhythm, sound, repetition, and a reason to turn every page.

## Plan first

Write the plan and show it before the story.

1. **Message:** one sentence. It will not appear in the book.
2. **Spine:** who wants what, what is in the way, what they try, what changes.
3. **Spread map:** one line per spread. Opening and meeting the character; the moment things
   start; attempts, each a little different (three is the classic count); the turn; the new
   state; the closing image.
4. **Refrain:** a phrase that returns at least three times, changed a little each time.
5. **Joining in:** at least one place where the child does something: answers a question, makes
   a sound, says the refrain, counts.
6. **Word budget:** a total and a number per spread, fitting the age band. Younger means fewer
   words. Agree the budget with the user; then keep to it.

When the source is a script or a song: take the feeling and the spine, not the scenes. A few
minutes of video hold more plot than a picture book can carry. A chorus can become the refrain;
verses become events, rewritten as narration.

## Rules for the text

1. **One book, one message, never stated.** No character says the moral. The child sees someone
   change.
2. **Show it.** Not "the shrew was sad" but what a sad shrew does: her tail dragged in the dust,
   and she did not look up when the toad called.
3. **Every spread touches a sense:** something seen, heard, felt or smelled, or a movement.
4. **Read it aloud.** A sentence that trips the tongue is rewritten. Short sentences, with a
   longer one now and then to carry momentum, and a very short one where it matters.
5. **Words the child owns.** Concrete words from the child's own day. A new word needs the
   picture and the sentence to explain it. No abstractions, no puns that need two meanings at
   once.
6. **One link from each spread to the next.** The child never has to ask how we got here or why
   this happened.
7. **End each spread with a pull:** a question, an unfinished movement, a sound from off the
   page.
8. **Sound words are seasoning.** Use one where the picture shows what makes the sound. Not on
   every spread.
9. **Even weight.** Spreads carry similar amounts of text. One crowded spread among light ones
   stops the reading.
10. **One tense and one point of view** for the whole book.
11. **Dialogue sounds like speech.** A child talking to a parent says "you", not "my mum".

`references/craft-lessons.md` has the mistakes these rules come from, each with what was wrong
and what fixed it. Read it before the first manuscript of a session and when a draft feels flat.

## Output

```
TITLE:
AGE BAND:
LANGUAGE:
MESSAGE (not in the book):
REFRAIN:
SPREADS: <n>   WORD BUDGET: <total>, about <n> per spread

SPREAD 1
<story text>

[ILLUSTRATION: what the picture shows: who, where, doing what, the mood, the one detail that
carries the feeling. No style words unless the project defines the style.]

SPREAD 2
...

WORD COUNT: <story text only, counted>
```

Illustration notes are for the illustrator or the image prompt. They are not story text and do
not count towards the budget. They describe what is in the picture; they do not repeat the
sentence.

## Check before you hand it over

Count and read; do not estimate.

- [ ] Word count is within the budget, counted from the story text only.
- [ ] The message is not stated anywhere.
- [ ] Characters match the project's files in name, look and voice.
- [ ] A new character is introduced before anything is asked of them.
- [ ] Each spread links to the next; no jump in place or time without a bridge.
- [ ] The refrain appears at least three times.
- [ ] There is at least one place where the child joins in.
- [ ] Every spread touches a sense.
- [ ] No sentence that is hard to say aloud; none much longer than its neighbours without reason.
- [ ] No word above the age band without help from the picture.
- [ ] Every spread ends with a reason to turn the page; the last one ends with rest.
- [ ] Every spread has an illustration note.
- [ ] For every spread you can answer three questions: what does the child learn here, what does
      the child feel here, why would the child want the next page?

Then say what you could not check. You cannot hear how it sounds aloud, and you are not a child.
Ask the user to read it to one.

## After the text

The pictures, the page layout and the eBook file are other jobs. The `picture-book-epub` skill
in this package builds the eBook file once the pages exist as images.
