"""Command line entry point: `youtubeslop run gameplay_story`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import Settings
from .pipeline import Pipeline
from .providers import make_renderer, make_script_writer, make_tts, make_uploader
from .templates import TemplateError, find_template, list_templates, load_template


def _cmd_run(args: argparse.Namespace) -> int:
    settings = Settings.load(args.env_file)
    template = load_template(find_template(args.template, Path(args.templates_dir)))

    writer_name = "fake" if args.dry_run else (args.script or settings.script_provider)
    tts_name = "fake" if args.dry_run else (args.tts or settings.tts_provider)
    upload = not (args.dry_run or args.no_upload)

    pipeline = Pipeline(
        writer=make_script_writer(writer_name, settings),
        tts=make_tts(tts_name, settings),
        renderer=make_renderer(),
        uploader=make_uploader(settings.uploader if upload else "none", settings),
        output_dir=Path(args.output_dir) if args.output_dir else settings.output_dir,
    )
    result = pipeline.run(template, seed=args.seed, upload=upload)
    print(f"Done: {result.video_path}")
    return 0


def _cmd_templates(args: argparse.Namespace) -> int:
    for path in list_templates(Path(args.templates_dir)):
        try:
            t = load_template(path)
            print(f"{t.id:24} {t.format:9} {t.min_seconds}-{t.max_seconds}s  {t.name}")
        except TemplateError as exc:
            print(f"{path.name:24} INVALID: {exc}")
    return 0


def _cmd_auth_youtube(args: argparse.Namespace) -> int:
    from .upload.youtube import authorize

    settings = Settings.load(args.env_file)
    authorize(settings.youtube_client_secrets_file, settings.youtube_token_file)
    print(f"Signed in. Token saved to {settings.youtube_token_file}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="youtubeslop", description=__doc__)
    parser.add_argument("--env-file", default=".env")
    parser.add_argument("--templates-dir", default="templates")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Make (and by default upload) one video from a template")
    run.add_argument("template", help="Template id (file name in templates/) or a YAML path")
    run.add_argument("--seed", type=int, help="Fix the random choices to reproduce a run")
    run.add_argument(
        "--dry-run",
        action="store_true",
        help="Use offline fake script and voice, and skip the upload",
    )
    run.add_argument("--no-upload", action="store_true", help="Render but don't upload")
    run.add_argument("--script", choices=["anthropic", "fake"], help="Override SCRIPT_PROVIDER")
    run.add_argument("--tts", choices=["elevenlabs", "fake"], help="Override TTS_PROVIDER")
    run.add_argument("--output-dir", help="Override OUTPUT_DIR")
    run.set_defaults(func=_cmd_run)

    templates = sub.add_parser("templates", help="List available templates")
    templates.set_defaults(func=_cmd_templates)

    auth = sub.add_parser("auth-youtube", help="Sign in to YouTube once and save the token")
    auth.set_defaults(func=_cmd_auth_youtube)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (TemplateError, FileNotFoundError, ValueError, NotImplementedError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
