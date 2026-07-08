from pathlib import Path


ASCII = "".join(chr(code) for code in range(0x20, 0x7F))
PUNCTUATION = "，。！？：；、“”‘’（）《》【】—…·￥％＋－×÷"
FULLWIDTH = (
    "　"
    "！＂＃＄％＆＇（）＊＋，－．／"
    "０１２３４５６７８９"
    "：；＜＝＞？＠"
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ"
    "［＼］＾＿｀"
    "ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ"
    "｛｜｝～"
)


def gb2312_chars() -> str:
    chars = []
    for high in range(0xB0, 0xF8):
        for low in range(0xA1, 0xFF):
            try:
                chars.append(bytes((high, low)).decode("gb2312"))
            except UnicodeDecodeError:
                continue
    return "".join(chars)


def unique_chars(text: str) -> str:
    seen = set()
    result = []
    for char in text:
        if char not in seen:
            seen.add(char)
            result.append(char)
    return "".join(result)


def main() -> None:
    out = Path(__file__).with_name("gb2312_chars.txt")
    ranges_out = Path(__file__).with_name("gb2312_ranges.txt")
    chars = unique_chars(ASCII + PUNCTUATION + FULLWIDTH + gb2312_chars())
    out.write_text(chars, encoding="utf-8", newline="")

    codepoints = sorted(ord(char) for char in chars)
    ranges = []
    start = prev = codepoints[0]
    for codepoint in codepoints[1:]:
        if codepoint == prev + 1:
            prev = codepoint
            continue
        ranges.append((start, prev))
        start = prev = codepoint
    ranges.append((start, prev))

    ranges_text = ",".join(
        f"0x{start:04X}" if start == end else f"0x{start:04X}-0x{end:04X}"
        for start, end in ranges
    )
    ranges_out.write_text(ranges_text, encoding="ascii", newline="")
    print(f"wrote {out} ({len(chars)} chars)")
    print(f"wrote {ranges_out} ({len(ranges)} ranges)")


if __name__ == "__main__":
    main()
