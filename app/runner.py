from typing import List, Dict
from .config import YOUTUBE_CHANNELS
from .scrapers.youtube import YouTubeScraper
from .scrapers.openai import OpenAIScraper
from .scrapers.anthropic import AnthropicScraper
from .database.repository import Repository
import logging

logging.basicConfig(level=logging.INFO)

def save_articles(repo: Repository, articles: list, method_name: str):
    """Helper function to save articles to the database."""
    if not articles:
        return

    article_dicts = [
        {
            "guid": a.guid,
            "title": a.title,
            "url": a.url,
            "published_at": a.published_at,
            "description": a.description,
            "category": a.category
        }
        for a in articles
    ]
    getattr(repo, method_name)(article_dicts)


def run_scrapers(hours: int = 168) -> Dict[str, list]:
    """Run all scrapers and store results in the database."""
    repo = Repository()
    youtube_scraper = YouTubeScraper()
    openai_scraper = OpenAIScraper()
    anthropic_scraper = AnthropicScraper()

    # --- YouTube ---
    youtube_videos = []
    video_dicts = []

    for channel_id in YOUTUBE_CHANNELS:
        try:
            videos = youtube_scraper.get_latest_videos(channel_id, hours=hours)
        except Exception as e:
            logging.error(f"Failed to scrape channel {channel_id}: {e}")
            videos = []

        youtube_videos.extend(videos)
        video_dicts.extend([
            {
                "video_id": v.video_id,
                "title": v.title,
                "url": v.url,
                "channel_id": channel_id,
                "published_at": v.published_at,
                "description": v.description,
                "transcript": v.transcript
            }
            for v in videos
        ])

    if video_dicts:
        repo.bulk_create_youtube_videos(video_dicts)

    # --- OpenAI ---
    try:
        openai_articles = openai_scraper.get_articles(hours=hours)
    except Exception as e:
        logging.error(f"Failed to scrape OpenAI articles: {e}")
        openai_articles = []

    save_articles(repo, openai_articles, "bulk_create_openai_articles")

    # --- Anthropic ---
    try:
        anthropic_articles = anthropic_scraper.get_articles(hours=hours)
    except Exception as e:
        logging.error(f"Failed to scrape Anthropic articles: {e}")
        anthropic_articles = []

    save_articles(repo, anthropic_articles, "bulk_create_anthropic_articles")

    return {
        "youtube": youtube_videos,
        "openai": openai_articles,
        "anthropic": anthropic_articles,
    }


if __name__ == "__main__":
    results = run_scrapers(hours=24)
    print(f"YouTube videos: {len(results['youtube'])}")
    print(f"OpenAI articles: {len(results['openai'])}")
    print(f"Anthropic articles: {len(results['anthropic'])}")
