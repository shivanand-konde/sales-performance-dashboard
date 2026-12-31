"""Run the complete dataset download, cleaning, and analysis workflow."""
from src.download_data import download_dataset
from src.clean_data import clean_workbook
from src.analyze import create_analysis

def main() -> None:
    download_dataset()
    clean_workbook()
    create_analysis()

if __name__ == "__main__":
    main()
