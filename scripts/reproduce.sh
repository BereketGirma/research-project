#!/bin/sh
set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
DATA_ROOT=${DATA_ROOT:-$PROJECT_ROOT/data}
RESULTS_DIR=${RESULTS_DIR:-$PROJECT_ROOT/results/reproduction}
PUBLISHED_RESULTS_DIR=${PUBLISHED_RESULTS_DIR:-$PROJECT_ROOT/results}
PYTHON=${PYTHON:-python}

export DATA_ROOT RESULTS_DIR
mkdir -p "$RESULTS_DIR"
cd "$PROJECT_ROOT"

run_tests() {
    "$PYTHON" -m unittest discover -s tests -v
    "$PYTHON" -m py_compile experiments/*.py src/retrieval/*.py src/tasks/*.py
    smoke_dir=$(mktemp -d)
    trap 'rm -rf "$smoke_dir"' EXIT HUP INT TERM
    "$PYTHON" experiments/run_cross_task_retrieval.py trace2code bm25 \
        --limit 1 \
        --output "$smoke_dir/trace2code_bm25.csv"
}

run_bm25() {
    "$PYTHON" experiments/run_bm25.py \
        --output "$RESULTS_DIR/bm25_edit2ripple_all.csv" \
        --summary "$RESULTS_DIR/bm25_edit2ripple_summary.json"
    "$PYTHON" experiments/run_cross_task_retrieval.py trace2code bm25 \
        --output "$RESULTS_DIR/trace2code_bm25_all.csv" --resume
    "$PYTHON" experiments/run_cross_task_retrieval.py code2test bm25 \
        --output "$RESULTS_DIR/code2test_bm25_all.csv" --resume
}

run_semantic() {
    "$PYTHON" experiments/run_semantic.py \
        --limit 58 \
        --output "$RESULTS_DIR/semantic_edit2ripple_all.csv" \
        --summary "$RESULTS_DIR/semantic_edit2ripple_summary.json"
    "$PYTHON" experiments/run_cross_task_retrieval.py trace2code semantic \
        --output "$RESULTS_DIR/trace2code_semantic_all.csv" --resume
    "$PYTHON" experiments/run_cross_task_retrieval.py code2test semantic \
        --output "$RESULTS_DIR/code2test_semantic_all.csv" --resume
}

run_hybrid() {
    "$PYTHON" experiments/run_hybrid.py \
        --bm25 "$RESULTS_DIR/bm25_edit2ripple_all.csv" \
        --semantic "$RESULTS_DIR/semantic_edit2ripple_all.csv" \
        --output "$RESULTS_DIR/hybrid_edit2ripple_all.csv" \
        --summary "$RESULTS_DIR/hybrid_edit2ripple_summary.json"
    "$PYTHON" experiments/run_cross_task_retrieval.py trace2code hybrid \
        --bm25 "$RESULTS_DIR/trace2code_bm25_all.csv" \
        --semantic "$RESULTS_DIR/trace2code_semantic_all.csv" \
        --output "$RESULTS_DIR/trace2code_hybrid_all.csv" --resume
    "$PYTHON" experiments/run_cross_task_retrieval.py code2test hybrid \
        --bm25 "$RESULTS_DIR/code2test_bm25_all.csv" \
        --semantic "$RESULTS_DIR/code2test_semantic_all.csv" \
        --output "$RESULTS_DIR/code2test_hybrid_all.csv" --resume
}

run_analysis() {
    "$PYTHON" experiments/analyze_cross_task.py
}

verify_results() {
    "$PYTHON" scripts/verify_reproduction.py \
        --expected "$PUBLISHED_RESULTS_DIR/cross_task_retrieval_summary.csv" \
        --actual "$RESULTS_DIR/cross_task_retrieval_summary.csv"
}

stage=${1:-test}
case "$stage" in
    data) scripts/download_arb_data.sh ;;
    test) run_tests ;;
    bm25) run_bm25 ;;
    semantic) run_semantic ;;
    hybrid) run_hybrid ;;
    analyze) run_analysis ;;
    verify) verify_results ;;
    all)
        scripts/download_arb_data.sh
        run_tests
        run_bm25
        run_semantic
        run_hybrid
        run_analysis
        verify_results
        ;;
    *)
        printf 'Usage: %s {data|test|bm25|semantic|hybrid|analyze|verify|all}\n' "$0" >&2
        exit 2
        ;;
esac
