from __future__ import annotations

import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from .config import DEFAULT_SETTINGS
from .ingest import build_index, estimate_index
from .qa import query_index
from .visualize import visualize_graph


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="graphrag")
    sub = parser.add_subparsers(dest="cmd", required=True)

    ingest = sub.add_parser("ingest", help="Ingest markdown notes and build index")
    ingest.add_argument(
        "--notes-dir",
        default=str(DEFAULT_SETTINGS.notes_dir),
        help="Notes directory",
    )
    ingest.add_argument(
        "--out",
        default=str(DEFAULT_SETTINGS.data_dir / "index.json"),
        help="Output index path",
    )
    ingest.add_argument(
        "--max-chars",
        type=int,
        default=DEFAULT_SETTINGS.chunk_max_chars,
        help="Max chars per chunk",
    )
    ingest.add_argument(
        "--include",
        nargs="*",
        help="Specific note filenames to include",
    )

    estimate = sub.add_parser("estimate", help="Estimate LLM calls and chunk counts")
    estimate.add_argument(
        "--notes-dir",
        default=str(DEFAULT_SETTINGS.notes_dir),
        help="Notes directory",
    )
    estimate.add_argument(
        "--max-chars",
        type=int,
        default=DEFAULT_SETTINGS.chunk_max_chars,
        help="Max chars per chunk",
    )

    query = sub.add_parser("query", help="Ask a question")
    query.add_argument("question", help="Question text")
    query.add_argument(
        "--index",
        default=str(DEFAULT_SETTINGS.data_dir / "index.json"),
        help="Index path",
    )
    query.add_argument("--top-k", type=int, default=DEFAULT_SETTINGS.top_k)
    query.add_argument("--graph-hops", type=int, default=DEFAULT_SETTINGS.graph_hops)
    query.add_argument("--show-sources", action="store_true")

    visualize = sub.add_parser("visualize", help="Render graph to HTML")
    visualize.add_argument(
        "--index",
        default=str(DEFAULT_SETTINGS.data_dir / "index.json"),
        help="Index path",
    )
    visualize.add_argument(
        "--out",
        default=str(DEFAULT_SETTINGS.data_dir / "graph.html"),
        help="Output HTML path",
    )

    return parser


def main() -> None:
    load_dotenv()
    parser = _build_parser()
    args = parser.parse_args()

    if args.cmd == "ingest":
        notes_dir = Path(args.notes_dir)
        out_path = Path(args.out)
        build_index(notes_dir, out_path, args.max_chars, include_files=args.include)
        print(f"Index saved to {out_path}")
        return

    if args.cmd == "estimate":
        notes_dir = Path(args.notes_dir)
        stats = estimate_index(notes_dir, args.max_chars)
        print(
            "files={files} sections={sections} chunks={chunks} words={words} "
            "chars={chars} est_tokens={est_tokens} extraction_calls={est_extraction_calls} "
            "embedding_calls={est_embedding_calls}".format(**stats)
        )
        return

    if args.cmd == "query":
        index_path = Path(args.index)
        answer, sources = query_index(
            index_path,
            args.question,
            top_k=args.top_k,
            graph_hops=args.graph_hops,
        )
        print(answer)
        if args.show_sources:
            print("\nSources:")
            print(json.dumps(sources, indent=2, ensure_ascii=True))
        return

    if args.cmd == "visualize":
        index_path = Path(args.index)
        out_path = Path(args.out)
        visualize_graph(index_path, out_path)
        print(f"Wrote {out_path}")
        return


if __name__ == "__main__":
    main()
