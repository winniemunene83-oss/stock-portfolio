from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import yfinance as yf   

app = Flask(__name__)

data = {
    "Country": ["USA", "USA", "USA", "USA", "USA", "USA"],
    "Market": ["NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ"],
    "Ticker": ["TSLA", "GOOGL", "NVDA", "AMZN", "AAPL", "MSFT"],
    "Sector": ["Automobile", "Technology", "Technology", "E-commerce", "Technology", "Technology"],
    "% of Portfolio": [0.10, 0.10, 0.10, 0.20, 0.25, 0.25],
    "Risk Level": ["Medium", "Medium", "Medium", "Medium", "Low", "Low"],
    "Amount Invested": [5000, 5000, 5000, 10000, 12500, 12500],
    "Purchase Price/Share": [200, 150, 300, 125, 230, 420],
    "Shares": [25, 33, 17, 80, 54, 30],
    "Current Price": [250, 180, 450, 180, 230, 420],  
}

portfolio = pd.DataFrame(data)



def get_latest_price(ticker: str) -> float:
    """Fetch the latest close price from Yahoo Finance"""
    global portfolio
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1d")
        if hist.empty:
            existing = portfolio.loc[portfolio["Ticker"] == ticker, "Current Price"]
            return float(existing.iloc[0]) if not existing.empty else 0.0
        return float(hist["Close"].iloc[-1])
    except Exception:
        existing = portfolio.loc[portfolio["Ticker"] == ticker, "Current Price"]
        return float(existing.iloc[0]) if not existing.empty else 0.0


def recompute_profit():
    """Recalculate Current Price and Profit/Loss for every row."""
    global portfolio

    portfolio["Current Price"] = portfolio["Ticker"].apply(get_latest_price)

    portfolio["Profit/Loss"] = (
        (portfolio["Current Price"] - portfolio["Purchase Price/Share"])
        * portfolio["Shares"]
    )


recompute_profit()
portfolio["id"] = range(len(portfolio))


@app.route("/")
def index():
    global portfolio

    recompute_profit()

    rows = portfolio.to_dict(orient="records")
    columns = [c for c in portfolio.columns if c != "id"]
    total_invested = float(portfolio["Amount Invested"].sum())
    total_profit = float(portfolio["Profit/Loss"].sum())

    return render_template(
        "index.html",
        rows=rows,
        columns=columns,
        total_invested=total_invested,
        total_profit=total_profit,
    )

@app.route("/add", methods=["GET", "POST"])
def add():
    global portfolio

    if request.method == "POST":
        new_row = {
            "Country": request.form["Country"],
            "Market": request.form["Market"],
            "Ticker": request.form["Ticker"],
            "Sector": request.form["Sector"],
            "% of Portfolio": float(request.form["percent"]),
            "Risk Level": request.form["Risk"],
            "Amount Invested": float(request.form["Amount"]),
            "Purchase Price/Share": float(request.form["PurchasePrice"]),
            "Shares": float(request.form["Shares"]),
            "Current Price": float(request.form["CurrentPrice"]),
        }

        portfolio = pd.concat(
            [portfolio, pd.DataFrame([new_row])],
            ignore_index=True,
        )

        recompute_profit()
        portfolio["id"] = range(len(portfolio))

        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/edit/<int:row_id>", methods=["GET", "POST"])
def edit(row_id):
    global portfolio

    row = portfolio.loc[portfolio["id"] == row_id].iloc[0]

    if request.method == "POST":
        mask = portfolio["id"] == row_id

        portfolio.loc[mask, "Country"] = request.form["Country"]
        portfolio.loc[mask, "Market"] = request.form["Market"]
        portfolio.loc[mask, "Ticker"] = request.form["Ticker"]
        portfolio.loc[mask, "Sector"] = request.form["Sector"]
        portfolio.loc[mask, "% of Portfolio"] = float(request.form["percent"])
        portfolio.loc[mask, "Risk Level"] = request.form["Risk"]
        portfolio.loc[mask, "Amount Invested"] = float(request.form["Amount"])
        portfolio.loc[mask, "Purchase Price/Share"] = float(request.form["PurchasePrice"])
        portfolio.loc[mask, "Shares"] = float(request.form["Shares"])
        portfolio.loc[mask, "Current Price"] = float(request.form["CurrentPrice"])

        recompute_profit()
        portfolio["id"] = range(len(portfolio))

        return redirect(url_for("index"))

    return render_template("edit.html", row=row)


@app.route("/delete/<int:row_id>", methods=["POST"])
def delete(row_id):
    global portfolio

    portfolio = portfolio[portfolio["id"] != row_id].reset_index(drop=True)

    recompute_profit()
    portfolio["id"] = range(len(portfolio))

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)