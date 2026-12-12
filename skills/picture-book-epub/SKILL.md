---
name: picture-book-epub
description: Build a fixed-layout EPUB 3 picture book from one image per page and prepare it for Amazon KDP. Use when the user has finished page images for a children's picture book and wants an eBook file, asks about EPUB, Kindle or KDP for a picture book, or needs the cover sizes, category and keyword limits or the AI disclosure rule. Ships a builder script that checks the pages, writes the EPUB and verifies the result, and a KDP reference in which every statement names the help page it was read on. Makes eBook files only. No print files, no text pop-ups.
---

# Picture book EPUB

The user has the pages of a picture book as images, one per page, with the text already in the
pictures. This skill turns them into a fixed-layout EPUB 3 file and tells the user what KDP says
about uploading it.

## Rules

1. **KDP facts come from the reference, not from memory.** `references/kdp-facts.md` restates
   what KDP's own help pages said on the date written in it, and gives the address of each page. Before you
   tell the user a number or a rule, find it there. If it is not there, open the KDP page and
   read it, or say that you do not know. KDP figures that circulate in forums and older guides
   contradict each other.
2. **A built file is not an accepted book.** The builder proves that the file is put together
   consistently. Whether a shop accepts it is decided by the shop's own checker and previewer.
   Say which of the checks in step 4 were run and which were not.
3. **eBook only.** This skill does not make print files and knows nothing verified about trim
   sizes, bleed or spines. Say so when the user asks.
4. **Do not upload or publish.** Building the file is your work. Uploading, pricing and
   publishing are the user's actions in their own account.

## Steps

### 1. Look at the pages

- One image per page, PNG or JPEG, in reading order, all with the same pixel size. The builder
  stops when one page differs, and lists which.
- A front cover image. It goes into the book as the cover and is not repeated as a page.
- For children's books KDP recommends a back cover page to close the story, without barcode,
  price or promotion. This advice is from KDP's guide for books with text pop-ups; say so when
  you give it.
- The text is part of the pictures. The reader cannot change the text size. KDP's measure for
  children's content is capital letters at least 4 mm high on a 7-inch device. An estimate you
  can use while looking at the pages: a 7-inch screen with sides in the ratio 16 to 10, held upright, is
  about 94 mm wide, so a page 1,600 pixels wide has about 17 pixels per millimetre and 4 mm is
  roughly 68 pixels. That is arithmetic, not a KDP figure. Tell the user when the text looks
  smaller, and that a device or previewer is the real test.

### 2. Write the config

Copy `references/book.example.json` into the book's folder and fill it in. Paths are relative to
the folder the config file is in.

| Key | Meaning |
|---|---|
| `title`, `author`, `language` | Required. `language` is a code such as `en` or `tr`. |
| `cover` | Required. The front cover image. |
| `pages` | Required. The page images in reading order. Each entry is a file name, or an object with `image`, and optionally `text` (the words on that page, used as alternative text) and `label` (puts the page into the table of contents). |
| `identifier` | `"auto"` for a new random identifier, or your own, starting with `urn:` (for an ISBN: `urn:isbn:` and the number). |
| `publisher`, `description`, `date` | Optional. |
| `orientation` | `"auto"` (default: from the shape of the pages), `"portrait"`, `"landscape"` or `"unlocked"`. |
| `book_type` | Optional: `"children"` (the script also accepts `"comic"`). See the reference for what KDP says it does. |

Take `text` from the manuscript, page by page. It is the text a screen reader gets for that page.

### 3. Build

```
python "${CLAUDE_SKILL_DIR}/scripts/build_fixed_epub.py" --config book.json --output book.epub
```

The script reads the config, checks the images, writes the file, opens it again and checks it.
It prints the page count, the page size and a RESULT line. Exit code 0 means the file is
consistent, 1 means the check found problems, 2 means nothing was built: the input was refused
or the output file could not be written. Page images are stored under neutral names (`page-0001` and so on), so your own file
names do not end up in the book.

### 4. Check with other tools

- `python "${CLAUDE_SKILL_DIR}/scripts/build_fixed_epub.py" --verify book.epub` repeats the
  builder's own check on a file.
- EPUBCheck, the validator of the EPUB standard, if the user has it installed. Do not install
  it for them without asking.
- Amazon's Kindle Previewer, and the preview in the KDP upload step, for how the pages look on
  device sizes. Only the user can do the second one.

### 5. Before the upload

Read `references/kdp-facts.md` with the user's book in mind and tell them what applies:
the cover file for the shop page, the categories and keywords, the reading age, and the rule
to declare text or pictures that were generated with AI tools. Take every KDP number from
the reference, not from this page.

## Report

```
BOOK: <title>, <n> pages, <width>x<height>, <orientation>
BUILT: <path>, builder result line
CHECKED WITH: builder verify / EPUBCheck / Kindle Previewer (which were run, which were not)
TEXT SIZE: <looked at, estimate in pixels, or not checked>
FOR THE USER TO DO: <upload, cover file, categories, keywords, AI declaration>
NOT COVERED: print files, text pop-ups, acceptance by the shop
```
