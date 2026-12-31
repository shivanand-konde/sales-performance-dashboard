# Dataset instructions

This project uses the **Online Retail** dataset from the UCI Machine Learning Repository.

- Official dataset page: https://archive.ics.uci.edu/dataset/352/online-retail
- Official download archive: https://archive.ics.uci.edu/static/public/352/online+retail.zip
- DOI: https://doi.org/10.24432/C5BW33
- Attribution: Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository.
- License: Creative Commons Attribution 4.0 International (CC BY 4.0).

The source workbook is not committed to this repository. Run `python -m src.download_data` from the repository root to download it into `data/raw/Online Retail.xlsx`. Then run `python -m src.run_pipeline`.

The data is historical (1 December 2010 to 9 December 2011) and monetary amounts are in GBP. It is not current company performance or data from a client engagement.
