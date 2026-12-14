"""Text analyses on tweets and the survey. Heavy, optional deps (see requirements.txt):

    python src/text.py wordclouds   # figures/wordcloud_*.png      (wordcloud, nltk)
    python src/text.py emotions     # dataset/emotions/*.csv       (googletrans, text2emotion; slow, online)
    python src/text.py scrape USER  # tweets/tweetsUSER.csv        (snscrape; broken since Twitter's 2023 API lockdown)
"""
import sys

import pandas as pd

import common as c

EMOTIONS = ["Happy", "Angry", "Surprise", "Sad", "Fear"]


def _wordcloud(texts, name, colormap):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import nltk
    from wordcloud import WordCloud

    nltk.download("stopwords", quiet=True)
    stop = set(nltk.corpus.stopwords.words("italian")) | {"https", "co", "t", "amp", "gt", "lt", "rt"}
    # was WordCloud().generate(str(series)): that's pandas' truncated preview, ~10 rows, not the text
    cloud = WordCloud(width=1600, height=900, background_color="white", colormap=colormap, stopwords=stop,
                      collocations=False).generate(" ".join(texts.dropna().astype(str)))
    c.FIGURES.mkdir(exist_ok=True)
    plt.imsave(c.FIGURES / f"wordcloud_{name}.png", cloud.to_array())
    print(f"figures/wordcloud_{name}.png")


def wordclouds():
    tweets = c.tweets()
    for name, group in tweets.groupby("Politico"):
        _wordcloud(group["Text"].str.replace(r"http\S+|@\w+", "", regex=True), name.lower(), "Reds")
    _wordcloud(c.survey()["motivazione"], "sondaggio", "Reds_r")


def emotions():
    import text2emotion as te
    from googletrans import Translator

    translator = Translator()
    for key in c.POLITICIANS:
        df = pd.read_csv(c.TWEETS / f"{key}.csv")
        scores = []
        for text in df["Text"].dropna():
            e = te.get_emotion(translator.translate(text, dest="en").text)
            if any(e.values()):  # tweets with no detectable emotion are skipped, as in the original
                scores.append(e)
        s = pd.DataFrame(scores)[EMOTIONS]
        out = pd.DataFrame({"Emotion": EMOTIONS, "Percentage": s.sum() / len(s) * 100, "Tot Valid": len(s)})
        out.to_csv(c.DATA / "emotions" / f"emotion{key}SentimentalAnalysis.csv", index=False)
        print(key, len(s), "tweet validi")


def scrape(user, since="2018-07-01", until="2022-11-30"):
    import snscrape.modules.twitter as sntwitter

    query = f"(from:{user}) since:{since} until:{until}"
    rows = [[t.date, t.id, t.content, t.retweetCount, t.replyCount, t.likeCount, t.user.username]
            for t in sntwitter.TwitterSearchScraper(query).get_items()]
    cols = ["Datetime", "Tweet Id", "Text", "Retweets", "Replies", "Likes", "Username"]
    pd.DataFrame(rows, columns=cols).to_csv(c.TWEETS / f"tweets{user}.csv", index=False)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["wordclouds"]
    {"wordclouds": wordclouds, "emotions": emotions, "scrape": scrape}[cmd](*args)
