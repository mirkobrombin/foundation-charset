# charset

Reads and writes old sets of characters for Foundation programs: letters, web pages and files that are not UTF-8.

- `Find` finds a set by one of its names, such as `latin1`, `windows-1251`, `shift_jis`, `gb18030` or `euc-kr`.
- `Decode` reads bytes as characters. What stands for none becomes U+FFFD, and `Faults` counts it.
- `NewDecoder` reads bytes that come in pieces, which may end within a character.
- `Encode` writes characters as bytes, and tells when one of them has no bytes. `EncodeForHtml` writes such ones as `&#number;`.
- `NewEncoder` writes many texts with the same table.
- `Sniff` looks for the mark at the start of UTF-8 and UTF-16.

It knows all 40 sets of the Encoding Standard, which browsers follow, with the same names, the same tables and the same way to go
on after a fault. Only UTF-16 is different: `Encode` writes it, while browsers write UTF-8 in its place.

## Use

```
dependency charset ^0.1.0 registry foundation
dependency octets ^0.1.2 registry foundation
```

```foundation
import charset
import octets

fn main() i32 {
    const cyrillic = charset.Find("windows-1251") else {
        return 1
    }
    const data = octets.FromHex("cff0e8e2e5f2") else {
        return 1
    }
    const read = charset.Decode(data, cyrillic)
    print(read.Text)
    const back = charset.Encode(read.Text, cyrillic) else {
        return 1
    }
    print(back.Hex())
    0
}
```

`gen/main.py` writes the tables from the files of the standard. The vectors in `testdata` come from `encoding_rs`, and the package
gives the same as it for every character and for millions of bytes by chance.

## License

MIT OR Apache-2.0.
