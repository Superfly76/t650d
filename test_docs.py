"""Lightweight README encoding and structure checks (standard library only)."""
from pathlib import Path

README = Path(__file__).with_name("README.md")
raw = README.read_bytes()
text = raw.decode("utf-8")  # Raises UnicodeDecodeError if the file is not valid UTF-8.

assert not raw.startswith(b"\xef\xbb\xbf"), "README.md should be UTF-8 without a BOM"
assert "[中文说明](#中文说明)" in text, "Chinese section link is missing or incorrect"
assert "## 中文说明" in text, "Chinese section heading is missing"

required_phrases = (
    "罗技 T650 无线充电式触控板",
    "双指滚动",
    "高分辨率滚动",
    "自动重新连接",
    "安装说明",
)
for phrase in required_phrases:
    assert phrase in text, "README.md is missing expected Chinese content: " + phrase

# These fingerprints catch the UTF-8-as-legacy-code-page mojibake that affected this section.
known_mojibake = ("涓枃", "鏄粰", "鍙屾寚", "瀹夎", "锛")
for fragment in known_mojibake:
    assert fragment not in text, "README.md contains a known mojibake fragment: " + fragment

# Private-use characters and replacement characters are not expected in this README.
for char in text:
    codepoint = ord(char)
    in_private_use_area = (
        0xE000 <= codepoint <= 0xF8FF
        or 0xF0000 <= codepoint <= 0xFFFFD
        or 0x100000 <= codepoint <= 0x10FFFD
    )
    assert not in_private_use_area, "README.md contains a private-use character"
    assert codepoint != 0xFFFD, "README.md contains a Unicode replacement character"

print("all documentation checks passed")
