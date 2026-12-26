import pathlib
import tempfile
import unittest

from package import HEADERS, validate


class PackageTest(unittest.TestCase):
    def test_invalid_results(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "results.csv"
            for row in ("", "broken", "2026-01-01,A,B,1,NA,C,D,E,TRUE"):
                with self.subTest(row=row), self.assertRaises(ValueError):
                    path.write_text(HEADERS[path.name] + "\n" + row)
                    validate(path)


if __name__ == "__main__":
    unittest.main()
