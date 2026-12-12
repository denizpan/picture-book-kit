# KDP facts for a picture book, with sources

What Amazon Kindle Direct Publishing (KDP) says about the things this skill touches. Every
statement below was read on the named KDP help page on 5 December 2026 and is restated here in
other words. KDP changes its pages without notice: open the page before you rely on a number,
and trust the page over this file.

Nothing below is from memory. What could not be found on a KDP page is listed at the end as not
verified, and the skill does not state it anywhere.

## Which file to upload

- KDP accepts EPUB files that follow its Kindle Publishing Guidelines. It also accepts KPF files,
  which are made with Amazon's own Kindle Create program, and Word files. PDF manuscripts are
  accepted only for a short list of languages.
  Source: "What file formats are supported for eBook manuscripts?"
  https://kdp.amazon.com/en_US/help/topic/G200634390
- MOBI files have not been accepted for fixed-layout books since 18 March 2025. KDP names EPUB
  and KPF as the formats for fixed-layout books.
  Source: "MOBI Support for eBooks Frequently Asked Questions"
  https://kdp.amazon.com/en_US/help/topic/GULSQMHU5MNH4EZM

## Two ways to make a fixed-layout children's book

**Kindle Create (Amazon's tool, makes a KPF file).** You import the pages as a PDF or as PNG or
JPEG images. The text should be on the page images already: for comics and kids' books the tool
has no text formatting. The export for publishing is a KPF file.
Source: "Prepare Comic and Kids' eBooks with Kindle Create"
https://kdp.amazon.com/en_US/help/topic/GJMRD9F78MS9F43R

**An EPUB you build yourself.** This is what `build_fixed_epub.py` makes. KDP's rules for it are
in the next section.

## Fixed-layout EPUB: what KDP asks for

Sources for this section:
"Creating Fixed-Layout Books with Text Pop-Ups" https://kdp.amazon.com/en_US/help/topic/GFFHCXVPHRZW8SJ5
and "Creating Fixed-Layout Books Without Pop-Ups" https://kdp.amazon.com/en_US/help/topic/GEGU359TQLKDJZZH

- **A book is fixed-layout as a whole.** It cannot be partly reflowable.
- **Layout field, required.** The package document must mark the book as fixed-layout, with
  `rendition:layout` set to `pre-paginated` or with `fixed-layout` set to `true`. The builder
  writes both.
- **Original resolution, required.** The `original-resolution` field gives the pixel size the
  pages were designed at; it has to be in proportion to the pages. The builder writes the size
  of your page images.
- **Orientation, optional.** `rendition:orientation` can lock the book to portrait or landscape.
  KDP notes that this is not supported on iOS at present. The builder locks to the shape of your
  pages unless you set `"orientation": "unlocked"`.
- **Book type, optional.** `book-type` set to `children` removes reader features such as sharing
  that make little sense in a children's book. KDP describes it for the pop-up format and says
  the format without pop-ups does not include it. The builder writes it only when you set
  `"book_type"` in the config (`"children"`; the script also accepts `"comic"`).
- **One HTML file per page.**
- **Text size.** A reader cannot change the text size in a fixed-layout book. KDP's answer is
  the text pop-up (Region Magnification), which enlarges a block of text when it is double-tapped. A
  pop-up is not needed when the text is at least 4 mm high in children's content, seen on a
  7-inch device; for books without pop-ups KDP makes that height the minimum for capital
  letters in body text. The builder makes no pop-ups, so the text in your page images
  has to be large enough.
- **Text that is part of the picture.** KDP describes two methods for books without pop-ups:
  live HTML text over a background image, or the text kept in the image with an invisible text
  layer on top so that it can be selected and searched. The builder does neither. It puts the
  text of the page into the image's alternative text, which is there for screen readers and is
  not the same thing.
- **Fonts.** KDP says fonts must be embedded in fixed-layout books. This skill reads that as a
  rule about live text; the page does not say so. The pages this builder makes contain no live
  text, and it embeds no fonts.
- **Back cover.** For children's books KDP recommends a back cover page to close the story,
  without barcode, price or promotion on it. This is in the guide for books with text pop-ups,
  and that guide says its advice is for that format.

## The cover inside the book

Source for this section: "Cover Image Guidelines for Kindle eBooks"
https://kdp.amazon.com/en_US/help/topic/G6GTK3T3NUHKLEFX

- A Kindle book must contain a cover image. It is named in the package document; KDP's preferred
  way is a manifest item with the property `cover-image`. The builder does this.
- Do not also add an HTML page that shows the cover: the cover can then appear twice, or the
  conversion can fail. The builder refuses a config that lists the cover file, or an exact copy
  of it, as a page; it cannot tell when another file shows the same picture.
- The cover inside the book should carry the title and the author, and no price or promotion.

## The cover you upload for the shop page

- TIFF or JPEG. Ideal size 2,560 pixels high by 1,600 wide. At least 1,000 by 625. No side
  longer than 10,000 pixels. Under 50 MB. Ideal height to width: at least 1.6 to 1. RGB colour.
  Source: "What criteria does my eBook's cover image need to meet?"
  https://kdp.amazon.com/en_US/help/topic/G200645690
- The cover guidelines page gives a lower floor for the size (a longest side of 500 pixels).
  Where the two pages differ, the stricter figure is the safe one. Both pages recommend a
  resolution of at least 300 PPI.
  Source: https://kdp.amazon.com/en_US/help/topic/G6GTK3T3NUHKLEFX

## Listing details

- **Categories:** three per book.
  Source: "KDP Categories" https://kdp.amazon.com/en_US/help/topic/G200652170
- **Keywords:** seven at most; each can be one word or a short phrase.
  Source: "Make Your Book More Discoverable with Keywords"
  https://kdp.amazon.com/en_US/help/topic/G201298500
- **Reading age:** optional. To be listed under the children's categories, a book needs one of
  four reading-age ranges: 0-2, 3-5, 6-8 or 9-12. Without a suitable reading age, a children's
  book may be left out of the children's categories chosen for it.
  Source: "KDP Categories" https://kdp.amazon.com/en_US/help/topic/G200652170
  and "Metadata Guidelines for Books" https://kdp.amazon.com/en_US/help/topic/G201097560
- **Title, description and other details** have their own rules (what may not be in a title, for
  example). Read them before writing the listing.
  Source: "Metadata Guidelines for Books" https://kdp.amazon.com/en_US/help/topic/G201097560

## Pictures or text made with AI

KDP requires you to say so when text, images or translations in a book were generated by an AI
tool. This covers the cover and the pictures inside, and it applies when you publish and when
you republish after changes. Content you made yourself and only improved with AI tools counts as
AI-assisted and does not have to be declared. Generated content that you edited heavily
afterwards still counts as generated.
Source: "Content Guidelines" https://kdp.amazon.com/en_US/help/topic/G200672390

## Not verified, so not stated anywhere in this skill

- Limits on the size of the uploaded book file or of single images.
- Royalty rates, price ranges and delivery costs.
- KDP Select terms.
- Grade range fields.
- Anything about paperback or hardcover: trim sizes, bleed, spine width, cover templates. This
  skill makes eBook files only.
- Whether a particular book made with this builder was accepted by KDP. Use Amazon's Kindle
  Previewer and the preview in the KDP upload step to see what your own file does.
