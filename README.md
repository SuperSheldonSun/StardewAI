<h1 align="center">StardewAI</h1>

<p align="center">Ask “What should I do today?” in summer, switch to winter and ask again.</p>

<p align="center">
  <a href="https://drive.google.com/file/d/1KXhtEeb4LzFSTpLGvUqv6U98tGweAf7W/view?usp=sharing"><strong>▶ Watch the full demo (2:57)</strong></a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#run-locally">Run locally</a>
</p>

<p align="center">
  <a href="https://drive.google.com/file/d/1KXhtEeb4LzFSTpLGvUqv6U98tGweAf7W/view?usp=sharing">
    <img src="docs/media/seasons.gif" width="600" alt="A player asks What should I do today? in summer and winter. The assistant switches from harvest advice to greenhouse planning.">
  </a>
</p>

<p align="center"><em>“What should I do today?” · Year 5, Day 10 · Summer → Winter</em></p>

I co-developed this project with [the StardewAI team](https://github.com/TheRealWiseWolfHolo/StardewAI). I worked on retrieval, the chat API and the interface. The assistant uses the in-game date and five turns of history to answer follow-up questions. Hints mode limits the tools it can call to avoid giving away a full walkthrough.

## Inside the demo

| Time | What to watch for |
| --- | --- |
| 0:05 | **Hints** · A question about hardwood on the farm leads to a follow-up about upgrading an axe. |
| 0:25 | **Walkthrough** · The player asks what to make with hardwood, reads a longer answer, then opens the wiki. |
| 1:25 | **Conversation memory** · After asking about Alex, the player asks “What food does he like?” without repeating his name. |
| 2:04 | **Seasonal planning** · The player changes only the season. Summer advice starts with harvesting crops. Winter advice covers the greenhouse and preparing for spring. |

## How it works

The mode switch changes which tools the agent can call. In **Hints**, it gets a single hint tool. In **Walkthrough**, it can search the wiki, look up a specific topic, or call a Python crop planner. The planner takes a crop, a target yield, and a season.

| Stage | Implementation |
| --- | --- |
| [Collect](src/scraper/wiki_scraper.py) | The scraper follows links across the Stardew Valley Wiki and extracts page text, infoboxes, and tables. |
| [Retrieve](src/rag/knowledge_base.py) | Sentence Transformers embeds text chunks. ChromaDB stores the vectors and returns related passages for a question. |
| [Decide](src/agent/stardew_agent.py) | A LangChain agent receives the question and the player's in-game date, then selects an available tool, including the [crop planner](src/planner/crop_planner.py). |
| [Display](src/frontend/templates/index.html) | [FastAPI](src/api/main.py) returns structured fields so the chat can show an image, a table, or a wiki link alongside the answer. |

A walkthrough may link to the closest wiki search result when the model omits a source. Treat that link as a starting point for checking the answer.

## Check the crop planner without an API key

If you plant on day 1 and wait seven days for the first harvest, a seven-day regrowth cycle gives you harvests on days 8, 15 and 22. Counting day 29 would underestimate how many seeds you need. The planner now checks that boundary and refuses to treat an unknown seed price as free.

```bash
python -m unittest discover -s tests -p test_planner.py -v
```

[These tests](tests/test_planner.py) use a small simulated wiki result. They check the calculation, including missing information and season mismatches. Live retrieval can still miss a price or a growth period.

## Run locally

Use Python 3.11, Git LFS, and an OpenAI API key. The agent uses the LangChain 0.3 API.

```bash
git lfs install
git clone https://github.com/SuperSheldonSun/StardewAI.git
cd StardewAI
git lfs pull
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a local `.env` file in the project root. Set `OPENAI_MODEL` to a chat model available to your account that supports function calling.

```dotenv
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=your_model_here
API_HOST=127.0.0.1
```

With the wiki snapshot downloaded, build the local index and start the app.

```bash
python setup.py --skip-scrape
```

Open [localhost:8002](http://localhost:8002). The first run downloads the embedding model and builds the ChromaDB index. The setup test and chat requests use the OpenAI API and may incur charges.

## License

[GNU General Public License v3.0](LICENSE). Game information comes from the [Stardew Valley Wiki](https://stardewvalleywiki.com/).
