# Two-file class and string-pointer fixture

Copy `project.txt`, `main.cpp`, `lib.cpp` and `box.h` into `files/`, then click the green flag. The Scratch compiler creates two COFF objects and links a native x64 EXE; the pure Scratch VM executes the same image. Expected output:

```text
BCD3
AB2
00
6568
BB88
6765
35090
```

The fixture exercises the 7-Zip-derived `Mid` and `Left` method bodies with a bounded fixed-buffer test class. It is not the complete 7-Zip `AString`.
