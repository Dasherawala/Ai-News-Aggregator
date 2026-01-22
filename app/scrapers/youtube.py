from datetime import datetime, timedelta, timezone
from typing import List, Optional

import feedparser
from pydantic import BaseModel

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable
)


# =====================
# Models
# =====================

class ChannelVideo(BaseModel):
    title: str
    url: str
    video_id: str
    published_at: datetime
    description: str
    transcript: Optional[str] = None


# =====================
# Scraper
# =====================

class YouTubeScraper:

    def _get_rss_url(self, channel_id: str) -> str:
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"

    def _extract_video_id(self, url: str) -> str:
        if "watch?v=" in url:
            return url.split("v=")[1].split("&")[0]
        if "youtu.be/" in url:
            return url.split("youtu.be/")[1].split("?")[0]
        if "shorts/" in url:
            return url.split("shorts/")[1].split("?")[0]
        return url

    # ✅ THIS IS THE ONLY CORRECT TRANSCRIPT METHOD
    def get_transcript(self, video_id: str) -> Optional[str]:
        try:
            transcript = YouTubeTranscriptApi.get_transcript(
                video_id,
                languages=["en"]
            )
            return " ".join(seg["text"] for seg in transcript)

        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
            print(f"[Transcript] Not available for {video_id}")
            return None

        except Exception as e:
            print(f"[Transcript Error] {video_id}: {e}")
            return None

    def get_latest_videos(
        self,
        channel_id: str,
        hours: int = 168,
        include_shorts: bool = False
    ) -> List[ChannelVideo]:

        feed = feedparser.parse(self._get_rss_url(channel_id))
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

        videos: List[ChannelVideo] = []

        for entry in feed.entries:
            if not include_shorts and "/shorts/" in entry.link:
                continue

            published = datetime(
                *entry.published_parsed[:6],
                tzinfo=timezone.utc
            )

            if published >= cutoff:
                videos.append(ChannelVideo(
                    title=entry.title,
                    url=entry.link,
                    video_id=self._extract_video_id(entry.link),
                    published_at=published,
                    description=entry.get("summary", "")
                ))

        print(f"[RSS] Found {len(videos)} videos")
        return videos

    def scrape_channel(
        self,
        channel_id: str,
        hours: int = 500,
        include_shorts: bool = False
    ) -> List[ChannelVideo]:

        videos = self.get_latest_videos(channel_id, hours, include_shorts)
        results: List[ChannelVideo] = []

        for video in videos:
            print(f"[Transcript] Fetching for {video.video_id}")
            transcript = self.get_transcript(video.video_id)

            results.append(
                video.model_copy(update={"transcript": transcript})
            )

        return results


# =====================
# Manual Test
# =====================

if __name__ == "__main__":
    scraper = YouTubeScraper()

    MATTHEW_BERMAN_CHANNEL_ID = "UCawZsQWqfGSbCI5yjkdVkTA"

    videos = scraper.scrape_channel(
        channel_id=MATTHEW_BERMAN_CHANNEL_ID,
        hours=500
    )

    print(f"\nTotal videos scraped: {len(videos)}\n")

    for i, v in enumerate(videos, 1):
        print(f"{i}. {v.title}")
        print(f"URL: {v.url}")
        print(f"Published: {v.published_at}")
        print(
            f"Transcript: "
            f"{v.transcript[:200] + '...' if v.transcript else 'No transcript'}\n"
        )
