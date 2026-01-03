"""
Expense Pipeline - Command Line Interface
==========================================

Run expense processing from the command line.

Usage:
    python -m expense_pipeline.cli --help
    python -m expense_pipeline.cli --download --parse --export
    python -m expense_pipeline.cli --pipeline  # Full pipeline
"""

import argparse
import sys
from pathlib import Path

from .config import settings
from .services import EmailService, ParserService


def print_header(title: str):
    """Print a section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_stats(stats: dict):
    """Print parsing statistics."""
    print(f"\n📈 Summary:")
    print(f"   Total transactions: {stats['total']}")
    print(f"   Included in calc:   {stats['included']}")
    print(f"   Excluded from calc: {stats['excluded']}")
    print(f"   Employee card:      {stats['employee_card']}")

    if stats.get("by_source"):
        print(f"\n📦 By Source:")
        for source, data in stats["by_source"].items():
            print(f"   {source}: {data['total']} total, {data['included']} included, {data['employee']} employee")

    if stats.get("exclusion_reasons"):
        print(f"\n🚫 Exclusion Reasons:")
        for reason, count in sorted(stats["exclusion_reasons"].items(), key=lambda x: -x[1]):
            print(f"   {reason}: {count}")


def cmd_download(args):
    """Download expense files from email."""
    print_header("📧 Downloading from Email")

    if not settings.gmail_app_password:
        print("❌ Gmail credentials not configured. Set GMAIL_APP_PASSWORD in .env")
        return False

    try:
        with EmailService() as service:
            downloaded = service.download_expense_files()

            if downloaded:
                for file in downloaded:
                    print(f"\n📥 Downloaded: {file.source}")
                    print(f"   📁 File: {file.filename}")
                    print(f"   📧 Subject: {file.email_subject[:50]}...")
                    print(f"   📅 Date: {file.email_date}")

                print(f"\n✅ Downloaded {len(downloaded)} files")
            else:
                print("⚠️ No expense files found in email")

            return True

    except Exception as e:
        print(f"❌ Download failed: {e}")
        return False


def cmd_parse(args):
    """Parse expense files."""
    print_header("📊 Parsing Expense Files")

    service = ParserService()

    try:
        providers = args.providers if args.providers else None
        transactions = service.parse_all(providers)

        if transactions:
            stats = service.get_stats()
            print_stats(stats)
            print(f"\n✅ Parsed {len(transactions)} transactions")
            return True, transactions
        else:
            print("⚠️ No transactions found")
            return False, []

    except Exception as e:
        print(f"❌ Parse failed: {e}")
        return False, []


def cmd_export(args, transactions=None):
    """Export transactions to CSV."""
    print_header("💾 Exporting to CSV")

    if transactions is None:
        service = ParserService()
        transactions = service.parse_all()

    if not transactions:
        print("⚠️ No transactions to export")
        return False

    try:
        import csv

        output_path = settings.expense_dir / (args.output or "2025_expenses.csv")

        fieldnames = [
            "source", "date", "type", "amount", "balance", "category",
            "description", "memo", "notes", "card_number", "merchant_id",
            "business_number", "include_in_calc", "exclusion_reason", "employee_card"
        ]

        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for tx in transactions:
                row = {
                    "source": tx.source,
                    "date": tx.date.strftime("%Y-%m-%d %H:%M:%S"),
                    "type": tx.type,
                    "amount": tx.amount,
                    "balance": tx.balance if tx.balance is not None else "",
                    "category": tx.category,
                    "description": tx.description,
                    "memo": tx.memo,
                    "notes": tx.notes,
                    "card_number": tx.card_number,
                    "merchant_id": tx.merchant_id,
                    "business_number": tx.business_number,
                    "include_in_calc": "TRUE" if tx.include_in_calc else "FALSE",
                    "exclusion_reason": tx.exclusion_reason or "",
                    "employee_card": "TRUE" if tx.employee_card else "FALSE",
                }
                writer.writerow(row)

        print(f"\n✅ Exported to {output_path}")
        return True

    except Exception as e:
        print(f"❌ Export failed: {e}")
        return False


def cmd_pipeline(args):
    """Run full pipeline: download -> parse -> export."""
    print_header("🚀 Running Full Pipeline")

    # Step 1: Download
    if not cmd_download(args):
        print("⚠️ Download step had issues, continuing with existing files...")

    # Step 2: Parse
    success, transactions = cmd_parse(args)
    if not success:
        return False

    # Step 3: Export
    return cmd_export(args, transactions)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Expense Pipeline CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --download              Download files from email
  %(prog)s --parse                 Parse existing files
  %(prog)s --export                Export to CSV
  %(prog)s --pipeline              Full pipeline (download + parse + export)
  %(prog)s -d -p -e                Same as --pipeline
  %(prog)s --parse --providers samsung hyundai
        """,
    )

    parser.add_argument(
        "-d", "--download",
        action="store_true",
        help="Download expense files from email",
    )
    parser.add_argument(
        "-p", "--parse",
        action="store_true",
        help="Parse expense files",
    )
    parser.add_argument(
        "-e", "--export",
        action="store_true",
        help="Export to CSV",
    )
    parser.add_argument(
        "--pipeline",
        action="store_true",
        help="Run full pipeline (download + parse + export)",
    )
    parser.add_argument(
        "--providers",
        nargs="+",
        help="Specific providers to parse (samsung, hyundai, kakao_personal, kakao_business)",
    )
    parser.add_argument(
        "-o", "--output",
        help="Output filename for CSV export",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Start the API server",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8002,
        help="Port for API server (default: 8002)",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("🏦 Expense Pipeline")
    print("=" * 60)

    # Start API server
    if args.serve:
        import uvicorn
        uvicorn.run(
            "expense_pipeline.main:app",
            host="0.0.0.0",
            port=args.port,
            reload=True,
        )
        return

    # Run pipeline
    if args.pipeline:
        success = cmd_pipeline(args)
        sys.exit(0 if success else 1)

    # Run individual commands
    transactions = None

    if args.download:
        cmd_download(args)

    if args.parse:
        success, transactions = cmd_parse(args)

    if args.export:
        cmd_export(args, transactions)

    # If no commands specified, show help
    if not any([args.download, args.parse, args.export, args.pipeline]):
        parser.print_help()

    print("\n" + "=" * 60)
    print("✨ Done!")
    print("=" * 60)


if __name__ == "__main__":
    main()
