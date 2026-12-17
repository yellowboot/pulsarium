"""
Pages about the personal cabinet (app.pulsarium.finance), rendered by
site_build.py with the same layout as the news pages.

Every claim here must match what the cabinet really does - check the
investor-platform code before adding one. Broker export steps were
checked against the brokers' own help pages (September 2026).
"""

import html
import json

esc = html.escape

APP_URL = "https://app.pulsarium.finance/"

CABINET_LINKS = [
    ("/portfolio-tracker/", "Portfolio tracker"),
    ("/dividend-tracker/", "Dividend tracker"),
    ("/price-alerts/", "Price alerts"),
    ("/import/", "Broker import"),
    ("/why-pulsarium/", "Why Pulsarium"),
]


def hero(eyebrow: str, h1: str, lead: str, secondary=None) -> str:
    second = (f'<a class="btn btn-ghost" href="{esc(secondary[0])}">{esc(secondary[1])}</a>'
              if secondary else "")
    return f"""<header class="page-head feature-head">
  <span class="eyebrow">{esc(eyebrow)}</span>
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="{APP_URL}">Create a free account</a>
    {second}
  </div>
  <p class="hero-note">Free during the public beta · No broker login needed · Two-factor sign-in</p>
</header>"""


# Screenshots of a demo account (sample data, no real portfolio): name ->
# height at 1600 px wide. WebP for the page, JPEG as the sharing image.
SHOTS = {
    "cabinet-overview": 769,
    "cabinet-overview-sectors": 776,
    "cabinet-portfolio": 780,
    "cabinet-dividends": 772,
    "cabinet-watchlists": 772,
    "cabinet-overview-calm": 773,
    "cabinet-company": 1285,
    "cabinet-company-calm": 1285,
}


def shot_pair(title: str, left: tuple, right: tuple) -> str:
    """Two screenshots side by side, each (name, alt, label)."""
    figures = "".join(
        f'<figure class="panel shot"><img src="/assets/shots/{name}.webp" alt="{esc(alt)}" width="1600" '
        f'height="{SHOTS[name]}" loading="lazy" decoding="async"><figcaption>{esc(label)}</figcaption></figure>'
        for name, alt, label in (left, right)
    )
    return f'<section class="block"><h2>{esc(title)}</h2><div class="shot-pair">{figures}</div></section>'


def shot(name: str, alt: str, caption: str, first: bool = False) -> str:
    """A cabinet screenshot; the first one on a page loads eagerly (it's in view)."""
    loading = 'fetchpriority="high"' if first else 'loading="lazy"'
    return (f'<figure class="panel shot"><img src="/assets/shots/{name}.webp" alt="{esc(alt)}" '
            f'width="1600" height="{SHOTS[name]}" {loading} decoding="async">'
            f'<figcaption>{esc(caption)} <span>Demo account with sample data.</span></figcaption></figure>')


# The research tutorial on YouTube: our own thumbnail first, the no-cookie player only after a click
# (no third-party request or cookie until the visitor asks for the video). Styles and script inline, so
# site.css and every page's asset version stay as they are.
RESEARCH_VIDEO = ("YaPNy9Y2r8k", "Before You Buy a Stock: the full check in one report")


def video_block(title: str, text: str) -> str:
    vid, label = RESEARCH_VIDEO
    return (
        '<style>.video-embed{position:relative;display:block;width:100%;max-width:820px;margin:0 auto;aspect-ratio:16/9;padding:0;'
        'border:1px solid rgba(255,255,255,.14);border-radius:16px;overflow:hidden;cursor:pointer;background:#050816;'
        'box-shadow:0 14px 40px rgba(0,0,0,.35)}.video-embed img{display:block;width:100%;height:100%;object-fit:cover;'
        'transition:transform .4s,filter .4s}.video-embed:hover img{transform:scale(1.03);filter:brightness(1.08)}'
        '.video-embed .play{position:absolute;left:50%;top:50%;width:72px;height:72px;margin:-36px 0 0 -36px;border-radius:50%;'
        'display:grid;place-items:center;background:rgba(8,12,30,.6);border:1px solid rgba(255,255,255,.5);backdrop-filter:blur(6px);'
        'box-shadow:0 0 24px rgba(255,43,214,.45)}.video-embed .play svg{width:28px;height:28px;margin-left:4px;fill:#fff}'
        '.video-embed iframe{position:absolute;inset:0;width:100%;height:100%;border:0}.video-note{margin:0 auto 18px;max-width:820px}</style>'
        f'<section class="block"><h2>{esc(title)}</h2><p class="video-note">{text}</p>'
        f'<button type="button" class="video-embed" data-video="{vid}" aria-label="Play the video: {esc(label)}">'
        '<img src="/assets/shots/research-tutorial.jpg" alt="" width="960" height="540" loading="lazy" decoding="async">'
        '<span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg></span></button></section>'
        "<script>document.querySelectorAll('.video-embed[data-video]').forEach(b=>b.addEventListener('click',()=>{"
        "const f=document.createElement('iframe');f.src=`https://www.youtube-nocookie.com/embed/${b.dataset.video}?autoplay=1&rel=0`;"
        "f.title=b.getAttribute('aria-label');f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;"
        "b.replaceChildren(f)},{once:true}))</script>"
    )


def features(title: str, cards: list) -> str:
    items = "".join(
        f'<article class="panel feature"><h3>{esc(h)}</h3><p>{p}</p></article>' for h, p in cards
    )
    # full rows: 3 across for 3/6 cards, 2 across for 2/4
    cols = 3 if len(cards) % 3 == 0 else 2
    return f'<section class="block"><h2>{esc(title)}</h2><div class="feature-grid cols-{cols}">{items}</div></section>'


def steps(title: str, items: list) -> str:
    lis = "".join(f"<li><strong>{esc(h)}</strong><span>{p}</span></li>" for h, p in items)
    return f'<section class="block"><h2>{esc(title)}</h2><ol class="steps">{lis}</ol></section>'


def faq(items: list) -> tuple:
    """Returns the FAQ section and its FAQPage JSON-LD."""
    body = "".join(
        f'<details class="faq-item"><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in items
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": html.unescape(_strip_tags(a))}}
            for q, a in items
        ],
    }
    section = f'<section class="block"><h2>Questions</h2><div class="faq">{body}</div></section>'
    return section, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'


def _strip_tags(text: str) -> str:
    out, depth = [], 0
    for ch in text:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def closing_cta(title: str, text: str) -> str:
    return f"""<aside class="panel cta">
  <div>
    <span class="eyebrow">Personal cabinet</span>
    <h2>{esc(title)}</h2>
    <p>{esc(text)}</p>
  </div>
  <a class="btn btn-primary" href="{APP_URL}">Get started free</a>
</aside>"""


def related(current: str) -> str:
    links = "".join(
        f'<a class="chip" href="{href}">{esc(name)}</a>' for href, name in CABINET_LINKS if href != current
    )
    return f'<section class="block"><h2>More in the cabinet</h2><div class="chips">{links}</div></section>'


COMMON_FAQ = {
    "identity": ("What is Pulsarium?",
                 "Pulsarium is an independent stock and ETF portfolio tracker and financial news platform. "
                 "You record transactions manually or import broker export files to follow your holdings, "
                 "dividends, watchlists and price alerts. Your investments remain with your chosen broker."),
    "free": ("Is Pulsarium free?",
             "Yes. The personal cabinet is free during the public beta: portfolios, dividends, watchlists, "
             "price alerts, broker import and the news feed. AI research on any company runs on credits, with one "
             "free credit a day during the beta. Paid plans are planned."),
    "broker": ("Do I have to connect my broker account?",
               "No. Pulsarium never asks for broker logins. You export a transaction file from your broker and "
               "upload it, or add trades by hand. Nothing reaches your broker account."),
    "delay": ("How current are the prices?",
              "US shares update during US trading hours, up to every 30 minutes; other listings use the latest "
              "end-of-day price. Prices come from exchange and market-data feeds and can differ slightly from your broker's. It is built "
              "for investors who follow their holdings, not for intraday trading."),
    "privacy": ("Who can see my portfolio?",
                "Only you. Every row is isolated to your account in the database, sign-in supports two-factor "
                "authentication, and you can export all your data or delete the account yourself at any time."),
}


# ---------------------------------------------------------------------------
# Broker import pages
# ---------------------------------------------------------------------------

IMPORT_REVIEW_STEPS = [
    ("Upload the file",
     "In the cabinet open <em>Account → Export / Import CSV → Import from a broker</em> and choose the file. "
     "CSV and TSV work; save an Excel file as CSV first."),
    ("Check the columns",
     "Pick the target portfolio. Pulsarium suggests the broker from the file name and pre-selects the date, operation, instrument, "
     "quantity, price and fee columns — check them and whether dates are day- or month-first. After a successful "
     "import the column choices for that file format are remembered on your device."),
    ("Review every row",
     "Click <em>Review rows</em>. Each trade is matched to a listing (the exchange is named, the most likely one is "
     "marked <em>best match</em>), already imported rows are skipped and possible duplicates are flagged. Nothing "
     "is saved until you confirm."),
]

BROKERS = {
    "revolut": {
        "region": "europe",
        "name": "Revolut",
        "export": [
            ("Open the statements", "In the Revolut app go to <em>Invest</em> (Stocks), tap <em>More</em> and then <em>Statements</em>."),
            ("Download the trading statement", "Choose the trading account statement, set the period to your whole history and download it as a spreadsheet (CSV or Excel)."),
        ],
        "notes": [
            ("Commission included", "Revolut's statement has no separate fee column; Pulsarium reads the commission from the difference between the total and quantity × price."),
            ("Cash rows handled", "Top-ups and withdrawals are listed separately and can be excluded in one click; stock-split rows are explained and left out, because positions already reflect the split."),
        ],
        "faq": ("Does the Revolut statement need editing first?",
                "No. Upload the statement as downloaded (CSV, or TSV/Excel saved as CSV). Pulsarium recognises "
                "Revolut's order types such as “BUY - MARKET” and “SELL - LIMIT”."),
    },
    "degiro": {
        "region": "europe",
        "name": "DEGIRO",
        "export": [
            ("Open Transactions on the web", "Log in to DEGIRO in a browser (the app can't export). Hover the <em>Inbox</em> icon in the left menu and open <em>Transactions</em>."),
            ("Export as CSV", "Set the date range to cover your whole history, click <em>Export</em> at the top right and choose <em>CSV</em>."),
        ],
        "notes": [
            ("ISIN-only files", "DEGIRO lists products by ISIN rather than ticker; Pulsarium turns each ISIN into its listings and lets you pick the exchange you actually bought on."),
            ("Buys and sells from the sign", "The file has no buy/sell column — a negative quantity marks a sale, as DEGIRO writes it."),
        ],
        "faq": ("Which DEGIRO export should I use?",
                "The Transactions export (Inbox → Transactions → Export → CSV). It holds every buy and sell with "
                "quantity, price and currency."),
    },
    "freetrade": {
        "region": "europe",
        "name": "Freetrade",
        "export": [
            ("Open the activity feed", "In the Freetrade app go to <em>Activity</em> and choose to export it."),
            ("Export CSV", "Request the CSV export of your activity feed and save the file Freetrade sends you."),
        ],
        "notes": [
            ("UK and US shares together", "Orders in pounds and in dollars are both read, with fractional shares kept exact and stamp duty as the fee."),
            ("Dividends with the tax withheld", "A US dividend comes with its gross amount and the US tax withheld; free shares are imported as buys; top-ups and interest are skipped."),
        ],
        "faq": [
            ("Which Freetrade file do I need?",
             "The activity feed exported as CSV. Upload it as it is: Pulsarium recognises its columns."),
            ("My account is in pounds but I hold US shares — is that a problem?",
             "No. Each US trade is imported in dollars at the share price you paid; Pulsarium converts values to "
             "your base currency for the portfolio totals."),
        ],
    },
    "trading-212": {
        "region": "europe",
        "name": "Trading 212",
        "export": [
            ("Open History", "In Trading 212 open the menu, go to <em>History</em> and tap the export icon at the top right."),
            ("Export CSV", "Pick the period (up to one year per file), include <em>Orders</em> and <em>Dividends</em>, and tap <em>Export CSV</em>. For a longer history, export one file per year and upload them one after another."),
        ],
        "notes": [
            ("Dividends come along", "Trading 212 names dividend rows like “Dividend (Ordinary)”; Pulsarium reads them as dividends."),
            ("Repeat uploads are safe", "Use the same broker name each time: rows imported before are recognised and skipped."),
        ],
        "faq": ("My Trading 212 history is longer than a year — what then?",
                "Trading 212 exports at most one year per file. Export each year separately and upload the files "
                "one by one; overlapping rows are recognised and skipped."),
    },
    "interactive-brokers": {
        "region": "us",
        "name": "Interactive Brokers",
        "short": "IBKR",
        "export": [
            ("Run an activity statement", "In the IBKR Client Portal open <em>Performance &amp; Reports → Statements</em> and run an <em>Activity</em> statement."),
            ("Download as CSV", "Choose the period (a year per file at most) and <em>CSV</em> as the format, then download it."),
        ],
        "notes": [
            ("Statement format recognised", "Pulsarium finds the Trades section inside the multi-section activity statement by itself."),
            ("One year per file", "For a longer history run one statement per year and upload them in turn; duplicates are skipped."),
        ],
        "faq": ("Do I need a Flex Query?",
                "No. A standard Activity statement exported as CSV is enough; Pulsarium reads its Trades section."),
    },
    "saxo": {
        "region": "europe",
        "name": "Saxo",
        "export": [
            ("Export the Transactions report", "In SaxoTraderGO or SaxoInvestor open your account's <em>Transactions</em> report, choose the period and export it to Excel."),
            ("Save it as CSV", "Open the file in Excel and save it as CSV. Danish and Dutch exports work too."),
        ],
        "notes": [
            ("Exchange from the symbol", "Saxo writes each listing as “AAPL:xnas”; Pulsarium takes the ticker and its exchange from it, so the right listing is picked."),
            ("Your account's currency", "Saxo books amounts in your account's currency; Pulsarium turns them back into the stock's currency with the file's conversion rate and finds each trade's commission."),
        ],
        "faq": [
            ("Which Saxo report do I need?",
             "The Transactions report exported to Excel and saved as CSV. It holds your trades, dividends and cash "
             "movements; deposits and fees are left out on their own."),
            ("Are Saxo dividends imported?",
             "Yes. Dividend rows come in as received dividends, as Saxo booked them."),
        ],
    },
    "xtb": {
        "region": "europe",
        "name": "XTB",
        "export": [
            ("Open the cash operations", "In xStation 5 open <em>History</em>, choose the <em>Cash operations</em> tab and set the period."),
            ("Export and save as CSV", "Click <em>Export</em> and choose Excel. In the file, open the <em>CASH OPERATION HISTORY</em> sheet and save it as CSV — the lines above the table can stay."),
        ],
        "notes": [
            ("Trades from the comment", "XTB writes each trade as “OPEN BUY 34 @ 11.748”; Pulsarium reads the shares and price from it, and the exchange and currency from the ticker's suffix (.US, .DE, .PL …)."),
            ("Dividends per share", "XTB lists a dividend per position and per share; Pulsarium adds it up for the shares in your file and applies the withholding rate XTB gives."),
        ],
        "faq": [
            ("Which XTB file do I need?",
             "The cash operation history from xStation 5 (History → Cash operations → Export), with its sheet "
             "saved as CSV. Interest, transfers and CFD rows are left out on their own."),
            ("What if my file starts after my first buy?",
             "Then a dividend can't be counted from the file's shares: the preview asks you to add it by hand, "
             "with the amount per share XTB lists."),
        ],
    },
    "zerodha": {
        "region": "india",
        "name": "Zerodha",
        "export": [
            ("Open the tradebook", "Log in to Zerodha Console, open <em>Reports → Tradebook</em>, choose the Equity segment and a date range (up to a year)."),
            ("Download as CSV", "Click <em>Download</em> and choose CSV. For a longer history, download one year at a time and upload the files one after another — rows already imported are skipped."),
        ],
        "notes": [
            ("NSE and BSE", "Each trade keeps its exchange (NSE or BSE) and its price in rupees, so it is matched to that listing."),
            ("Equity trades", "Futures and options rows are marked for you to exclude."),
        ],
        "faq": [
            ("Does the tradebook include charges?",
             "No. Zerodha's tradebook lists price and quantity only; brokerage, STT and stamp duty are in the "
             "contract notes, so trades come in without fees."),
            ("Are dividends in the tradebook?",
             "No. Add dividends by hand, or confirm the ones Pulsarium detects for your holdings."),
        ],
    },
    # US brokers: parsing was checked on sample files in each broker's style;
    # the pages say so and point to the in-app report for anything unread.
    "robinhood": {
        "region": "us",
        "name": "Robinhood",
        "export": [
            ("Request an activity report", "In the Robinhood app or website open <em>Account → Reports and statements</em>, create a custom account activity report and choose the start and end dates."),
            ("Download the CSV", "Robinhood prepares the report in the background — usually within a couple of hours, at most a day — and notifies you; then download it as CSV from <em>Reports</em>."),
        ],
        "notes": [
            ("US formats understood", "Month-first dates, dollar signs and thousands separators in amounts are read as Robinhood writes them."),
            ("Trades and dividends", "Buys, sells and dividends are read; rows that are neither, such as transfers, are flagged so you can exclude them."),
        ],
        "faq": ("What if a row from my Robinhood file isn't recognised?",
                "It is flagged in the preview instead of being guessed. Exclude it or fix the ticker — and send the "
                "report offered on the import screen, so we can add that format."),
    },
    "fidelity": {
        "region": "us",
        "name": "Fidelity",
        "export": [
            ("Open your history", "Log in to Fidelity, pick the account and open <em>Activity &amp; Orders → History</em>."),
            ("Download the CSV", "Choose a date range, apply it and click <em>Download</em>. If Fidelity limits the range of one download, download a few periods and upload them one after another — rows already imported are skipped."),
        ],
        "notes": [
            ("Fees and commissions", "Separate fee and commission columns are both counted in the trade's cost."),
            ("US formats understood", "Month-first dates, dollar signs and thousands separators in amounts are read as Fidelity writes them."),
        ],
        "faq": ("Can I import several Fidelity accounts?",
                "Yes. Download each account's history and import it into the same portfolio or into separate ones; "
                "use the same broker name each time so repeated rows are recognised."),
    },
    "charles-schwab": {
        "region": "us",
        "name": "Charles Schwab",
        "short": "Schwab",
        "export": [
            ("Open Transactions history", "Log in to Schwab, go to <em>Accounts → History</em>, choose the account and set the date range (all transaction types)."),
            ("Export as CSV", "Click <em>Export</em> at the top right, choose CSV and save the file."),
        ],
        "notes": [
            ("Fees and commissions", "Schwab's combined “Fees &amp; Comm” column is read as the trade's full cost."),
            ("US formats understood", "Month-first dates, dollar signs and thousands separators in amounts are read as Schwab writes them."),
        ],
        "faq": ("Does Pulsarium connect to my Schwab account?",
                "No. Nothing connects to Schwab: you export your history as a CSV and upload the file. Your Schwab "
                "login never leaves your hands."),
    },
    "etrade": {
        "region": "us",
        "name": "E*TRADE",
        "export": [
            ("Open your transaction history", "Log in to E*TRADE on the website, open <em>Accounts → Transactions</em>, choose the account, set a custom date range and click <em>Search</em>."),
            ("Download the spreadsheet", "Click the download icon and choose the spreadsheet (CSV) format. E*TRADE saves the file as <em>DownloadTxnHistory.csv</em>."),
        ],
        "notes": [
            ("Upload it as it is", "The account and total lines above the table are skipped; two-digit years and the “--” in empty cells are read as E*TRADE writes them."),
            ("Trades and dividends", "Bought, Sold and dividend rows are read; interest and transfers are left out as cash movements, and anything else is flagged so you can exclude it."),
        ],
        "faq": [
            ("Which E*TRADE file do I need?",
             "The transaction history downloaded as a spreadsheet (<em>DownloadTxnHistory.csv</em>). No need to "
             "delete the lines above the table — Pulsarium finds the table itself."),
            ("Are my E*TRADE dividends imported too?",
             "Yes. Dividend and qualified dividend rows come in with the trades and are recorded as received "
             "dividends of the position that paid them."),
        ],
    },
    "webull": {
        "region": "us",
        "name": "Webull",
        "export": [
            ("Export your orders", "In the Webull app open <em>Account</em>, pick the account, go to <em>History</em> and tap the export icon at the top right. In the desktop app it is the <em>Orders</em> widget's menu → <em>Export Orders</em>."),
            ("Save the file from your email", "Confirm your email address: within about 5–10 minutes Webull sends the CSV (<em>Webull_Orders_Records.csv</em>) as an attachment. Save it and upload it."),
        ],
        "notes": [
            ("Only filled orders", "Cancelled and failed orders are skipped on their own; a partly filled order is imported for the shares that were filled, at their average price."),
            ("The US trading day", "Webull writes order times in New York time (EST/EDT); every trade keeps the date Webull shows, after-hours trades included."),
        ],
        "faq": [
            ("Which Webull file do I need?",
             "The orders export Webull emails to you (<em>Webull_Orders_Records.csv</em>). Upload it as it is: it "
             "lists every order, and only the filled ones become trades."),
            ("Are Webull dividends imported?",
             "Webull's orders file has no dividends. Pulsarium detects the dividends of the stocks you hold and "
             "shows them for your confirmation; once confirmed, they are recorded against the position."),
        ],
    },
    "vanguard": {
        "region": "us",
        "name": "Vanguard",
        "export": [
            ("Open the Download center", "Log in to Vanguard and open the <em>Download center</em> (under your accounts' balances and holdings)."),
            ("Download a CSV file", "Choose the spreadsheet-compatible CSV format, your accounts and a date range, and download the file — Vanguard names it <em>OfxDownload.csv</em>."),
        ],
        "notes": [
            ("Holdings table skipped", "The file starts with your current holdings; Pulsarium finds the transactions below them by itself."),
            ("Settlement fund is cash", "Moves in and out of your settlement fund (VMFXX and the like) are left out on their own; your funds' dividends and capital gains distributions come in, their reinvestments as buys."),
        ],
        "faq": [
            ("Which Vanguard file do I need?",
             "The transaction history from the Download center as a CSV file (<em>OfxDownload.csv</em>). Upload it "
             "as it is — there's no need to delete the holdings at the top."),
            ("My file has several Vanguard accounts — what then?",
             "The preview asks you to pick one account per import, so you can bring each into its own portfolio. "
             "Shares moved between your accounts are flagged for you to add by hand."),
        ],
    },
    "merrill-edge": {
        "region": "us",
        "name": "Merrill Edge",
        "export": [
            ("Open your account activity", "Log in to Merrill Edge, open the account and go to its <em>Activity</em> (transaction history); set the date range."),
            ("Download as CSV", "Use the download option and choose CSV, then save the file."),
        ],
        "notes": [
            ("Operations read by name", "Merrill names each operation in its description (Purchase, Sale, Dividend, Foreign Dividend …); Pulsarium reads them as buys, sells and dividends, with foreign tax withholding added to its dividend."),
            ("Splits and cash left out", "A split booked as a dividend of shares is left out, because splits are applied automatically; so are deposits and bank interest. Options are marked for you to exclude."),
        ],
        "faq": [
            ("Which Merrill Edge file do I need?",
             "The account activity downloaded as CSV for the period you want. Upload it as it is."),
            ("What about shares transferred in?",
             "Shares that arrived from another broker or a share plan are flagged: add them by hand with your "
             "average price, then exclude that row."),
        ],
    },
    "m1-finance": {
        "region": "us",
        "name": "M1 Finance",
        "short": "M1",
        "export": [
            ("Open your portfolio's activity", "Log in to M1 on the web, choose the portfolio on the <em>Invest</em> tab and open its <em>Activity</em>."),
            ("Download the Activity Summary", "Click <em>Activity Summary</em> and save the CSV file. In the iOS app: Accounts → the account's three dots → <em>Download CSV file</em>."),
        ],
        "notes": [
            ("Fractional shares kept exact", "M1 buys in fractions of a share; every fill is imported with its exact units and unit price."),
            ("Cash left out", "Deposits, withdrawals, transfers and interest hold no shares, so they are skipped on their own; dividends are imported as income."),
        ],
        "faq": [
            ("Which M1 file do I need?",
             "The Activity Summary of the portfolio, downloaded as CSV. The holdings and tax-lot downloads are a "
             "snapshot, not a history, so they are not the right file."),
            ("My pie rebalanced many times — is that a problem?",
             "No. Each rebalance is a set of small buys and sells; they are all imported and your average price is "
             "worked out from them."),
        ],
    },
    "firstrade": {
        "region": "us",
        "name": "Firstrade",
        "export": [
            ("Open the Tax Center", "Log in to Firstrade and open the <em>Tax Center</em>; choose the account information download."),
            ("Download the history as CSV", "Pick <em>Excel CSV</em>, the account and the date range, then save the file (it is named like FT_CSV_12345678.csv)."),
        ],
        "notes": [
            ("Buys, sells and dividends", "Firstrade's BUY, SELL and DIVIDEND rows are read directly; a non-resident tax withheld on a dividend is added to that dividend."),
            ("Cash left out", "Interest, wires and other money movements hold no shares and are skipped on their own."),
        ],
        "faq": [
            ("Which Firstrade file do I need?",
             "The account history from the Tax Center, in Excel CSV format. The gain/loss download is a tax report, "
             "not your trade history."),
            ("I'm not a US resident — what about the withholding tax?",
             "Firstrade books the tax withheld on a dividend as a separate row; Pulsarium adds it to the dividend, "
             "so you see the gross amount and the tax."),
        ],
    },
}


def broker_page(slug: str, broker: dict) -> dict:
    name = broker["name"]
    short = broker.get("short", name)
    notes = features(f"What Pulsarium does with a {short} file", broker["notes"])
    # one broker question, or a list of them
    own = broker["faq"] if isinstance(broker["faq"], list) else [broker["faq"]]
    faq_section, faq_ld = faq([*own, COMMON_FAQ["broker"], COMMON_FAQ["free"]])
    body = (
        hero(f"Broker import · {name}",
             f"Import your {esc(name)} trades into a portfolio tracker",
             f"Export your transaction history from {esc(name)} and upload the file to Pulsarium's free cabinet: "
             "every trade is checked with you before it is saved, and your broker login never leaves your hands.",
             ("/import/", "All supported brokers"))
        + steps(f"1. Export the file from {name}", broker["export"])
        + steps("2. Import it into Pulsarium", IMPORT_REVIEW_STEPS)
        + shot("cabinet-portfolio", "Imported trades shown as positions in the Pulsarium portfolio table",
               "After the import: every position with its average cost, P&L, dividends and weight.")
        + notes
        + closing_cta(f"Track your {short} portfolio in one place",
                      "Positions, dividends, price alerts and news about what you hold — free during the beta.")
        + faq_section
        + related("/import/")
    )
    return {
        "path": f"/import/{slug}/",
        "crumb": name,
        "parent": ("Broker import", "/import/"),
        "title": f"Import {name} trades into a portfolio tracker: step by step | Pulsarium",
        "description": f"How to export your {name} transaction history and import it into Pulsarium's free portfolio "
                       f"tracker: every trade reviewed before saving, no broker login needed.",
        "body": body,
        "head": faq_ld,
    }


# ---------------------------------------------------------------------------
# Feature pages
# ---------------------------------------------------------------------------

def portfolio_tracker() -> dict:
    faq_section, faq_ld = faq([COMMON_FAQ["free"], COMMON_FAQ["broker"],
                               ("Can I track several portfolios in different currencies?",
                                "Yes. Create as many portfolios as you need, each with its own base currency; "
                                "positions in other currencies are converted for the totals."),
                               COMMON_FAQ["delay"], COMMON_FAQ["privacy"]])
    body = (
        hero("Portfolio tracker",
             "A private, free stock portfolio tracker",
             "See every holding, its weight and performance in one calm workspace — with the dividends it pays, "
             "alerts at your price levels and the news that concerns it. Import trades from your broker's file; "
             "no broker login needed.",
             ("/import/", "Import from your broker"))
        + shot("cabinet-overview", "Pulsarium overview: portfolio value, performance chart, top positions, news and alert bands",
               "The overview: value and P&L, performance, top positions, the news about them and alert bands.", first=True)
        + features("Everything about your holdings, in one place", [
            ("Several portfolios and currencies", "Keep separate portfolios — each with its own base currency — and see positions, weights and value converted for you."),
            ("Performance over time", "A performance chart with the ranges you need, plus the day's move of every position."),
            ("Weight limits", "Set a maximum weight per position and see when one grows past it — a simple risk check most trackers leave out."),
            ("Dividends and splits handled", "Dividends and stock splits are detected automatically and applied once you confirm them. See the <a href=\"/dividend-tracker/\">dividend calendar</a>."),
            ("News about what you own", "The Signal Feed filters market news to your holdings and watchlists, tagged by sentiment."),
            ("Your data stays yours", "Two-factor sign-in, data isolated per account, full export of transactions and account data, and self-service deletion."),
        ])
        + shot("cabinet-portfolio", "Pulsarium portfolio table with shares, average cost, price, P&L, dividends and weight",
               "Every position with its average cost, price, unrealized and realized P&L, dividends and weight.")
        + shot("cabinet-company", "Pulsarium company page for NVIDIA: price history, position, price alerts, key figures from SEC filings, dividends and news",
               "Every stock you hold or watch has its own page: price history, your position and alerts, private "
               "notes, its news and, for US-listed companies, key figures and dividend history from SEC filings.")
        + steps("Start in three steps", [
            ("Create a free account", "Sign up with email or Google and turn on two-factor authentication if you like."),
            ("Add your trades", "Upload your broker's file — <a href=\"/import/\">Fidelity, Schwab, Vanguard, Robinhood, E*TRADE, Webull, IBKR, Trading 212, Revolut, DEGIRO</a> or any CSV/TSV — or add trades by hand."),
            ("Follow along", "Watch weights, dividends and news; set <a href=\"/price-alerts/\">price alerts</a> on the names you are waiting for."),
        ])
        + closing_cta("Put your portfolio in one calm place",
                      "Free during the public beta. No broker login, no ads, no selling of your data.")
        + faq_section
        + related("/portfolio-tracker/")
    )
    return {
        "path": "/portfolio-tracker/", "crumb": "Portfolio tracker", "og_image": "/assets/shots/cabinet-overview.jpg",
        "title": "Free stock portfolio tracker with dividends, alerts and news | Pulsarium",
        "description": "Track several stock portfolios in different currencies: weights, performance, dividends, "
                       "price alerts and news about your holdings. Import from Fidelity, Schwab, Vanguard, Robinhood, E*TRADE, IBKR, Trading 212 or Revolut "
                       "files - no broker login. Free during the beta.",
        "body": body, "head": faq_ld,
    }


def dividend_tracker() -> dict:
    faq_section, faq_ld = faq([
        ("How does Pulsarium know about my dividends?",
         "When a company you hold declares a dividend, the cabinet detects it and shows it for your confirmation; "
         "once confirmed, it is recorded against the position. Dividends in broker files are imported too."),
        ("Does it show upcoming dividends?",
         "Yes. The dividend calendar lists expected payouts for your holdings and a monthly view of your dividend flow."),
        COMMON_FAQ["free"], COMMON_FAQ["broker"],
    ])
    body = (
        hero("Dividend tracker",
             "Track your dividends and see what's coming",
             "A dividend calendar for your own holdings: expected payouts, your monthly dividend flow and every "
             "dividend recorded against the position that paid it.",
             ("/portfolio-tracker/", "See the portfolio tracker"))
        + shot("cabinet-dividends", "Pulsarium dividend calendar with expected payouts and monthly dividend flow",
               "The dividend calendar: announced and estimated payouts, the next 90 days and the monthly flow.", first=True)
        + features("Built for dividend investors", [
            ("Dividend calendar", "Expected payouts for the companies you hold, in one calendar."),
            ("Monthly dividend flow", "See how much income arrives month by month."),
            ("Detected, then confirmed", "New dividends and stock splits are detected automatically and applied only after you confirm them — no silent changes to your records."),
            ("Imported with your trades", "Dividend rows in broker files (for example Trading 212's “Dividend (Ordinary)”) come in with the trades."),
        ])
        + shot("cabinet-company-calm", "Pulsarium company page for Coca-Cola in the light theme, with dividends per share by year and a run of increases since 2008",
               "For US-listed companies, the company page shows the dividend per share by year from SEC filings, "
               "adjusted for splits, and how long it has kept rising.")
        + closing_cta("See your dividend income at a glance",
                      "Add your holdings once — the calendar and monthly flow follow. Free during the beta.")
        + faq_section
        + related("/dividend-tracker/")
    )
    return {
        "path": "/dividend-tracker/", "crumb": "Dividend tracker", "og_image": "/assets/shots/cabinet-dividends.jpg",
        "title": "Free dividend tracker and dividend calendar for your stocks | Pulsarium",
        "description": "A dividend calendar for your own portfolio: expected payouts, monthly dividend flow, "
                       "dividends and splits detected automatically and confirmed by you. Free during the beta.",
        "body": body, "head": faq_ld,
    }


def price_alerts() -> dict:
    faq_section, faq_ld = faq([
        ("When is an alert checked?",
         "Whenever the price updates — for US shares up to every 30 minutes during trading hours — and once every "
         "trading day after the US close, against that day's high and low. Pulsarium is built for investors waiting "
         "for a level, not for intraday trading."),
        ("How am I notified?",
         "In the cabinet and by email, if you keep email notifications on. You choose which notifications you get."),
        COMMON_FAQ["free"],
    ])
    body = (
        hero("Price alerts",
             "Stock price alerts at the levels you choose",
             "Put the stocks you are waiting for on a watchlist, set an upper or lower price, and get an email when "
             "the price reaches it — no need to check the market every day.",
             ("/portfolio-tracker/", "See the portfolio tracker"))
        + shot("cabinet-watchlists", "Pulsarium watchlist with upper and lower price alerts per stock",
               "A watchlist with an upper and a lower alert on each name.", first=True)
        + features("Wait for your price, calmly", [
            ("Upper and lower levels", "Set a price above, below, or both for any name on a watchlist."),
            ("Alert bands on the overview", "See at a glance how close each name is to its alert — the closest ones first."),
            ("Email and in-app", "Notifications reach you by email and in the cabinet; turn each kind on or off."),
            ("News next to the price", "Watchlist names feed the Signal Feed, so you see why a price is moving."),
        ])
        + closing_cta("Set your first price alert",
                      "Create a watchlist, add a level and let Pulsarium watch the price for you.")
        + faq_section
        + related("/price-alerts/")
    )
    return {
        "path": "/price-alerts/", "crumb": "Price alerts", "og_image": "/assets/shots/cabinet-watchlists.jpg",
        "title": "Free stock price alerts by email for your watchlist | Pulsarium",
        "description": "Set upper and lower price alerts on a stock watchlist and get an email when the closing "
                       "price crosses your level. Free during the beta, no broker login needed.",
        "body": body, "head": faq_ld,
    }


# The hub lists brokers by our audience: the US first, then the UK and
# Europe, then India.
HUB_ORDER = ["fidelity", "charles-schwab", "vanguard", "robinhood", "etrade", "merrill-edge", "webull",
             "m1-finance", "firstrade", "interactive-brokers", "freetrade", "trading-212", "revolut", "degiro", "saxo", "xtb", "zerodha"]


def import_hub() -> dict:
    def cards(region: str) -> str:
        chosen = sorted(((slug, b) for slug, b in BROKERS.items() if b["region"] == region),
                        key=lambda item: HUB_ORDER.index(item[0]))
        items = "".join(
            f'<a class="panel feature feature-link" href="/import/{slug}/"><h3>{esc(b["name"])}</h3>'
            f'<p>How to export your {esc(b["name"])} history and import it, step by step →</p></a>'
            for slug, b in chosen
        )
        return f'<div class="feature-grid cols-{3 if len(chosen) % 3 == 0 else 2}">{items}</div>'

    faq_section, faq_ld = faq([
        ("My broker isn't listed — can I still import?",
         "Usually yes. Any CSV or TSV transaction file with a date, operation, instrument, quantity and price "
         "can be imported: you match the columns once and review the rows before saving."),
        COMMON_FAQ["broker"], COMMON_FAQ["free"],
    ])
    body = (
        hero("Broker import",
             "Import your trades from a broker file — no broker login",
             "Pulsarium reads the transaction exports of Fidelity, Charles Schwab, Vanguard, Robinhood, E*TRADE, "
             "Merrill Edge, Webull, M1 Finance, Firstrade and Interactive Brokers in the US, Freetrade, Trading 212, Revolut, DEGIRO, Saxo and XTB in the "
             "UK and Europe, and Zerodha in India — and CSV or TSV files from other brokers once you match their columns. Every row is reviewed with you before anything is saved.",
             ("/portfolio-tracker/", "See the portfolio tracker"))
        + f'<section class="block"><h2>US brokers</h2>{cards("us")}</section>'
        + f'<section class="block"><h2>UK and European brokers</h2>{cards("europe")}</section>'
        + f'<section class="block"><h2>India</h2>{cards("india")}</section>'
        + steps("How the import works", IMPORT_REVIEW_STEPS)
        + features("Why file import instead of a broker connection", [
            ("Your login stays with you", "Pulsarium never asks for broker credentials and no third-party aggregator gets access to your account."),
            ("You see every row", "Duplicates, unknown instruments and cash movements are flagged for you to decide — nothing is merged silently."),
            ("Repeat uploads are safe", "Upload a newer file later: rows already imported are recognised and skipped."),
        ])
        + closing_cta("Bring your trades in", "Create a free account and upload your first broker file.")
        + faq_section
    )
    return {
        "path": "/import/", "crumb": "Broker import",
        "title": "Import broker trades into a portfolio tracker: Fidelity, Schwab, Vanguard, Robinhood | Pulsarium",
        "description": "Import your broker's transaction export into Pulsarium's free portfolio tracker: Fidelity, "
                       "Schwab, Vanguard, Robinhood, E*TRADE, Merrill Edge, Webull, M1 Finance, Firstrade, IBKR, Freetrade, Trading 212, Revolut, DEGIRO, Saxo, XTB, Zerodha or any CSV/TSV. "
                       "No broker login, every row reviewed.",
        "body": body, "head": faq_ld,
    }


def why_pulsarium() -> dict:
    faq_section, faq_ld = faq([COMMON_FAQ["identity"], COMMON_FAQ["broker"], COMMON_FAQ["privacy"], COMMON_FAQ["free"], COMMON_FAQ["delay"]])
    body = (
        hero("Why Pulsarium",
             "A stock and ETF portfolio tracker that doesn't need your broker login",
             "Pulsarium is an independent portfolio tracking and financial news platform for individual investors. "
             "Add transactions manually or import your broker's export file, then follow your holdings, dividends, "
             "watchlists, price alerts and company news in your personal account. Your investments remain with your chosen broker.",
             ("/import/", "See supported brokers"))
        + shot("cabinet-overview-sectors", "Pulsarium overview with allocation by sector, performance and news",
               "The overview with allocation by sector, performance and the news about your holdings.", first=True)
        + features("What sets it apart", [
            ("No credentials, no aggregator", "Nothing connects to your broker. You decide what goes in, file by file."),
            ("News where your money is", "A live news desk tagged by ticker and sector, and a feed filtered to what you hold — not a social timeline."),
            ("Risk you can see", "Weight limits per position and alert bands that show how close each name is to your level."),
            ("Calm by design", "No ads, no public portfolios, no leaderboards. Two themes — a neon night mode and a calm light one — in the cabinet and on the news site."),
            ("Privacy you can check", "Two-factor sign-in, data isolated per account, full export and self-service deletion."),
            ("Free to start", "The cabinet is free during the public beta, AI research included: one free credit a day."),
        ])
        + video_block("AI research, step by step",
                      "One report checks a company the way you would before buying: the latest results, P/E against its "
                      "own history and its industry, insiders, scenarios and what could prove the idea wrong. "
                      "One free credit a day during the beta.")
        + shot_pair("Two themes, one workspace",
                    ("cabinet-overview", "Pulsarium overview in the dark Neon theme", "Neon — a night mode with glow"),
                    ("cabinet-overview-calm", "Pulsarium overview in the light Calm theme", "Calm — a quiet light theme"))
        + closing_cta("Try it with your own portfolio", "Create a free account and import your broker file in minutes.")
        + faq_section
        + related("/why-pulsarium/")
    )
    return {
        "path": "/why-pulsarium/", "crumb": "Why Pulsarium", "og_image": "/assets/shots/cabinet-overview-sectors.jpg",
        "title": "About Pulsarium — Stock & ETF Portfolio Tracker and Financial News",
        "description": "Track your stocks, ETFs, dividends and price alerts from the files your broker already gives you "
                       "— no broker credentials, no aggregator, no ads. Free during the public beta.",
        "body": body, "head": faq_ld,
    }


def earnings_season() -> dict:
    """Earnings reports since Oct 12, 2026 as one interactive picture (every refresh adds the new reports): assets/market-map.js draws it from
    assets/season-q3-2026.js (a dated snapshot, Oct 12 - Dec 11, 2026, refreshed by hand); the figures in the text are the same snapshot."""
    def chips(attr: str, items: list) -> str:
        return "".join(f'<button type="button" class="chip" {attr}="{value}">{esc(label)}</button>' for value, label in items)
    picture = f"""<section class="panel market-map mm-full" data-season="full" aria-label="Interactive picture of earnings reports since October 12, 2026" hidden>
  <div class="mm-body">
    <div class="mm-stage"><canvas role="img" aria-label="One line per company: up if the stock rose after its earnings report, down if it fell"></canvas></div>
    <div class="mm-side">
      <div class="mm-info" data-season-info aria-live="polite"></div>
      <div class="mm-group"><span>Group by</span><div class="mm-controls" role="group" aria-label="How the companies are grouped">{chips("data-season-layout", [(0, "Date"), (1, "Result"), (2, "Sector")])}</div></div>
      <div class="mm-group"><span>Highlight</span><div class="mm-controls" role="group" aria-label="Which companies are lit">{chips("data-season-filter", [("all", "All"), ("beatfell", "Beat and fell"), ("move10", "Moved 10%+"), ("giants", "The six giants")])}</div></div>
    </div>
  </div>
  <p class="mm-note">Up = the stock rose, down = it fell. The thicker the line, the larger the company. Reports from Oct 12 to Dec 11, 2026.</p>
</section>"""
    body = (
        '<header class="page-head feature-head"><span class="eyebrow">Earnings reports · since&nbsp;Oct&nbsp;12</span>'
        "<h1>839 stocks on the day after their earnings reports</h1>"
        '<p class="lead">One line is one company worth $10 billion or more. It points up if the stock rose on its first '
        "trading day after the report and down if it fell. Regroup the lines by date, by result or by sector, and point at "
        "any line to see the company.</p></header>"
        + picture
        + features("What the season showed", [
            ("53% rose, 47% fell", "Of 839 companies worth $10 billion or more, 443 closed higher on the first trading day after their report and 393 closed lower."),
            ("A beat was almost a coin flip", "655 of 836 companies beat profit forecasts. 361 of them rose and 291 fell anyway. Of the 150 that missed, 65 rose."),
            ("The six giants all fell", "Apple, Microsoft, Alphabet, Amazon, Meta and Tesla each closed lower the day after reporting. Of 65 companies worth $200 billion or more, 40% rose."),
            ("Staples and energy took it hardest", "75% of consumer staples companies and 62% of energy companies fell; in technology, 55%. Utilities did best: 61% rose. Sectors as labelled by Nasdaq."),
            ("One in six moved 10% or more", "The biggest one-day moves: JFrog +35.3%, Glaukos +33.6%, AppLovin +31.0%; Reddit −29.2%, Intel −28.6%, ServiceNow −26.9%."),
            ("The market over the same weeks", "The S&amp;P 500 fell 9.5% between October 12 and December 11, 2026. Nvidia beat forecasts on November 17 and fell 2.9% the next day."),
        ])
        + steps("How it was counted", [
            ("The reports", "4,572 earnings reports on Nasdaq's public earnings calendar between October 12 and December 11, 2026. The picture shows the 839 companies worth $10 billion or more with a known release time."),
            ("The move", "Close to close on the first trading day after the report: the same day for a report before the open, the next day for a report after the close."),
            ("Beat or missed", "Reported profit per share against the published forecast, as listed in public earnings calendars. This page is a dated snapshot and is not investment advice."),
        ])
        + closing_cta("Follow the next season with your own portfolio", "Create a free account: report dates for the companies you hold, their news and SEC figures in one place.")
    )
    return {
        "path": "/earnings-season/", "crumb": "Earnings season",
        "title": "Earnings Season in One Picture — 839 Stocks After Their Reports",
        "description": "An interactive picture of earnings reports since October 12, 2026: 839 companies worth $10 billion or more, "
                       "each stock's move on the first trading day after its report. 78% beat forecasts; 44% of those fell.",
        "body": body,
        "head": '<link rel="stylesheet" href="/assets/market-map.css?v=5">\n'
                '<script src="/assets/season-q3-2026.js?v=5" defer></script>\n<script src="/assets/market-map.js?v=5" defer></script>\n',
    }


LOCKUPS_JSON = "assets/lockups.json"
NYSE_HOLIDAYS = {
    "2025-11-27", "2025-12-25", "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19",
    "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26",
    "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24", "2028-01-17", "2028-02-21",
    "2028-04-14", "2028-05-29", "2028-06-19", "2028-07-04", "2028-09-04", "2028-11-23", "2028-12-25",
}
_LOCK_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 11V8a5 5 0 0 1 10 0v3" fill="none" stroke="currentColor" '
              'stroke-width="2.4" stroke-linecap="round"{open}/><rect x="4.5" y="11" width="15" height="10.5" rx="2.6" fill="currentColor"/></svg>')


def lockup_calendar() -> dict:
    """/lock-up-calendar/: the lock-ups of US IPOs that raised $1B+, typed by hand from each final prospectus into
    assets/lockups.json. The company cards are rendered here (they read without JavaScript and for search engines);
    lockups.js adds the "next to unlock" cards, the padlock timeline and keeps the status chips current."""
    from datetime import datetime, timedelta, timezone

    with open(LOCKUPS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    # today in New York without tz data (Windows Python has none): US DST runs from the 2nd Sunday of March to the
    # 1st Sunday of November, both at 2:00 local
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    y = now.year
    dst_on = datetime(y, 3, 8 + (6 - datetime(y, 3, 8).weekday()) % 7, 7)
    dst_off = datetime(y, 11, 1 + (6 - datetime(y, 11, 1).weekday()) % 7, 6)
    today = (now - timedelta(hours=4 if dst_on <= now < dst_off else 5)).date().isoformat()

    def day(d):
        dt = datetime.fromisoformat(d)
        return f"{dt:%b} {dt.day}, {dt.year}"

    def qty(n):
        if n >= 1e9:
            return f"{n / 1e9:.2f}".rstrip("0").rstrip(".") + "B"
        if n >= 1e6:
            return (f"{n / 1e6:.0f}" if n >= 1e8 else f"{n / 1e6:.1f}".rstrip("0").rstrip(".")) + "M"
        return f"{n:,.0f}"

    def size(s):
        if s.get("pct") is not None:
            return (f"{qty(s['shares'])} shares · " if s.get("shares") else "") + f"{s['pct']}% of the company"
        return f"{qty(s['shares'])} shares" if s.get("shares") else "size not disclosed"

    def free_day(d):
        # lockups.json stores the first day the shares may be sold (moved past weekends and NYSE_HOLIDAYS when typed in)
        return d

    def chip(d):
        if not d:
            return "tbd", "Date TBD"
        free = free_day(d)
        if free < today:
            return "done", "Released"
        left = (datetime.fromisoformat(free) - datetime.fromisoformat(today)).days
        return ("soon" if left <= 14 else "up"), ("Today" if left == 0 else f"In {left} d")

    def next_up(c):
        return min((s["date"] for s in c["steps"] if s.get("date") and free_day(s["date"]) >= today), default="9999")

    # largest company first: all its shares at the IPO price (Anthropic at the midpoint until it is priced)
    # companies whose lock-ups are all behind them go last
    def all_done(c):
        return all(st.get("date") and st["date"] < today for st in c["steps"])

    companies = sorted(data["companies"], key=lambda c: (all_done(c), -(c.get("outstanding") or 0) * (c.get("price") or c.get("price_mid") or 0)))
    import math

    def orb(c, upcoming):
        """The company as a ring: the whole circle is all its shares, each coloured arc one release step (by size, in
        date order from the top): bright = still locked, faint = released, pink = next. Drawn here; lockups.css animates it."""
        r, circ, gap = 44, 2 * math.pi * 44, 1.6
        arcs, start = [], 0.0
        steps = sorted(c["steps"], key=lambda s: s.get("date") or "9999")
        for k, s in enumerate(steps):
            length = circ * (s["pct"] / 100 if s.get("pct") is not None else 0.012)
            cls = chip(s.get("date"))[0] + (" next" if s.get("date") == upcoming else "")
            tip = f"{s['label']} · {day(s['date']) if s.get('date') else 'date TBD'} · {size(s)}"
            arcs.append(f'<circle class="arc {cls}" cx="60" cy="60" r="{r}" style="--k:{k}" stroke-dasharray="{max(0.6, length - gap):.2f} {circ:.2f}" '
                        f'stroke-dashoffset="{-start:.2f}" data-tip="{esc(tip)}"><title>{esc(tip)}</title></circle>')
            start += length
        if upcoming != "9999":
            left = (datetime.fromisoformat(upcoming) - datetime.fromisoformat(today)).days
            centre = f'<b data-date="{upcoming}">{left}</b><small>days</small>'
        elif any(not s.get("date") for s in c["steps"]):
            centre = "<b>TBD</b><small>next date</small>"
        else:
            centre = '<b class="free">FREE</b><small>released</small>'
        return (f'<div class="lu-orb"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="base" cx="60" cy="60" r="{r}"/>'
                f'{"".join(arcs)}</svg><div class="lu-orb-c">{centre}</div></div>')

    cards = []
    for c in companies:
        rows = []
        for s in c["steps"]:
            cls, text = chip(s.get("date"))
            trigger = f". {esc(s['trigger'])}" if s.get("trigger") else ""
            sized = esc(size(s)).replace(f"{s['pct']}%", f'<b class="lu-pct">{s["pct"]}%</b>') if s.get("pct") is not None else esc(size(s))
            rows.append(f'<li data-date="{esc(s.get("date") or "")}"><span class="lu-date">{day(s["date"]) if s.get("date") else "TBD"}</span>'
                        f'<span><strong>{esc(s["label"])}</strong> — {sized}{trigger}</span>'
                        f'<span class="lu-chip {cls}">{text}</span></li>')
        raised = ("≈ " if c.get("raised_est") else "") + f"${c['raised'] / 1e9:.2f}".rstrip("0").rstrip(".") + "B"
        price = f"${c['price']:g}" if c.get("price") else "price pending"
        note = f'<p class="lu-note">{esc(c["note"])}</p>' if c.get("note") else ""
        upcoming = next_up(c)
        nx = next((s for s in c["steps"] if s.get("date") == upcoming), None)
        if nx:
            line = f'Next <b>{day(upcoming)[:-6]}</b>' + (f' · <b class="lu-pct">{nx["pct"]:g}%</b> of shares' if nx.get("pct") is not None else "")
        elif any(not s.get("date") for s in c["steps"]):
            line = "Next date set by an earnings report"
        else:
            line = "All shares released"
        cards.append(f"""<article class="panel lu-co" id="{esc(c['ticker'].lower())}">
  <div class="lu-co-main">{orb(c, upcoming)}
    <div class="lu-co-txt"><span class="lu-tk">{esc(c['ticker'])}</span><h3>{esc(c['name'])}</h3>
      <p class="lu-line">{line}</p><p class="lu-meta">IPO {day(c['ipo_date'])[:-6]} · {price} · {raised}</p></div></div>
  <details class="lu-more"><summary>All steps ({len(c['steps'])})</summary><ol class="lu-steps">{''.join(rows)}</ol>{note}
    <p class="lu-src">Source: <a href="{esc(c['sec'])}" target="_blank" rel="noopener">final prospectus on SEC EDGAR</a></p></details>
</article>""")

    nxt = sorted(((free_day(s["date"]), c, s) for c in companies for s in c["steps"]
                  if s.get("date") and free_day(s["date"]) >= today), key=lambda r: r[0])
    nxt_text = f" Next: {nxt[0][1]['name']}, shares free from {day(nxt[0][0])}." if nxt else ""
    names = ", ".join(c["name"] for c in sorted(companies, key=lambda c: -c["raised"])[:3])
    closed_icon = _LOCK_ICON.format(open="")
    open_icon = _LOCK_ICON.format(open=' transform="rotate(-30 17 11)"')
    legend = (f'<div class="lu-legend"><span>{closed_icon} Locked</span>'
              f'<span>{open_icon} Released</span>'
              '<span><span class="lu-ipo" style="position:static;margin:0 4px 0 2px;display:inline-block"></span> IPO day</span>'
              '<span>? Date set by a future earnings report · far-off steps sit in the last column</span></div>')
    body = (
        '<header class="page-head feature-head"><span class="eyebrow">IPO lock-ups · US listings that raised $1B+</span>'
        "<h1>Lock-up calendar</h1>"
        '<p class="lead">After an IPO, founders, employees and early investors usually promise not to sell for a while. '
        "This calendar shows the lock-ups still running for US IPOs that raised $1 billion or more: "
        "the date, the size and the exact terms from each company's prospectus.</p></header>"
        f'<section class="lu" data-src="/assets/lockups.json?v=3">'
        '<div hidden><div class="lu-sec-title"><h2>The calendar</h2><span>One row per IPO · a bigger padlock frees a bigger share</span></div>'
        f'<div class="panel lu-chart"><div class="lu-scroll"><div class="lu-grid"></div></div>{legend}'
        '<div class="lu-tip" role="tooltip"></div></div></div>'
        '<div class="lu-sec-title"><h2>Every IPO at a glance</h2><span>Full ring = all the company\'s shares · each arc = one release</span></div>'
        '<div class="lu-key"><span><i class="k-up"></i>Still locked</span><span><i class="k-next"></i>Next release</span>'
        '<span><i class="k-done"></i>Released</span><span><i class="k-base"></i>Free since the IPO</span></div>'
        f'<div class="lu-list">{"".join(cards)}</div></section>'
        + features("What a lock-up is", [
            ("A promise not to sell", "Before an IPO, founders, employees and early investors sign lock-up agreements with the banks running "
             "the deal: no selling for a set time, usually 180 days. It keeps a flood of shares off the market in the first months."),
            ("Some unlock in steps", "Newer deals often open in stages: a slice after the first earnings report, more after the "
             "next, or earlier if the stock trades well above the IPO price. Every stage is listed separately here."),
            ("An unlock is not a sale", "When a lock-up ends, holders may sell; many don't. Prices sometimes weaken around large "
             "releases, but the date alone says nothing about where a stock goes next."),
        ])
        + steps("How this calendar is built", [
            ("The list", "US IPOs priced since November 2025 that raised at least $1 billion before the over-allotment option. "
             "A company leaves the list once all its shares are free."),
            ("The terms", "Read by hand from each company's final prospectus (Form 424B4) on SEC EDGAR, plus later filings for "
             "early releases and waivers. Every card links to its source."),
            ("The dates", "A step tied to an earnings report gets its date once the company announces when it reports; until "
             f"then it shows as TBD. Dates are New York calendar days. Updated {day(data['updated'])}. This page is "
             "information, not investment advice."),
        ])
        + closing_cta("Track the companies you own", "Create a free account: report dates, SEC filings, insider trades and news "
                      "for your holdings in one place.")
    )
    names_ld = [c["name"] for c in sorted(companies, key=lambda c: -(c.get("outstanding") or 0) * (c.get("price") or c.get("price_mid") or 0))]
    dataset = {
        "@context": "https://schema.org", "@type": "Dataset",
        "name": "IPO lock-up expiration calendar: US IPOs that raised $1 billion or more",
        "description": "Lock-up release steps of US IPOs since November 2025 that raised at least $1 billion before the "
                       "over-allotment option, while their lock-ups run: for each step the first day the shares may be sold, the number of shares and "
                       "their share of the company, and the trigger, read from the final prospectus (Form 424B4) on SEC EDGAR.",
        "url": "https://pulsarium.finance/lock-up-calendar/",
        "keywords": ["IPO lock-up", "lock-up expiration", "lock-up calendar", "IPO"] + names_ld[:6],
        "dateModified": data["updated"],
        "creator": {"@type": "Organization", "name": "Pulsarium", "url": "https://pulsarium.finance/"},
        "isAccessibleForFree": True,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "about": [{"@type": "Corporation", "name": n} for n in names_ld],
        "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json",
                          "contentUrl": "https://pulsarium.finance/assets/lockups.json"}],
    }
    return {
        "path": "/lock-up-calendar/", "crumb": "Lock-up calendar",
        "title": "IPO Lock-up Expiration Calendar: " + ", ".join(names_ld[:2]) + " & More",
        "description": "When do IPO shares unlock? Upcoming lock-up expiration dates for US IPOs since late 2025 that raised $1B+ "
                       "(" + ", ".join(names_ld[:4]) + "): each release, its size and the prospectus terms.",
        "body": body,
        "head": '<link rel="stylesheet" href="/assets/lockups.css?v=2">\n<script src="/assets/lockups.js?v=2" defer></script>\n'
                f'<script type="application/ld+json">{json.dumps(dataset, ensure_ascii=False)}</script>\n',
    }


def all_pages() -> list:
    pages = [portfolio_tracker(), dividend_tracker(), price_alerts(), import_hub(), why_pulsarium(), earnings_season(),
             lockup_calendar()]
    pages += [broker_page(slug, broker) for slug, broker in BROKERS.items()]
    return pages
