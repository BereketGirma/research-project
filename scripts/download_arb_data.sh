#!/bin/sh
set -eu

DATA_ROOT=${DATA_ROOT:-/workspace/data}
REPO_ID=${ARB_DATASET_REPO:-eyuansu71/agent_retrieval_bench}

mkdir -p "$DATA_ROOT/releases"

expected_sha256() {
    case "$1" in
        v2_edit2ripple) printf '%s\n' 'a174196d69b531d176a65c76fea928b3f1c893710baa4efccc48e901ff404b2c' ;;
        v2_trace2code) printf '%s\n' '19b252e8cfff42107fedc74005dbb6972f2970af33651ce0c1571546819e41c4' ;;
        v2_code2test) printf '%s\n' '387cdfb25835b176ba27707d43dc31cae6b31514231923af237ad04deef19c0b' ;;
        *) printf 'Unknown release: %s\n' "$1" >&2; exit 2 ;;
    esac
}

for release in v2_edit2ripple v2_trace2code v2_code2test; do
    if [ -f "$DATA_ROOT/benchmark/$release/manifest.json" ] \
        && [ -f "$DATA_ROOT/corpus/$release/corpus_manifest.jsonl" ]; then
        printf '%s is already present; skipping.\n' "$release"
        continue
    fi

    archive_name="agent_retrieval_bench_${release}.tar.zst"
    archive="$DATA_ROOT/releases/$release/$archive_name"
    printf 'Downloading %s from %s...\n' "$release" "$REPO_ID"
    hf download "$REPO_ID" \
        --repo-type dataset \
        --local-dir "$DATA_ROOT" \
        --include "releases/$release/*"

    expected=$(expected_sha256 "$release")
    actual=$(sha256sum "$archive" | awk '{print $1}')
    if [ "$actual" != "$expected" ]; then
        printf 'Checksum mismatch for %s: expected %s, got %s\n' \
            "$archive" "$expected" "$actual" >&2
        exit 1
    fi

    printf 'Extracting benchmark and corpus for %s...\n' "$release"
    zstd -dc "$archive" | tar -xf - -C "$DATA_ROOT" --wildcards \
        "./benchmark/$release/*" \
        "./corpus/$release/*"

    test -f "$DATA_ROOT/benchmark/$release/manifest.json"
    test -f "$DATA_ROOT/corpus/$release/corpus_manifest.jsonl"
done

printf 'All required ARB releases are available under %s.\n' "$DATA_ROOT"
