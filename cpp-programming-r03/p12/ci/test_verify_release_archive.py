"""Public-safe test data only. No instructor package or answers."""
import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from verify_release_archive import verify

STUDENT_ZIP = Path(__file__).resolve().parents[1] / "CPP_Programming_KO_R03_P12_Student.zip"
STUDENT_SHA = "b597fe63daae2919a2db9f6e8f9d7b0fcc48f23951bafbeece8a1d4e66c04899"


class TestReleaseGate(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.parts = self.root / "parts"
        self.parts.mkdir()
        self.out = self.root / "assets"
        self.archive = "fixture.zip"
        self.members = [f"sample_{i}.txt" for i in range(6)]
        source = self.root / self.archive
        with zipfile.ZipFile(source, "w") as z:
            for i, name in enumerate(self.members):
                z.writestr(name, f"synthetic public fixture {i}\n" * 30)
        self.data = source.read_bytes()
        self.digest = hashlib.sha256(self.data).hexdigest()
        self.split(self.data, 53)

    def split(self, data, count):
        for p in self.parts.iterdir():
            p.unlink()
        for i in range(count):
            (self.parts / f"{self.archive}.part{i:03d}").write_bytes(
                data[(len(data)*i)//count:(len(data)*(i+1))//count]
            )

    def run_gate(self, digest=None, members=None):
        verify(self.parts, self.archive, digest or self.digest, 53, self.out,
               self.members if members is None else members)

    def test_53_parts_and_6_members(self):
        self.run_gate()
        self.assertEqual((self.out / self.archive).read_bytes(), self.data)
        for i, name in enumerate(self.members):
            self.assertEqual((self.out / name).read_text(), f"synthetic public fixture {i}\n" * 30)

    def test_missing_part(self):
        (self.parts / f"{self.archive}.part009").unlink()
        with self.assertRaises(ValueError):
            self.run_gate()
        self.assertFalse(self.out.exists())

    def test_corrupted_part(self):
        p = self.parts / f"{self.archive}.part009"
        p.write_bytes(p.read_bytes() + b"x")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.run_gate()
        self.assertFalse(self.out.exists())

    def test_missing_member(self):
        with self.assertRaisesRegex(ValueError, "missing or ambiguous"):
            self.run_gate(members=["absent.txt"])
        self.assertFalse(self.out.exists())

    def test_invalid_zip_even_with_matching_hash(self):
        invalid = b"not a ZIP" * 100
        self.split(invalid, 53)
        with self.assertRaises(zipfile.BadZipFile):
            self.run_gate(digest=hashlib.sha256(invalid).hexdigest())
        self.assertFalse(self.out.exists())

    def test_refuses_overwrite(self):
        self.out.mkdir()
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            self.run_gate()

    def test_real_public_student_zip(self):
        data = STUDENT_ZIP.read_bytes()
        self.archive = STUDENT_ZIP.name
        self.split(data, 53)
        self.run_gate(digest=STUDENT_SHA, members=[])
        self.assertEqual((self.out / self.archive).read_bytes(), data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
