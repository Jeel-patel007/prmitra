import hashlib, hmac
from app.diff import annotate
from app.main import valid_signature

def test_added_lines():
    d = "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1,2 +1,2 @@\n x = 1\n-y = 2\n+y = 3\n"
    assert annotate(d)[1] == {("a.py", 2)}

def test_signature():
    good = "sha256=" + hmac.new(b"s", b"{}", hashlib.sha256).hexdigest()
    assert valid_signature(b"{}", good, "s")
    assert not valid_signature(b"{}", "sha256=bad", "s")
    assert not valid_signature(b"{}", good, "")
