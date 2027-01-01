"""Only transport changes. The campaign and the draft still own verification."""

from contextlib import redirect_stderr, redirect_stdout
import errno
import gzip
from io import StringIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import CharacterDraft, Chronicle, OriginDraft, new_campaign
from living_wuxia.__main__ import main, save_new
from living_wuxia.save_files import read_journal


class SavedFileTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.file = self.root / "first.json.gz"

    def cli(self, *arguments, reject=False):
        output, errors = StringIO(), StringIO()
        with patch("sys.argv", ["rpg", *map(str, arguments)]), redirect_stdout(output), redirect_stderr(errors):
            if reject:
                with self.assertRaises(SystemExit) as ex:
                    main()
                self.assertEqual(ex.exception.code, 2)
                self.assertFalse(output.getvalue())
                return errors.getvalue()
            main()
        return output.getvalue()

    def test_compact_deterministic_private_gzip_and_default_canonical_json(self):
        c = new_campaign(seed=4)
        c.tell("player", "name", "Wen", "江湖")
        plain, second = self.root / "first.json", self.root / "SECOND.JSON.GZ"
        with patch.object(Chronicle, "loads", wraps=Chronicle.loads) as replay:
            save_new(c, self.file)
            self.assertEqual(replay.call_count, 1)
        save_new(c, plain)
        save_new(c, second)
        raw = self.file.read_bytes()
        self.assertEqual(raw, second.read_bytes())
        self.assertEqual(raw[4:8], bytes(4))
        self.assertLess(len(raw), len(plain.read_bytes()))
        self.assertEqual(plain.read_text(encoding="utf-8"), c.dumps())
        self.assertEqual(gzip.decompress(raw).decode(), c.dumps(compact=True))
        self.assertEqual(Chronicle.loads(read_journal(self.file)).dumps(), c.dumps())
        if os.name == "posix":
            for path in (self.file, plain, second):
                self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_read_by_content_across_extensions(self):
        c = new_campaign(seed=3)
        renamed = self.root / "no-extension"
        save_new(c, self.file)
        self.file.rename(renamed)
        self.file.write_text(c.dumps(), encoding="utf-8")
        for path in (renamed, self.file):
            self.assertEqual(self.cli("--resume", path), c.scenes.inspect() + "\n")

    def test_commands_mix_plain_and_compressed_files_and_compare_histories(self):
        latest = self.root / "after.json"
        brief = self.root / "view.html"
        self.cli("--new", "--seed", 11, "--save", self.file)
        first = self.file.read_bytes()
        end = self.cli("--journey", self.file, "--way", "guard", "--panel", "auto", "--save", latest)
        change = self.cli("--resume", latest, "--panel", "changes", "--since", self.file)
        self.assertIn("Stamina", change)
        self.assertTrue(end.startswith(change.strip()))
        self.cli("--resume", self.file, "--folio", brief)
        self.assertIn("Living Wuxia", brief.read_text(encoding="utf-8"))
        self.assertEqual(first, self.file.read_bytes())

    def test_each_draft_type_supports_compression_and_entry(self):
        for region, expected in (("tern", CharacterDraft), ("crown", OriginDraft)):
            draft = self.root / (region + ".json.gz")
            played = self.root / (region + "-life.json.gz")
            self.cli("--create", "--origin", region, "--choose", "name", "Yun", "--save", draft)
            self.assertIs(type(CharacterDraft.loads(read_journal(draft))), expected)
            start = self.cli("--create", draft, "--enter", "--seed", 4, "--save", played)
            self.assertEqual(start, self.cli("--resume", played))
            self.cli("--create", played, reject=True)

    def test_truncation_bad_crc_and_damaged_json_never_write_a_turn(self):
        after = self.root / "after.json.gz"
        raw = gzip.compress(new_campaign(seed=4).dumps().encode())
        for data in (raw[:-3], raw[:-5] + b"xxxxx", b"\x1f\x8b", b"\x1f\x8b" + b"!" * 25,
                     gzip.compress(b"not-json"), gzip.compress(b"\xff"),
                     gzip.compress(b'{"format":"lw-1","events":[],"events":[]}')):
            self.file.write_bytes(data)
            self.cli("--journey", self.file, "--way", "rest", "--save", after, reject=True)
            self.assertEqual(self.file.read_bytes(), data)
            self.assertFalse(after.exists())

    def test_failed_verification_cannot_publish_a_partial_file(self):
        c = new_campaign(seed=4)
        with patch.object(Chronicle, "loads", side_effect=ValueError("invalid replay")):
            with self.assertRaises(ValueError):
                save_new(c, self.file)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_competing_writer_keeps_its_file(self):
        c = new_campaign(seed=4)
        self.file.write_bytes(b"another keeper's record")
        with self.assertRaises(FileExistsError):
            save_new(c, self.file)
        self.assertEqual(self.file.read_bytes(), b"another keeper's record")
        self.assertEqual(list(self.root.iterdir()), [self.file])

    def test_without_hardlinks_still_exclusive_and_owner_only(self):
        c = new_campaign(seed=4)
        with patch("living_wuxia.save_files.os.link", side_effect=OSError(errno.EOPNOTSUPP, "links")):
            save_new(c, self.file)
            with self.assertRaises(FileExistsError):
                save_new(c, self.file)
        self.assertEqual(Chronicle.loads(read_journal(self.file)).dumps(), c.dumps())
        self.assertEqual(list(self.root.iterdir()), [self.file])
        if os.name == "posix":
            self.assertEqual(self.file.stat().st_mode & 0o077, 0)
