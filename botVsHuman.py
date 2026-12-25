#MKEWIN
#botVsHuman FINAL PROJECT

#will download bot vs human web traffic data from CloudFlare radar if no saved data is present. 
#should create 5 figures to represent data
import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from dotenv import load_dotenv

load_dotenv()
#Constant differing colors for figures
PURPLE, TEAL, GREEN = "#785EF0", "#009E73", "#32CD32" 

def loadFixedData():
    #assigning CSV columns/ loading data
    #skips the title line
    dataFrame = pd.read_csv("CFData.csv", skiprows=1, parse_dates=["Date"])
    #rename the csv columns
    dataFrame = dataFrame.rename(columns={"Human %": "Human", "Bot %": "Bot"})
    return dataFrame.sort_values("Date")

#had help with this function!
def pullLiveData():
    token2 = os.environ['CLOUDFLARE_TOKEN']
    try:
        r = requests.get("https://api.cloudflare.com/client/v4/radar/http/timeseries_groups/bot_class",
                            headers={"Authorization": f"Bearer {token2}"},
                            params={"dateRange": "1d", "aggInterval": "1h", "format": "json"},
                            timeout=30,
            )
        r.raise_for_status()
    except requests.RequestException:
        print("Could not get live data at this time. Check your connection and API token\n")
        return None
    
    print("Status: ", r.status_code)
    print(r.json())
    r.raise_for_status()
    live = pd.DataFrame(r.json()["result"]["serie_0"])
    live.columns = [c.lower() for c in live.columns]
    live["timestamps"] = pd.to_datetime(live["timestamps"], utc=True)
    live[["human", "bot"]] = live[["human", "bot"]].astype(float)
    return live
    
#menu that prompts user to enter a number 1-5
#outputs error detection statement if invalid input
def getMenuSelection():
    print("Please select a figure to generate: \n")
    print("1. Figure 1: Raw data from the past 6 months (FIXED) ")
    print("2. Figure 2: Bot Percentage of HTTP Requests Over 7 Days (FIXED) ")
    print("3. Figure 3: Bot Percentage Before and After the September Increase (FIXED) ")
    print("4. Figure 4: Average Bot Percentage by Day of the Week (FIXED) ")
    print("5. Figure 5: Live Data via API (24 hours) ")
    print("0. EXIT")
    
    while True:
        selection = input("\nEnter a number 0-5: ")
        if selection in {"0", "1", "2", "3", "4", "5"}:
            return int(selection)
        print("Invalid input! Please enter 0-5!")

#figure 1: RAW DATA
def figure1(df):
    fig1, plt1 = plt.subplots(figsize=(10, 5))
    plt1.plot(df["Date"], df["Human"], color=TEAL, label="Human")
    plt1.plot(df["Date"], df["Bot"], color=PURPLE, label="Bot")
    plt1.set_title("Figure 1: Daily Bot Vs. Human Web Traffic")
    plt1.set_xlabel("Date (UTC)")
    plt1.set_ylabel("Percentage of HTTP Requests (%)")
    plt1.set_ylim(0, 100)
    plt1.legend()
    plt1.grid(alpha=0.3)
    fig1.autofmt_xdate()
    fig1.savefig("figure1.png", dpi=300)

#figure 2 Bot 7 Day Average
def figure2(df):
    smooth = df["Bot"].rolling(7, center=True).mean()
    fig2, plt2 = plt.subplots(figsize=(10, 5))
    plt2.plot(df["Date"], df["Bot"], color=PURPLE, label="Bot (daily)")
    plt2.plot(df["Date"], smooth, color=GREEN, label="Bot (7 day avg.)")
    plt2.set_title("Figure 2: Bot Percentage with 7 Day Average")
    plt2.set_xlabel("Date (UTC)")
    plt2.set_ylabel("Percentage of HTTP Requests (%)")
    plt2.legend()
    plt2.grid(alpha=0.3)
    fig2.autofmt_xdate()
    fig2.savefig("figure2.png", dpi=300)

#figure 3: supposed to show the growth of bot percentage over time
def figure3(df):
    days =(df["Date"] - df["Date"].iloc[0]).dt.days
    fit = stats.linregress(days, df["Bot"])
    
    #dates where the jump in percentages occurs
    jumpStart = pd.Timestamp("2026-09-10")
    jumpEnd = pd.Timestamp("2026-09-24")
    
    #avergae of bot percentage before and after the jump in percentages occurs
    before = df[df["Date"] < jumpStart]["Bot"]
    after =df[df["Date"] > jumpEnd]["Bot"]
    
    fig3, plt3 = plt.subplots(figsize=(10, 5))
    plt3.plot(df["Date"], df["Bot"], color=PURPLE, label="Bot (daily)")
    
    #shade over transition period
    plt3.axvspan(jumpStart, jumpEnd, color="gray", alpha=0.25, label="Transition period")
    
    #horizontal lines at the average before and after jump in percentages
    plt3.hlines(before.mean(), df["Date"].min(), jumpStart, color=GREEN, linewidth=2.5,
                label=f"Mean before: {before.mean():.1f}%")
    plt3.hlines(after.mean(), df["Date"].max(), jumpStart, color="black", linestyles="--", linewidth=2.5,
                label=f"Mean after: {after.mean():.1f}%")   
    
    #best-fit line, made thinner to stand out more
    plt3.set_title("Figure 3: Bot Percentage Before and After the September Increase")
    plt3.set_xlabel("Date (UTC)")
    plt3.set_ylabel("Bot Percentage of HTTP Requests (%)")
    plt3.legend()
    plt3.grid(alpha=0.3)
    fig3.tight_layout()
    fig3.autofmt_xdate()
    fig3.savefig("figure3.png", dpi=300)
    print("Slope (percentage of points per day):", fit.slope)
    print("P-Value:", fit.pvalue)
    print(f"Mean before: {before.mean():.2f}% Mean after: {after.mean():.2f}")

#figure 4: weekday average (want to know if there is more bot activity on specific days)
def figure4(df):
    weekdayAvg = df["Bot"].groupby(df["Date"].dt.dayofweek).mean()
    fig4, plt4 = plt.subplots(figsize=(10, 5))
    plt4.plot(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], weekdayAvg,
        color=PURPLE, label="Bot (avg.)")
    plt4.set_title("Figure 4: Average Bot Percentage by Day of the Week")
    plt4.set_xlabel("Day of Week")
    plt4.set_ylabel("Percentage of HTTP Requests (%)")
    plt4.legend()
    plt4.grid(alpha=0.3)
    fig4.savefig("figure4.png", dpi=300)

#figure 5: Live data from CloudFlare API
def figure5(live):
    fig5, plt5 = plt.subplots(figsize=(10, 5))
    plt5.plot(live["timestamps"], live["human"], color=TEAL, label="Human")
    plt5.plot(live["timestamps"], live["bot"], color=PURPLE, label="Bot")
    plt5.set_title("Figure 5: Live Bot Vs. Human Web Traffic (Past 24 Hours)")
    plt5.set_xlabel("Date (UTC)")
    plt5.set_ylabel("Percentage of HTTP Requests (%)")
    plt5.set_ylim(0, 100)
    plt5.legend()
    plt5.grid(alpha=0.3)
    fig5.autofmt_xdate()
    fig5.savefig("figure5.png", dpi=300)
    

#menu choice selections - will loop until the user exits
def main():
    df = None
    try:
        while True:
            choice = getMenuSelection()
            if choice == 0:
                break
            if choice  in {1, 2, 3, 4}:
                df = loadFixedData()
            print(f"Generating Figure{choice}...") 
            if choice == 1:
                figure1(df)
            elif choice == 2:
                figure2(df)
            elif choice == 3:
                figure3(df)
            elif choice == 4:
                figure4(df)
            elif choice == 5:
                print("Pulling live data from CloudFlare...")
                live = pullLiveData()
                if live is None:
                    continue
                figure5(live)
            #waits until the window is closed before allowing you to select the next figure
            print("Close the figure window to return to the menu.")     
            #display all figures
            plt.show()
            plt.close("all")
    except KeyboardInterrupt:
        print()
    plt.close("all")
    print("Goodbye!")

if __name__ == "__main__":
    main()
