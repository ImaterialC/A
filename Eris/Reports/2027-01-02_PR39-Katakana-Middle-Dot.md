# Eris PR #39 middle dot fix

- **Changes** — [bd9a16a](https://github.com/ImaterialC/Eris/commit/bd9a16a0824afe9f16ea857e1d1e54e36e7bda79) updates `utf::ContainsJapanese` in `runtime/src/core/utf.cpp` and corrects its contract in `utf.h`. [Host CI on 999926a](https://github.com/ImaterialC/Eris/actions/runs/53250700375/job/164907073327) failed at `test_utf_and_text.cpp:45` because U+30FB falls inside the Katakana range. The filter now skips that character and continues scanning. Existing assertions remain intact.
- **Test Focus** — Expect false for `・` and `A・B`, true for `・カ` and `・冒険`. Check English labels with `【CHAIN】` and halfwidth Kana.
- **Remaining Chores** — Verify Host Core Tests (ASan/UBSan), Android builds and compiler parity on the new PR head. All are unverified at handoff. No local tests, lint or documentation pass run.
