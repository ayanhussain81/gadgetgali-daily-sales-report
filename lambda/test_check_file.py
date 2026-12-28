"""Offline check with a fake S3 client: python test_check_file.py"""
import io, sys, types
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
class NoSuchKey(Exception): pass
class FakeS3:
    exceptions = types.SimpleNamespace(NoSuchKey=NoSuchKey)
    def get_object(self, Bucket, Key):
        name = Key.split("/")[-1]
        for folder in ("orders", "bad_file"):
            if (DATA / folder / name).exists():
                return {"Body": io.BytesIO((DATA / folder / name).read_bytes())}
        raise NoSuchKey
sys.modules["boto3"] = types.SimpleNamespace(client=lambda _: FakeS3())
from check_file import lambda_handler

run = lambda d: lambda_handler({"bucket": "b", "run_date": d}, None)
assert run("2026-12-01") == {"ok": True, "reason": ""}
assert "unit_price" in run("2026-12-08")["reason"]
assert "not found" in run("2026-12-09")["reason"]
try:
    run("2026-12-01' OR 1=1"); raise SystemExit("a bad date should fail")
except ValueError:
    pass
print("all checks passed")
