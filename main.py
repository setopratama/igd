import argparse
import re
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from downloader import InstagramDownloader

# Regex for Instagram post/reel/tv URLs
INSTAGRAM_URL_PATTERN = re.compile(
    r'https?://(www\.)?instagram\.com/(p|reels?|tv)/[\w-]+/?'
)

console = Console()

def parse_args():
    parser = argparse.ArgumentParser(description="Instagram Video Downloader CLI Tool")
    parser.add_argument("--links", type=str, default="links.txt", help="Path to the file containing links")
    parser.add_argument("--output", type=str, default="./output", help="Directory where videos will be saved")
    parser.add_argument("--quality", type=str, default="best", choices=["best", "worst", "720", "1080"], help="Video quality settings")
    parser.add_argument("--verbose", action="store_true", help="Show detailed yt-dlp logs")
    return parser.parse_args()

def read_links(file_path: str) -> list:
    path = Path(file_path)
    if not path.exists():
        console.print(f"[bold red]Error:[/bold red] File '{file_path}' not found.")
        return []
        
    links = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            # Skip comments and empty lines
            if line and not line.startswith('#'):
                # Basic validation
                if INSTAGRAM_URL_PATTERN.match(line):
                    links.append(line)
                else:
                    console.print(f"[yellow]Warning:[/yellow] Invalid Instagram URL skipped: {line}")
    
    # Remove duplicates
    return list(dict.fromkeys(links))

def main():
    args = parse_args()
    
    console.print(Panel.fit("📥 [bold]Instagram Video Downloader[/bold]", border_style="blue"))
    
    links = read_links(args.links)
    if not links:
        console.print("[bold yellow]No valid links to process. Exiting.[/bold yellow]")
        sys.exit(0)
        
    console.print(f"📂 Links file : [cyan]{args.links}[/cyan]")
    console.print(f"📁 Output dir : [cyan]{args.output}[/cyan]")
    console.print(f"🎯 Quality    : [cyan]{args.quality}[/cyan]")
    console.print("")

    downloader = InstagramDownloader(
        output_dir=args.output,
        quality=args.quality,
        verbose=args.verbose
    )
    
    all_results = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Processing links...", total=len(links))
        
        for i, url in enumerate(links, 1):
            progress.update(task, description=f"Downloading [{i}/{len(links)}]: {url}")
            results = downloader.download([url])
            all_results.extend(results)
            
            res = results[0]
            if res["status"] == "success":
                console.print(f"      ✅ [green]Saved:[/green] {res['path']}")
            else:
                console.print(f"      ❌ [red]Failed:[/red] {res.get('error', 'Unknown error')}")
                
            progress.advance(task)

    # Final Summary Table
    console.print("\n" + "━" * 40)
    summary_table = Table(title="Download Summary", show_header=True, header_style="bold magenta")
    summary_table.add_column("Status", style="bold")
    summary_table.add_column("Count", justify="right")
    
    success_count = sum(1 for r in all_results if r["status"] == "success")
    failed_count = sum(1 for r in all_results if r["status"] == "failed")
    
    summary_table.add_row("✅ Success", f"[green]{success_count}[/green]")
    summary_table.add_row("❌ Failed", f"[red]{failed_count}[/red]")
    
    console.print(summary_table)
    console.print(f"📁 [bold]Full output folder:[/bold] [cyan]{Path(args.output).absolute()}[/cyan]")

if __name__ == "__main__":
    main()
