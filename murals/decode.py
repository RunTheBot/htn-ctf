from PIL import Image

def logic_byte(b: int) -> int:
    """
    b is an 8-bit value (0–255).  We map it into booleans RGB0…RGB7
    with RGB0 = bit7 (MSB), RGB7 = bit0 (LSB), then compute `out`.
    Returns 1 if out==True, else 0.
    """
    rgb = [bool((b >> (7 - i)) & 1) for i in range(8)]
    # inter1 = ((RGB1 and RGB2) or RGB4) and RGB3
    inter1 = ((rgb[1] and rgb[2]) or rgb[4]) and rgb[3]
    # out = ((not RGB0) and inter1)
    #       and (inter1 or (inter1 or (RGB5 and (RGB6 ^ RGB7))))
    out = ((not rgb[0]) and inter1) and (
        inter1 or (inter1 or (rgb[5] and (rgb[6] ^ rgb[7])))
    )
    return 1 if out else 0

def decode_strip_all_channels(
    path: str, channels: list[str] = ["r", "g", "b"]
) -> str:
    """
    Open the 1×N png at `path`. For each pixel, in the order of `channels`,
    run the 8-bit channel value through logic_byte() and collect all bits.
    Then group bits into bytes (MSB first) and return the ASCII string.
    """
    im = Image.open(path)
    w, h = im.size
    assert h == 1, "Image must be exactly 1 pixel tall!"
    bits: list[int] = []

    for x in range(w):
        pix = im.getpixel((x, 0))
        # pix is either an int or a tuple (r,g,b[,a])
        for ch in channels:
            if isinstance(pix, tuple):
                val = {"r": pix[0], "g": pix[1], "b": pix[2]}[ch]
            else:
                # single-channel image
                val = pix
            bits.append(logic_byte(val))

    # truncate so total bits is a multiple of 8
    bits = bits[: len(bits) - (len(bits) % 8)]

    # pack every 8 bits into one byte
    chars: list[str] = []
    for i in range(0, len(bits), 8):
        byte = 0
        for b in bits[i : i + 8]:
            byte = (byte << 1) | b
        chars.append(chr(byte))

    return "".join(chars)

if __name__ == "__main__":
    message = decode_strip_all_channels("2.png", channels=["r", "g", "b"])
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(message)
    print("Decoded text written to output.txt")