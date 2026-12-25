# Bot vs. Human Web Traffic
Python tool that charts bot and human web traffic using Cloudflare Radar data.

![Bot share before and after the September increase](figure3.png)

## Setup
1. pip install requests pandas matplotlib scipy python-dotenv
2. Create a file named .env containing: CLOUDFLARE_TOKEN=your_token_here
3. python botVsHuman.py

Figures 1 to 4 use the included CSV. Figure 5 pulls live data and needs a token.

Data: Cloudflare Radar
