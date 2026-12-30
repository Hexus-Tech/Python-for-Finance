# Python for Finance

By **David Sotres** · [Hexus Tech](https://hexus.tech/)

Learn Python through 53 chapters, five milestone projects and two case studies. Read the saved examples on GitHub, experiment in JupyterLab or build the Docusaurus reader locally.

Start with a cash balance you can check in your head. By the end, you’ll be able to investigate why two portfolios perform differently, test a trading rule on unseen data and trace a simulated order through a local trading engine.

[Start here](book/notebooks/00%20Getting%20Started.ipynb) · [Browse the book](book/CONTENTS.ipynb) · [Try Chapter 1](book/notebooks/01%20Section%20-%20Python%20from%20Zero%20and%20Financial%20Mathematics/01%20Chapter%20-%20Getting%20Started%20with%20Jupyter%20and%20Python%20for%20Finance.ipynb) · [Explore the projects](book/notebooks/10%20Reference%20and%20Closing/01%20Projects%20and%20Applied%20Cases.ipynb)

## Your first five minutes

Open Chapter 1 in JupyterLab. Run the calculation with 1,000 USD in cash and a contribution of 250 USD. Now change the contribution to 400 USD. If you still see 1,250 USD, which cell needs to run again?

You can follow the first calculation with basic arithmetic. The notebooks include saved results so you can also read along on GitHub. To try your own inputs, run a working copy using the [local setup](#run-the-notebooks).

## Choose a starting point

The 53 chapters are organized into nine sections. Five milestone projects and two case studies appear alongside the chapters that prepare you for them.

| Section | Chapters | A question you’ll investigate |
| --- | --- | --- |
| [01. Python from Zero and Financial Mathematics](book/notebooks/01%20Section%20-%20Python%20from%20Zero%20and%20Financial%20Mathematics/00%20Start%20Here%20-%20Section%2001.ipynb) | 01–08 | How much is a future payment worth today? |
| [02. Numerical Computing and Financial Data](book/notebooks/02%20Section%20-%20Numerical%20Computing%20and%20Financial%20Data/00%20Start%20Here%20-%20Section%2002.ipynb) | 09–15 | Which returns can you calculate when a price is missing? |
| [03. Applied Statistics for Finance](book/notebooks/03%20Section%20-%20Applied%20Statistics%20for%20Finance/00%20Start%20Here%20-%20Section%2003.ipynb) | 16–19 | How far might a sample estimate be from the population mean? |
| [04. Risk, Portfolios, and Asset Pricing](book/notebooks/04%20Section%20-%20Risk%2C%20Portfolios%2C%20and%20Asset%20Pricing/00%20Start%20Here%20-%20Section%2004.ipynb) | 20–28 | How much of a portfolio’s return can its benchmark explain? |
| [05. Systematic Strategy Research](book/notebooks/05%20Section%20-%20Systematic%20Strategy%20Research/00%20Start%20Here%20-%20Section%2005.ipynb) | 29–37 | Would a trading rule survive realistic costs? |
| [06. Public APIs and Crypto Markets](book/notebooks/06%20Section%20-%20Public%20APIs%20and%20Crypto%20Markets/00%20Start%20Here%20-%20Section%2006.ipynb) | 38–42 | How much trading does a rebalancing rule require? |
| [07. Machine Learning for Finance](book/notebooks/07%20Section%20-%20Machine%20Learning%20for%20Finance/00%20Start%20Here%20-%20Section%2007.ipynb) | 43–47 | Can a neural network improve on a simple baseline? |
| [08. Sequential Decisions and Reinforcement Learning](book/notebooks/08%20Section%20-%20Sequential%20Decisions%20and%20Reinforcement%20Learning/00%20Start%20Here%20-%20Section%2008.ipynb) | 48–50 | How should a decision change when an episode ends? |
| [09. Safe Financial Systems Engineering](book/notebooks/09%20Section%20-%20Safe%20Financial%20Systems%20Engineering/00%20Start%20Here%20-%20Section%2009.ipynb) | 51–53 | What happens if a trading process stops halfway through an order? |

## Put the ideas to work

- After Chapter 15 · [Milestone Project 1. Market Data Quality and Returns Brief](book/notebooks/02%20Section%20-%20Numerical%20Computing%20and%20Financial%20Data/15A%20Milestone%20Project%2001%20-%20Market%20Data%20Quality%20and%20Returns%20Brief.ipynb)
- After Chapter 23 · [Milestone Project 2. Tail-Risk Simulation and Withdrawal Stress Test](book/notebooks/04%20Section%20-%20Risk%2C%20Portfolios%2C%20and%20Asset%20Pricing/23A%20Milestone%20Project%2002%20-%20Tail-Risk%20Simulation%20and%20Withdrawal%20Stress%20Test.ipynb)
- After Chapter 28 · [Milestone Project 3. Index Tracking Portfolio Forward Test](book/notebooks/04%20Section%20-%20Risk%2C%20Portfolios%2C%20and%20Asset%20Pricing/28A%20Milestone%20Project%2003%20-%20Index%20Tracking%20Portfolio%20Forward%20Test.ipynb)
- After Chapter 28 · [Case Study 1. Client Portfolio Review and Sector Alpha Report](book/notebooks/04%20Section%20-%20Risk%2C%20Portfolios%2C%20and%20Asset%20Pricing/28B%20Case%20Study%2001%20-%20Client%20Portfolio%20Review%20and%20Sector%20Alpha%20Report.ipynb)
- After Chapter 37 · [Milestone Project 4. Strategy Robustness and Forward-Test Notebook](book/notebooks/05%20Section%20-%20Systematic%20Strategy%20Research/37A%20Milestone%20Project%2004%20-%20Strategy%20Robustness%20and%20Forward-Test%20Notebook.ipynb)
- After Chapter 42 · [Milestone Project 5. Crypto Rebalancing Drift and Turnover Memo](book/notebooks/06%20Section%20-%20Public%20APIs%20and%20Crypto%20Markets/42A%20Milestone%20Project%2005%20-%20Crypto%20Rebalancing%20Drift%20and%20Turnover%20Memo.ipynb)
- After Chapter 53 · [Case Study 2. Building a Local Quantitative Trading Engine](book/notebooks/09%20Section%20-%20Safe%20Financial%20Systems%20Engineering/53A%20Case%20Study%2002%20-%20Building%20a%20Local%20Quantitative%20Trading%20Engine.ipynb)

## Run the notebooks

Download or clone this repository. Keep the contents of `book/` together so the notebooks can find the data, helper module and local engine. From the repository root, open a terminal with Conda available.

```sh
cd book
conda create -c conda-forge --prefix ./env python=3.14.10 pip
conda activate ./env
python -m pip install -r requirements.txt
jupyter lab CONTENTS.ipynb
```

[Getting Started](book/notebooks/00%20Getting%20Started.ipynb) includes illustrated instructions and a Windows environment file. For Case Study 2, use a local environment that can launch Python scripts. The engine simulates execution and requires no broker credentials.

## Working in Google Colab

The [Chapter 1 notebook in Google Colab](https://colab.research.google.com/drive/1p79XE76XtuSlBfT37ZBZCWGYgrog-Dpn) is a starting point for browser practice. In the reader, **View Source Code** opens the exact notebook on GitHub. The **Open in Colab** links point to the corresponding notebooks on Google Drive. Access depends on file permissions. Run a working copy so your changes stay separate. The hosted environment can differ from the local one.

- Chapters 7 and 8 use `numpy_financial`. In a fresh Colab runtime, run `%pip install -q numpy-financial==1.0.0` in a cell before the imports.
- Each milestone project uses a matching CSV from [book/data](book/data/). In a fresh session, run the cells in order. The notebook retrieves a missing CSV from the [verified data revision](https://github.com/Hexus-Tech/Python-for-Finance/tree/591e741104831bf384e97c765f1dbac55fd2b8dd/book/data) and checks its size and SHA-256 before analysis. A different local file stops the check and stays untouched.
- Case Study 2 runs a separate Python process. Read it online and run it in JupyterLab with [the complete engine](book/case_study_2/).

## Reproduce the data

The [dataset catalog](book/datasets.json) records the origin, byte count, SHA-256 and dictionary for each of the 11 synthetic CSV files. The file digest identifies the exact version of each dataset. Run `python book/fetch_data.py` from the repository root to check the local copies offline. See [data recovery and source verification](VERIFICATION.md) for the optional public retrieval path.

## Preview the website

To read the book in Docusaurus, start from the repository root with Node.js 26.13.1 and npm 11.20.0. The website uses the notebooks’ saved outputs. Building it does not run Python.

```sh
cd website
npm ci
npm run build
npm run check
npm run serve
```

Open [the local reader](http://127.0.0.1:8154/). For development, use `npm start` instead of the production preview. Restart after editing notebooks to regenerate the pages.

## How the files fit together

- [book/](book/) contains the Jupyter index, numbered notebooks, data and supporting code. You can use it independently of the website.
- [website/](website/) builds navigation and pages from [the reading order](website/reading-order.json). Edit the notebooks to change lesson content.

## Responsible use and license

The examples are for education. A strong backtest can depend on the sample period, trading costs and the information available at each decision. Never put account credentials in a notebook.

See [PolyForm Noncommercial 1.0.0](License-PolyForm-Noncommercial-1.0.0.md) for the repository’s current terms. See the [third-party notices](THIRD_PARTY_NOTICES.md) for bundled assets and dependencies.
