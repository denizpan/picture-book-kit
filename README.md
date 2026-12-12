# Picture book kit

Two Claude Code skills and one script for making a children's picture book as an eBook.

- **`picture-book-writer`** writes the text, spread by spread, with a note for the illustrator
  under each spread. It plans before it writes (one message, a spread map, a refrain, a moment
  where the child joins in) and checks the draft against its own checklist. A reference file
  describes sixteen mistakes that make a manuscript read like an outline, each with what fixed
  it.
- **`picture-book-epub`** turns finished page images into a fixed-layout EPUB 3 file with
  `build_fixed_epub.py`, checks the result, and tells you what Amazon KDP says about uploading
  it. Its KDP reference names the help page behind every statement and the date it was read.

It does not draw the pictures, lay out the pages or make print files. It does not upload
anything.

## Install

In Claude Code:

```
/plugin marketplace add denizpan/picture-book-kit
/plugin install picture-book-kit@picture-book-kit
```

The script needs Python 3 and nothing else.

## Use

Ask Claude for a picture book text and say who it is for: "Write a picture book for ages 3 to 5
about a child who is left-handed. Ten spreads." The writer asks for what is missing and
shows its plan before the story.

When the pages exist as images, ask Claude to build the eBook, or run the script yourself from a
clone of this repository:

```
python skills/picture-book-epub/scripts/build_fixed_epub.py --config book.json --output book.epub
python skills/picture-book-epub/scripts/build_fixed_epub.py --verify book.epub
```

`book.json` names the title, author, language, cover and the page images in reading order. A
full example is in `skills/picture-book-epub/references/book.example.json`.

```json
{
  "title": "The Shrew and the Thimble",
  "author": "Your Name",
  "language": "en",
  "cover": "pages/cover.jpg",
  "pages": [
    { "image": "pages/01-title.jpg", "label": "Title page", "text": "The Shrew and the Thimble" },
    { "image": "pages/02.jpg", "text": "One day a small shrew found a thimble under an upturned boat." }
  ]
}
```

What the builder does:

- Refuses the input, and writes nothing, when a file is missing or is not PNG or JPEG, when the
  page images do not all have the same pixel size, or when the cover file, or an exact copy of
  it, is also in the list of pages.
- Writes one page per image, the cover as the book's cover image and not as a page, a table of
  contents from the pages that have a `label`, and the fixed-layout fields that KDP's help pages
  describe.
- Puts each page's `text` into the image's alternative text.
- Stores page images under neutral names, so your file names do not end up in the book.
- Gives the same file for the same input when you pass `--modified` and a fixed `identifier`.
- Opens the finished file again and checks that it is consistent: every file inside it can be
  read back, the manifest and those files agree, every page has a viewport and shows one
  image, which is in the file, is not the cover and has alternative text, and the table of
  contents (both `nav.xhtml` and `toc.ncx`) links only to files in the manifest. It does not
  look at the pictures, and it is not EPUBCheck. A file too damaged to check is reported as a
  problem.
- Refuses an output path that is one of the input files. Any other file that is already at that
  path is replaced without asking.

## KDP facts

`skills/picture-book-epub/references/kdp-facts.md` restates what KDP's help pages said on
5 December 2026 about formats, fixed-layout rules, covers, categories, keywords, reading age
and the declaration of AI-generated text and pictures. Each statement has its address. KDP changes its
pages: open the page before you rely on a number. What could not be found on a KDP page is
listed there as not verified.

## Customise for your project

The writer knows how picture books work. It does not know your characters. Put them in the
`CLAUDE.md` file at the root of your project; the skill reads that file and keeps to it. Copy
this block and fill it in:

```markdown
## Picture books in this project

- Series and world: <name; where it happens; what is always true there>
- Characters: <name, what they look like, how they talk, what they would never do>
- Listener: <age band>; language: <code>
- Shape of a book: <number of spreads, word budget, tense, who tells the story>
- Recurring elements: <a refrain, an opening or closing line, a ritual>
- Never in these books: <themes, words, kinds of scene>
- Illustration notes: <what the illustrator or image tool needs: style words, format, what to avoid>
- Reading test: <who reads drafts aloud, and to whom>
```

For the eBook, the choices are in `book.json`: orientation, the labels that form the table of
contents, and whether to set `"book_type": "children"`.

## What is tested, and what is not

Tested in December 2026 on Windows 10 with Python 3.14:

- 17 automated tests (`python -B -m unittest discover -s tests`): a book is built from generated
  page images and its contents are read back; refused inputs; the builder's check against 36
  damaged files.
- The builder's check on one small book with every byte changed in turn, and with random
  changes and cuts (more than 11,000 damaged copies): every copy that was not reported as a
  problem still held the contents of the original, and the check did not crash on any of them.
- A real picture book was built again from its page images and compared with the EPUB
  of the same book made by the single-book script this builder was rewritten from: the same
  pages in the same order, page and cover images identical byte for byte, the same layout
  fields. The two files differ in other ways, on purpose: no fonts are embedded; an older Kindle
  field for text pop-ups is not written; `book-type` is written only on request; the NCX is
  declared in the manifest; pages and images have neutral names; pages carry a language, and
  the alternative text comes from the page's text, label or number; the stylesheet is shorter.
- The statements in the KDP reference were each read on the KDP page named next to them.
- The plugin was loaded into Claude Code from a local folder (`claude --plugin-dir`), once for each
  skill. The eBook skill wrote the config for four generated page images, built the file with
  the script from the plugin's own path, ran the verify step and answered in its report format.
  The writer skill read the characters and the shape of the book from the `CLAUDE.md` of a
  small test project, showed its plan before a four-spread manuscript in the documented format,
  counted the words and said what it could not check.
- After publishing, the plugin was installed from GitHub into an empty Claude Code configuration
  folder. The installed files were the audited ones, and the installed builder script built and
  verified a small book from generated page images. The skills were not run through Claude Code
  from that installed copy.

Not tested:

- EPUBCheck and Kindle Previewer were not run on a file from this builder.
- Whether KDP or any other shop accepts a file from this builder.
- macOS and Linux, and Python versions before 3.14.
- Screen readers. Nobody checked whether a Kindle device or app reads the alternative text
  aloud.
- The writer's rules on a finished book. They come from manuscripts written and revised in
  private projects. The manuscript from the test above was not read to a child, and no editor
  judged it.

## Limits

- The text of a fixed-layout page is part of the picture. Readers cannot change the text size,
  and the builder makes no text pop-ups. Design the pages with large text.
- eBook only. Nothing here is about paperbacks or hardcovers.
- The builder's own words are English: a page without `label` gets a title such as "Page 3",
  which is also its alternative text when it has no `text`, and a book without labels gets one
  contents entry, "Start".
- A manuscript that passes the writer's checklist has not been read to a child. Do that.

This is an independent project. It is not affiliated with or endorsed by Amazon.

## Related

- [elevenlabs-skill](https://github.com/denizpan/elevenlabs-skill): ElevenLabs guide for prompting, voice design and the API
- [kling-ai-skill](https://github.com/denizpan/kling-ai-skill): Kling AI video guide
- [denetci-ajani](https://github.com/denizpan/denetci-ajani): an independent auditor agent that checks work before it is called done (in Turkish)
- [translation-bible](https://github.com/denizpan/translation-bible): professional translation and natural writing standards
- [turkce-dil-uzmanlari](https://github.com/denizpan/turkce-dil-uzmanlari): Turkish and English language experts with a live Turkish dictionary checker
- [chatgpt-claude-bridge](https://github.com/denizpan/chatgpt-claude-bridge): a local mailbox that lets Claude Code and Codex leave each other messages
- [voiceover-quality-gate](https://github.com/denizpan/voiceover-quality-gate): checks generated narration before it is published
- [public-release-audit](https://github.com/denizpan/public-release-audit): audits a private skill, plugin or repository before it is published
- [kids-content-review-board](https://github.com/denizpan/kids-content-review-board): AI readers for children's stories and texts, and a safety and privacy check for the pages and apps that carry them

## Licence

MIT. See `LICENSE`.

---

Resimli kitap araç seti (İngilizce). İki skill ve bir betikten oluşur. Biri çocuklar için resimli
kitap metnini sayfa çiftlerine (spread) bölerek yazar ve her çiftin altına çizer için not düşer.
Öteki, bitmiş sayfa görsellerinden betikle sabit düzen EPUB 3 dosyası oluşturur, dosyayı kendisi
denetler ve Amazon KDP'nin yükleme kurallarını kaynak sayfasıyla birlikte söyler. Set görsel
üretmez, baskı dosyası hazırlamaz, hiçbir şey yüklemez. Seti kendi projene uyarlamak için
"Customise for your project" bölümündeki şablonu projenin kökündeki `CLAUDE.md` dosyasına
kopyalayıp karakterlerini, dünyanı ve kitabın yapısını yaz.
