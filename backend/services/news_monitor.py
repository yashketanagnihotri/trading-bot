import logging
import time
import feedparser
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from textblob import TextBlob
from backend.core.config import settings

logger = logging.getLogger(__name__)

class NewsMonitor:
    def __init__(self):
        self.last_news_check = 0
        self.news_cache = []
        self.trading_paused = False
        self.pause_until = None
        self.pause_reason = None
        
        # High-impact keywords that trigger trading pause
        self.high_impact_keywords = [
            'rbi', 'reserve bank', 'repo rate', 'monetary policy',
            'budget', 'union budget', 'finance minister',
            'sebi', 'circuit breaker', 'trading halt',
            'ban', 'scam', 'fraud', 'investigation',
            'war', 'attack', 'emergency', 'lockdown'
        ]
        
        # RSS feeds for Indian financial news
        self.rss_feeds = [
            'https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms',  # ET Markets
            'https://www.moneycontrol.com/rss/marketreports.xml',  # MoneyControl
            'https://www.business-standard.com/rss/markets-106.rss',  # Business Standard
        ]
        
        # Fetch news immediately on startup
        logger.info("Fetching initial news...")
        self.fetch_latest_news()
    
    def fetch_latest_news(self) -> List[Dict]:
        """Fetch news from multiple sources"""
        news_items = []
        
        try:
            # Fetch from RSS feeds
            for feed_url in self.rss_feeds:
                try:
                    feed = feedparser.parse(feed_url)
                    for entry in feed.entries[:5]:  # Get top 5 from each source
                        news_items.append({
                            'time': datetime.now().isoformat(),
                            'headline': entry.title,
                            'source': feed.feed.title if hasattr(feed.feed, 'title') else 'RSS',
                            'link': entry.link if hasattr(entry, 'link') else '',
                            'published': entry.published if hasattr(entry, 'published') else ''
                        })
                except Exception as e:
                    logger.error(f"Error fetching RSS feed {feed_url}: {e}")
            
            # Fetch from NewsAPI if key is available
            if hasattr(settings, 'NEWSAPI_KEY') and settings.NEWSAPI_KEY:
                try:
                    url = 'https://newsapi.org/v2/top-headlines'
                    params = {
                        'apiKey': settings.NEWSAPI_KEY,
                        'country': 'in',
                        'category': 'business',
                        'pageSize': 10
                    }
                    response = requests.get(url, params=params, timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        for article in data.get('articles', []):
                            news_items.append({
                                'time': article.get('publishedAt', datetime.now().isoformat()),
                                'headline': article.get('title', ''),
                                'source': article.get('source', {}).get('name', 'NewsAPI'),
                                'link': article.get('url', ''),
                                'published': article.get('publishedAt', '')
                            })
                except Exception as e:
                    logger.error(f"Error fetching NewsAPI: {e}")
            
            # Analyze sentiment for each news item
            for item in news_items:
                item['sentiment'] = self.analyze_sentiment(item['headline'])
                item['impact'] = self.assess_impact(item['headline'])
            
            # Update cache
            self.news_cache = news_items[:20]  # Keep latest 20
            self.last_news_check = time.time()
            
            logger.info(f"Fetched {len(news_items)} news items")
            return news_items
            
        except Exception as e:
            logger.error(f"Error in fetch_latest_news: {e}")
            return []
    
    def analyze_sentiment(self, text: str) -> str:
        """Analyze sentiment of text using TextBlob"""
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                return 'positive'
            elif polarity < -0.1:
                return 'negative'
            else:
                return 'neutral'
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return 'neutral'
    
    def assess_impact(self, headline: str) -> str:
        """Assess the impact level of news"""
        headline_lower = headline.lower()
        
        # Check for high-impact keywords
        for keyword in self.high_impact_keywords:
            if keyword in headline_lower:
                return 'HIGH'
        
        # Medium impact indicators
        medium_keywords = ['nifty', 'sensex', 'market', 'stock', 'index', 'earnings', 'result']
        for keyword in medium_keywords:
            if keyword in headline_lower:
                return 'MEDIUM'
        
        return 'LOW'
    
    def detect_market_events(self, news_items: List[Dict]) -> bool:
        """Detect if there's a major market event"""
        for item in news_items:
            if item['impact'] == 'HIGH':
                # Check if news is recent (within last 30 minutes)
                try:
                    news_time = datetime.fromisoformat(item['time'].replace('Z', '+00:00'))
                    if datetime.now() - news_time < timedelta(minutes=30):
                        logger.warning(f"High-impact news detected: {item['headline']}")
                        return True
                except:
                    pass
        return False
    
    def should_pause_trading(self) -> bool:
        """Check if trading should be paused due to news"""
        # Check if currently in pause period
        if self.pause_until and datetime.now() < self.pause_until:
            return True
        else:
            self.trading_paused = False
            self.pause_until = None
            self.pause_reason = None
        
        # Check for new high-impact news
        if time.time() - self.last_news_check > 300:  # Check every 5 minutes
            news_items = self.fetch_latest_news()
            
            if self.detect_market_events(news_items):
                # Pause trading for 10 minutes
                self.trading_paused = True
                self.pause_until = datetime.now() + timedelta(minutes=10)
                
                # Find the high-impact news
                for item in news_items:
                    if item['impact'] == 'HIGH':
                        self.pause_reason = item['headline']
                        break
                
                logger.warning(f"Trading paused due to: {self.pause_reason}")
                return True
        
        return False
    
    def get_news_summary(self) -> Dict:
        """Get news summary for dashboard"""
        return {
            'latest_news': self.news_cache[:10],
            'trading_paused': self.trading_paused,
            'pause_reason': self.pause_reason,
            'pause_until': self.pause_until.isoformat() if self.pause_until else None
        }
    
    def get_market_sentiment(self) -> str:
        """Get overall market sentiment from recent news"""
        if not self.news_cache:
            return 'neutral'
        
        sentiments = [item['sentiment'] for item in self.news_cache[:10]]
        positive_count = sentiments.count('positive')
        negative_count = sentiments.count('negative')
        
        if positive_count > negative_count * 1.5:
            return 'positive'
        elif negative_count > positive_count * 1.5:
            return 'negative'
        else:
            return 'neutral'

# Global instance
news_monitor = NewsMonitor()
