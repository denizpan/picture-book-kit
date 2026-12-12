"""Tests for build_fixed_epub.py.

Page images are made in a temporary folder: small PNG files written with the standard library,
and JPEG files that consist of headers only (enough for the builder, which reads sizes and copies
bytes but never decodes an image).

    python -B -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET
import zipfile
import zlib

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "picture-book-epub" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build_fixed_epub as builder  # noqa: E402

OPF = {"opf": "http://www.idpf.org/2007/opf", "dc": "http://purl.org/dc/elements/1.1/"}
MODIFIED = "2026-01-01T00:00:00Z"
IDENTIFIER = "urn:uuid:00000000-0000-4000-8000-000000000001"


def png(path, width, height, shade=200):
    """Write a one-colour PNG."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    row = b"\x00" + bytes([shade]) * width
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))
    pathlib.Path(path).write_bytes(data)


def jpeg_header(path, width, height):
    """Write the headers of a JPEG file: start, an application segment, the frame header with the size, end."""
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof0 = b"\xff\xc0" + struct.pack(">HBHHB", 11, 8, height, width, 1) + b"\x01\x11\x00"
    pathlib.Path(path).write_bytes(b"\xff\xd8" + app0 + sof0 + b"\xff\xd9")


def run(*args):
    result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "build_fixed_epub.py"), *map(str, args)],
                            capture_output=True, text=True, encoding="utf-8")
    return result.returncode, result.stdout, result.stderr


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="picture-book-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        (self.tmp / "pages").mkdir()
        png(self.tmp / "pages" / "cover.png", 160, 256, 90)
        for number in range(1, 5):
            png(self.tmp / "pages" / f"p{number}.png", 160, 256, 100 + number)

    def config(self, **changes):
        data = {
            "title": "The Thimble & the <Shrew>", "author": "A. Writer", "language": "en", "identifier": IDENTIFIER,
            "publisher": "Small Press", "description": "A test book.", "date": "2026-03-15",
            "cover": "pages/cover.png",
            "pages": [{"image": "pages/p1.png", "label": "Title page", "text": "The Shrew and the Thimble"},
                      {"image": "pages/p2.png", "text": "One day a shrew found a thimble. \"Who dropped it?\" she asked."},
                      "pages/p3.png",
                      {"image": "pages/p4.png", "label": "The end"}],
        }
        data.update(changes)
        path = self.tmp / "book.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def build(self, **changes):
        output = self.tmp / "out" / "book.epub"
        code, out, err = run("--config", self.config(**changes), "--output", output, "--modified", MODIFIED)
        return code, out, err, output


class Build(Base):
    def test_builds_a_consistent_book(self):
        code, out, err, output = self.build()
        self.assertEqual(code, 0, out + err)
        self.assertIn("Pages: 4, page size 160x256, orientation portrait, book type not set", out)
        self.assertIn("RESULT: the file is consistent.", out)
        with zipfile.ZipFile(output) as archive:
            infos = archive.infolist()
            self.assertEqual(infos[0].filename, "mimetype")
            self.assertEqual(infos[0].compress_type, zipfile.ZIP_STORED)
            self.assertEqual(archive.read("mimetype"), b"application/epub+zip")
            self.assertEqual({info.date_time for info in infos}, {(1980, 1, 1, 0, 0, 0)})   # no clock in the file
            names = archive.namelist()
            self.assertEqual(len(names), 1 + 5 + 1 + 4 * 2)       # mimetype, five fixed files, cover, four pages with images
            package = ET.fromstring(archive.read("OEBPS/content.opf"))
            self.assertEqual(package.findtext(".//dc:title", "", OPF), "The Thimble & the <Shrew>")
            self.assertEqual(package.findtext(".//dc:identifier", "", OPF), IDENTIFIER)
            self.assertEqual([package.findtext(f".//dc:{tag}", "", OPF) for tag in ("creator", "publisher", "description", "date", "language")],
                             ["A. Writer", "Small Press", "A test book.", "2026-03-15", "en"])
            properties = {m.get("property"): m.text for m in package.iterfind(".//opf:meta[@property]", OPF)}
            self.assertEqual(properties, {"dcterms:modified": MODIFIED, "rendition:layout": "pre-paginated",
                                          "rendition:spread": "none", "rendition:orientation": "portrait"})
            named = {m.get("name"): m.get("content") for m in package.iterfind(".//opf:meta[@name]", OPF)}
            self.assertEqual(named, {"fixed-layout": "true", "original-resolution": "160x256"})
            spine = [r.get("idref") for r in package.iterfind(".//opf:spine/opf:itemref", OPF)]
            self.assertEqual(spine, ["page-0001", "page-0002", "page-0003", "page-0004"])
            self.assertNotIn("cover-image", spine)
            cover = [i for i in package.iterfind(".//opf:manifest/opf:item", OPF) if i.get("properties") == "cover-image"]
            self.assertEqual([c.get("href") for c in cover], ["images/cover.png"])
            self.assertEqual(archive.read("OEBPS/images/page-0002.png"), (self.tmp / "pages" / "p2.png").read_bytes())
            page2 = archive.read("OEBPS/page-0002.xhtml").decode("utf-8")
            self.assertIn('<meta name="viewport" content="width=160, height=256"/>', page2)
            self.assertIn('lang="en" xml:lang="en"', page2)
            self.assertIn("alt='One day a shrew found a thimble. \"Who dropped it?\" she asked.'", page2)
            self.assertIn('alt="Page 3"', archive.read("OEBPS/page-0003.xhtml").decode("utf-8"))
            nav = archive.read("OEBPS/nav.xhtml").decode("utf-8")
            self.assertIn('<li><a href="page-0001.xhtml">Title page</a></li>', nav)
            self.assertIn('<li><a href="page-0004.xhtml">The end</a></li>', nav)
            self.assertNotIn("page-0002.xhtml", nav)
            for name in names:
                if name.endswith((".xhtml", ".opf", ".ncx", ".xml")):
                    ET.fromstring(archive.read(name))            # every XML file is well-formed

    def test_same_input_gives_the_same_file(self):
        _, _, _, output = self.build()
        first = output.read_bytes()
        output.unlink()
        self.build()
        self.assertEqual(first, output.read_bytes())

    def test_options(self):
        code, out, _, output = self.build(book_type="children", orientation="unlocked")
        self.assertEqual(code, 0, out)
        self.assertIn("orientation unlocked, book type children", out)
        with zipfile.ZipFile(output) as archive:
            opf = archive.read("OEBPS/content.opf").decode("utf-8")
        self.assertIn('<meta name="book-type" content="children"/>', opf)
        self.assertNotIn("rendition:orientation", opf)
        code, out, _, output = self.build(book_type="comic", language="pt-BR")
        self.assertEqual(code, 0, out)
        with zipfile.ZipFile(output) as archive:
            opf = archive.read("OEBPS/content.opf").decode("utf-8")
            page = archive.read("OEBPS/page-0001.xhtml").decode("utf-8")
        self.assertIn('<meta name="book-type" content="comic"/>', opf)
        self.assertIn("<dc:language>pt-BR</dc:language>", opf)
        self.assertIn('lang="pt-BR" xml:lang="pt-BR"', page)

    def test_landscape_pages_and_jpeg_files(self):
        for number in range(1, 3):
            jpeg_header(self.tmp / "pages" / f"wide{number}.jpg", 300, 200)
        jpeg_header(self.tmp / "pages" / "cover.jpeg", 600, 400)      # the same shape; the same bytes would be refused as a page
        code, out, _, output = self.build(cover="pages/cover.jpeg", pages=["pages/wide1.jpg", "pages/wide2.jpg"])
        self.assertEqual(code, 0, out)
        self.assertIn("Pages: 2, page size 300x200, orientation landscape", out)
        with zipfile.ZipFile(output) as archive:
            opf = archive.read("OEBPS/content.opf").decode("utf-8")
            self.assertIn('href="images/cover.jpeg" media-type="image/jpeg" properties="cover-image"', opf)
            self.assertIn('href="images/page-0001.jpg" media-type="image/jpeg"', opf)
            self.assertIn('<li><a href="page-0001.xhtml">Start</a></li>', archive.read("OEBPS/nav.xhtml").decode("utf-8"))

    def test_notes(self):
        png(self.tmp / "pages" / "square.png", 200, 200)
        code, out, _, _ = self.build(cover="pages/square.png", pages=["pages/p1.png", "pages/p2.png"])
        self.assertEqual(code, 0, out)
        self.assertIn("Note: the cover is 200x200, a different shape from the pages (160x256).", out)
        self.assertIn("Note: no page has \"text\", so each image has only its label or page number", out)
        code, out, _, _ = self.build(pages=[{"image": "pages/p1.png", "text": "Hello."}, "pages/p2.png", "pages/p3.png"])
        self.assertEqual(code, 0, out)
        self.assertIn("Note: 2 of 3 pages have no \"text\"; their alternative text", out)
        code, out, _, _ = self.build(pages=[{"image": "pages/p1.png", "text": "Hello."}, "pages/p2.png"])
        self.assertEqual(code, 0, out)
        self.assertIn("Note: 1 of 2 pages has no \"text\"; its alternative text", out)


class Refusals(Base):
    def refuse(self, expected, **changes):
        code, out, err, output = self.build(**changes)
        self.assertEqual(code, 2, out + err)
        self.assertIn(expected, err)
        self.assertFalse(output.exists(), "nothing is written when the input is refused")

    def test_bad_input_is_refused_and_nothing_is_written(self):
        png(self.tmp / "pages" / "big.png", 320, 512)
        (self.tmp / "pages" / "notes.txt").write_text("x", encoding="utf-8")
        (self.tmp / "pages" / "fake.png").write_bytes(b"not an image")
        self.refuse("\"title\" is missing", title=" ")
        self.refuse("cover: no image file given", cover=None)
        self.refuse("cover: file not found: pages/nope.png", cover="pages/nope.png")
        self.refuse("\"pages\" must be a list with at least one page", pages=[])
        self.refuse("page 2: file not found: pages/missing.png", pages=["pages/p1.png", "pages/missing.png"])
        self.refuse("page 1: pages/notes.txt is not a PNG or JPEG file", pages=["pages/notes.txt"])
        self.refuse("fake.png: not a PNG or JPEG file that can be read", pages=["pages/fake.png"])
        self.refuse("do not all have the same pixel size (160x256: pages 1, 2; 320x512: pages 3)",
                    pages=["pages/p1.png", "pages/p2.png", "pages/big.png"])
        self.refuse("\"identifier\" must be \"auto\" or start with urn:", identifier="978-0-00-000000-0")
        self.refuse("\"book_type\" must be", book_type="kids")
        self.refuse("\"orientation\" must be", orientation="sideways")
        self.refuse("\"date\" must look like", date="15 March 2026")
        self.refuse("\"date\" must look like", date="2026-99-99")
        self.refuse("\"identifier\" must be \"auto\" or start with urn:", identifier="urn:")
        self.refuse("\"language\" must be a language code", language="English, mostly")
        self.refuse("page 2 is the cover image", pages=["pages/p1.png", "pages/cover.png"])
        shutil.copy(self.tmp / "pages" / "cover.png", self.tmp / "pages" / "copy.png")
        self.refuse("page 1 is the cover image", pages=["pages/copy.png", "pages/p2.png"])
        jpeg_header(self.tmp / "pages" / "wrong.png", 160, 256)
        self.refuse("page 2: pages/wrong.png holds JPEG data under another file extension; rename it to .jpg",
                    pages=["pages/p1.png", "pages/wrong.png"])

    def test_command_line_refusals(self):
        code, _, err = run()
        self.assertEqual(code, 2)
        self.assertIn("Pass --config and --output, or --verify.", err)
        code, _, err = run("--config", self.tmp / "none.json", "--output", self.tmp / "x.epub")
        self.assertEqual(code, 2)
        self.assertIn("the config file cannot be read", err)
        (self.tmp / "broken.json").write_text("{ nope", encoding="utf-8")
        code, _, err = run("--config", self.tmp / "broken.json", "--output", self.tmp / "x.epub")
        self.assertEqual(code, 2)
        self.assertIn("not valid JSON", err)
        code, _, err = run("--config", self.config(), "--output", self.tmp / "x.epub", "--modified", "yesterday")
        self.assertEqual(code, 2)
        self.assertIn("--modified must look like", err)
        # An output path that cannot be written is not a traceback: nothing is built, exit code 2.
        code, out, err = run("--config", self.config(), "--output", self.tmp / "pages")
        self.assertEqual(code, 2, out + err)
        self.assertIn("the output file could not be written", err)
        self.assertNotIn("Traceback", err)
        # The output may not be one of the inputs: nothing is overwritten.
        config = self.config()
        before = config.read_bytes(), (self.tmp / "pages" / "p1.png").read_bytes()
        for target in (config, self.tmp / "pages" / "p1.png", self.tmp / "pages" / "cover.png"):
            code, out, err = run("--config", config, "--output", target)
            self.assertEqual(code, 2, out + err)
            self.assertIn("the output path is one of the input files", err)
        self.assertEqual(before, (config.read_bytes(), (self.tmp / "pages" / "p1.png").read_bytes()))
        link = self.tmp / "link.epub"
        try:
            os.link(self.tmp / "pages" / "p1.png", link)
        except (OSError, NotImplementedError, AttributeError):
            return      # no hard links on this file system
        code, out, err = run("--config", config, "--output", link)
        self.assertEqual(code, 2, out + err)
        self.assertIn("the output path is one of the input files", err)
        self.assertEqual(before[1], (self.tmp / "pages" / "p1.png").read_bytes())


class Verify(Base):
    def damaged(self, change):
        """Build a good book, rewrite one entry with `change`, return the verify output."""
        _, _, _, good = self.build()
        bad = self.tmp / "bad.epub"
        with zipfile.ZipFile(good) as source, zipfile.ZipFile(bad, "w") as target:
            for info in source.infolist():
                result = change(info.filename, source.read(info.filename))
                if result is not None:
                    target.writestr(info, result, compress_type=info.compress_type)
        return run("--verify", bad)

    def test_a_good_book_verifies(self):
        _, _, _, good = self.build()
        code, out, _ = run("--verify", good)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT: the file is consistent.", out)

    def test_damage_is_found(self):
        cases = [
            (lambda name, data: None if name == "OEBPS/images/page-0003.png" else data, "the manifest lists images/page-0003.png, which is not in the file"),
            (lambda name, data: data.replace(b"pre-paginated", b"reflowable") if name.endswith(".opf") else data, "rendition:layout is not pre-paginated"),
            (lambda name, data: data.replace(b'<itemref idref="page-0002" properties="rendition:page-spread-center"/>', b'<itemref idref="cover-image"/>')
             if name.endswith(".opf") else data, "the cover image must not be a page of its own in the spine"),
            (lambda name, data: data.replace(b"width=160, height=256", b"width=999, height=256") if name == "OEBPS/page-0002.xhtml" else data,
             "page-0002.xhtml: viewport width=999, height=256 differs from original-resolution"),
            (lambda name, data: data.replace(b"</div>", b"") if name == "OEBPS/page-0004.xhtml" else data, "page-0004.xhtml is not well-formed"),
            (lambda name, data: data.replace(b' properties="nav"', b"") if name.endswith(".opf") else data, "there must be exactly one navigation document"),
            (lambda name, data: data.replace(b'alt="Page 3"', b'alt=""') if name == "OEBPS/page-0003.xhtml" else data, "the image has no alternative text"),
            (lambda name, data: b"application/zip" if name == "mimetype" else data, "\"mimetype\" must be stored uncompressed and hold exactly application/epub+zip"),
            (lambda name, data: data.replace(MODIFIED.encode(), b"yesterday") if name.endswith(".opf") else data, "dcterms:modified is missing or not in the form"),
            (lambda name, data: re.sub(rb"\s*<dc:identifier[^>]*>.*?</dc:identifier>", b"", data) if name.endswith(".opf") else data, "dc:identifier is missing"),
            (lambda name, data: re.sub(rb"\s*<dc:title>.*?</dc:title>", b"", data) if name.endswith(".opf") else data, "dc:title is missing"),
            (lambda name, data: re.sub(rb"\s*<dc:language>.*?</dc:language>", b"", data) if name.endswith(".opf") else data, "dc:language is missing"),
            (lambda name, data: data.replace(b'name="original-resolution"', b'name="original-size"') if name.endswith(".opf") else data, "original-resolution is missing"),
            (lambda name, data: data.replace(b' properties="cover-image"', b"") if name.endswith(".opf") else data, "there must be exactly one cover image in the manifest"),
            (lambda name, data: re.sub(rb"\s*<itemref[^>]*/>", b"", data) if name.endswith(".opf") else data, "the spine is empty"),
            (lambda name, data: data.replace(b'<itemref idref="page-0003"', b'<itemref idref="page-0099"') if name.endswith(".opf") else data,
             "the spine names page-0099, which is not in the manifest"),
            (lambda name, data: data.replace(b'name="viewport"', b'name="viewpoint"') if name == "OEBPS/page-0002.xhtml" else data, "page-0002.xhtml has no viewport"),
            (lambda name, data: data.replace(b"<img ", b'<img src="images/page-0003.png" alt="again"/><img ') if name == "OEBPS/page-0003.xhtml" else data,
             "page-0003.xhtml must show exactly one image"),
            (lambda name, data: data.replace(b'src="images/page-0002.png"', b'src="images/none.png"') if name == "OEBPS/page-0002.xhtml" else data,
             "page-0002.xhtml shows images/none.png, which is not in the file"),
            (lambda name, data: data.replace(b' src="images/page-0002.png"', b"") if name == "OEBPS/page-0002.xhtml" else data, "page-0002.xhtml: the image has no src"),
            (lambda name, data: data.replace(b'src="images/page-0002.png"', b'src="images/cover.png"') if name == "OEBPS/page-0002.xhtml" else data,
             "page-0002.xhtml shows the cover image; the cover must not be repeated as a page"),
        ]
        for change, expected in cases:
            code, out, _ = self.damaged(change)
            self.assertEqual(code, 1, expected + "\n" + out)
            self.assertIn(expected, out)
            self.assertIn("The file is not consistent.", out)

    def test_damage_to_the_other_files_is_found(self):
        cases = [
            (lambda name, data: data.replace(b"</ol>", b"") if name == "OEBPS/nav.xhtml" else data, "nav.xhtml is not well-formed"),
            (lambda name, data: data.replace(b'href="page-0004.xhtml"', b'href="page-0099.xhtml"') if name == "OEBPS/nav.xhtml" else data,
             "nav.xhtml links to page-0099.xhtml, which is not in the manifest"),
            (lambda name, data: data.replace(b'src="page-0001.xhtml"', b'src="page-0099.xhtml"') if name == "OEBPS/toc.ncx" else data,
             "toc.ncx links to page-0099.xhtml, which is not in the manifest"),
            (lambda name, data: b"not an image at all" if name == "OEBPS/images/page-0002.png" else data,
             "images/page-0002.png does not hold the kind of image its media type says (image/png)"),
            (lambda name, data: re.sub(rb"\s*<dc:creator>.*?</dc:creator>", b"", data) if name.endswith(".opf") else data, "dc:creator is missing"),
            (lambda name, data: data.replace(b' href="style.css"', b"") if name.endswith(".opf") else data, "a manifest item has no href"),
        ]
        for change, expected in cases:
            code, out, err = self.damaged(change)
            self.assertEqual(code, 1, expected + "\n" + out + err)
            self.assertIn(expected, out)
            self.assertNotIn("Traceback", err)

    def test_an_entry_that_cannot_be_read_back_is_found(self):
        _, _, _, good = self.build()
        for entry in ("OEBPS/page-0002.xhtml", "OEBPS/images/page-0003.png"):
            data = bytearray(good.read_bytes())
            with zipfile.ZipFile(good) as archive:
                info = archive.getinfo(entry)
            name_length, extra_length = struct.unpack("<HH", data[info.header_offset + 26:info.header_offset + 30])
            start = info.header_offset + 30 + name_length + extra_length
            for position in range(start + info.compress_size // 2, start + info.compress_size // 2 + 4):
                data[position] ^= 0xFF      # damage the stored bytes of this one entry
            bad = self.tmp / "unreadable.epub"
            bad.write_bytes(bytes(data))
            code, out, err = run("--verify", bad)
            self.assertEqual(code, 1, entry + out + err)
            self.assertIn("is damaged and cannot be read back", out)
            self.assertIn("RESULT: 1 problem. The file is not consistent.", out)
            self.assertNotIn("Traceback", err)

    def central_entry(self, data, name):
        """Offset of the central directory record of one entry."""
        position = data.rfind(b"PK\x05\x06")
        start = struct.unpack("<I", data[position + 16:position + 20])[0]
        while data[start:start + 4] == b"PK\x01\x02":
            name_length, extra_length, comment_length = struct.unpack("<HHH", data[start + 28:start + 34])
            if data[start + 46:start + 46 + name_length] == name.encode():
                return start
            start += 46 + name_length + extra_length + comment_length
        raise AssertionError(f"{name} is not in the central directory")

    def test_damage_to_the_directory_of_the_archive_is_reported_without_a_traceback(self):
        _, _, _, good = self.build()
        original = good.read_bytes()
        cases = [("version needed to read the entry", 6, b"\xff\xff", "not a readable EPUB file"),
                 ("the flag that says the entry is encrypted", 8, b"\x01\x00", "is damaged and cannot be read back"),
                 ("a compression method that does not exist", 10, b"\x63\x00", "is damaged and cannot be read back")]
        for what, offset, value, expected in cases:
            data = bytearray(original)
            record = self.central_entry(data, "OEBPS/page-0002.xhtml")
            data[record + offset:record + offset + 2] = value
            bad = self.tmp / "directory.epub"
            bad.write_bytes(bytes(data))
            code, out, err = run("--verify", bad)
            self.assertEqual(code, 1, what + out + err)
            self.assertIn(expected, out, what)
            self.assertIn("The file is not consistent.", out, what)
            self.assertNotIn("Traceback", err, what)

    def test_an_error_nobody_listed_is_a_problem_too(self):
        _, _, _, good = self.build()
        with mock.patch.object(builder.zipfile.ZipFile, "infolist", side_effect=MemoryError("planted")):
            found, facts = builder.verify(good)
        self.assertEqual(len(found), 1)
        self.assertIn("the file could not be checked", found[0])
        self.assertIn("MemoryError: planted", found[0])
        self.assertEqual(facts, {})

    def test_the_builder_checks_what_it_built(self):
        output = self.tmp / "checked.epub"
        printed = io.StringIO()
        with mock.patch.object(builder, "verify", return_value=(["planted problem"], {})) as check, contextlib.redirect_stdout(printed):
            code = builder.main(["--config", str(self.config()), "--output", str(output), "--modified", MODIFIED])
        self.assertEqual(code, 1)
        check.assert_called_once_with(str(output))
        self.assertIn("PROBLEM  planted problem", printed.getvalue())
        self.assertIn("The file is not consistent.", printed.getvalue())

    def test_extra_file_and_wrong_mimetype(self):
        _, _, _, good = self.build()
        extra = self.tmp / "extra.epub"
        shutil.copy(good, extra)
        with zipfile.ZipFile(extra, "a") as archive:
            archive.writestr("OEBPS/notes.txt", "left behind")
        code, out, _ = run("--verify", extra)
        self.assertEqual(code, 1)
        self.assertIn("OEBPS/notes.txt is in the file but not in the manifest", out)
        with zipfile.ZipFile(extra, "a") as archive:
            archive.writestr("readme.txt", "outside the book folder")
        code, out, _ = run("--verify", extra)
        self.assertEqual(code, 1)
        self.assertIn("readme.txt is in the file but is not part of the book", out)
        wrong = self.tmp / "wrong.epub"
        with zipfile.ZipFile(good) as source, zipfile.ZipFile(wrong, "w", zipfile.ZIP_DEFLATED) as target:
            for info in reversed(source.infolist()):
                target.writestr(info.filename, source.read(info.filename))
        code, out, _ = run("--verify", wrong)
        self.assertEqual(code, 1)
        self.assertIn("the first entry is not \"mimetype\"", out)
        (self.tmp / "junk.epub").write_bytes(b"not a zip")
        code, out, _ = run("--verify", self.tmp / "junk.epub")
        self.assertEqual(code, 1)
        self.assertIn("not a readable EPUB file", out)


class ImageSize(Base):
    def test_png_and_jpeg_headers(self):
        png(self.tmp / "a.png", 1600, 2560)
        jpeg_header(self.tmp / "b.jpg", 2560, 1600)
        self.assertEqual(builder.image_size(self.tmp / "a.png"), (1600, 2560))
        self.assertEqual(builder.image_size(self.tmp / "b.jpg"), (2560, 1600))
        (self.tmp / "c.png").write_bytes(b"GIF89a")
        with self.assertRaises(builder.ConfigError):
            builder.image_size(self.tmp / "c.png")


class Example(unittest.TestCase):
    def test_the_example_config_is_valid_json_with_the_documented_keys(self):
        example = json.loads((ROOT / "skills" / "picture-book-epub" / "references" / "book.example.json").read_text(encoding="utf-8"))
        self.assertTrue({"title", "author", "language", "cover", "pages"} <= set(example))
        self.assertTrue(all("image" in page for page in example["pages"]))


if __name__ == "__main__":
    unittest.main()
