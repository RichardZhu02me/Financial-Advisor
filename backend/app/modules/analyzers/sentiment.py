from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from app.core.container import registry
from app.modules.protocol import NewsArticle, SentimentResult

_vader = SentimentIntensityAnalyzer()


class SentimentAnalyzer:
    def _score_text(self, text: str) -> float:
        scores = _vader.polarity_scores(text)
        return scores["compound"]

    async def get_sentiment(self, ticker: str, max_articles: int = 15) -> SentimentResult:
        provider = registry.get("data_provider")
        articles = await provider.get_news(ticker, max_articles=max_articles)
        scored_articles = []
        total_score = 0.0
        for article in articles:
            score = self._score_text(f"{article.title}. {article.summary}")
            article.sentiment_score = score
            scored_articles.append(article)
            total_score += score
        avg_score = total_score / len(scored_articles) if scored_articles else 0.0
        return SentimentResult(
            ticker=ticker,
            overall_score=round(avg_score, 4),
            articles=scored_articles,
        )

    async def analyze(self, ticker: str) -> dict:
        result = await self.get_sentiment(ticker)
        label = "NEUTRAL"
        if result.overall_score >= 0.15:
            label = "POSITIVE"
        elif result.overall_score <= -0.15:
            label = "NEGATIVE"
        return {
            "ticker": ticker,
            "score": result.overall_score,
            "label": label,
            "article_count": len(result.articles),
        }
