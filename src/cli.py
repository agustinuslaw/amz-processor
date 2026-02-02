import typer
from loaders.json_loader import load_orders, load_orders_from_directory

app = typer.Typer(help="Amazon Order Item Name Shortener")

@app.command()
def process(
    input_dir: str = typer.Argument(..., help="Directory containing Amazon order JSON files"),
    output_csv: str = typer.Argument(..., help="Path to output CSV file"),
):
    """
    Process Amazon order JSON files and output a CSV with original and shortened item names.
    """

    typer.echo(f"Processing files in {input_dir}...")
    typer.echo(f"Output will be saved to {output_csv}")
    
    # Here you would add the logic to load the JSON files, process them,
    # shorten item names, and write to the CSV.
    # This is a placeholder for demonstration purposes.
    
    orders = load_orders(input_dir)
    for order in orders:
        for item in order.items:
            shortened_name = item.title[:20]  # Example shortening logic
            typer.echo(f"Original: {item.title} | Shortened: {shortened_name}")    
    
    

if __name__ == "__main__":
    app()