# PDF and security

The rule for the PDFs is: **free to read, but not editable.** Everyone can open, print and copy text, also with a screen reader. Nobody should be able to change a book without this being noticed.

## Two PDFs for each book

| | `<Book> N5-N4.pdf` | `<Book> N5-N4 (PDF-A).pdf` |
|---|---|---|
| For | reading and printing | archives (PDF/A-2b) |
| Open, print, copy text, screen reader | ✓ | ✓ |
| Editing, comments, forms, page changes | blocked, AES-256 | not blocked: PDF/A forbids encryption |
| Signature and timestamp | ✓ | ✓ |

No PDF can stop every program. Some ignore the lock. That is why the **signature** matters more: after any change it is no longer valid.

## How a PDF is made

1. **Print.** Chrome prints the web page to A4 through Playwright, and the program adds the covers.
2. **Prepare.** [finish.py](../n5_n4/src/common/finish.py) adds title, licence and colour profile, as PDF/A needs them.
3. **Lock** the main PDF. The archive copy stays open.
4. **Sign** both. The signature allows no changes ("certified, no changes allowed").
5. **Timestamp.** DigiCert, or Sectigo if DigiCert does not answer, confirms when the file was signed. The service gets only a hash, never the book.
6. **Checksums.** `SHA256SUMS` lists every published file, and is signed with the same key. This protects the web pages, which cannot carry a signature of their own.

`finish.py` stops if no timestamp service answers. It then leaves the old PDF as it was.

## Certificate

The certificate is self-made (RSA 3072, valid until December 2036). PDF readers therefore call the signer "unknown". The fingerprint is what proves the origin:

```text
07:90:A6:91:2D:77:5A:BB:55:56:78:8A:91:3B:F3:1B:F0:D6:37:E3:E7:30:E2:E6:71:3C:30:D0:28:77:BE:C0
```

It must be the same in the [README](../README.md#is-my-copy-the-original), here and on the start page. `site.py` writes it into the start page.

The private key and the passwords are in `secret/`, only on the owner's computer. **Never commit, copy or print them.** A backup in a safe place is important: without the key, no new version can carry the same signature.

## Check the files

In `n5_n4`. This needs no key:

```powershell
python src/common/finish.py --check
```

Every line must begin with `ok`. The check covers signatures, timestamps, lock, PDF/A mark, page security and checksums. GitHub also tests the archive copies with veraPDF, the reference program for PDF/A.

## After a change

| You changed | Run in `n5_n4` |
|---|---|
| A web page, the start page, a licence | `python src/common/site.py`, then `python src/common/finish.py --sums` |
| A book | print it, then `python src/common/site.py` and `python src/common/finish.py grammar` (or `vocabulary`, or both) |

Never change a file in `release/` by hand: its checksum or signature would no longer fit.
