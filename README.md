# Localisation Delta Check

A read-only check for duplicate keys introduced by an export of a single Hearts of Iron IV localisation file. Compare the file you supplied to the exporter with the file it produced. A pre-existing duplicate does not fail the check unless the export adds yet another occurrence of that key.

```sh
python loc_delta.py before.yml after.yml
python -m unittest -v
```

A key present once before and twice afterwards yields its key name, prior count, and both line numbers in the output file. Values are not included. Exit codes: **0** no new duplicates, **1** new duplicate occurrences, **2** unreadable input, missing header or language mismatch.

Works with Python 3.10+ standard library, UTF-8 with or without BOM, optional indentation and optional numeric entry versions. This checks recognised quoted key lines only. It is not a general YAML parser, a check for all file-format errors, a cross-file mod override resolver, or a check for changes to translated values. It never reads the game or writes either input.

The included fixtures are synthetic. This is a standalone checker, not a patch to a game or editor.
