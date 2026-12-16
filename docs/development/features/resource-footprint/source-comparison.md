# Adoption source comparison

Compare the commit introducing the footprint record to its first parent. On a fresh checkout these commands locate that pair and reproduce its maintenance counts.

```bash
candidate=$(git log --diff-filter=A -1 --format=%H -- tools/validation/footprint.py)
git diff --name-status "$candidate^" "$candidate"
git diff --numstat "$candidate^" "$candidate"
git diff --exit-code "$candidate^" "$candidate" -- crates apps bindings Cargo.toml Cargo.lock VERSION
```

The last comparison covers the product sources, language bindings, root Rust dependency declarations and product version. The resulting changed-file count in that scope is zero. The changed release verifier reads observation summaries during package verification. It adds no application dependency. The QA feature calls the Python standard library and the existing ARC reader. The number of changed product paths is a calculation over Git objects. It provides no measurement of runtime memory or installed bytes.
