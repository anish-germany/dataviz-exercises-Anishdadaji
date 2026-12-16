# Week 11 · Superstore Performance

Use Python 3.11 or 3.12. Keep week11 and data side by side. From the directory containing both folders, run these commands in Windows PowerShell.

```powershell
py -m pip install -r week11/requirements.txt
py -m streamlit run week11/app.py
```

Open Monitor → How is the business performing? → Where for state and region margins. Hover over a state to see its margin. The map may require internet access to load Plotly's US boundaries.

Open Diagnose → How do discounts affect profit? for the three KPI cards. Both views use the latest order year (2017). Margin equals summed profit divided by summed sales. Discounted sales are recorded sales on lines with a positive discount. The gap uses unrounded margins. Losses count individual lines with negative profit across all orders.

Data source: [Superstore on Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final), Sample - Superstore.csv renamed to data/superstore.csv.

For GitHub, add week11/ and data/superstore.csv at the repository root. Keep existing files in data/.
