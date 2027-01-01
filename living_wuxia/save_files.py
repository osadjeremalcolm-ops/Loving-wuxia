"""Private standalone campaign and character journals. The filename chooses how to write."""

import errno
import gzip
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
import zlib

from .campaign import CharacterDraft
from .chronicle import Chronicle


def read_journal(path: Path) -> str:
    """Trust the header so renamed files and earlier plain .gz saves both work."""
    data = path.read_bytes()
    if data.startswith(b"\x1f\x8b"):
        try:
            data = gzip.decompress(data)
        except (gzip.BadGzipFile, EOFError, zlib.error) as exc:
            raise ValueError("incomplete or damaged gzip journal") from exc
    return data.decode("utf-8")


def _copy_exclusively(path, payload):
    """Filesystems without hard links still require exclusive creation and readback."""
    with open(path, "x+b", opener=lambda name, flags: os.open(name, flags, 0o600)) as out:
        created = os.fstat(out.fileno())
        try:
            out.write(payload)
            out.flush()
            os.fsync(out.fileno())
            out.seek(0)
            if out.read() != payload:
                raise OSError("incomplete private save")
        except BaseException:
            out.close()
            if path.exists() and os.path.samestat(path.lstat(), created):
                path.unlink()
            raise


def save_new(session: Chronicle | CharacterDraft, path: Path) -> None:
    """Publish only a verified journal. Never replace another keeper's save."""
    path = Path(path)
    compact = path.name.lower().endswith(".json.gz")
    expected = session.dumps(compact=compact)
    payload = expected.encode("utf-8")
    if compact:
        payload = gzip.compress(payload, compresslevel=3, mtime=0)
    staged = NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(staged.name)
    try:
        with staged:
            staged.write(payload)
            staged.flush()
            os.fsync(staged.fileno())
        recovered = read_journal(temp)
        if recovered != expected or type(session).loads(recovered).dumps(compact=compact) != expected:
            raise ValueError("save did not round-trip")
        try:
            os.link(temp, path)
        except OSError as exc:
            if exc.errno not in (errno.EPERM, errno.ENOSYS, errno.EOPNOTSUPP, errno.EXDEV):
                raise
            _copy_exclusively(path, payload)
    finally:
        temp.unlink(missing_ok=True)
